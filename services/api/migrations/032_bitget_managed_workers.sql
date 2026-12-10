-- Managed services are assigned one account and one purpose by the host provisioner.
CREATE TABLE platform.bitget_managed_roles (
    database_role name PRIMARY KEY REFERENCES platform.credential_role_bindings(database_role),
    tenant_id uuid NOT NULL,
    user_id uuid NOT NULL,
    account_id uuid NOT NULL,
    purpose text NOT NULL CHECK (purpose IN ('demo','live_key','live_journal')),
    FOREIGN KEY (tenant_id,user_id) REFERENCES platform.memberships(tenant_id,user_id),
    FOREIGN KEY (tenant_id,account_id) REFERENCES platform.accounts(tenant_id,id),
    UNIQUE (tenant_id,user_id,purpose)
);
ALTER TABLE platform.bitget_managed_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform.bitget_managed_roles FORCE ROW LEVEL SECURITY;
CREATE POLICY migration_management ON platform.bitget_managed_roles TO investalo_migration
    USING (true) WITH CHECK (true);
REVOKE ALL ON platform.bitget_managed_roles FROM PUBLIC, investalo_runtime, investalo_credentials_worker;

CREATE FUNCTION platform.bitget_managed_role(p_purpose text,p_account uuid)
RETURNS boolean LANGUAGE sql SECURITY DEFINER STABLE SET search_path=pg_catalog AS $$
    SELECT EXISTS (
        SELECT 1 FROM platform.bitget_managed_roles r
        JOIN platform.credential_role_bindings b USING (database_role,tenant_id,user_id)
        WHERE r.database_role=SESSION_USER AND r.purpose=p_purpose AND r.account_id=p_account
    );
$$;
REVOKE ALL ON FUNCTION platform.bitget_managed_role(text,uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION platform.bitget_managed_role(text,uuid) TO investalo_credentials_worker;

CREATE OR REPLACE FUNCTION platform.bitget_live_key_account(p_account uuid)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
DECLARE actor record;
BEGIN
    IF SESSION_USER <> 'investalo_bitget_live_read' AND NOT platform.bitget_managed_role('live_key',p_account) THEN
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

CREATE OR REPLACE FUNCTION platform.record_demo_trade_fills(p_account uuid, p_connection uuid, p_rows jsonb)
RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    actor record;
    fill record;
    stored platform.trade_journal%ROWTYPE;
    total integer := 0;
BEGIN
    IF SESSION_USER <> 'investalo_demo_trading_credential' AND NOT platform.bitget_managed_role('demo',p_account) THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    SELECT * INTO STRICT actor FROM platform.credential_context();
    IF NOT EXISTS (
        SELECT 1 FROM platform.demo_credential_connections c
        JOIN platform.accounts a ON a.tenant_id = c.tenant_id AND a.id = c.platform_account_id
        WHERE c.tenant_id = actor.tenant_id AND c.user_id = actor.user_id
          AND c.platform_account_id = p_account AND c.connection_id = p_connection
          AND c.profile = 'bitget-classic-demo-trading-secret/1'
          AND a.broker = 'bitget' AND a.mode = 'bitget_demo' AND a.currency = 'USDT'
    ) THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    IF jsonb_typeof(p_rows) IS DISTINCT FROM 'array' OR octet_length(p_rows::text) > 50000
       OR jsonb_array_length(p_rows) NOT BETWEEN 1 AND 100 THEN
        RAISE EXCEPTION 'invalid_trades' USING ERRCODE='22023';
    END IF;
    FOR fill IN SELECT * FROM jsonb_to_recordset(p_rows) AS item(
        native_order_digest text, symbol text, side text, executed_at timestamptz,
        quantity numeric, price numeric, fee numeric, realized_pnl numeric,
        cycle integer, closes_cycle boolean)
    LOOP
        INSERT INTO platform.trade_journal (
            tenant_id, user_id, account_id, native_order_digest, source, mode, market, symbol, side,
            executed_at, quantity, price, currency, fee, realized_pnl, cycle, closes_cycle
        ) VALUES (
            actor.tenant_id, actor.user_id, p_account, fill.native_order_digest, 'automatic', 'demo', 'crypto',
            fill.symbol, fill.side, fill.executed_at, fill.quantity, fill.price, 'USDT', fill.fee,
            fill.realized_pnl, fill.cycle, fill.closes_cycle
        ) ON CONFLICT (tenant_id, account_id, native_order_digest) DO NOTHING;
        IF NOT FOUND THEN
            SELECT * INTO STRICT stored FROM platform.trade_journal
            WHERE tenant_id = actor.tenant_id AND account_id = p_account
                AND native_order_digest = fill.native_order_digest;
            IF (stored.user_id, stored.symbol, stored.side, stored.executed_at, stored.quantity, stored.price,
                stored.fee, stored.realized_pnl, stored.cycle, stored.closes_cycle)
                IS DISTINCT FROM
               (actor.user_id, fill.symbol, fill.side, fill.executed_at, fill.quantity, fill.price,
                fill.fee, fill.realized_pnl, fill.cycle, fill.closes_cycle) THEN
                RAISE EXCEPTION 'trade_evidence_conflict' USING ERRCODE='22023';
            END IF;
        END IF;
        total := total + 1;
    END LOOP;
    RETURN total;
END $$;

CREATE OR REPLACE FUNCTION platform.record_bitget_live_trade_fills(p_account uuid, p_connection uuid, p_rows jsonb)
RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    actor record;
    fill record;
    stored platform.trade_journal%ROWTYPE;
    total integer := 0;
BEGIN
    IF SESSION_USER <> 'investalo_bitget_live_trading_worker' AND NOT platform.bitget_managed_role('live_journal',p_account) THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    SELECT * INTO STRICT actor FROM platform.credential_context();
    IF NOT EXISTS (
        SELECT 1 FROM platform.bitget_live_capital b
        JOIN platform.accounts a ON (a.tenant_id,a.id)=(b.tenant_id,b.account_id)
        JOIN platform.credential_connections c
          ON (c.tenant_id,c.user_id,c.platform_account_id)=(b.tenant_id,b.user_id,b.account_id)
        WHERE (b.tenant_id,b.user_id,b.account_id)=(actor.tenant_id,actor.user_id,p_account)
          AND c.connection_id=p_connection AND c.connection_mode='real_futures_trading'
          AND a.broker='bitget' AND a.mode='read_only' AND a.currency='USDT'
    ) THEN
        RAISE EXCEPTION 'access_denied' USING ERRCODE='42501';
    END IF;
    IF jsonb_typeof(p_rows) IS DISTINCT FROM 'array' OR octet_length(p_rows::text)>50000
       OR jsonb_array_length(p_rows) NOT BETWEEN 1 AND 100 THEN
        RAISE EXCEPTION 'invalid_trades' USING ERRCODE='22023';
    END IF;
    FOR fill IN SELECT * FROM jsonb_to_recordset(p_rows) AS item(
        native_order_digest text, symbol text, side text, executed_at timestamptz,
        quantity numeric, price numeric, fee numeric, realized_pnl numeric,
        cycle integer, closes_cycle boolean)
    LOOP
        IF fill.symbol NOT IN ('AVAXUSDT','BNBUSDT','BTCUSDT','ETHUSDT','LINKUSDT','SOLUSDT','XRPUSDT')
           OR fill.fee>0 OR (fill.side='buy' AND fill.realized_pnl IS NOT NULL)
           OR (fill.side='sell' AND fill.realized_pnl IS NULL)
           OR fill.executed_at>clock_timestamp()+interval '5 seconds' THEN
            RAISE EXCEPTION 'invalid_trades' USING ERRCODE='22023';
        END IF;
        INSERT INTO platform.trade_journal (
            tenant_id,user_id,account_id,native_order_digest,source,mode,market,symbol,side,
            executed_at,quantity,price,currency,fee,realized_pnl,cycle,closes_cycle
        ) VALUES (
            actor.tenant_id,actor.user_id,p_account,fill.native_order_digest,'automatic','live','crypto',
            fill.symbol,fill.side,fill.executed_at,fill.quantity,fill.price,'USDT',fill.fee,
            fill.realized_pnl,fill.cycle,fill.closes_cycle
        ) ON CONFLICT (tenant_id,account_id,native_order_digest) DO NOTHING;
        IF NOT FOUND THEN
            SELECT * INTO STRICT stored FROM platform.trade_journal
                WHERE tenant_id=actor.tenant_id AND account_id=p_account AND native_order_digest=fill.native_order_digest;
            IF (stored.user_id,stored.source,stored.mode,stored.symbol,stored.side,stored.executed_at,stored.quantity,
                stored.price,stored.fee,stored.realized_pnl,stored.cycle,stored.closes_cycle)
                IS DISTINCT FROM
               (actor.user_id,'automatic'::text,'live'::text,fill.symbol,fill.side,fill.executed_at,
                fill.quantity,fill.price,fill.fee,fill.realized_pnl,fill.cycle,fill.closes_cycle) THEN
                RAISE EXCEPTION 'trade_evidence_conflict' USING ERRCODE='22023';
            END IF;
        END IF;
        total := total+1;
    END LOOP;
    RETURN total;
END $$;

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
              (SESSION_USER='investalo_bitget_live_read' OR platform.bitget_managed_role('live_key',OLD.platform_account_id))
              AND OLD.connection_mode='real_read_only'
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
