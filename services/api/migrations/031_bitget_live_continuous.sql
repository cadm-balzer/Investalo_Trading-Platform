-- Only a new assertion explicitly prepared for ongoing trading grants it.
ALTER TABLE platform.bitget_live_start_proofs ADD COLUMN continuous boolean NOT NULL DEFAULT false;

CREATE FUNCTION platform.bitget_live_continuous_prepare(p_account uuid,p_revision integer,p_symbols text[],p_limit integer,p_rp text,
    p_binding bytea,p_challenge bytea,p_session_expires bigint,p_epoch bigint,p_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE attempt jsonb; settings jsonb;
BEGIN
    IF p_symbols IS NULL OR p_limit IS NULL OR p_limit NOT BETWEEN 3 AND 7
       OR NOT (cardinality(p_symbols) BETWEEN 1 AND 7)
       OR EXISTS (SELECT 1 FROM unnest(p_symbols) AS symbol
                   WHERE symbol IS NULL OR symbol NOT IN ('AVAXUSDT','BNBUSDT','BTCUSDT','ETHUSDT',
                                                         'LINKUSDT','SOLUSDT','XRPUSDT'))
       OR cardinality(p_symbols)<>(SELECT count(DISTINCT symbol) FROM unnest(p_symbols) AS symbol) THEN
        RAISE EXCEPTION 'invalid_live_symbols' USING ERRCODE='22023';
    END IF;
    attempt:=platform.bitget_live_start_prepare(p_account,p_revision,p_rp,p_binding,p_challenge,
        p_session_expires,p_epoch,p_auth_time);
    settings:=jsonb_build_object('symbols',p_symbols,'basket_limit',p_limit);
    UPDATE platform.bitget_live_start_proofs SET continuous=true,terms=terms||settings
    WHERE id=(attempt->>'attempt_id')::uuid;
    RETURN jsonb_set(attempt,'{terms}',(attempt->'terms')||settings);
END $$;

CREATE OR REPLACE FUNCTION platform.bitget_live_start_lock(p_account uuid,p_id uuid,p_rp text,p_binding bytea,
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
    IF proof.continuous THEN
        current_terms:=current_terms||jsonb_build_object('symbols',proof.terms->'symbols',
                                                         'basket_limit',proof.terms->'basket_limit');
    END IF;
    IF proof.verified_at IS NOT NULL OR current_terms<>proof.terms
       OR proof.expires_at<=extract(epoch FROM clock_timestamp()) THEN
        RAISE EXCEPTION 'start_unavailable' USING ERRCODE='42501';
    END IF;
    RETURN proof;
END $$;

CREATE FUNCTION platform.bitget_live_continuous_claim(p_account uuid,p_id uuid,p_rp text,p_binding bytea,
    p_epoch bigint,p_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE attempt jsonb;
BEGIN
    attempt:=platform.bitget_live_start_claim(p_account,p_id,p_rp,p_binding,p_epoch,p_auth_time);
    IF NOT EXISTS (SELECT 1 FROM platform.bitget_live_start_proofs WHERE id=p_id AND continuous) THEN
        RAISE EXCEPTION 'continuous_start_required' USING ERRCODE='42501';
    END IF;
    RETURN attempt;
END $$;

CREATE FUNCTION platform.bitget_live_continuous_finish(p_account uuid,p_id uuid,p_rp text,p_binding bytea,
    p_counter bigint,p_backed_up boolean,p_checked_at bigint,p_epoch bigint,p_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM platform.bitget_live_start_proofs WHERE id=p_id AND continuous) THEN
        RAISE EXCEPTION 'continuous_start_required' USING ERRCODE='42501';
    END IF;
    PERFORM platform.bitget_live_start_finish(p_account,p_id,p_rp,p_binding,p_counter,p_backed_up,
        p_checked_at,p_epoch,p_auth_time);
    RETURN platform.bitget_live_continuous_status(p_account,p_epoch,p_auth_time);
END $$;

CREATE FUNCTION platform.bitget_live_continuous_worker_start(p_account uuid)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE receipt jsonb;
BEGIN
    receipt:=platform.bitget_live_worker_start(p_account);
    IF NOT EXISTS (SELECT 1 FROM platform.bitget_live_start_proofs WHERE id=(receipt->>'receipt_id')::uuid
        AND continuous) THEN
        RETURN NULL;
    END IF;
    RETURN receipt;
END $$;

CREATE FUNCTION platform.bitget_live_continuous_status(p_account uuid,p_epoch bigint,p_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record; status jsonb; configured jsonb;
BEGIN
    SELECT * INTO STRICT actor FROM platform.passkey_actor(p_epoch,p_auth_time);
    status:=platform.bitget_live_start_status(p_account,p_epoch,p_auth_time);
    IF status->>'state'='start_confirmed' AND NOT EXISTS (
        SELECT 1 FROM platform.bitget_live_start_proofs WHERE id=(status->>'receipt_id')::uuid AND continuous) THEN
        status:=jsonb_set(status,'{state}','"pilot_confirmed"');
    END IF;
    SELECT jsonb_build_object('symbols',p.terms->'symbols','basket_limit',p.terms->'basket_limit') INTO configured
    FROM platform.bitget_live_start_proofs p
    WHERE (p.tenant_id,p.user_id,p.account_id)=(actor.tenant_id,actor.user_id,p_account)
      AND p.continuous AND p.verified_at IS NOT NULL
    ORDER BY (p.terms->>'control_revision')::integer DESC LIMIT 1;
    RETURN status||coalesce(configured,jsonb_build_object('basket_limit',3,
        'symbols',jsonb_build_array('AVAXUSDT','BNBUSDT','BTCUSDT','ETHUSDT','LINKUSDT','SOLUSDT','XRPUSDT')));
END $$;

CREATE FUNCTION platform.bitget_live_continuous_pause(p_account uuid,p_revision integer,p_epoch bigint,p_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
BEGIN
    PERFORM platform.bitget_live_start_pause(p_account,p_revision,p_epoch,p_auth_time);
    RETURN platform.bitget_live_continuous_status(p_account,p_epoch,p_auth_time);
END $$;

REVOKE ALL ON FUNCTION
    platform.bitget_live_continuous_prepare(uuid,integer,text[],integer,text,bytea,bytea,bigint,bigint,bigint),
    platform.bitget_live_continuous_claim(uuid,uuid,text,bytea,bigint,bigint),
    platform.bitget_live_continuous_finish(uuid,uuid,text,bytea,bigint,boolean,bigint,bigint,bigint),
    platform.bitget_live_continuous_pause(uuid,integer,bigint,bigint),
    platform.bitget_live_continuous_status(uuid,bigint,bigint),
    platform.bitget_live_continuous_worker_start(uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION
    platform.bitget_live_continuous_prepare(uuid,integer,text[],integer,text,bytea,bytea,bigint,bigint,bigint),
    platform.bitget_live_continuous_claim(uuid,uuid,text,bytea,bigint,bigint),
    platform.bitget_live_continuous_finish(uuid,uuid,text,bytea,bigint,boolean,bigint,bigint,bigint),
    platform.bitget_live_continuous_pause(uuid,integer,bigint,bigint),
    platform.bitget_live_continuous_status(uuid,bigint,bigint) TO investalo_runtime;
GRANT EXECUTE ON FUNCTION platform.bitget_live_continuous_worker_start(uuid) TO investalo_credentials_worker;
