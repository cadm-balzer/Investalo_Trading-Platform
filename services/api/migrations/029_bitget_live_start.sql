-- A live CBT start has its own user-verification purpose and durable receipt.
CREATE TABLE platform.bitget_live_start_proofs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id uuid NOT NULL,
    user_id uuid NOT NULL,
    account_id uuid NOT NULL,
    rp_id text NOT NULL,
    auth_epoch bigint NOT NULL,
    oidc_auth_time bigint NOT NULL,
    session_binding bytea NOT NULL CHECK (octet_length(session_binding)=32),
    challenge bytea NOT NULL CHECK (octet_length(challenge)=32),
    passkey_id uuid NOT NULL REFERENCES platform.passkey_credentials(passkey_id),
    passkey_version bigint NOT NULL,
    terms jsonb NOT NULL,
    prepared_at bigint NOT NULL,
    expires_at bigint NOT NULL CHECK (expires_at>prepared_at AND expires_at<=prepared_at+120),
    claimed_transaction xid8,
    verified_at bigint,
    UNIQUE (rp_id,challenge),
    FOREIGN KEY (tenant_id,user_id,account_id)
        REFERENCES platform.bitget_live_capital(tenant_id,user_id,account_id),
    CHECK (verified_at IS NULL OR claimed_transaction IS NOT NULL)
);

CREATE TABLE platform.bitget_live_control (
    tenant_id uuid NOT NULL,
    user_id uuid NOT NULL,
    account_id uuid NOT NULL,
    revision integer NOT NULL CHECK (revision>0),
    start_id uuid REFERENCES platform.bitget_live_start_proofs(id),
    PRIMARY KEY (tenant_id,user_id,account_id),
    FOREIGN KEY (tenant_id,user_id,account_id)
        REFERENCES platform.bitget_live_capital(tenant_id,user_id,account_id)
);

ALTER TABLE platform.bitget_live_start_proofs ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform.bitget_live_start_proofs FORCE ROW LEVEL SECURITY;
ALTER TABLE platform.bitget_live_control ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform.bitget_live_control FORCE ROW LEVEL SECURITY;
CREATE POLICY migration_management ON platform.bitget_live_start_proofs
    TO investalo_migration USING (true) WITH CHECK (true);
CREATE POLICY migration_management ON platform.bitget_live_control
    TO investalo_migration USING (true) WITH CHECK (true);
REVOKE ALL ON platform.bitget_live_start_proofs,platform.bitget_live_control
    FROM PUBLIC,investalo_runtime,investalo_credentials_worker,investalo_research_worker;

-- The capital row is the stable lock, including before the first control row exists.
CREATE FUNCTION platform.bitget_live_control_terms(p_tenant uuid,p_user uuid,p_account uuid,p_start boolean)
RETURNS jsonb LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE
    account_record record;
    connection_record record;
    generation integer;
BEGIN
    SELECT a.name,a.status,b.capital_usdt,b.revision INTO account_record
    FROM platform.bitget_live_capital b JOIN platform.accounts a
        ON (a.tenant_id,a.id)=(b.tenant_id,b.account_id)
    WHERE (b.tenant_id,b.user_id,b.account_id)=(p_tenant,p_user,p_account)
      AND a.broker='bitget' AND a.mode='read_only' AND a.currency='USDT'
    FOR UPDATE OF b FOR SHARE OF a;
    IF NOT FOUND THEN RAISE EXCEPTION 'access_denied' USING ERRCODE='42501'; END IF;
    SELECT c.revision INTO generation FROM platform.bitget_live_control c
        WHERE (c.tenant_id,c.user_id,c.account_id)=(p_tenant,p_user,p_account);
    IF NOT p_start THEN
        RETURN jsonb_build_object('account_id',p_account,'control_revision',coalesce(generation,0));
    END IF;
    IF account_record.status NOT IN ('disconnected','ready') OR account_record.capital_usdt IS NULL OR account_record.capital_usdt<=0 THEN
        RAISE EXCEPTION 'start_unavailable' USING ERRCODE='42501';
    END IF;
    SELECT c.connection_id,c.credential_revision,c.storage_version INTO STRICT connection_record
    FROM platform.credential_connections c
    WHERE (c.tenant_id,c.user_id,c.platform_account_id)=(p_tenant,p_user,p_account)
      AND c.status='active' AND c.connection_mode='real_futures_trading' FOR SHARE OF c;
    RETURN jsonb_build_object('purpose','bitget-cbt-live-start/1','account_id',p_account,
        'account_name',account_record.name,'capital_usdt',account_record.capital_usdt::text,
        'capital_revision',account_record.revision,'connection_id',connection_record.connection_id,
        'credential_revision',connection_record.credential_revision,'storage_version',connection_record.storage_version,
        'control_revision',coalesce(generation,0),'leverage',2,'basket_limit',3,
        'symbols',jsonb_build_array('AVAXUSDT','BNBUSDT','BTCUSDT','ETHUSDT','LINKUSDT','SOLUSDT','XRPUSDT'));
END $$;

CREATE FUNCTION platform.bitget_live_start_prepare(p_account uuid,p_capital_revision integer,p_rp text,
    p_binding bytea,p_challenge bytea,p_session_expires bigint,p_epoch bigint,p_oidc_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record; factor record; terms jsonb; proof platform.bitget_live_start_proofs%ROWTYPE; now_seconds bigint;
BEGIN
    SELECT * INTO STRICT actor FROM platform.passkey_actor(p_epoch,p_oidc_auth_time);
    PERFORM platform.passkey_rp(p_rp);
    PERFORM platform.passkey_slot(actor.tenant_id,actor.user_id,p_rp);
    terms:=platform.bitget_live_control_terms(actor.tenant_id,actor.user_id,p_account,true);
    SELECT * INTO STRICT factor FROM platform.passkey_read(p_rp,p_epoch,p_oidc_auth_time)
        WHERE status='active' AND enrollment_epoch=p_epoch AND storage_version<9007199254740991;
    now_seconds:=floor(extract(epoch FROM clock_timestamp()))::bigint;
    IF (terms->>'capital_revision')::integer IS DISTINCT FROM p_capital_revision
       OR p_binding IS NULL OR octet_length(p_binding)<>32
       OR p_challenge IS NULL OR octet_length(p_challenge)<>32
       OR p_session_expires IS NULL OR p_session_expires<=now_seconds
       OR EXISTS(SELECT 1 FROM platform.bitget_live_start_proofs a
            WHERE (a.tenant_id,a.user_id,a.rp_id)=(actor.tenant_id,actor.user_id,p_rp)
              AND a.verified_at IS NULL AND a.expires_at>now_seconds OFFSET 7) THEN
        RAISE EXCEPTION 'start_unavailable' USING ERRCODE='42501';
    END IF;
    INSERT INTO platform.bitget_live_start_proofs
        (tenant_id,user_id,account_id,rp_id,auth_epoch,oidc_auth_time,session_binding,challenge,
         passkey_id,passkey_version,terms,prepared_at,expires_at)
    VALUES (actor.tenant_id,actor.user_id,p_account,p_rp,p_epoch,p_oidc_auth_time,p_binding,p_challenge,
         factor.passkey_id,factor.storage_version,terms,now_seconds,least(p_session_expires,now_seconds+120))
    RETURNING * INTO proof;
    RETURN jsonb_build_object('attempt_id',proof.id,'terms',proof.terms,'prepared_at',proof.prepared_at,
        'expires_at',proof.expires_at,'passkey_id',proof.passkey_id,'passkey_version',proof.passkey_version);
END $$;

-- Internal row lock shared by claim and verification. The actor and account are always checked first.
CREATE FUNCTION platform.bitget_live_start_lock(p_account uuid,p_id uuid,p_rp text,p_binding bytea,
    p_epoch bigint,p_oidc_auth_time bigint)
RETURNS platform.bitget_live_start_proofs LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE actor record; proof platform.bitget_live_start_proofs%ROWTYPE; current_terms jsonb;
BEGIN
    SELECT * INTO STRICT actor FROM platform.passkey_actor(p_epoch,p_oidc_auth_time);
    PERFORM platform.passkey_rp(p_rp);
    PERFORM platform.passkey_slot(actor.tenant_id,actor.user_id,p_rp);
    current_terms:=platform.bitget_live_control_terms(actor.tenant_id,actor.user_id,p_account,true);
    SELECT a.* INTO STRICT proof FROM platform.bitget_live_start_proofs a
        WHERE a.id=p_id AND (a.tenant_id,a.user_id,a.account_id)=(actor.tenant_id,actor.user_id,p_account)
          AND a.rp_id=p_rp AND a.session_binding=p_binding AND a.auth_epoch=p_epoch
          AND a.oidc_auth_time=p_oidc_auth_time FOR UPDATE OF a;
    IF proof.verified_at IS NOT NULL OR current_terms<>proof.terms
       OR proof.expires_at<=extract(epoch FROM clock_timestamp()) THEN
        RAISE EXCEPTION 'start_unavailable' USING ERRCODE='42501';
    END IF;
    RETURN proof;
END $$;

CREATE FUNCTION platform.bitget_live_start_claim(p_account uuid,p_id uuid,p_rp text,p_binding bytea,
    p_epoch bigint,p_oidc_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE proof platform.bitget_live_start_proofs%ROWTYPE;
BEGIN
    proof:=platform.bitget_live_start_lock(p_account,p_id,p_rp,p_binding,p_epoch,p_oidc_auth_time);
    IF proof.claimed_transaction IS NOT NULL THEN RAISE EXCEPTION 'already_claimed' USING ERRCODE='42501'; END IF;
    UPDATE platform.bitget_live_start_proofs SET claimed_transaction=pg_current_xact_id() WHERE id=proof.id;
    RETURN jsonb_build_object('attempt_id',proof.id,'terms',proof.terms,'prepared_at',proof.prepared_at,
        'expires_at',proof.expires_at,'passkey_id',proof.passkey_id,'passkey_version',proof.passkey_version,
        'challenge',translate(rtrim(encode(proof.challenge,'base64'),'='),'+/','-_'));
END $$;

CREATE FUNCTION platform.bitget_live_start_finish(p_account uuid,p_id uuid,p_rp text,p_binding bytea,
    p_counter bigint,p_backed_up boolean,p_checked_at bigint,p_epoch bigint,p_oidc_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE proof platform.bitget_live_start_proofs%ROWTYPE; now_seconds bigint; next_revision integer;
BEGIN
    proof:=platform.bitget_live_start_lock(p_account,p_id,p_rp,p_binding,p_epoch,p_oidc_auth_time);
    now_seconds:=floor(extract(epoch FROM clock_timestamp()))::bigint;
    IF proof.claimed_transaction IS NULL OR proof.claimed_transaction=pg_current_xact_id()
       OR p_checked_at IS NULL OR p_checked_at<greatest(proof.prepared_at,now_seconds-15)
       OR p_checked_at>least(proof.expires_at-1,now_seconds+5) THEN
        RAISE EXCEPTION 'invalid_verification' USING ERRCODE='42501';
    END IF;
    PERFORM platform.passkey_assertion_cas(proof.passkey_id,proof.passkey_version,p_counter,p_backed_up,
        p_epoch,p_oidc_auth_time);
    IF proof.expires_at<=extract(epoch FROM clock_timestamp()) THEN
        RAISE EXCEPTION 'start_unavailable' USING ERRCODE='42501';
    END IF;
    next_revision:=(proof.terms->>'control_revision')::integer+1;
    UPDATE platform.bitget_live_start_proofs SET verified_at=p_checked_at WHERE id=proof.id;
    INSERT INTO platform.bitget_live_control (tenant_id,user_id,account_id,revision,start_id)
        VALUES (proof.tenant_id,proof.user_id,proof.account_id,next_revision,proof.id)
        ON CONFLICT (tenant_id,user_id,account_id) DO UPDATE
        SET revision=excluded.revision,start_id=excluded.start_id;
    RETURN jsonb_build_object('state','start_confirmed','revision',next_revision,'receipt_id',proof.id);
END $$;

CREATE FUNCTION platform.bitget_live_start_pause(p_account uuid,p_revision integer,p_epoch bigint,p_oidc_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record; terms jsonb; next_revision integer;
BEGIN
    SELECT * INTO STRICT actor FROM platform.passkey_actor(p_epoch,p_oidc_auth_time);
    terms:=platform.bitget_live_control_terms(actor.tenant_id,actor.user_id,p_account,false);
    IF (terms->>'control_revision')::integer IS DISTINCT FROM p_revision THEN
        RAISE EXCEPTION 'concurrent_change' USING ERRCODE='40001';
    END IF;
    next_revision:=p_revision+1;
    INSERT INTO platform.bitget_live_control (tenant_id,user_id,account_id,revision,start_id)
        VALUES (actor.tenant_id,actor.user_id,p_account,next_revision,NULL)
        ON CONFLICT (tenant_id,user_id,account_id) DO UPDATE
        SET revision=excluded.revision,start_id=NULL;
    RETURN jsonb_build_object('state','paused','revision',next_revision,'receipt_id',NULL);
END $$;

CREATE FUNCTION platform.bitget_live_current_start(p_tenant uuid,p_user uuid,p_account uuid)
RETURNS jsonb LANGUAGE plpgsql SET search_path=pg_catalog AS $$
DECLARE receipt jsonb;
BEGIN
    SELECT jsonb_build_object('receipt_id',p.id,'revision',control.revision,'terms',p.terms,
        'verified_at',p.verified_at) INTO receipt
    FROM platform.bitget_live_control control
    JOIN platform.bitget_live_start_proofs p ON p.id=control.start_id
        AND (p.tenant_id,p.user_id,p.account_id)=(control.tenant_id,control.user_id,control.account_id)
    JOIN platform.users u ON u.id=p.user_id AND u.active AND u.auth_epoch=p.auth_epoch
        AND p.oidc_auth_time>=extract(epoch FROM u.reauth_after)
    JOIN platform.passkey_credentials k ON k.passkey_id=p.passkey_id AND k.status='active'
        AND k.enrollment_epoch=p.auth_epoch
    JOIN platform.bitget_live_capital b ON (b.tenant_id,b.user_id,b.account_id)=(p.tenant_id,p.user_id,p.account_id)
        AND b.revision=(p.terms->>'capital_revision')::integer AND b.capital_usdt=(p.terms->>'capital_usdt')::numeric
    JOIN platform.accounts a ON (a.tenant_id,a.id)=(p.tenant_id,p.account_id) AND a.status IN ('disconnected','ready')
    JOIN platform.credential_connections c ON (c.tenant_id,c.user_id,c.platform_account_id)=(p.tenant_id,p.user_id,p.account_id)
        AND c.connection_id=(p.terms->>'connection_id')::uuid AND c.status='active'
        AND c.connection_mode='real_futures_trading' AND c.credential_revision=(p.terms->>'credential_revision')::bigint
        AND c.storage_version=(p.terms->>'storage_version')::bigint
    WHERE (control.tenant_id,control.user_id,control.account_id)=(p_tenant,p_user,p_account)
      AND control.revision=(p.terms->>'control_revision')::integer+1 AND p.verified_at IS NOT NULL;
    RETURN receipt;
END $$;

CREATE FUNCTION platform.bitget_live_start_status(p_account uuid,p_epoch bigint,p_oidc_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record; terms jsonb; result jsonb;
BEGIN
    SELECT * INTO STRICT actor FROM platform.passkey_actor(p_epoch,p_oidc_auth_time);
    terms:=platform.bitget_live_control_terms(actor.tenant_id,actor.user_id,p_account,false);
    SELECT jsonb_build_object('state',CASE WHEN c.start_id IS NULL THEN 'paused'
        WHEN platform.bitget_live_current_start(actor.tenant_id,actor.user_id,p_account) IS NULL THEN 'stale'
        ELSE 'start_confirmed' END,
        'revision',c.revision,'receipt_id',c.start_id) INTO result
    FROM platform.bitget_live_control c
    WHERE (c.tenant_id,c.user_id,c.account_id)=(actor.tenant_id,actor.user_id,p_account);
    RETURN coalesce(result,jsonb_build_object('state','paused','revision',0,'receipt_id',NULL));
END $$;

CREATE FUNCTION platform.bitget_live_worker_start(p_account uuid)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record;
BEGIN
    IF platform.bitget_live_key_account(p_account) IS NOT TRUE THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    SELECT * INTO STRICT actor FROM platform.credential_context();
    RETURN platform.bitget_live_current_start(actor.tenant_id,actor.user_id,p_account);
END $$;

REVOKE ALL ON FUNCTION platform.bitget_live_control_terms(uuid,uuid,uuid,boolean),
    platform.bitget_live_current_start(uuid,uuid,uuid),
    platform.bitget_live_start_lock(uuid,uuid,text,bytea,bigint,bigint),
    platform.bitget_live_start_prepare(uuid,integer,text,bytea,bytea,bigint,bigint,bigint),
    platform.bitget_live_start_claim(uuid,uuid,text,bytea,bigint,bigint),
    platform.bitget_live_start_finish(uuid,uuid,text,bytea,bigint,boolean,bigint,bigint,bigint),
    platform.bitget_live_start_pause(uuid,integer,bigint,bigint),
    platform.bitget_live_start_status(uuid,bigint,bigint),platform.bitget_live_worker_start(uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION
    platform.bitget_live_start_prepare(uuid,integer,text,bytea,bytea,bigint,bigint,bigint),
    platform.bitget_live_start_claim(uuid,uuid,text,bytea,bigint,bigint),
    platform.bitget_live_start_finish(uuid,uuid,text,bytea,bigint,boolean,bigint,bigint,bigint),
    platform.bitget_live_start_pause(uuid,integer,bigint,bigint),
    platform.bitget_live_start_status(uuid,bigint,bigint) TO investalo_runtime;
GRANT EXECUTE ON FUNCTION platform.bitget_live_worker_start(uuid) TO investalo_credentials_worker;
