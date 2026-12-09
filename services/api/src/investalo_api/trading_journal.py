"""Personal manual trades and the read model of reconciled broker executions."""
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Query
from pydantic import AwareDatetime, BaseModel, ConfigDict, StringConstraints

from .database import transaction
from .settings import Settings
from .user_management import Identity

Mode = Literal["demo", "live"]
Market = Literal["crypto", "forex", "indices", "commodities", "equities", "other"]
Side = Literal["buy", "sell"]
TradeStatus = Literal["active", "closed"]
Source = Literal["automatic", "manual"]
Symbol = Annotated[str, StringConstraints(pattern=r"^[A-Z0-9][A-Z0-9._/-]{0,31}$")]
Amount = Annotated[str, StringConstraints(pattern=r"^[0-9]{1,20}(?:\.[0-9]{1,18})?$")]
SignedAmount = Annotated[str, StringConstraints(pattern=r"^-?[0-9]{1,20}(?:\.[0-9]{1,18})?$")]
Currency = Annotated[str, StringConstraints(pattern=r"^[A-Z0-9]{2,10}$")]
Note = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500,
                                        pattern=r"^[^\x00-\x1f\x7f-\x9f]+$")]
BERLIN = ZoneInfo("Europe/Berlin")
PAGE_SIZE = 50
FIELDS = ("id", "source", "mode", "market", "symbol", "side", "executed_at", "quantity",
          "price", "currency", "fee", "realized_pnl", "note", "status")
STATUS = """CASE WHEN j.source = 'manual' THEN j.manual_status
    WHEN EXISTS (
        SELECT 1 FROM platform.trade_journal closing
        WHERE closing.tenant_id = j.tenant_id AND closing.user_id = j.user_id
          AND closing.account_id = j.account_id AND closing.symbol = j.symbol
          AND closing.cycle = j.cycle AND closing.closes_cycle
    ) THEN 'closed' ELSE 'active' END"""


class ManualTrade(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: UUID
    mode: Mode
    market: Market
    symbol: Symbol
    side: Side
    executed_at: AwareDatetime
    quantity: Amount
    price: Amount
    currency: Currency
    fee: SignedAmount | None = None
    realized_pnl: SignedAmount | None = None
    note: Note | None = None
    status: TradeStatus


class TradeFilters(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Mode | None = None
    market: Market | None = None
    source: Source | None = None
    side: Side | None = None
    status: TradeStatus | None = None
    asset: Symbol | None = None
    from_date: date | None = None
    until_date: date | None = None
    before_at: AwareDatetime | None = None
    before_id: UUID | None = None


def public_trade(row):
    result = {key: row[key] for key in FIELDS}
    result["id"] = str(row["id"])
    result["executed_at"] = row["executed_at"].isoformat()
    for key in ("quantity", "price", "fee", "realized_pnl"):
        if row[key] is not None:
            result[key] = format(row[key], "f")
    return result


def create_trading_journal_router(settings: Settings) -> APIRouter:
    router = APIRouter(prefix="/v1/trading-journal")

    @router.get("")
    def list_trades(filters: Annotated[TradeFilters, Query()], identity: Identity):
        dates = [value for value in (filters.from_date, filters.until_date) if value is not None]
        if (any(not 1900 <= value.year <= 9998 for value in dates)
                or len(dates) == 2 and dates[0] > dates[1]
                or (filters.before_at is None) != (filters.before_id is None)):
            raise HTTPException(422, "Invalid journal filter")
        clauses = ["j.tenant_id = %s", "j.user_id = %s"]
        arguments = []
        for key in ("mode", "market", "source", "side"):
            value = getattr(filters, key)
            if value is not None:
                clauses.append(f"j.{key} = %s")
                arguments.append(value)
        if filters.status is not None:
            clauses.append(f"({STATUS}) = %s")
            arguments.append(filters.status)
        if filters.asset is not None:
            clauses.append("strpos(j.symbol, %s) > 0")
            arguments.append(filters.asset)
        if filters.from_date is not None:
            clauses.append("j.executed_at >= %s")
            arguments.append(datetime.combine(filters.from_date, time.min, BERLIN))
        if filters.until_date is not None:
            clauses.append("j.executed_at < %s")
            arguments.append(datetime.combine(filters.until_date + timedelta(days=1), time.min, BERLIN))
        if filters.before_at is not None:
            clauses.append("(j.executed_at,j.id) < (%s,%s)")
            arguments.extend((filters.before_at, filters.before_id))
        columns = ",".join(f"j.{field}" for field in FIELDS if field != "status")
        with transaction(settings, identity) as (db, user):
            rows = db.execute(
                f"SELECT {columns}, {STATUS} AS status FROM platform.trade_journal j "
                f"WHERE {' AND '.join(clauses)} ORDER BY j.executed_at DESC,j.id DESC LIMIT %s",
                (identity.tenant_id, user["id"], *arguments, PAGE_SIZE + 1),
            ).fetchall()
        entries = [public_trade(row) for row in rows[:PAGE_SIZE]]
        cursor = {key: entries[-1][key] for key in ("executed_at", "id")} if len(rows) > PAGE_SIZE else None
        return {"tenant_id": str(identity.tenant_id), "entries": entries, "next": cursor}

    @router.post("", status_code=201)
    def add_trade(payload: ManualTrade, identity: Identity):
        value = payload.model_dump()
        for name in ("quantity", "price", "fee", "realized_pnl"):
            if value[name] is not None:
                value[name] = Decimal(value[name])
        if (value["quantity"] <= 0 or value["price"] <= 0
                or value["executed_at"].year < 1900
                or value["executed_at"] > datetime.now(timezone.utc) + timedelta(minutes=5)):
            raise HTTPException(422, "Invalid journal trade")
        with transaction(settings, identity) as (db, user):
            owner = {"tenant_id": identity.tenant_id, "user_id": user["id"]}
            db.execute(
                "INSERT INTO platform.trade_journal (tenant_id,user_id,id,source,mode,market,symbol,side,"
                "executed_at,quantity,price,currency,fee,realized_pnl,note,manual_status) "
                "VALUES (%(tenant_id)s,%(user_id)s,%(id)s,'manual',%(mode)s,%(market)s,%(symbol)s,"
                "%(side)s,%(executed_at)s,%(quantity)s,%(price)s,%(currency)s,%(fee)s,%(realized_pnl)s,"
                "%(note)s,%(status)s) ON CONFLICT (tenant_id,user_id,id) DO NOTHING", {**owner, **value},
            )
            row = db.execute("SELECT *, manual_status AS status FROM platform.trade_journal "
                             "WHERE tenant_id=%s AND user_id=%s AND id=%s",
                             (identity.tenant_id, user["id"], payload.id)).fetchone()
            if not row or row["source"] != "manual" or any(row[key] != submitted for key, submitted in value.items()):
                raise HTTPException(409, "Journal entry already recorded")
            return public_trade(row)

    @router.post("/{trade_id}/close")
    def close_trade(trade_id: UUID, identity: Identity):
        with transaction(settings, identity) as (db, user):
            updated = db.execute(
                "UPDATE platform.trade_journal SET manual_status='closed' "
                "WHERE tenant_id=%s AND user_id=%s AND id=%s AND source='manual' RETURNING id",
                (identity.tenant_id, user["id"], trade_id),
            ).fetchone()
            if not updated:
                raise HTTPException(404, "Journal trade not found")
            return {"ok": True}

    return router
