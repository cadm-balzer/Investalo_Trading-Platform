"""Authenticated persistence and ownership of the assigned Echtgeld budget."""
from dataclasses import replace
import json
import os
from uuid import uuid4

from fastapi.testclient import TestClient
import pytest

from conftest import token
from investalo_api.database import connect
from investalo_api.main import create_app
from investalo_api.provision import provision
from investalo_api.settings import Settings, secret_file


def test_live_capital_is_exact_versioned_and_assigned_to_one_user():
    if not os.getenv("API_TEST_ADMIN_USER"):
        pytest.skip("Requires PostgreSQL fixture with migration 025")
    runtime = replace(Settings.from_environment(), bitget_live_settings=True)
    admin = replace(runtime, database_parameters={**runtime.database_parameters,
                    "user": os.environ["API_TEST_ADMIN_USER"]},
                    database_password=secret_file("API_TEST_ADMIN_PASSWORD_FILE"))
    issuer = runtime.oidc_issuer
    subjects = [uuid4().hex for _ in range(2)]
    owner, tenant = provision(admin, issuer=issuer, subject=subjects[0], tenant_name="Live", role="owner")
    other, other_tenant = provision(admin, issuer=issuer, subject=subjects[1], tenant_name="Other", role="owner")
    live, demo = uuid4(), uuid4()
    with connect(admin) as db:
        db.execute("INSERT INTO platform.memberships(tenant_id,user_id,role) VALUES(%s,%s,'trader')", (tenant, other))
        for account, mode in ((live, "read_only"), (demo, "bitget_demo")):
            db.execute("INSERT INTO platform.accounts(tenant_id,id,name,broker,mode,currency) "
                       "VALUES(%s,%s,'Fixture','bitget',%s,'USDT')", (tenant, account, mode))
        db.execute("INSERT INTO platform.bitget_live_capital(tenant_id,user_id,account_id) VALUES(%s,%s,%s)",
                   (tenant, owner, live))

    base = "/v1/bitget-live/settings/"
    client = TestClient(create_app(runtime))
    assert client.get(base + str(live)).status_code == 401

    def call(*, account=live, data=None, subject=subjects[0], tenant_id=tenant, status=200):
        path = base + str(account)
        raw = json.dumps(data).encode() if data is not None else b""
        method = "POST" if data is not None else "GET"
        jwt = token(runtime, method=method, target=path, body=raw,
                    claims={"sub": subject, "tenant_id": str(tenant_id), "auth_epoch": 0})
        response = client.request(method, path, content=raw, headers={
            "Authorization": f"Bearer {jwt}", "Content-Type": "application/json"})
        assert response.status_code == status, response.text
        return response.json()

    assert call() == dict(tenant_id=str(tenant), account_id=str(live), capital_usdt=None, revision=0)
    for amount in ("-1", "1e3", "1234.123456789", 5000):
        call(data=dict(capital_usdt=amount, revision=0), status=422)
    assert call(data=dict(capital_usdt="5000.12500001", revision=0))["revision"] == 1
    assert call()["capital_usdt"] == "5000.12500001"
    call(data=dict(capital_usdt="10000", revision=0), status=409)
    call(subject=subjects[1], status=404)
    call(data=dict(capital_usdt="10000", revision=1), subject=subjects[1], status=409)
    call(subject=subjects[1], tenant_id=other_tenant, status=403)
    call(account=demo, status=403)
    assert call(data=dict(capital_usdt="0", revision=1))["revision"] == 2
    assert call()["capital_usdt"] == "0"
