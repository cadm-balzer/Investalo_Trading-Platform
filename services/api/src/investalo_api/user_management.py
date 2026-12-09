"""Platform group membership and invitation-only provisioning."""
import hashlib
from pathlib import Path
import secrets
import time
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, StringConstraints
import psycopg

from .auth import Assertion, authenticate
from .database import assert_runtime, connect, transaction
from .invitation_directory import EmailInUse, USERNAME, assert_email_available, install_identity, read_identities
from .settings import Settings


Identity = Annotated[Assertion, Depends(authenticate)]
Group = Literal["admin", "member"]
Token = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{43}$")]
PUBLIC_PRINCIPAL = "investalo:invitation-enrollment"


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


Email = Annotated[str, StringConstraints(strip_whitespace=True, max_length=254,
    pattern=r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,63}$")]


class Invite(Input):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100,
                                           pattern=r"^[^\x00-\x1f\x7f]+$")]
    email: Email
    group: Group


class ChangeGroup(Input):
    group: Group
    expected_group: Group


class CheckToken(Input):
    token: Token


class AcceptInvitation(CheckToken):
    password_hash: Annotated[str, StringConstraints(
        pattern=r"^\$argon2id\$v=19\$m=65536,t=3,p=2\$[A-Za-z0-9+/]{22}\$[A-Za-z0-9+/]{43}$")]


class LinkIdentity(Input):
    username: Annotated[str, StringConstraints(pattern=r"^invite-[a-f0-9]{32}$")]


def token_hash(token: str) -> bytes:
    return hashlib.sha256(token.encode("ascii")).digest()


def require_fresh(identity: Assertion) -> None:
    if not 0 <= int(time.time()) - identity.oidc_auth_time <= 900:
        raise HTTPException(401, "Reauthentication required")


def permission_result(result: str) -> dict:
    if result != "ok":
        raise HTTPException({"denied": 403, "missing": 404, "conflict": 409}[result], "Change rejected")
    return {"ok": True}


def create_user_management_router(settings: Settings) -> APIRouter:
    router = APIRouter(prefix="/v1")
    if settings.invitation_directory is None:
        return router
    directory = Path(settings.invitation_directory)

    @router.get("/admin/access")
    def access(identity: Identity):
        with transaction(settings, identity) as (db, _):
            return db.execute("SELECT platform.has_group_permission('manage_users') AS allowed").fetchone()

    @router.get("/admin/users")
    def users(identity: Identity):
        with transaction(settings, identity) as (db, _):
            result = db.execute("SELECT platform.read_user_management() AS result").fetchone()["result"]
            if result is None:
                raise HTTPException(403, "Access denied")
            try:
                accounts = read_identities(directory)["users"]
                for user in result["users"]:
                    account = accounts.get(user["username"] or "pilot")
                    if isinstance(account, dict) and isinstance(account.get("email"), str):
                        user["email"] = account["email"]
            except (OSError, ValueError):
                raise HTTPException(503, "Identity directory unavailable") from None
            return result

    @router.post("/admin/invitations", status_code=201)
    def invite(payload: Invite, identity: Identity):
        require_fresh(identity)
        token = secrets.token_urlsafe(32)
        try:
            with transaction(settings, identity) as (db, _):
                try:
                    created = db.execute("SELECT platform.create_user_invitation(%s,%s,%s,%s) AS created",
                                         (token_hash(token), payload.name, payload.email, payload.group)).fetchone()
                except psycopg.errors.UniqueViolation:
                    raise HTTPException(409, "Email already in use") from None
                if not created["created"]:
                    raise HTTPException(403, "Access denied")
                # The database holds the same lock used while installing an identity.
                assert_email_available(read_identities(directory), payload.email)
                return {"token": token}
        except EmailInUse:
            raise HTTPException(409, "Email already in use") from None
        except (OSError, ValueError):
            raise HTTPException(503, "Invitation unavailable") from None

    @router.post("/admin/invitations/{invitation_id}/revoke")
    def revoke(invitation_id: UUID, identity: Identity):
        require_fresh(identity)
        with transaction(settings, identity) as (db, _):
            return permission_result(db.execute("SELECT platform.revoke_user_invitation(%s) AS result",
                                                (invitation_id,)).fetchone()["result"])

    @router.post("/admin/users/{user_id}/group")
    def group(user_id: UUID, payload: ChangeGroup, identity: Identity):
        require_fresh(identity)
        with transaction(settings, identity) as (db, _):
            return permission_result(db.execute("SELECT platform.change_user_group(%s,%s,%s) AS result",
                                                (user_id, payload.group, payload.expected_group)).fetchone()["result"])

    def enrollment(identity: Assertion, token: str, password_hash: str | None = None) -> dict:
        if identity.subject != PUBLIC_PRINCIPAL or identity.tenant_id is not None or identity.auth_epoch is not None:
            raise HTTPException(403, "Access denied")
        try:
            with connect(settings) as db:
                assert_runtime(db)
                account = db.execute("SELECT platform.enroll_invitation(%s,%s,%s) AS account", (
                    token_hash(token), identity.oidc_issuer, password_hash is not None,
                )).fetchone()["account"]
                if account is None:
                    raise HTTPException(404, "Invitation unavailable")
                if password_hash is not None:
                    install_identity(directory, account, password_hash)
                    return {"username": account["username"], "email": account["email"]}
                return {"username": account["username"]}
        except EmailInUse:
            raise HTTPException(409, "Email already in use") from None
        except (OSError, ValueError, psycopg.Error):
            raise HTTPException(503, "Enrollment unavailable") from None

    @router.post("/user-invitations/check")
    def check(payload: CheckToken, identity: Identity):
        return enrollment(identity, payload.token)

    @router.post("/user-invitations/accept")
    def accept(payload: AcceptInvitation, identity: Identity):
        return enrollment(identity, payload.token, payload.password_hash)

    @router.post("/user-invitations/link")
    def link(payload: LinkIdentity, identity: Identity):
        require_fresh(identity)
        if identity.subject == PUBLIC_PRINCIPAL or identity.tenant_id is not None or identity.auth_epoch is not None:
            raise HTTPException(403, "Access denied")
        invitation_id = UUID(USERNAME.fullmatch(payload.username)[1])
        try:
            with connect(settings) as db:
                assert_runtime(db)
                linked = db.execute("SELECT platform.link_invited_user(%s,%s,%s,%s) AS linked", (
                    invitation_id, identity.oidc_issuer, identity.subject, identity.oidc_auth_time,
                )).fetchone()["linked"]
                if not linked:
                    raise HTTPException(403, "Access denied")
                return {"ok": True}
        except psycopg.Error:
            raise HTTPException(503, "Enrollment unavailable") from None

    return router
