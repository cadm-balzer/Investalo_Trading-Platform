"""Dedicated trusted-BFF authority for starting and pausing live CBT."""
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator

from .database import transaction
from .passkey_action_proofs import Identity
from .passkey_credential_authorizations import _live_assertion, _purpose_configuration
from .passkeys import SAFE_INTEGER, _canonical_uuid, decode_b64url, parse_request
from .settings import Settings


class Prepare(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    capital_revision: int = Field(ge=1, le=2_147_483_647)
    session_binding: str = Field(pattern=r"^[0-9a-f]{64}$", repr=False)
    challenge: str = Field(min_length=43, max_length=43, repr=False)
    session_expires_at: int = Field(ge=1, le=SAFE_INTEGER)
    first_symbol: str = Field(pattern=r"^(AVAX|BNB|BTC|ETH|LINK|SOL|XRP)USDT$")
    first_max_planned_notional: str = Field(pattern=r"^(0|[1-9][0-9]{0,11})(\.[0-9]{1,8})?$")

    @field_validator("challenge")
    @classmethod
    def valid_challenge(cls, value):
        decode_b64url(value, 32, 32)
        return value


class Claim(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    attempt_id: str
    session_binding: str = Field(pattern=r"^[0-9a-f]{64}$", repr=False)

    @field_validator("attempt_id")
    @classmethod
    def valid_attempt(cls, value):
        return _canonical_uuid(value)


class Finish(Claim):
    counter: int = Field(ge=0, le=0xffff_ffff)
    backed_up: bool
    checked_at: int = Field(ge=1, le=SAFE_INTEGER)


class Pause(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    revision: int = Field(ge=0, lt=2_147_483_647)


def create_bitget_live_start_router(settings: Settings) -> APIRouter:
    router = APIRouter(prefix="/v1/bitget-live/control")
    if not settings.bitget_live_start:
        return router

    def execute(identity, statement, args):
        _live_assertion(identity)
        with transaction(settings, identity) as (db, _):
            row = db.execute(statement, (*args, identity.auth_epoch, identity.oidc_auth_time)).fetchone()
            _live_assertion(identity)
            if not row or not isinstance(row["result"], dict):
                raise HTTPException(503, "Service unavailable")
        return row["result"]

    @router.get("/{account}")
    def status(account: UUID, identity: Identity):
        _purpose_configuration(settings, identity)
        return execute(identity, "SELECT platform.bitget_live_start_status(%s,%s,%s) AS result", (account,))

    @router.post("/{account}/prepare")
    async def prepare(account: UUID, request: Request, identity: Identity):
        rp, _ = _purpose_configuration(settings, identity)
        body = parse_request(await request.body(), Prepare)
        return execute(identity, "SELECT platform.bitget_live_first_start_prepare(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) AS result",
                       (account, body.capital_revision, body.first_symbol, Decimal(body.first_max_planned_notional),
                        rp, bytes.fromhex(body.session_binding),
                        decode_b64url(body.challenge, 32, 32), body.session_expires_at))

    @router.post("/{account}/claim")
    async def claim(account: UUID, request: Request, identity: Identity):
        rp, _ = _purpose_configuration(settings, identity)
        body = parse_request(await request.body(), Claim)
        return execute(identity, "SELECT platform.bitget_live_first_start_claim(%s,%s,%s,%s,%s,%s) AS result",
                       (account, UUID(body.attempt_id), rp, bytes.fromhex(body.session_binding)))

    @router.post("/{account}/finish")
    async def finish(account: UUID, request: Request, identity: Identity):
        rp, _ = _purpose_configuration(settings, identity)
        body = parse_request(await request.body(), Finish)
        return execute(identity, "SELECT platform.bitget_live_first_start_finish(%s,%s,%s,%s,%s,%s,%s,%s,%s) AS result",
                       (account, UUID(body.attempt_id), rp, bytes.fromhex(body.session_binding),
                        body.counter, body.backed_up, body.checked_at))

    @router.post("/{account}/pause")
    async def pause(account: UUID, request: Request, identity: Identity):
        _purpose_configuration(settings, identity)
        body = parse_request(await request.body(), Pause)
        return execute(identity, "SELECT platform.bitget_live_start_pause(%s,%s,%s,%s) AS result",
                       (account, body.revision))

    return router
