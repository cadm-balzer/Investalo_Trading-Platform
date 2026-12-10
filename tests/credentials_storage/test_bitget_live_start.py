"""Real PostgreSQL checks for a dedicated live start and the read-only worker."""
import json
import os
from secrets import token_bytes
from time import time

from psycopg.errors import InsufficientPrivilege, NoDataFound
import pytest

from investalo_bitget.signing import FUTURES_PATH
from investalo_bitget.transport import ReadResponse
from investalo_credential_store.passkey_request_assertion import LIVE_FUTURES_KEY_MODE

from conftest import connect_as
from test_onboarding_flow import Broker, keyring, request
from test_passkey_authorization_flow import RP, actor, clock, enroll, token
from test_passkey_onboarding_flow import issue, services


@pytest.fixture
def live_start(credential_database, tmp_path):
    assert os.environ["CREDENTIAL_TEST_USER_A"] == "investalo_bitget_live_read"
    fixture = credential_database
    enroll(fixture)
    account = fixture["account_a"]
    with connect_as("admin") as db:
        db.execute("INSERT INTO platform.bitget_live_capital(tenant_id,user_id,account_id,capital_usdt,revision) "
                   "VALUES(%s,%s,%s,80,1)", (fixture["tenant_a"], fixture["user_a"], account))
    broker = Broker()
    broker.patch = {"authorities": ["cpow", "coow", "stor"]}

    def transport(packet):
        if packet.path == FUTURES_PATH:
            return ReadResponse(200, json.dumps({"code": "00000", "requestTime": int(time() * 1000),
                "data": [{"marginCoin": "USDT", "accountEquity": "100", "available": "100"}]}).encode())
        return broker(packet)

    ring, _ = keyring(tmp_path / "keys")
    original = json.loads(request(fixture, "register"))
    body = json.dumps({**original, "key_mode": LIVE_FUTURES_KEY_MODE}).encode()
    receipt = issue(fixture, "register", body)
    _, executor = services(fixture, ring, transport, receipt, require_usdt_futures=True,
                           key_mode=LIVE_FUTURES_KEY_MODE)
    saved = executor.apply("register", token=token(receipt), body=body)
    return fixture, account, saved.connection_id


def call(db, name, values):
    placeholders = ",".join("%s" for _ in values)
    return db.execute(f"SELECT platform.bitget_live_{name}({placeholders}) AS result", values).fetchone()["result"]


def prepare(fixture, account, binding):
    with connect_as("runtime") as db:
        actor(db, fixture)
        now = clock(db)
        return call(db, "start_prepare", (account, 1, RP, binding, token_bytes(32), now + 90, 0, now)), now


def claim(db, account, attempt, binding, auth_time):
    return call(db, "start_claim", (account, attempt, RP, binding, 0, auth_time))


def finish(db, account, attempt, binding, auth_time):
    return call(db, "start_finish", (account, attempt, RP, binding, 0, False, clock(db), 0, auth_time))


def test_start_requires_original_committed_claim_and_pause_withdraws_worker_receipt(live_start):
    fixture, account, connection = live_start
    binding = token_bytes(32)
    attempt, auth = prepare(fixture, account, binding)
    key = attempt["attempt_id"]
    assert attempt["terms"] == {"purpose": "bitget-cbt-live-start/1", "account_id": str(account),
        "account_name": "Synthetic read-only account", "capital_usdt": "80", "capital_revision": 1,
        "connection_id": str(connection), "credential_revision": 1, "storage_version": 1,
        "control_revision": 0, "leverage": 2, "basket_limit": 3,
        "symbols": ["AVAXUSDT", "BNBUSDT", "BTCUSDT", "ETHUSDT", "LINKUSDT", "SOLUSDT", "XRPUSDT"]}
    with connect_as("a") as db:
        assert call(db, "worker_start", (account,)) is None

    with pytest.raises(InsufficientPrivilege), connect_as("runtime") as db:
        actor(db, fixture)
        assert claim(db, account, key, binding, auth)["terms"] == attempt["terms"]
        finish(db, account, key, binding, auth)

    with pytest.raises(NoDataFound), connect_as("runtime") as db:
        actor(db, fixture)
        claim(db, account, key, token_bytes(32), auth)

    with connect_as("runtime") as db:
        actor(db, fixture)
        assert len(claim(db, account, key, binding, auth)["challenge"]) == 43

    with pytest.raises(InsufficientPrivilege), connect_as("runtime") as db:
        actor(db, fixture)
        claim(db, account, key, binding, auth)

    with connect_as("runtime") as db:
        actor(db, fixture)
        assert finish(db, account, key, binding, auth) == {
            "state": "start_confirmed", "revision": 1, "receipt_id": key}
    with connect_as("a") as db:
        assert call(db, "worker_start", (account,))["receipt_id"] == key
    with pytest.raises(InsufficientPrivilege), connect_as("b") as db:
        call(db, "worker_start", (account,))
    with pytest.raises(InsufficientPrivilege), connect_as("runtime") as db:
        actor(db, fixture)
        finish(db, account, key, binding, auth)
    with connect_as("runtime") as db:
        actor(db, fixture)
        assert call(db, "start_pause", (account, 1, 0, auth)) == {
            "state": "paused", "revision": 2, "receipt_id": None}
    with connect_as("a") as db:
        assert call(db, "worker_start", (account,)) is None


def test_live_start_rejects_drifts_during_confirmation_and_invalidates_old_approval(live_start):
    fixture, account, _ = live_start
    binding = token_bytes(32)
    old, auth = prepare(fixture, account, binding)
    with connect_as("runtime") as db:
        actor(db, fixture)
        claim(db, account, old["attempt_id"], binding, auth)
        call(db, "start_pause", (account, 0, 0, auth))
    with pytest.raises(InsufficientPrivilege), connect_as("runtime") as db:
        actor(db, fixture)
        finish(db, account, old["attempt_id"], binding, auth)

    latest, auth = prepare(fixture, account, binding)
    with connect_as("runtime") as db:
        actor(db, fixture)
        claim(db, account, latest["attempt_id"], binding, auth)
    with connect_as("runtime") as db:
        actor(db, fixture)
        finish(db, account, latest["attempt_id"], binding, auth)
        assert call(db, "start_status", (account, 0, auth))["state"] == "start_confirmed"
        db.execute("UPDATE platform.bitget_live_capital SET capital_usdt=81,revision=2 WHERE account_id=%s", (account,))
    with connect_as("a") as db:
        assert call(db, "worker_start", (account,)) is None
    with connect_as("runtime") as db:
        actor(db, fixture)
        assert call(db, "start_status", (account, 0, auth))["state"] == "stale"


def test_first_order_has_its_own_confirmed_terms_and_matches_current_start(live_start):
    fixture, account, _ = live_start
    binding = token_bytes(32)
    legacy, auth = prepare(fixture, account, binding)
    with connect_as("runtime") as db:
        actor(db, fixture)
        claim(db, account, legacy["attempt_id"], binding, auth)
    with connect_as("runtime") as db:
        actor(db, fixture)
        finish(db, account, legacy["attempt_id"], binding, auth)
    with connect_as("a") as db:
        assert call(db, "worker_start", (account,))["receipt_id"] == legacy["attempt_id"]
        assert call(db, "worker_first_order", (account,)) is None

    with connect_as("runtime") as db:
        actor(db, fixture)
        proof = call(db, "first_start_prepare", (account, 1, "BTCUSDT", "12.25", RP, binding, token_bytes(32),
                                                  auth + 90, 0, auth))
    key = proof["attempt_id"]
    expected = {"purpose": "bitget-cbt-first-order/1", "symbol": "BTCUSDT",
                "max_planned_notional": "12.25", "valid_seconds": 86400}
    assert proof["first_order"] == expected
    with connect_as("a") as db:
        assert call(db, "worker_first_order", (account,)) is None

    with connect_as("runtime") as db:
        actor(db, fixture)
        claimed = call(db, "first_start_claim", (account, key, RP, binding, 0, auth))
        assert claimed["first_order"] == expected
    with connect_as("runtime") as db:
        actor(db, fixture)
        checked_at = clock(db)
        assert call(db, "first_start_finish", (account, key, RP, binding, 0, False, checked_at, 0, auth)) == {
            "state": "start_confirmed", "revision": 2, "receipt_id": key}
    with connect_as("a") as db:
        assert call(db, "worker_first_order", (account,)) == {
            "purpose": "bitget-cbt-first-order/1", "approval_id": key, "start_id": key,
            "symbol": "BTCUSDT", "max_planned_notional": "12.25", "expires_at": checked_at + 86400}
    with connect_as("runtime") as db:
        actor(db, fixture)
        call(db, "start_pause", (account, 2, 0, auth))
    with connect_as("a") as db:
        assert call(db, "worker_first_order", (account,)) is None


def test_generic_start_finish_cannot_activate_first_order_receipt(live_start):
    fixture, account, _ = live_start
    binding = token_bytes(32)
    with connect_as("runtime") as db:
        actor(db, fixture)
        auth = clock(db)
        proof = call(db, "first_start_prepare", (account, 1, "ETHUSDT", "6", RP, binding, token_bytes(32),
                                                  auth + 90, 0, auth))
    with connect_as("runtime") as db:
        actor(db, fixture)
        call(db, "first_start_claim", (account, proof["attempt_id"], RP, binding, 0, auth))
    with connect_as("runtime") as db:
        actor(db, fixture)
        finish(db, account, proof["attempt_id"], binding, auth)
    with connect_as("a") as db:
        assert call(db, "worker_start", (account,))["receipt_id"] == proof["attempt_id"]
        assert call(db, "worker_first_order", (account,)) is None


def test_continuous_start_requires_own_assertion_and_persists_demo_style_controls(live_start):
    fixture, account, _ = live_start
    binding = token_bytes(32)
    symbols = ["BTCUSDT"]
    old, auth = prepare(fixture, account, binding)
    with pytest.raises(InsufficientPrivilege), connect_as("runtime") as db:
        actor(db, fixture)
        call(db, "continuous_claim", (account, old["attempt_id"], RP, binding, 0, auth))
    with connect_as("runtime") as db:
        actor(db, fixture)
        claim(db, account, old["attempt_id"], binding, auth)
    with connect_as("runtime") as db:
        actor(db, fixture)
        finish(db, account, old["attempt_id"], binding, auth)
        assert call(db, "continuous_status", (account, 0, auth))["state"] == "pilot_confirmed"
        new = call(db, "continuous_prepare", (account, 1, symbols, 4, RP, binding, token_bytes(32), auth + 90, 0, auth))
    key = new["attempt_id"]
    assert new["terms"]["symbols"] == symbols and new["terms"]["basket_limit"] == 4
    with connect_as("a") as db:
        assert call(db, "continuous_worker_start", (account,)) is None
    with connect_as("runtime") as db:
        actor(db, fixture)
        assert call(db, "continuous_claim", (account, key, RP, binding, 0, auth))["terms"] == new["terms"]
    with connect_as("runtime") as db:
        actor(db, fixture)
        assert call(db, "continuous_finish", (account, key, RP, binding, 0, False, clock(db), 0, auth)) == {
            "state": "start_confirmed", "revision": 2, "receipt_id": key, "symbols": symbols, "basket_limit": 4}
    with connect_as("a") as db:
        receipt = call(db, "continuous_worker_start", (account,))
        assert receipt["receipt_id"] == key and receipt["terms"]["basket_limit"] == 4
        assert call(db, "worker_first_order", (account,)) is None
    with connect_as("runtime") as db:
        actor(db, fixture)
        assert call(db, "continuous_pause", (account, 2, 0, auth)) == {
            "state": "paused", "revision": 3, "receipt_id": None, "symbols": symbols, "basket_limit": 4}
    with connect_as("a") as db:
        assert call(db, "continuous_worker_start", (account,)) is None


def test_managed_key_role_is_limited_to_its_exact_account_and_purpose(live_start):
    fixture, pilot, _ = live_start
    tenant, user, account = (fixture[key] for key in ("tenant_b", "user_b", "account_b"))
    with connect_as("admin") as db:
        db.execute("INSERT INTO platform.bitget_live_capital(tenant_id,user_id,account_id) VALUES (%s,%s,%s)",
                   (tenant,user,account))
        db.execute("INSERT INTO platform.bitget_managed_roles VALUES (%s,%s,%s,%s,'live_key')",
                   (os.environ["CREDENTIAL_TEST_USER_B"],tenant,user,account))
    with connect_as("b") as db:
        assert call(db,"key_account",(account,)) is True
        assert call(db,"worker_start",(account,)) is None
        assert db.execute("SELECT platform.bitget_managed_role(%s,%s) AS permitted",
                          ("live_key",pilot)).fetchone()["permitted"] is False
    with pytest.raises(InsufficientPrivilege), connect_as("b") as db:
        call(db,"key_account",(pilot,))
    with pytest.raises(InsufficientPrivilege), connect_as("b") as db:
        db.execute("SELECT platform.record_bitget_live_trade_fills(%s,%s,'[]'::jsonb)",(account,account))
    with connect_as("a") as db:
        assert call(db,"key_account",(pilot,)) is True
        assert call(db,"key_account",(account,)) is False
