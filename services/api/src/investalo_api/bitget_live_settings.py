"""User budget for future Echtgeld baskets, stored independently of the credential."""
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from .credential_action import action_context
from .database import transaction
from .settings import Settings
from .user_management import Identity


class CapitalUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    capital_usdt: Annotated[str, StringConstraints(pattern=r"^(0|[1-9][0-9]{0,11})(\.[0-9]{1,8})?$")]
    revision: Annotated[int, Field(strict=True, ge=0, lt=2_147_483_647)]


def _snapshot(identity, account_id, row):
    capital = format(row["capital_usdt"], "f") if row["capital_usdt"] is not None else None
    return {"tenant_id": str(identity.tenant_id), "account_id": str(account_id),
            "capital_usdt": capital, "revision": row["revision"]}


def create_bitget_live_settings_router(settings: Settings) -> APIRouter:
    router = APIRouter(prefix="/v1/bitget-live/settings")

    def ensure_account(db, identity, user, account_id):
        if user["role"] not in ("owner", "trader"):
            raise HTTPException(403, "Access denied")
        if action_context(db, account_id, identity)["account"]["status"] == "paused":
            raise HTTPException(404, "Bitget account unavailable")
        return (identity.tenant_id, user["id"], account_id)

    @router.get("/{account_id}")
    def read(account_id: UUID, identity: Identity):
        if not settings.bitget_live_settings:
            raise HTTPException(404, "Not found")
        with transaction(settings, identity) as (db, user):
            key = ensure_account(db, identity, user, account_id)
            row = db.execute(
                "SELECT capital_usdt,revision FROM platform.bitget_live_capital "
                "WHERE tenant_id=%s AND user_id=%s AND account_id=%s", key,
            ).fetchone()
            if not row:
                raise HTTPException(404, "Bitget account unavailable")
            return _snapshot(identity, account_id, row)

    @router.post("/{account_id}")
    def save(account_id: UUID, body: CapitalUpdate, identity: Identity):
        if not settings.bitget_live_settings:
            raise HTTPException(404, "Not found")
        with transaction(settings, identity) as (db, user):
            key = ensure_account(db, identity, user, account_id)
            capital = Decimal(body.capital_usdt)
            row = db.execute(
                "UPDATE platform.bitget_live_capital SET capital_usdt=%s,revision=revision+1 "
                "WHERE tenant_id=%s AND user_id=%s AND account_id=%s AND revision=%s "
                "RETURNING capital_usdt,revision", (capital, *key, body.revision),
            ).fetchone()
            if not row:
                raise HTTPException(409, "Capital settings changed")
        return _snapshot(identity, account_id, row)

    return router
