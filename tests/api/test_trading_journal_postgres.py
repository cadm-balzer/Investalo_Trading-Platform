"""Signed journal API and restricted worker ingestion against real PostgreSQL."""
from base64 import b64encode
from dataclasses import replace
import json
import os
from uuid import uuid4

from fastapi.testclient import TestClient
import psycopg
from psycopg.types.json import Jsonb
import pytest

from conftest import token
from investalo_api.database import connect
from investalo_api.main import create_app
from investalo_api.provision import provision
from investalo_api.settings import Settings, secret_file

PATH = "/v1/trading-journal"
WRITER = "investalo_demo_trading_credential"


@pytest.fixture
def journal():
    if not os.getenv("API_TEST_ADMIN_USER"):
        pytest.skip("Requires an isolated PostgreSQL database with migration 024")
    runtime = Settings.from_environment()
    admin = replace(runtime, database_parameters={**runtime.database_parameters, "user": os.environ["API_TEST_ADMIN_USER"]},
                    database_password=secret_file("API_TEST_ADMIN_PASSWORD_FILE"))
    subjects = [uuid4().hex for _ in range(3)]
    owner, tenant = provision(admin, issuer=runtime.oidc_issuer, subject=subjects[0], tenant_name="Journal", role="owner")
    second, foreign = provision(admin, issuer=runtime.oidc_issuer, subject=subjects[1], tenant_name="Other", role="owner")
    same_tenant_user, _ = provision(admin, issuer=runtime.oidc_issuer, subject=subjects[2], tenant_name="Third", role="owner")
    account, connection = uuid4(), uuid4()
    with connect(admin) as db:
        db.execute("INSERT INTO platform.memberships(tenant_id,user_id,role) VALUES (%s,%s,'trader')",
                   (tenant, same_tenant_user))
        db.execute("INSERT INTO platform.accounts(tenant_id,id,name,broker,mode,currency,status) "
                   "VALUES (%s,%s,'Synthetic Demo','bitget','bitget_demo','USDT','ready')", (tenant, account))
    client = TestClient(create_app(runtime))

    def call(target=PATH, payload=None, status=200, subject=0, tenant_id=tenant, method=None):
        raw = json.dumps(payload).encode() if payload is not None else b""
        method = method or ("POST" if payload is not None else "GET")
        signed = token(runtime, method=method, target=target, body=raw,
            claims={"sub": subjects[subject], "tenant_id": str(tenant_id), "auth_epoch": 0})
        res = client.request(method, target, content=raw, headers={
            "Authorization": f"Bearer {signed}", "Content-Type": "application/json"})
        assert res.status_code == status, res.text
        return res.json()

    return runtime, admin, owner, tenant, foreign, account, connection, client, call


def test_manual_trade_lifecycle_and_active_filters(journal):
    _, _, _, tenant, foreign, _, _, client, call = journal
    assert client.get(PATH).status_code == 401
    trade = dict(id=str(uuid4()), mode="live", market="forex", symbol="EUR/USD", side="buy",
                 executed_at="2025-07-05T22:01:00Z", quantity="2.500", price="1.021",
                 currency="USD", fee="-0.0050", status="active", note="Test")
    assert call(payload=trade, status=201)["status"] == "active"
    assert call(payload=trade, status=201)["quantity"] == "2.500"
    call(payload={**trade, "price": "1.022"}, status=409)
    call(payload={**trade, "source": "automatic"}, status=422)
    call(payload={**trade, "quantity": "0"}, status=422)
    filters = "?mode=live&source=manual&market=forex&status=active&asset=EUR&side=buy&from_date=2025-07-06&until_date=2025-07-06"
    assert [row["id"] for row in call(PATH + filters)["entries"]] == [trade["id"]]
    assert call(PATH + "?until_date=2025-07-05")["entries"] == []
    assert call(PATH + "?from_date=2025-07-06&until_date=2025-07-05", status=422)
    assert call(PATH + "?before_id=" + str(uuid4()), status=422)
    assert call(subject=1, tenant_id=foreign)["entries"] == []
    assert call(subject=2, tenant_id=tenant)["entries"] == []
    close = f"{PATH}/{trade['id']}/close"
    call(close, subject=2, tenant_id=tenant, method="POST", status=404)
    assert call(close, method="POST") == {"ok": True}
    assert call(close, method="POST") == {"ok": True}
    assert call(PATH + "?status=active")["entries"] == []
    assert call(PATH + "?status=closed")["entries"][0]["id"] == trade["id"]


def test_scoped_native_backfill_deduplicates_and_closes_basket(journal):
    if not os.getenv("API_TEST_TRADE_WRITER"):
        pytest.skip("Requires the isolated restricted Demo writer login")
    runtime, admin, owner, tenant, _, account, connection, _, call = journal
    writer = replace(runtime, database_parameters={**runtime.database_parameters, "user": WRITER},
                     database_password=secret_file("API_TEST_TRADE_WRITER_PASSWORD_FILE"))
    envelope = dict(schema_version="credential-envelope/1", kek_id="synthetic",
                    payload_nonce=b64encode(bytes(12)).decode(), wrap_nonce=b64encode(bytes(12)).decode(),
                    wrapped_dek=b64encode(bytes(48)).decode(), ciphertext=b64encode(bytes(32)).decode())
    with connect(admin) as db:
        db.execute("INSERT INTO platform.credential_role_bindings VALUES (%s,%s,%s)", (WRITER, tenant, owner))
        db.execute(
            "INSERT INTO platform.demo_credential_connections (tenant_id,user_id,platform_account_id,connection_id,"
            "broker_uid,parent_uid,profile,connection_mode,egress_ip,provisioning_digest,credential_revision,"
            "storage_version,status,envelope,authorities) VALUES (%s,%s,%s,%s,'123','0',"
            "'bitget-classic-demo-trading-secret/1','demo_futures_spot_trading','192.0.2.2',%s,1,1,'active',%s,%s)",
            (tenant, owner, account, connection, "a"*64, Jsonb(envelope), Jsonb(["coow", "cpow", "stow"])),
        )

    entry = dict(native_order_digest="1"*64, symbol="BTCUSDT", side="buy", executed_at="2025-01-01T12:00:00Z",
                 quantity="1.0", price="70259.340000000000000000000000000001", fee="-0.1", realized_pnl=None,
                 cycle=1, closes_cycle=False)

    def ingest(rows, db_config=writer, selected=account):
        with connect(db_config) as db:
            return db.execute("SELECT platform.record_demo_trade_fills(%s,%s,%s) AS n",
                              (selected, connection, Jsonb(rows))).fetchone()["n"]

    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        ingest([entry], runtime)
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        ingest([entry], selected=uuid4())
    assert ingest([entry]) == ingest([entry]) == 1
    rows = call(PATH + "?mode=demo&source=automatic&status=active")["entries"]
    assert len(rows) == 1 and rows[0]["price"] == entry["price"] and "native_order_digest" not in rows[0]
    close_api = f"{PATH}/{rows[0]['id']}/close"
    call(close_api, method="POST", status=404)
    with pytest.raises(psycopg.errors.InvalidParameterValue):
        ingest([{**entry, "price": "123"}])
    partial = {**entry, "native_order_digest": "2"*64, "side": "sell", "quantity": "0.5", "realized_pnl": "1.2"}
    assert ingest([partial]) == 1
    assert len(call(PATH + "?status=active")["entries"]) == 2
    final = {**partial, "native_order_digest": "3"*64, "executed_at": "2025-01-01T12:01:00Z", "closes_cycle": True}
    assert ingest([final]) == 1
    assert call(PATH + "?status=active")["entries"] == []
    assert len(call(PATH + "?status=closed")["entries"]) == 3
    new_trade = {**entry, "native_order_digest": "4"*64, "cycle": 2}
    assert ingest([new_trade]) == 1
    assert len(call(PATH + "?status=active")["entries"]) == 1
