"""Native executions bound to the original Echtgeld order detail."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
import hashlib

from investalo_trading.futures_broker_margin import NATIVE_CASH_TOLERANCE, native_average_matches
from investalo_trading.models import precise

from . import parse
from .futures_live_order import LiveOrderCommand, LiveOrderObservation, digest
from .futures_live_targets import order_id

MAX_PAGES = 8
ZERO = Decimal(0)


@dataclass(frozen=True, repr=False)
class LiveExecution:
    native_id: str
    quantity: Decimal
    price: Decimal
    quote: Decimal
    fee: Decimal
    realized_pnl: Decimal
    executed_at: datetime


@dataclass(frozen=True, repr=False)
class LiveExecutionEvidence:
    order_digest: str
    native_order_id: str
    fills: tuple[LiveExecution, ...]
    quantity: Decimal
    quote: Decimal
    average_price: Decimal
    fee: Decimal
    realized_pnl: Decimal
    source_digest: str


def _amount(raw, key, *, signed=False, positive=False):
    value = parse.amount(raw.get(key), signed=signed)
    if value is None or positive and value <= 0:
        raise ValueError("missing live execution amount")
    return value


@precise
def parse_live_fill_page(response, command, observation, *, now, cursor):
    raw, at = parse.envelope(response)
    if (type(raw) is not dict or not {"endId", "fillList"}.issubset(raw) or at < observation.observed_at
            or not timedelta(0) <= now - at <= timedelta(seconds=5)):
        raise ValueError("unconfirmed live executions page")
    end = order_id(raw["endId"], nullable=True)
    rows = raw["fillList"]
    if rows in (None, []):
        if end is not None:
            raise ValueError("unexpected live executions cursor")
        return (), None
    if type(rows) is not list or len(rows) > 100:
        raise ValueError("unconfirmed live executions page")
    fills = []
    seen = set()
    if end is None or cursor is not None and int(end) >= int(cursor):
        raise ValueError("live executions cursor did not advance")
    for row in rows:
        if (type(row) is not dict or row.get("orderId") != observation.native_id
                or row.get("symbol") != command.symbol or row.get("side") != command.side
                or row.get("posMode") != "one_way_mode"):
            raise ValueError("execution belongs to a different live order")
        trade_id = order_id(row.get("tradeId"))
        if trade_id in seen or cursor is not None and int(trade_id) >= int(cursor):
            raise ValueError("duplicate or out-of-range live execution")
        seen.add(trade_id)
        executed = parse.EPOCH + timedelta(milliseconds=parse.timestamp_ms(row.get("cTime")))
        if not observation.created_at <= executed <= observation.updated_at:
            raise ValueError("execution outside original order clock")
        fee_detail = row.get("feeDetail")
        if type(fee_detail) is not list or len(fee_detail) != 1 or type(fee_detail[0]) is not dict:
            raise ValueError("unconfirmed live execution fee")
        fee_row = fee_detail[0]
        fee = _amount(fee_row, "totalFee", signed=True)
        deduction = fee_row.get("totalDeductionFee")
        if (fee_row.get("feeCoin") != "USDT" or fee_row.get("deduction") != "no" or fee > 0
                or deduction is not None and parse.amount(deduction, signed=True) != 0):
            raise ValueError("live fee is not a known USDT debit")
        quantity = _amount(row, "baseVolume", positive=True)
        price = _amount(row, "price", positive=True)
        quote = _amount(row, "quoteVolume", positive=True)
        pnl = _amount(row, "profit", signed=True)
        if (quantity % command.limits.quantity_step or abs(quantity * price - quote) > NATIVE_CASH_TOLERANCE
                or command.side == "buy" and pnl):
            raise ValueError("live execution arithmetic differs")
        fills.append(LiveExecution(trade_id, quantity, price, quote, fee, pnl, executed))
    if int(end) > min(map(int, seen)):
        raise ValueError("live executions cursor overlaps the page")
    return tuple(fills), end


@precise
def reconcile_live_executions(pages, command, observation, *, now, price_tick):
    """Full terminal quantity, VWAP, fee and price PnL. Margin/funding are separate."""
    if (type(command) is not LiveOrderCommand or type(observation) is not LiveOrderObservation
            or observation.state not in ("filled", "canceled") or observation.quantity <= ZERO
            or observation.average is None or observation.fee is None or observation.quote_volume is None
            or observation.created_at is None or observation.updated_at is None
            or type(price_tick) is not Decimal or not price_tick.is_finite() or price_tick <= ZERO
            or type(pages) is not tuple or not 2 <= len(pages) <= MAX_PAGES):
        raise ValueError("terminal live order detail and complete execution pages required")
    cursor = None
    fills = []
    hashes = []
    for index, response in enumerate(pages):
        if index and cursor is None:
            raise ValueError("extra page after the end of live executions")
        batch, cursor = parse_live_fill_page(response, command, observation, now=now, cursor=cursor)
        fills.extend(batch)
        hashes.append(hashlib.sha256(response.body).hexdigest())
    if cursor is not None or len({fill.native_id for fill in fills}) != len(fills):
        raise ValueError("live executions are incomplete or duplicated")
    quantity = sum((fill.quantity for fill in fills), ZERO)
    quote = sum((fill.quote for fill in fills), ZERO)
    fee = sum((fill.fee for fill in fills), ZERO)
    if (quantity != observation.quantity or abs(quote - observation.quote_volume) > NATIVE_CASH_TOLERANCE
            or abs(fee - observation.fee) > NATIVE_CASH_TOLERANCE):
        raise ValueError("live executions disagree with original order totals")
    average = quote / quantity
    if not native_average_matches(observation.average, average, quantity, price_tick):
        raise ValueError("live executions disagree with the original order average")
    return LiveExecutionEvidence(digest(command.record()), observation.native_id,
                                 tuple(sorted(fills, key=lambda fill: (fill.executed_at, int(fill.native_id)))),
                                 quantity, quote, average, fee, sum((fill.realized_pnl for fill in fills), ZERO),
                                 digest((command.record(), observation.response_sha256, hashes)))
