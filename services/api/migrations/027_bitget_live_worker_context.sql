-- Read the current pilot configuration without granting table or write access.
CREATE FUNCTION platform.bitget_live_worker_context(p_account uuid)
RETURNS TABLE(account_status text,connection_id uuid,credential_revision bigint,storage_version bigint,
              capital_usdt numeric,capital_revision integer)
LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record;
BEGIN
    IF platform.bitget_live_key_account(p_account) IS NOT TRUE THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    SELECT * INTO STRICT actor FROM platform.credential_context();
    RETURN QUERY SELECT a.status::text,c.connection_id,c.credential_revision,c.storage_version,
                        b.capital_usdt,b.revision
        FROM platform.bitget_live_capital b
        JOIN platform.accounts a ON (a.tenant_id,a.id)=(b.tenant_id,b.account_id)
        LEFT JOIN platform.credential_connections c
          ON (c.tenant_id,c.user_id,c.platform_account_id)=(b.tenant_id,b.user_id,b.account_id)
          AND c.status='active' AND c.connection_mode='real_futures_trading'
        WHERE (b.tenant_id,b.user_id,b.account_id)=(actor.tenant_id,actor.user_id,p_account);
    IF NOT FOUND THEN RAISE EXCEPTION 'access_denied' USING ERRCODE='42501'; END IF;
END $$;

REVOKE ALL ON FUNCTION platform.bitget_live_worker_context(uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION platform.bitget_live_worker_context(uuid) TO investalo_credentials_worker;
