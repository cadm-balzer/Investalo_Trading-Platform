ALTER TABLE platform.trade_journal DROP CONSTRAINT trade_journal_check;
ALTER TABLE platform.trade_journal ADD CONSTRAINT trade_journal_source_shape CHECK (
    (source = 'manual' AND manual_status IS NOT NULL AND account_id IS NULL AND cycle IS NULL
     AND native_order_digest IS NULL AND NOT closes_cycle)
    OR
    (source = 'automatic' AND manual_status IS NULL AND account_id IS NOT NULL AND cycle IS NOT NULL
     AND native_order_digest IS NOT NULL AND note IS NULL AND mode IN ('demo', 'live') AND market = 'crypto'
     AND currency = 'USDT' AND fee IS NOT NULL AND (NOT closes_cycle OR side = 'sell'))
);

-- The separately bound live trading worker can publish replayed, settled fills.
-- The observer/custody LOGIN and the Demo writer have no live write authority.
CREATE FUNCTION platform.record_bitget_live_trade_fills(p_account uuid, p_connection uuid, p_rows jsonb)
RETURNS integer LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE
    actor record;
    fill record;
    stored platform.trade_journal%ROWTYPE;
    total integer := 0;
BEGIN
    IF SESSION_USER <> 'investalo_bitget_live_trading_worker' THEN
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

REVOKE ALL ON FUNCTION platform.record_bitget_live_trade_fills(uuid,uuid,jsonb) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION platform.record_bitget_live_trade_fills(uuid,uuid,jsonb) TO investalo_credentials_worker;
