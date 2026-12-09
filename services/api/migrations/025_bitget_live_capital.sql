CREATE TABLE platform.bitget_live_capital (
    tenant_id uuid NOT NULL,
    user_id uuid NOT NULL,
    account_id uuid NOT NULL,
    capital_usdt numeric CHECK (capital_usdt >= 0 AND capital_usdt < 1e12
        AND scale(capital_usdt) <= 8),
    revision integer NOT NULL DEFAULT 0 CHECK (revision >= 0),
    CHECK ((revision = 0) = (capital_usdt IS NULL)),
    PRIMARY KEY (tenant_id, user_id, account_id),
    FOREIGN KEY (tenant_id, user_id) REFERENCES platform.memberships(tenant_id, user_id),
    FOREIGN KEY (tenant_id, account_id) REFERENCES platform.accounts(tenant_id, id)
);

ALTER TABLE platform.bitget_live_capital ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform.bitget_live_capital FORCE ROW LEVEL SECURITY;
CREATE POLICY own_bitget_live_capital ON platform.bitget_live_capital TO investalo_runtime
    USING (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
        AND user_id = NULLIF(current_setting('app.user_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid
        AND user_id = NULLIF(current_setting('app.user_id', true), '')::uuid);
CREATE POLICY migration_management ON platform.bitget_live_capital TO investalo_migration
    USING (true) WITH CHECK (true);
REVOKE ALL ON platform.bitget_live_capital FROM PUBLIC, investalo_runtime, investalo_credentials_worker;
GRANT SELECT ON platform.bitget_live_capital TO investalo_runtime;
GRANT UPDATE (capital_usdt, revision) ON platform.bitget_live_capital TO investalo_runtime;
