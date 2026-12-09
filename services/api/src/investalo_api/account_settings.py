"""Self-service settings for the authenticated Cockpit user."""
from hashlib import sha256
import hmac
import json
from pathlib import Path
import re
import secrets
from threading import BoundedSemaphore
from typing import Annotated

from argon2.exceptions import VerificationError, VerifyMismatchError
from argon2.low_level import Type, hash_secret, verify_secret
from fastapi import APIRouter, HTTPException
from pydantic import StringConstraints, field_validator

from .database import transaction
from .invitation_directory import EmailInUse, assert_email_available, read_identities, write_identities
from .settings import Settings
from .user_management import Email, Identity, Input, require_fresh


class Profile(Input):
    nickname: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40,
                                               pattern=r"^[^\x00-\x1f\x7f-\x9f]+$")] | None


class LoginIdentity(Input):
    # Set by the BFF from the signed preferred_username claim, never by the browser.
    username: Annotated[str, StringConstraints(pattern=r"^(pilot|invite-[a-f0-9]{32})$")]


class CurrentPassword(LoginIdentity):
    current_password: Annotated[str, StringConstraints(min_length=1, max_length=512)]


class ChangePassword(CurrentPassword):
    password: Annotated[str, StringConstraints(min_length=15, max_length=512)]

    @field_validator("password")
    @classmethod
    def valid_password(cls, value: str) -> str:
        if not value.strip() or len(value.encode()) > 512 or re.search(r"[\x00-\x1f\x7f]", value):
            raise ValueError("Invalid password")
        return value


class RequestEmail(CurrentPassword):
    email: Email


class ConfirmEmail(LoginIdentity):
    email: Email
    expected: Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]


def _version(username: str, account: dict) -> str:
    return sha256(json.dumps([username, account["email"], account["password"]]).encode()).hexdigest()


def _verify_password(password: str, account: dict) -> None:
    if len(password.encode()) > 512:
        raise HTTPException(422, "Invalid password")
    stored = account["password"]
    if not re.fullmatch(r"\$argon2id\$v=19\$m=65536,t=3,p=2\$[A-Za-z0-9+/]{22}\$[A-Za-z0-9+/]{43}", stored):
        raise HTTPException(503, "Password verification unavailable")
    try:
        verify_secret(stored.encode("ascii"), password.encode(), Type.ID)
    except VerifyMismatchError:
        raise HTTPException(403, "Current password rejected") from None
    except VerificationError:
        raise HTTPException(503, "Password verification unavailable") from None


def create_account_settings_router(settings: Settings) -> APIRouter:
    router = APIRouter(prefix="/v1/account")

    @router.get("/profile")
    def profile(identity: Identity):
        with transaction(settings, identity) as (db, user):
            row = db.execute("SELECT nickname FROM platform.account_profiles WHERE user_id=%s",
                             (user["id"],)).fetchone()
            return row or {"nickname": None}

    @router.post("/profile")
    def update_profile(payload: Profile, identity: Identity):
        with transaction(settings, identity) as (db, user):
            return db.execute(
                "INSERT INTO platform.account_profiles(user_id,nickname) VALUES (%s,%s) "
                "ON CONFLICT (user_id) DO UPDATE SET nickname=excluded.nickname RETURNING nickname",
                (user["id"], payload.nickname)).fetchone()

    if settings.invitation_directory is None:
        return router
    directory = Path(settings.invitation_directory)
    # Limit memory used by Argon2 and avoid queueing expensive password checks.
    hashing = BoundedSemaphore(1)

    def lookup(db, payload: LoginIdentity):
        if not db.execute("SELECT platform.account_login_matches(%s) AS matches",
                          (payload.username,)).fetchone()["matches"]:
            raise HTTPException(403, "Login unavailable")
        document = read_identities(directory)
        account = document["users"].get(payload.username)
        if (not isinstance(account, dict) or account.get("disabled", False)
                or not isinstance(account.get("email"), str) or not isinstance(account.get("password"), str)):
            raise HTTPException(403, "Login unavailable")
        return document, account

    def email_available(db, document: dict, username: str, email: str, account: dict):
        if email.lower() == account["email"].lower():
            raise HTTPException(422, "Email unchanged")
        if db.execute("SELECT platform.invitation_email_reserved(%s) AS reserved",
                      (email,)).fetchone()["reserved"]:
            raise HTTPException(409, "Email in use")
        assert_email_available(document, email, username)

    @router.post("/security")
    def security(payload: LoginIdentity, identity: Identity):
        try:
            with transaction(settings, identity) as (db, _):
                _, account = lookup(db, payload)
                return {"email": account["email"]}
        except (OSError, ValueError):
            raise HTTPException(503, "Identity directory unavailable") from None

    def verify_current_password(payload: ChangePassword | RequestEmail, identity: Identity):
        require_fresh(identity)
        if not hashing.acquire(blocking=False):
            raise HTTPException(429, "Please retry later")
        try:
            with transaction(settings, identity) as (db, _):
                db.execute("SELECT pg_advisory_xact_lock(724809363)")
                document, account = lookup(db, payload)
                _verify_password(payload.current_password, account)
                if isinstance(payload, RequestEmail):
                    email_available(db, document, payload.username, payload.email, account)
                    return {"expected": _version(payload.username, account)}
                if hmac.compare_digest(payload.password.encode(), payload.current_password.encode()):
                    raise HTTPException(422, "Password unchanged")
                account["password"] = hash_secret(payload.password.encode(), secrets.token_bytes(16),
                    time_cost=3, memory_cost=65536, parallelism=2, hash_len=32, type=Type.ID).decode("ascii")
                write_identities(directory, document)
                return {"ok": True}
        except EmailInUse:
            raise HTTPException(409, "Email in use") from None
        except (OSError, ValueError):
            raise HTTPException(503, "Identity directory unavailable") from None
        finally:
            hashing.release()

    @router.post("/security/password")
    def change_password(payload: ChangePassword, identity: Identity):
        return verify_current_password(payload, identity)

    @router.post("/security/email/request")
    def request_email(payload: RequestEmail, identity: Identity):
        return verify_current_password(payload, identity)

    @router.post("/security/email/confirm")
    def confirm_email(payload: ConfirmEmail, identity: Identity):
        require_fresh(identity)
        try:
            with transaction(settings, identity) as (db, _):
                db.execute("SELECT pg_advisory_xact_lock(724809363)")
                document, account = lookup(db, payload)
                if not hmac.compare_digest(_version(payload.username, account), payload.expected):
                    raise HTTPException(409, "Login details changed")
                email_available(db, document, payload.username, payload.email, account)
                account["email"] = payload.email
                write_identities(directory, document)
                return {"email": payload.email}
        except EmailInUse:
            raise HTTPException(409, "Email in use") from None
        except (OSError, ValueError):
            raise HTTPException(503, "Identity directory unavailable") from None

    return router
