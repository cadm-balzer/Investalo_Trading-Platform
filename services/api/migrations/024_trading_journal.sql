CREATE TABLE platform.trade_journal (
    tenant_id uuid NOT NULL,
    user_id uuid NOT NULL,
    id uuid NOT NULL DEFAULT gen_random_uuid(),
    account_id uuid,
    native_order_digest text CHECK (native_order_digest ~ '^[a-f0-9]{64}$'),
    source text NOT NULL CHECK (source IN ('automatic', 'manual')),
    mode text NOT NULL CHECK (mode IN ('demo', 'live')),
    market text NOT NULL CHECK (market IN ('crypto', 'forex', 'indices', 'commodities', 'equities', 'other')),
    symbol text NOT NULL CHECK (symbol ~ '^[A-Z0-9][A-Z0-9._/-]{0,31}$'),
    side text NOT NULL CHECK (side IN ('buy', 'sell')),
    executed_at timestamptz NOT NULL CHECK (isfinite(executed_at)),
    quantity numeric NOT NULL CHECK (quantity > 0 AND quantity < 1e31 AND scale(quantity) <= 48),
    price numeric NOT NULL CHECK (price > 0 AND price < 1e31 AND scale(price) <= 48),
    currency text NOT NULL CHECK (currency ~ '^[A-Z0-9]{2,10}$'),
    fee numeric CHECK (abs(fee) < 1e31 AND scale(fee) <= 48),
    realized_pnl numeric CHECK (abs(realized_pnl) < 1e31 AND scale(realized_pnl) <= 48),
    note text CHECK (length(note) BETWEEN 1 AND 500),
    manual_status text CHECK (manual_status IN ('active', 'closed')),
    cycle integer CHECK (cycle > 0),
    closes_cycle boolean NOT NULL DEFAULT false,
    PRIMARY KEY (tenant_id, user_id, id),
    UNIQUE (tenant_id, account_id, native_order_digest),
    FOREIGN KEY (tenant_id, user_id) REFERENCES platform.memberships(tenant_id, user_id),
    FOREIGN KEY (tenant_id, account_id) REFERENCES platform.accounts(tenant_id, id),
    CHECK (
        (source = 'manual' AND manual_status IS NOT NULL AND account_id IS NULL AND cycle IS NULL
         AND native_order_digest IS NULL AND NOT closes_cycle)
        OR
        (source = 'automatic' AND manual_status IS NULL AND account_id IS NOT NULL AND cycle IS NOT NULL
         AND native_order_digest IS NOT NULL AND note IS NULL AND mode = 'demo' AND market = 'crypto'
         AND currency = 'USDT' AND fee IS NOT NULL AND (NOT closes_cycle OR side = 'sell'))
    )
);

CREATE INDEX trade_journal_time ON platform.trade_journal(tenant_id, user_id, executed_at DESC, id DESC);
CREATE UNIQUE INDEX trade_journal_cycle_close
    ON platform.trade_journal(tenant_id, account_id, symbol, cycle) WHERE closes_cycle;

ALTER TABLE platform.trade_journal ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform.trade_journal FORCE ROW LEVEL SECURITY;
CREATE POLICY own_trades ON platform.trade_journal FOR SELECT TO investalo_runtime
    USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
        AND user_id = NULLIF(current_setting('app.user_id', true), '')::uuid);
CREATE POLICY own_manual_insert ON platform.trade_journal FOR INSERT TO investalo_runtime
    WITH CHECK (source = 'manual'
        AND tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
        AND user_id = NULLIF(current_setting('app.user_id', true), '')::uuid);
CREATE POLICY own_manual_close ON platform.trade_journal FOR UPDATE TO investalo_runtime
    USING (source = 'manual'
        AND tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
        AND user_id = NULLIF(current_setting('app.user_id', true), '')::uuid)
    WITH CHECK (source = 'manual' AND manual_status = 'closed'
        AND tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
        AND user_id = NULLIF(current_setting('app.user_id', true), '')::uuid);
CREATE POLICY migration_management ON platform.trade_journal TO investalo_migration USING (true) WITH CHECK (true);
REVOKE ALL ON platform.trade_journal FROM PUBLIC, investalo_runtime, investalo_credentials_worker;
GRANT SELECT, INSERT ON platform.trade_journal TO investalo_runtime;
GRANT UPDATE (manual_status) ON platform.trade_journal TO investalo_runtime;

-- The writer can only publish executions for its assigned Bitget Demo account.
-- The replayed journal remains the evidence and the database copy is immutable.
CREATE FUNCTION platform.record_demo_trade_fills(p_account uuid, p_connection uuid, p_rows jsonb)
RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    actor record;
    fill record;
    stored platform.trade_journal%ROWTYPE;
    total integer := 0;
BEGIN
    IF SESSION_USER <> 'investalo_demo_trading_credential' THEN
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
REVOKE ALL ON FUNCTION platform.record_demo_trade_fills(uuid, uuid, jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION platform.record_demo_trade_fills(uuid, uuid, jsonb) TO investalo_credentials_worker;
