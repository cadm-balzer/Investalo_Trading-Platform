"""Invitation lifecycle through the signed API and real PostgreSQL/RLS."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
import os
from uuid import uuid4

from fastapi.testclient import TestClient
import psycopg
import pytest

from conftest import token
from investalo_api.bootstrap_user_management import bootstrap
from investalo_api.database import connect
from investalo_api.main import create_app
from investalo_api.provision import provision
from investalo_api.settings import Settings, secret_file
from investalo_api.user_management import PUBLIC_PRINCIPAL


@pytest.fixture
def setup(tmp_path):
    if not os.getenv("API_TEST_ADMIN_USER"):
        pytest.skip("Requires isolated PostgreSQL with migrations through 022")
    source = Settings.from_environment()
    runtime = replace(source, invitation_directory=str(tmp_path))
    operator = replace(source, database_parameters={**source.database_parameters, "user": os.environ["API_TEST_ADMIN_USER"]},
                       database_password=secret_file("API_TEST_ADMIN_PASSWORD_FILE"))
    pilot_subject = str(uuid4())
    pilot, tenant = provision(operator, issuer=runtime.oidc_issuer, subject=pilot_subject, tenant_name="Pilot", role="owner")
    bootstrap(operator, pilot, tenant, runtime.oidc_issuer)
    bootstrap(operator, pilot, tenant, runtime.oidc_issuer)
    with connect(operator) as db:
        db.execute("INSERT INTO platform.accounts(tenant_id,name,broker,mode,currency) VALUES (%s,'Pilot only','mt5','mt5_demo','USDT')", (tenant,))
    tmp_path.chmod(0o2750)
    directory = tmp_path / "users.json"
    directory.write_text('{"users":{"pilot":{"password":"original","email":"pilot@example.invalid"}}}')
    directory.chmod(0o640)
    return runtime, operator, pilot, tenant, pilot_subject, directory


def test_admin_groups_invitation_and_tenant_isolation(setup):
    runtime, operator, pilot, tenant, pilot_subject, directory = setup
    client = TestClient(create_app(runtime))
    invited_subject = str(uuid4())

    def call(path, *, subject=pilot_subject, active_tenant=tenant, payload=None, status=200):
        method = "GET" if payload is None else "POST"
        body = json.dumps(payload).encode() if payload is not None else b""
        claims = {"sub": subject}
        if active_tenant:
            claims.update(tenant_id=str(active_tenant), auth_epoch=0)
        headers = {"Authorization": "Bearer " + token(runtime, method=method, target=path, body=body, claims=claims)}
        if body:
            headers["Content-Type"] = "application/json"
        response = client.request(method, path, headers=headers, content=body)
        assert response.status_code == status, response.text
        return response.json()

    assert client.get("/v1/admin/users").status_code == 401
    assert call("/v1/admin/access") == {"allowed": True}
    assert call("/v1/admin/users")["users"][0]["self"] is True
    assert call("/v1/overview")["accounts"][0]["name"] == "Pilot only"
    call(f"/v1/admin/users/{pilot}/group", payload={"group": "member", "expected_group": "admin"}, status=409)
    call("/v1/me", subject=invited_subject, active_tenant=None, status=403)
    call("/v1/user-invitations/link", subject=invited_subject, active_tenant=None,
         payload={"username": "invite-" + uuid4().hex}, status=403)

    with connect(runtime) as db, pytest.raises(psycopg.errors.InsufficientPrivilege):
        db.execute("SELECT token_hash FROM platform.user_invitations")

    def invite(email, group):
        return call("/v1/admin/invitations", payload={"name": group, "email": email, "group": group}, status=201)["token"]

    def enroll(path, value, status, **extra):
        return call(f"/v1/user-invitations/{path}", subject=PUBLIC_PRINCIPAL, active_tenant=None,
                    payload={"token": value, **extra}, status=status)

    def revoke(invite_id):
        # This endpoint has an empty body and retains request replay protection.
        path = f"/v1/admin/invitations/{invite_id}/revoke"
        assert client.post(path, headers={"Authorization": "Bearer " + token(runtime, method="POST", target=path,
            claims={"sub": pilot_subject, "tenant_id": str(tenant), "auth_epoch": 0})}).status_code == 200

    revoked = invite("revoked@example.invalid", "member")
    expired = invite("expired@example.invalid", "member")
    with connect(operator) as db:
        db.execute("UPDATE platform.user_invitations SET expires_at = clock_timestamp() WHERE email = %s", ("expired@example.invalid",))
    roster = call("/v1/admin/users")
    revoke(next(row["id"] for row in roster["invitations"] if row["email"] == "revoked@example.invalid"))
    enroll("check", revoked, 404)
    enroll("check", expired, 404)

    chosen = invite("member@example.invalid", "member")
    call("/v1/admin/invitations", payload={"name": "Duplicate", "email": "MEMBER@example.invalid",
                                           "group": "admin"}, status=409)
    call("/v1/admin/invitations", payload={"name": "Duplicate", "email": "PILOT@example.invalid",
                                           "group": "admin"}, status=409)
    assert chosen not in json.dumps(call("/v1/admin/users"))
    username = enroll("check", chosen, 200)["username"]
    fake_hash = "$argon2id$v=19$m=65536,t=3,p=2$" + "a" * 22 + "$" + "a" * 43
    call("/v1/user-invitations/link", subject=invited_subject, active_tenant=None, payload={"username": username}, status=403)
    call("/v1/user-invitations/check", active_tenant=None, payload={"token": chosen}, status=403)
    directory.chmod(0o600)
    enroll("accept", chosen, 503, password_hash=fake_hash)
    directory.chmod(0o640)
    assert enroll("check", chosen, 200)["username"] == username

    def concurrent_accept(_):
        path = "/v1/user-invitations/accept"
        body = json.dumps({"token": chosen, "password_hash": fake_hash}).encode()
        signature = token(runtime, method="POST", target=path, body=body, claims={"sub": PUBLIC_PRINCIPAL})
        return client.post(path, content=body, headers={"Authorization": "Bearer " + signature,
            "Content-Type": "application/json"}).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(concurrent_accept, range(2))) == [200, 404]
    enroll("check", chosen, 404)
    assert json.loads(directory.read_text())["users"]["pilot"]["password"] == "original"
    assert json.loads(directory.read_text())["users"][username]["email"] == "member@example.invalid"
    assert next(row for row in call("/v1/admin/users")["invitations"] if row["name"] == "member" and row["status"] == "mfa_pending")

    call("/v1/user-invitations/link", subject=invited_subject, active_tenant=None, payload={"username": username})
    call("/v1/user-invitations/link", subject=str(uuid4()), active_tenant=None, payload={"username": username}, status=403)
    me = call("/v1/me", subject=invited_subject, active_tenant=None)
    member_tenant = me["memberships"][0]["tenant_id"]
    member_id = me["user"]["id"]
    assert member_tenant != str(tenant)
    assert call("/v1/overview", subject=invited_subject, active_tenant=member_tenant)["accounts"] == []
    call("/v1/overview", subject=invited_subject, status=403)
    assert call("/v1/admin/access", subject=invited_subject, active_tenant=member_tenant) == {"allowed": False}
    call("/v1/admin/users", subject=invited_subject, active_tenant=member_tenant, status=403)
    call("/v1/admin/invitations", subject=invited_subject, active_tenant=member_tenant,
         payload={"name": "Denied", "email": "denied@example.invalid", "group": "admin"}, status=403)
    call(f"/v1/admin/users/{member_id}/group", subject=invited_subject, active_tenant=member_tenant,
         payload={"expected_group": "member", "group": "admin"}, status=403)
    call(f"/v1/admin/users/{member_id}/group", payload={"expected_group": "member", "group": "admin"})
    assert call("/v1/admin/access", subject=invited_subject, active_tenant=member_tenant) == {"allowed": True}
    call("/v1/overview", subject=invited_subject, status=403)
    call(f"/v1/admin/users/{pilot}/group", subject=invited_subject, active_tenant=member_tenant,
         payload={"expected_group": "admin", "group": "member"})
    assert call("/v1/admin/access") == {"allowed": False}
    assert call("/v1/overview")["accounts"][0]["name"] == "Pilot only"
    _check_self_service(setup, {"sub": invited_subject, "tenant_id": member_tenant}, username)


def _check_self_service(setup, admin, invited_username):
    import time

    from argon2.low_level import Type, hash_secret, verify_secret

    runtime, _, _, tenant, subject, directory = setup
    client = TestClient(create_app(runtime))
    original_password = "original synthetic password"
    new_password = "replacement synthetic password"
    record = json.loads(directory.read_text())
    record["users"]["pilot"]["password"] = hash_secret(original_password.encode(), b"synthetic salt!!",
        time_cost=3, memory_cost=65536, parallelism=2, hash_len=32, type=Type.ID).decode()
    directory.write_text(json.dumps(record))

    def call(path, payload=None, status=200, **claims):
        body = json.dumps(payload).encode() if payload is not None else b""
        method = "POST" if payload is not None else "GET"
        authorization = token(runtime, method=method, target=path, body=body,
            claims={"sub": subject, "tenant_id": str(tenant), "auth_epoch": 0, **claims})
        response = client.request(method, path, headers={
            "Authorization": "Bearer " + authorization, "Content-Type": "application/json",
        }, content=body)
        assert response.status_code == status, response.text
        return response.json()

    profile = "/v1/account/profile"
    login = "/v1/account/security"
    assert client.get(profile).status_code == 401
    assert call(profile) == {"nickname": None}
    assert call(profile, {"nickname": "  Demo 🐱  "}) == {"nickname": "Demo 🐱"}
    assert call(profile) == {"nickname": "Demo 🐱"}
    assert call(profile, **admin) == {"nickname": None}
    call(profile, {"nickname": "x", "user_id": str(uuid4())}, 422)
    call(profile, tenant_id=str(uuid4()), status=403)
    call(profile, sub=str(uuid4()), status=403)
    assert call(profile, {"nickname": None}) == {"nickname": None}

    assert call(login, {"username": "pilot"}) == {"email": "pilot@example.invalid"}
    call(login, {"username": invited_username}, 403)
    call(login, {"username": "pilot"}, 403, **admin)
    assert call(login, {"username": invited_username}, **admin) == {"email": "member@example.invalid"}
    password_input = {"username": "pilot", "current_password": original_password, "password": new_password}
    call(login + "/password", password_input, 401, oidc_auth_time=int(time.time()) - 901)
    call(login + "/password", {**password_input, "current_password": "wrong"}, 403)
    before = call(login + "/email/request", {"username": "pilot",
        "current_password": original_password, "email": "new@example.invalid"})
    assert call(login + "/password", password_input) == {"ok": True}
    assert call(login, {"username": "pilot"}) == {"email": "pilot@example.invalid"}
    email_input = {"username": "pilot", "email": "new@example.invalid", **before}
    call(login + "/email/confirm", email_input, 409)
    before = call(login + "/email/request", {"username": "pilot",
        "current_password": new_password, "email": "new@example.invalid"})
    invitation = call("/v1/admin/invitations", {"name": "Reserved", "email": "NEW@example.invalid", "group": "member"}, 201, **admin)
    call(login + "/email/confirm", {**email_input, **before}, 409)
    invitation_id = next(row["id"] for row in call("/v1/admin/users", **admin)["invitations"]
                         if row["email"] == "NEW@example.invalid")
    revoke = f"/v1/admin/invitations/{invitation_id}/revoke"
    assert client.post(revoke, headers={"Authorization": "Bearer " + token(runtime, method="POST",
        target=revoke, claims={**admin, "auth_epoch": 0})}).status_code == 200
    assert len(invitation["token"]) == 43
    assert call(login + "/email/confirm", {**email_input, **before}) == {"email": "new@example.invalid"}
    call(login + "/email/confirm", {**email_input, **before}, 409)
    assert any(user["email"] == "new@example.invalid" for user in call("/v1/admin/users", **admin)["users"])
    assert call(login, {"username": "pilot"}) == {"email": "new@example.invalid"}
    final_user = json.loads(directory.read_text())["users"]["pilot"]
    assert verify_secret(final_user["password"].encode(), new_password.encode(), Type.ID)
    assert directory.stat().st_mode & 0o777 == 0o640
