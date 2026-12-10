"""Check the actual live journal SQL permission and idempotency boundaries."""
from datetime import datetime, timezone
import json
import os
from time import time
from uuid import uuid4

from psycopg.errors import InsufficientPrivilege, InvalidParameterValue
from psycopg.types.json import Jsonb
import pytest

from investalo_bitget.signing import FUTURES_PATH
from investalo_bitget.transport import ReadResponse
from investalo_credential_store.passkey_request_assertion import LIVE_FUTURES_KEY_MODE

from conftest import connect_as
from test_onboarding_flow import Broker, keyring, request
from test_passkey_authorization_flow import enroll, token
from test_passkey_onboarding_flow import issue, services

WRITER = "investalo_bitget_live_trading_worker"
PUBLISH = "SELECT platform.record_bitget_live_trade_fills(%s,%s,%s)"


def test_live_journal_only_accepts_bound_worker_and_immutable_native_rows(credential_database, tmp_path, monkeypatch):
    if os.environ["CREDENTIAL_TEST_USER_A"] != "investalo_bitget_live_read":
        pytest.skip("requires the dedicated live credential LOGIN")
    with connect_as("admin", tuple_rows=True) as db:
        if db.execute("SELECT EXISTS(SELECT FROM pg_roles WHERE rolname=%s)", (WRITER,)).fetchone() != (True,):
            pytest.skip("requires the isolated live journal writer role")

    fixture = credential_database
    enroll(fixture)
    account = fixture["account_a"]
    with connect_as("admin") as db:
        db.execute("INSERT INTO platform.bitget_live_capital(tenant_id,user_id,account_id) VALUES(%s,%s,%s)",
                   (fixture["tenant_a"], fixture["user_a"], account))
        db.execute("INSERT INTO platform.credential_role_bindings(database_role,tenant_id,user_id) VALUES(%s,%s,%s)",
                   (WRITER, fixture["tenant_a"], fixture["user_a"]))

    broker = Broker()
    broker.patch = {"authorities": ["cpow", "coow", "stor"]}

    def transport(packet):
        if packet.path == FUTURES_PATH:
            return ReadResponse(200, json.dumps({"code": "00000", "requestTime": int(time() * 1000),
                "data": [{"marginCoin": "USDT", "accountEquity": "10000", "available": "9999"}]}).encode())
        return broker(packet)

    ring, _ = keyring(tmp_path / "keys")
    fields = json.loads(request(fixture, "register"))
    body = json.dumps({**fields, "key_mode": LIVE_FUTURES_KEY_MODE}).encode()
    receipt = issue(fixture, "register", body)
    _, executor = services(fixture, ring, transport, receipt, require_usdt_futures=True,
                           key_mode=LIVE_FUTURES_KEY_MODE)
    saved = executor.apply("register", token=token(receipt), body=body)
    now = datetime.now(timezone.utc).isoformat()
    row = dict(native_order_digest="d" * 64, symbol="BTCUSDT", side="buy", executed_at=now,
               quantity="0.01", price="10000", fee="-0.06", realized_pnl=None, cycle=3, closes_cycle=False)
    values = (account, saved.connection_id, Jsonb([row]))
    for identity in ("a", "b", "runtime"):
        with pytest.raises(InsufficientPrivilege), connect_as(identity, tuple_rows=True) as db:
            db.execute(PUBLISH, values)

    # The fixture's independent LOGIN map already supplies a socket and password.
    monkeypatch.setenv("CREDENTIAL_TEST_USER_UNBOUND", WRITER)
    with connect_as("unbound", tuple_rows=True) as db:
        assert db.execute(PUBLISH, values).fetchone() == (1,)
    with connect_as("unbound", tuple_rows=True) as db:
        assert db.execute(PUBLISH, values).fetchone() == (1,)
    with pytest.raises(InvalidParameterValue), connect_as("unbound", tuple_rows=True) as db:
        db.execute(PUBLISH, (account, saved.connection_id, Jsonb([{**row, "fee": "-0.04"}])))
    with pytest.raises(InsufficientPrivilege), connect_as("unbound", tuple_rows=True) as db:
        db.execute(PUBLISH, (account, uuid4(), values[2]))

    close = dict(row, native_order_digest="e" * 64, side="sell", price="10100",
                 realized_pnl="1", closes_cycle=True)
    with connect_as("unbound", tuple_rows=True) as db:
        assert db.execute(PUBLISH, (account, saved.connection_id, Jsonb([close]))).fetchone() == (1,)
    with connect_as("admin", tuple_rows=True) as db:
        result = db.execute("SELECT mode,source,side,closes_cycle FROM platform.trade_journal "
                            "WHERE account_id=%s ORDER BY side", (account,)).fetchall()
    assert result == [("live", "automatic", "buy", False), ("live", "automatic", "sell", True)]
