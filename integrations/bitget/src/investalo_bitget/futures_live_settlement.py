"""Reconcile a Classic USDT-M fill with native collateral and complete account bills."""
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal
import hashlib

from investalo_trading.futures_broker_margin import NATIVE_CASH_TOLERANCE, native_average_matches
from investalo_trading.models import precise

from . import parse
from .futures_live_account import MAX_AGE, _positions
from .futures_live_fills import LiveExecutionEvidence
from .futures_live_order import LiveOrderCommand, LiveOrderObservation, LiveOrderScope, digest
from .futures_live_targets import order_id
from .models import AccountBinding

ZERO = Decimal(0)
TWO = Decimal(2)
MAX_BILL_PAGES = 8


def _money(value, *, signed=False):
    parsed = parse.amount(value, signed=signed)
    if parsed is None:
        raise ValueError("unconfirmed native money field")
    return parsed


def _text(value):
    return format(value, "f")


def _source_hash(response):
    return hashlib.sha256(response.body).hexdigest()


def check_live_scope(scope, binding):
    if (type(scope) is not LiveOrderScope or type(binding) is not AccountBinding
            or binding.expected_egress_ip is None
            or (str(binding.owner.tenant_id), str(binding.owner.user_id), binding.expected_uid,
                binding.expected_parent_id) != (scope.tenant_id, scope.user_id, scope.broker_uid, scope.parent_uid)):
        raise ValueError("native live financial scope mismatch")


@dataclass(frozen=True, repr=False)
class LiveMoneyPosition:
    symbol: str
    side: str
    mode: str
    margin_mode: str
    quantity: Decimal
    available: Decimal
    average: Decimal
    leverage: Decimal
    margin: Decimal
    funding: Decimal
    deducted_fee: Decimal
    realized: Decimal
    delegated: Decimal
    auto_margin: str

    def record(self):
        return {key: _text(value) if type(value) is Decimal else value for key, value in vars(self).items()}

    @classmethod
    def from_record(cls, value):
        fields = dict(value)
        for key in ("quantity", "available", "average", "leverage", "margin", "deducted_fee", "delegated"):
            fields[key] = _money(fields[key])
        for key in ("funding", "realized"):
            fields[key] = _money(fields[key], signed=True)
        return cls(**fields)

    @property
    def key(self):
        return (self.symbol, self.side)

    def require_owned_long(self):
        if ((self.side, self.mode, self.margin_mode, self.leverage, self.auto_margin)
                != ("long", "one_way_mode", "isolated", TWO, "off")
                or self.quantity <= ZERO or self.margin <= ZERO
                or self.available != self.quantity or self.delegated != ZERO):
            raise ValueError("complete owned isolated live position required")


@dataclass(frozen=True, repr=False)
class LiveMoneySnapshot:
    scope: LiveOrderScope
    wallet_at: datetime
    positions_at: datetime
    cash: Decimal
    isolated_margin: Decimal
    crossed_margin: Decimal
    locked: Decimal
    positions: tuple[LiveMoneyPosition, ...]
    source_sha256: str

    @property
    def first_at(self):
        return min(self.wallet_at, self.positions_at)

    @property
    def last_at(self):
        return max(self.wallet_at, self.positions_at)

    def record(self):
        return dict(scope=vars(self.scope), wallet_at=self.wallet_at.isoformat(),
                    positions_at=self.positions_at.isoformat(), cash=_text(self.cash),
                    isolated_margin=_text(self.isolated_margin), crossed_margin=_text(self.crossed_margin),
                    locked=_text(self.locked), positions=[p.record() for p in self.positions],
                    source_sha256=self.source_sha256)

    @classmethod
    def from_record(cls, value):
        fields = dict(value)
        fields["scope"] = LiveOrderScope(**fields["scope"])
        for key in ("wallet_at", "positions_at"):
            fields[key] = datetime.fromisoformat(fields[key])
        fields["cash"] = _money(fields["cash"], signed=True)
        for key in ("isolated_margin", "crossed_margin", "locked"):
            fields[key] = _money(fields[key])
        fields["positions"] = tuple(LiveMoneyPosition.from_record(row) for row in fields["positions"])
        snapshot = cls(**fields)
        if (snapshot.record() != value or not all(t.utcoffset() == timedelta(0)
                for t in (snapshot.wallet_at, snapshot.positions_at))
                or snapshot.last_at - snapshot.first_at >= MAX_AGE
                or len(snapshot.source_sha256) != 64 or any(c not in "0123456789abcdef" for c in snapshot.source_sha256)
                or tuple(p.key for p in snapshot.positions) != tuple(sorted({p.key for p in snapshot.positions}))):
            raise ValueError("invalid durable live money snapshot")
        return snapshot

    def target(self, symbol):
        selected = [p for p in self.positions if p.symbol == symbol]
        if len(selected) > 1:
            raise ValueError("multiple live positions on the target contract")
        if selected:
            selected[0].require_owned_long()
            return selected[0]
        return None


@precise
def live_money_snapshot(wallet_response, positions_response, scope, *, now, allow_blank_grant=False):
    wallet, wallet_at = parse.envelope(wallet_response)
    raw, positions_at = parse.envelope(positions_response)
    if (not timedelta(0) <= now - max(wallet_at, positions_at)
            or now - min(wallet_at, positions_at) >= MAX_AGE
            or type(wallet) is not list or len(wallet) != 1 or type(wallet[0]) is not dict):
        raise ValueError("fresh native live margin sources required")
    wallet = wallet[0]
    blank_grant_accepted = allow_blank_grant is True and wallet.get("grant") == ""
    if ((wallet.get("marginCoin"), wallet.get("assetMode")) != ("USDT", "single")
            or _money(wallet.get("coupon")) != ZERO
            or not blank_grant_accepted and _money(wallet.get("grant")) != ZERO):
        raise ValueError("own single-USDT collateral required")
    positions = {(p.symbol, p.side): p for p in _positions(raw)}
    money_positions = []
    for row in raw:
        p = positions.get((row["symbol"], row["holdSide"]))
        margin = _money(row.get("marginSize"))
        if p is None:
            if margin:
                raise ValueError("flat live position has margin")
            continue
        funding = ZERO if row.get("totalFee") == "" else _money(row.get("totalFee"), signed=True)
        if row.get("assetMode") != "single" or row.get("autoMargin") not in ("on", "off"):
            raise ValueError("unknown margin position accounting")
        money_positions.append(LiveMoneyPosition(p.symbol, p.side, p.position_mode, p.margin_mode, p.quantity,
                               p.available, p.average_entry, p.leverage, margin, funding,
                               _money(row.get("deductedFee")), _money(row.get("achievedProfits"), signed=True),
                               _money(row.get("openDelegateSize")), row["autoMargin"]))
    isolated = _money(wallet.get("isolatedMargin"))
    if abs(isolated - sum((p.margin for p in money_positions if p.margin_mode == "isolated"), ZERO)) > NATIVE_CASH_TOLERANCE:
        raise ValueError("wallet and positions disagree on isolated margin")
    return LiveMoneySnapshot(scope, wallet_at, positions_at,
        _money(wallet.get("accountEquity"), signed=True) - _money(wallet.get("unrealizedPL"), signed=True),
        isolated, _money(wallet.get("crossedMargin")), _money(wallet.get("locked")),
        tuple(sorted(money_positions, key=lambda p: p.key)),
        digest(("bitget-live-money-snapshot/1", vars(scope), _source_hash(wallet_response),
                _source_hash(positions_response))))


@dataclass(frozen=True, repr=False)
class LiveMoneyBaseline:
    snapshot: LiveMoneySnapshot
    price_tick: Decimal
    cycle: int

    def check(self, command, attempted_at):
        if (type(self.snapshot) is not LiveMoneySnapshot or command.scope != self.snapshot.scope
                or not timedelta(0) <= attempted_at - self.snapshot.last_at
                or attempted_at - self.snapshot.first_at >= MAX_AGE
                or type(self.cycle) is not int or not 1 <= self.cycle < 2**31
                or type(self.price_tick) is not Decimal or not self.price_tick.is_finite() or self.price_tick <= ZERO):
            raise ValueError("original fresh live money baseline required")
        old = self.snapshot.target(command.symbol)
        if (old.quantity if old is not None else ZERO) != command.before_quantity:
            raise ValueError("live money baseline quantity mismatch")

    def record(self):
        return {"snapshot": self.snapshot.record(), "price_tick": _text(self.price_tick), "cycle": self.cycle}

    @classmethod
    def from_record(cls, value):
        baseline = cls(LiveMoneySnapshot.from_record(value["snapshot"]), _money(value["price_tick"]), value["cycle"])
        if baseline.record() != value:
            raise ValueError("invalid durable live money baseline")
        return baseline


@dataclass(frozen=True, repr=False)
class LiveAccountBill:
    native_id: str
    kind: str
    symbol: str
    amount: Decimal
    fee: Decimal
    at: datetime


def parse_live_bill_page(response, *, start, end, now, cursor):
    raw, at = parse.envelope(response)
    if (not start < end <= at <= now or end - start > timedelta(days=30) or now - at >= MAX_AGE
            or type(raw) is not dict or set(raw) != {"bills", "endId"}
            or type(raw["bills"]) is not list or len(raw["bills"]) > 100):
        raise ValueError("unconfirmed live account bill page")
    ending = order_id(raw["endId"], nullable=True)
    rows, ids = [], set()
    for item in raw["bills"]:
        if type(item) is not dict:
            raise ValueError("invalid live account bill")
        key = order_id(item.get("billId"))
        created = parse.EPOCH + timedelta(milliseconds=parse.timestamp_ms(item.get("cTime")))
        kind, symbol = item.get("businessType"), item.get("symbol")
        if (key in ids or cursor is not None and int(key) >= int(cursor)
                or not start <= created <= end or item.get("coin") != "USDT"
                or type(kind) is not str or type(symbol) is not str
                or parse.amount(item.get("feeByCoupon")) not in (None, ZERO)):
            raise ValueError("live account bill differs from its native scope")
        ids.add(key)
        rows.append(LiveAccountBill(key, kind, symbol, _money(item.get("amount"), signed=True),
                                    _money(item.get("fee"), signed=True), created))
    if ((not ids and ending is not None) or
            (ids and (ending is None or int(ending) != min(map(int, ids))))):
        raise ValueError("incomplete live account bill cursor proof")
    return tuple(rows), ending, at


@dataclass(frozen=True, repr=False)
class LiveSettlement:
    order_digest: str
    native_order_digest: str
    quantity: Decimal
    quote: Decimal
    fee: Decimal
    realized_pnl: Decimal
    margin_delta: Decimal
    remaining_quantity: Decimal
    executed_at: datetime
    cycle: int
    account_funding: tuple[tuple[str, str, Decimal], ...]
    source_sha256: str

    def record(self):
        return {**vars(self), **{key: _text(value) for key, value in vars(self).items() if type(value) is Decimal},
                "executed_at": self.executed_at.isoformat(),
                "account_funding": [[bill, contract, _text(amount)] for bill, contract, amount in self.account_funding]}

    @classmethod
    def from_record(cls, value):
        fields = dict(value)
        for key in ("quantity", "quote", "remaining_quantity"):
            fields[key] = _money(fields[key])
        for key in ("fee", "realized_pnl", "margin_delta"):
            fields[key] = _money(fields[key], signed=True)
        fields["executed_at"] = datetime.fromisoformat(fields["executed_at"])
        fields["account_funding"] = tuple((bill, contract, _money(amount, signed=True))
                                          for bill, contract, amount in fields["account_funding"])
        result = cls(**fields)
        if result.record() != value:
            raise ValueError("invalid durable live settlement")
        return result

    def check(self, command, attempted_at):
        if (self.order_digest != digest(command.record()) or not 0 < self.quantity <= command.quantity
                or type(self.cycle) is not int or not 1 <= self.cycle < 2**31
                or self.quote <= ZERO or self.fee > ZERO or self.executed_at.utcoffset() != timedelta(0)
                or self.executed_at < attempted_at.replace(microsecond=attempted_at.microsecond // 1000 * 1000)
                or (command.side == "buy" and (self.margin_delta <= ZERO or self.realized_pnl != ZERO
                    or self.remaining_quantity != command.before_quantity + self.quantity))
                or (command.side == "sell" and (self.margin_delta >= ZERO
                    or self.remaining_quantity != command.before_quantity - self.quantity))):
            raise ValueError("live settlement does not match the original order")


@dataclass(frozen=True, repr=False)
class LiveMoneyCancellation:
    order_digest: str
    native_order_digest: str
    source_sha256: str

    def check(self, command, _attempted_at):
        if self.order_digest != digest(command.record()):
            raise ValueError("live cancellation does not match the original order")


@precise
def reconcile_live_money(command, baseline, observation, execution, after, pages, *, attempted_at, now, native_stop=False):
    """Money sources must explain the order and all activity in its wallet window."""
    if (type(command) is not LiveOrderCommand or type(baseline) is not LiveMoneyBaseline
            or type(observation) is not LiveOrderObservation or observation.state not in ("filled", "canceled")
            or observation.created_at is None or observation.updated_at is None
            or type(after) is not LiveMoneySnapshot or type(pages) is not tuple
            or not 1 <= len(pages) <= MAX_BILL_PAGES):
        raise ValueError("live financial evidence missing")
    baseline.check(command, attempted_at)
    before = baseline.snapshot
    if (after.scope != command.scope or after.first_at < observation.observed_at
            or now - after.first_at >= MAX_AGE or now < after.last_at
            or (before.crossed_margin, before.locked) != (after.crossed_margin, after.locked)):
        raise ValueError("live account snapshot does not follow the original order")
    bills, hashes = live_bill_evidence(pages, before, after, now=now)
    return _settle_live_evidence(command, baseline, observation, execution, after, bills, hashes,
                                 attempted_at=attempted_at, native_stop=native_stop)


def live_bill_evidence(pages, before, after, *, now):
    if not 1 <= len(pages) <= MAX_BILL_PAGES:
        raise ValueError("live account bills are incomplete")
    cursor, bills, seen, hashes, last_at = None, [], set(), [], after.last_at
    for index, response in enumerate(pages):
        if index and cursor is None:
            raise ValueError("unexpected extra live account bill page")
        batch, cursor, at = parse_live_bill_page(response, start=before.first_at, end=after.last_at,
                                                now=now, cursor=cursor)
        if at < last_at or any(row.native_id in seen for row in batch):
            raise ValueError("live account bill pages overlap or reverse")
        last_at = at
        seen.update(row.native_id for row in batch)
        bills.extend(batch)
        hashes.append(_source_hash(response))
    if cursor is not None:
        raise ValueError("live account bills are incomplete")

    return tuple(bills), tuple(hashes)


def _settle_live_evidence(command, baseline, observation, execution, after, bills, hashes, *,
                          attempted_at, native_stop):
    before = baseline.snapshot
    command_digest = digest(command.record())
    scope = vars(command.scope)
    native_digest = digest(("bitget-live-native-order/1", scope, observation.native_id))
    if execution is None:
        if (observation.state != "canceled" or observation.quantity != ZERO or observation.fee != ZERO
                or bills or after.positions != before.positions
                or abs(after.cash - before.cash) > NATIVE_CASH_TOLERANCE
                or abs(after.isolated_margin - before.isolated_margin) > NATIVE_CASH_TOLERANCE):
            raise ValueError("unfilled cancellation has unexplained financial changes")
        return LiveMoneyCancellation(command_digest, native_digest,
            digest(("bitget-live-cancellation/1", baseline.record(), after.record(), observation.response_sha256, hashes)))
    if (type(execution) is not LiveExecutionEvidence or execution.order_digest != command_digest
            or execution.native_order_id != observation.native_id or execution.quantity != observation.quantity
            or not execution.fills):
        raise ValueError("native executions do not belong to the live order")
    native_full_close = (native_stop is True and command.side == "sell"
                         and execution.quantity == command.before_quantity)
    previous, current = {p.key: p for p in before.positions}, {p.key: p for p in after.positions}
    old, new = before.target(command.symbol), after.target(command.symbol)
    trade, funding = [], {}
    for row in bills:
        if row.kind == command.side and row.symbol == command.symbol and row.fee <= ZERO and row.at >= observation.created_at:
            trade.append(row)
        elif row.kind == "contract_settle_fee" and row.fee == ZERO and before.last_at < row.at:
            positions = [p for p in before.positions if p.symbol == row.symbol]
            if len(positions) != 1 or (positions[0].key not in current
                    and not (native_full_close and positions[0].key == (command.symbol, "long"))):
                raise ValueError("unallocated live funding overlaps an order")
            funding.setdefault(positions[0].key, []).append(row)
        else:
            raise ValueError("unexplained live account activity overlaps the order")
    if not trade:
        raise ValueError("missing native trade bills")
    fee, pnl = sum((r.fee for r in trade), ZERO), sum((r.amount for r in trade), ZERO)
    funds = {key: sum((r.amount for r in rows), ZERO) for key, rows in funding.items()}
    if (abs(fee - execution.fee) > NATIVE_CASH_TOLERANCE or abs(pnl - execution.realized_pnl) > NATIVE_CASH_TOLERANCE
            or abs(after.cash - before.cash - fee - pnl - sum(funds.values(), ZERO)) > NATIVE_CASH_TOLERANCE):
        raise ValueError("wallet, fills and live account bills disagree")
    for key in (previous.keys() | current.keys()) - {(command.symbol, "long")}:
        p = previous.get(key)
        if p is None or replace(p, funding=p.funding + funds.get(key, ZERO)) != current.get(key):
            raise ValueError("unexplained foreign position change")
    old_quantity = command.before_quantity
    quantity = execution.quantity
    remaining = old_quantity + quantity if command.side == "buy" else old_quantity - quantity
    if remaining != (new.quantity if new is not None else ZERO):
        raise ValueError("native fill and live remaining position disagree")
    margin = (new.margin if new is not None else ZERO) - (old.margin if old is not None else ZERO)
    if abs(after.isolated_margin - before.isolated_margin - margin) > NATIVE_CASH_TOLERANCE:
        raise ValueError("native isolated margin delta differs")
    old_average = old.average if old is not None else ZERO
    if command.side == "buy":
        average = (old_quantity * old_average + execution.quote) / remaining
        expected_margin = execution.quote / TWO
        expected_pnl = ZERO
    else:
        average = old_average
        expected_margin = -old.margin * quantity / old_quantity
        expected_pnl = execution.quote - quantity * old_average
    if (abs(margin - expected_margin) > NATIVE_CASH_TOLERANCE or abs(pnl - expected_pnl) > NATIVE_CASH_TOLERANCE):
        raise ValueError("native margin or price PnL lacks independent confirmation")
    if new is not None:
        if (not native_average_matches(new.average, average, remaining, baseline.price_tick)
                or abs(new.deducted_fee - (old.deducted_fee if old else ZERO) + fee) > NATIVE_CASH_TOLERANCE
                or abs(new.realized - (old.realized if old else ZERO) - pnl) > NATIVE_CASH_TOLERANCE
                or abs(new.funding - (old.funding if old else ZERO)
                       - funds.get(new.key, ZERO)) > NATIVE_CASH_TOLERANCE):
            raise ValueError("native isolated position counters disagree")
    account_funding = tuple((digest(("bitget-live-funding/1", scope, row.native_id)), row.symbol, row.amount)
                           for row in sorted((r for rows in funding.values() for r in rows),
                                            key=lambda bill: (bill.at, int(bill.native_id))))
    result = LiveSettlement(execution.order_digest, native_digest,
        quantity, execution.quote, execution.fee, execution.realized_pnl, margin, remaining,
        execution.fills[-1].executed_at, baseline.cycle, account_funding,
        digest(("bitget-live-settlement/1", baseline.record(), after.record(), execution.source_digest, hashes)))
    result.check(command, attempted_at)
    return result
