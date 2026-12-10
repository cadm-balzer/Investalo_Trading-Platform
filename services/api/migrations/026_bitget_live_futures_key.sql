-- A trading-capable key binds to the existing pilot account. This grants no order authority.
ALTER TABLE platform.credential_connections DROP CONSTRAINT credential_connections_connection_mode_check;
ALTER TABLE platform.credential_connections ADD CONSTRAINT credential_connections_connection_mode_check
    CHECK (connection_mode IN ('real_read_only', 'real_futures_trading'));

CREATE FUNCTION platform.bitget_live_key_account(p_account uuid)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record;
BEGIN
    IF SESSION_USER <> 'investalo_bitget_live_read' THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    SELECT * INTO STRICT actor FROM platform.credential_context();
    RETURN EXISTS (
        SELECT FROM platform.bitget_live_capital b JOIN platform.accounts a
          ON a.tenant_id=b.tenant_id AND a.id=b.account_id
        WHERE b.tenant_id=actor.tenant_id AND b.user_id=actor.user_id
          AND b.account_id=p_account AND a.broker='bitget' AND a.mode='read_only' AND a.currency='USDT'
    );
END $$;

CREATE FUNCTION platform.bitget_live_futures_key_read(p_account uuid,p_connection uuid)
RETURNS SETOF platform.credential_connections LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record;
BEGIN
    IF platform.bitget_live_key_account(p_account) IS NOT TRUE THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    SELECT * INTO STRICT actor FROM platform.credential_context();
    RETURN QUERY SELECT c.* FROM platform.credential_connections c
        WHERE c.tenant_id=actor.tenant_id AND c.user_id=actor.user_id
          AND c.platform_account_id=p_account AND c.connection_id=p_connection AND c.status='active'
        FOR SHARE OF c;
END $$;

CREATE FUNCTION platform.bitget_live_futures_key_write(p_action text,p_account uuid,p_connection uuid,
    p_revision bigint,p_storage bigint,p_uid text,p_parent text,p_envelope jsonb)
RETURNS SETOF platform.credential_connections LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record; previous platform.credential_connections%ROWTYPE; target jsonb;
BEGIN
    IF platform.bitget_live_key_account(p_account) IS NOT TRUE THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    SELECT * INTO STRICT actor FROM platform.credential_context();
    SELECT a.receipt->'target' INTO STRICT target FROM platform.passkey_credential_authorizations a
        WHERE a.consumed_by=SESSION_USER AND a.state='locked' AND a.lock_transaction=pg_current_xact_id()
          AND a.receipt->>'tenant_id'=actor.tenant_id::text AND a.receipt->>'user_id'=actor.user_id::text;
    IF p_action NOT IN ('register','replace','revoke')
        OR p_action IS DISTINCT FROM target->>'action'
        OR p_account::text IS DISTINCT FROM target->>'platform_account_id'
        OR p_connection::text IS DISTINCT FROM target->>'connection_id'
        OR p_revision::text IS DISTINCT FROM target->>'expected_revision'
        OR p_storage::text IS DISTINCT FROM target->>'expected_storage' THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    IF p_action <> 'revoke' AND (p_uid IS NULL OR p_uid !~ '^[1-9][0-9]{0,19}$'
            OR (p_parent IS NOT NULL AND p_parent !~ '^(0|[1-9][0-9]{0,19})$')
            OR platform.credential_envelope_valid(p_envelope) IS NOT TRUE) THEN
        RAISE EXCEPTION 'invalid_record' USING ERRCODE='22023';
    END IF;
    IF p_action='register' THEN
        RETURN QUERY INSERT INTO platform.credential_connections
            (tenant_id,user_id,platform_account_id,connection_id,broker_uid,parent_uid,
             connection_mode,credential_revision,storage_version,status,envelope)
            VALUES(actor.tenant_id,actor.user_id,p_account,p_connection,p_uid,p_parent,
                   'real_futures_trading',1,1,'active',p_envelope) RETURNING *;
        RETURN;
    END IF;
    SELECT c.* INTO previous FROM platform.bitget_live_futures_key_read(p_account,p_connection) c;
    IF NOT FOUND OR previous.credential_revision IS DISTINCT FROM p_revision
            OR previous.storage_version IS DISTINCT FROM p_storage THEN
        RAISE EXCEPTION 'concurrent_change' USING ERRCODE='40001';
    END IF;
    IF p_action='revoke' THEN
        RETURN QUERY UPDATE platform.credential_connections c SET status='revoked',storage_version=p_storage+1
            WHERE c.tenant_id=actor.tenant_id AND c.connection_id=p_connection RETURNING c.*;
    ELSE
        IF p_uid IS DISTINCT FROM previous.broker_uid OR p_parent IS DISTINCT FROM previous.parent_uid THEN
            RAISE EXCEPTION 'identity_conflict' USING ERRCODE='23505';
        END IF;
        RETURN QUERY UPDATE platform.credential_connections c
            SET credential_revision=p_revision+1,storage_version=p_storage+1,
                connection_mode='real_futures_trading',envelope=p_envelope
            WHERE c.tenant_id=actor.tenant_id AND c.connection_id=p_connection RETURNING c.*;
    END IF;
EXCEPTION WHEN unique_violation THEN
    RAISE EXCEPTION 'identity_conflict' USING ERRCODE='23505';
END $$;

REVOKE ALL ON FUNCTION platform.bitget_live_key_account(uuid),platform.bitget_live_futures_key_read(uuid,uuid),
    platform.bitget_live_futures_key_write(text,uuid,uuid,bigint,bigint,text,text,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION platform.bitget_live_key_account(uuid),platform.bitget_live_futures_key_read(uuid,uuid),
    platform.bitget_live_futures_key_write(text,uuid,uuid,bigint,bigint,text,text,jsonb) TO investalo_credentials_worker;

CREATE OR REPLACE FUNCTION platform.guard_credential_connection()
RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog AS $$
BEGIN
    IF TG_OP IN ('DELETE','TRUNCATE') THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    ELSIF TG_OP='INSERT' THEN
        IF NEW.status<>'active' OR NEW.credential_revision<>1 OR NEW.storage_version<>1 THEN
            RAISE EXCEPTION 'invalid_record' USING ERRCODE='22023';
        END IF;
    ELSE
        IF OLD.status='revoked'
           OR (OLD.tenant_id,OLD.user_id,OLD.platform_account_id,OLD.connection_id,
               OLD.broker_uid,OLD.parent_uid,OLD.broker,OLD.account_family)
              IS DISTINCT FROM
              (NEW.tenant_id,NEW.user_id,NEW.platform_account_id,NEW.connection_id,
               NEW.broker_uid,NEW.parent_uid,NEW.broker,NEW.account_family)
           OR (NEW.connection_mode IS DISTINCT FROM OLD.connection_mode AND NOT (
              SESSION_USER='investalo_bitget_live_read' AND OLD.connection_mode='real_read_only'
              AND NEW.connection_mode='real_futures_trading' AND NEW.status='active'
              AND NEW.credential_revision=OLD.credential_revision+1))
           OR OLD.storage_version=9223372036854775807
           OR NEW.storage_version<>OLD.storage_version+1 THEN
            RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
        END IF;
        IF NEW.status='revoked' THEN
            IF NEW.credential_revision<>OLD.credential_revision OR NEW.envelope IS DISTINCT FROM OLD.envelope THEN
                RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
            END IF;
        ELSIF NEW.status<>'active' OR
              (NEW.credential_revision<>OLD.credential_revision AND
               (OLD.credential_revision=9223372036854775807 OR NEW.credential_revision<>OLD.credential_revision+1)) OR
              (NEW.credential_revision=OLD.credential_revision AND
               (NEW.envelope->'payload_nonce' IS DISTINCT FROM OLD.envelope->'payload_nonce'
                OR NEW.envelope->'ciphertext' IS DISTINCT FROM OLD.envelope->'ciphertext')) THEN
            RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE OR REPLACE FUNCTION platform.credential_owned(p_connection uuid,p_for_revoke boolean DEFAULT false)
RETURNS platform.credential_connections
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE context_row record; connection_row platform.credential_connections%ROWTYPE;
BEGIN
    SELECT * INTO STRICT context_row FROM platform.credential_context();
    SELECT c.* INTO connection_row FROM platform.credential_connections c
        JOIN platform.accounts a ON a.tenant_id=c.tenant_id AND a.id=c.platform_account_id
        WHERE c.tenant_id=context_row.tenant_id AND c.user_id=context_row.user_id
          AND c.connection_id=p_connection AND c.status='active'
          AND c.connection_mode='real_read_only'
          AND (p_for_revoke OR (a.broker='bitget' AND a.mode='read_only' AND a.status<>'paused'))
        FOR UPDATE OF c FOR SHARE OF a;
    IF NOT FOUND THEN RAISE EXCEPTION 'access_denied' USING ERRCODE='42501'; END IF;
    RETURN connection_row;
END $$;
