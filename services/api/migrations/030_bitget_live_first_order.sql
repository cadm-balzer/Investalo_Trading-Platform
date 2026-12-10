-- Explicit first-order terms are recorded before the start challenge is returned.
CREATE TABLE platform.bitget_live_first_order_proofs (
    proof_id uuid PRIMARY KEY REFERENCES platform.bitget_live_start_proofs(id),
    symbol text NOT NULL CHECK (symbol IN ('AVAXUSDT','BNBUSDT','BTCUSDT','ETHUSDT','LINKUSDT','SOLUSDT','XRPUSDT')),
    max_planned_notional numeric NOT NULL CHECK (
        max_planned_notional>=5 AND max_planned_notional<1e12 AND scale(max_planned_notional)<=8),
    confirmed_at bigint
);
ALTER TABLE platform.bitget_live_first_order_proofs ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform.bitget_live_first_order_proofs FORCE ROW LEVEL SECURITY;
CREATE POLICY migration_management ON platform.bitget_live_first_order_proofs
    TO investalo_migration USING (true) WITH CHECK (true);
REVOKE ALL ON platform.bitget_live_first_order_proofs
    FROM PUBLIC,investalo_runtime,investalo_credentials_worker,investalo_research_worker;

CREATE FUNCTION platform.bitget_live_first_order_terms(p_proof uuid)
RETURNS jsonb LANGUAGE sql SET search_path=pg_catalog AS $$
    SELECT jsonb_build_object('purpose','bitget-cbt-first-order/1','symbol',symbol,
        'max_planned_notional',max_planned_notional::text,'valid_seconds',86400)
    FROM platform.bitget_live_first_order_proofs WHERE proof_id=p_proof;
$$;

CREATE FUNCTION platform.bitget_live_first_start_prepare(p_account uuid,p_capital_revision integer,
    p_symbol text,p_max_notional numeric,p_rp text,p_binding bytea,p_challenge bytea,
    p_session_expires bigint,p_epoch bigint,p_oidc_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE attempt jsonb; proof uuid;
BEGIN
    IF p_symbol IS NULL OR p_max_notional IS NULL OR p_max_notional<5 OR p_max_notional>=1e12
       OR scale(p_max_notional)>8 THEN
        RAISE EXCEPTION 'invalid_first_order' USING ERRCODE='22023';
    END IF;
    attempt:=platform.bitget_live_start_prepare(p_account,p_capital_revision,p_rp,
        p_binding,p_challenge,p_session_expires,p_epoch,p_oidc_auth_time);
    IF NOT (attempt->'terms'->'symbols' ? p_symbol)
       OR p_max_notional>2*(attempt->'terms'->>'capital_usdt')::numeric THEN
        RAISE EXCEPTION 'first_order_outside_start_terms' USING ERRCODE='42501';
    END IF;
    proof:=(attempt->>'attempt_id')::uuid;
    INSERT INTO platform.bitget_live_first_order_proofs(proof_id,symbol,max_planned_notional)
        VALUES (proof,p_symbol,p_max_notional);
    RETURN attempt || jsonb_build_object('first_order',platform.bitget_live_first_order_terms(proof));
END $$;

CREATE FUNCTION platform.bitget_live_first_start_claim(p_account uuid,p_id uuid,p_rp text,p_binding bytea,
    p_epoch bigint,p_oidc_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE attempt jsonb; selected jsonb;
BEGIN
    attempt:=platform.bitget_live_start_claim(p_account,p_id,p_rp,p_binding,p_epoch,p_oidc_auth_time);
    selected:=platform.bitget_live_first_order_terms(p_id);
    IF selected IS NULL THEN RAISE EXCEPTION 'missing_first_order_terms' USING ERRCODE='42501'; END IF;
    RETURN attempt || jsonb_build_object('first_order',selected);
END $$;

CREATE FUNCTION platform.bitget_live_first_start_finish(p_account uuid,p_id uuid,p_rp text,p_binding bytea,
    p_counter bigint,p_backed_up boolean,p_checked_at bigint,p_epoch bigint,p_oidc_auth_time bigint)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE result jsonb;
BEGIN
    result:=platform.bitget_live_start_finish(p_account,p_id,p_rp,p_binding,p_counter,p_backed_up,
        p_checked_at,p_epoch,p_oidc_auth_time);
    UPDATE platform.bitget_live_first_order_proofs SET confirmed_at=p_checked_at
        WHERE proof_id=p_id AND confirmed_at IS NULL;
    IF NOT FOUND THEN RAISE EXCEPTION 'missing_first_order_terms' USING ERRCODE='42501'; END IF;
    RETURN result;
END $$;

CREATE FUNCTION platform.bitget_live_worker_first_order(p_account uuid)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE start_receipt jsonb; selected record;
BEGIN
    -- Reuses the read-only role, current start, current actor and key/capital CAS.
    start_receipt:=platform.bitget_live_worker_start(p_account);
    IF start_receipt IS NULL THEN RETURN NULL; END IF;
    SELECT p.proof_id,p.symbol,p.max_planned_notional,p.confirmed_at+86400 AS expires_at INTO selected
    FROM platform.bitget_live_first_order_proofs p
    WHERE p.proof_id=(start_receipt->>'receipt_id')::uuid AND p.confirmed_at=(start_receipt->>'verified_at')::bigint
      AND p.confirmed_at+86400>extract(epoch FROM clock_timestamp());
    IF NOT FOUND THEN RETURN NULL; END IF;
    RETURN jsonb_build_object('purpose','bitget-cbt-first-order/1','approval_id',selected.proof_id,
        'start_id',selected.proof_id,'symbol',selected.symbol,
        'max_planned_notional',selected.max_planned_notional::text,'expires_at',selected.expires_at);
END $$;

REVOKE ALL ON FUNCTION platform.bitget_live_first_order_terms(uuid),
    platform.bitget_live_first_start_prepare(uuid,integer,text,numeric,text,bytea,bytea,bigint,bigint,bigint),
    platform.bitget_live_first_start_claim(uuid,uuid,text,bytea,bigint,bigint),
    platform.bitget_live_first_start_finish(uuid,uuid,text,bytea,bigint,boolean,bigint,bigint,bigint),
    platform.bitget_live_worker_first_order(uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION
    platform.bitget_live_first_start_prepare(uuid,integer,text,numeric,text,bytea,bytea,bigint,bigint,bigint),
    platform.bitget_live_first_start_claim(uuid,uuid,text,bytea,bigint,bigint),
    platform.bitget_live_first_start_finish(uuid,uuid,text,bytea,bigint,boolean,bigint,bigint,bigint) TO investalo_runtime;
GRANT EXECUTE ON FUNCTION platform.bitget_live_worker_first_order(uuid) TO investalo_credentials_worker;
