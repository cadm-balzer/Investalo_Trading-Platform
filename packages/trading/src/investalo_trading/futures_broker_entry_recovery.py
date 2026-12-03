"""Atomic exact-quote recovery of an unresolved native entry; no resend."""
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal, localcontext

from .capital_digest import CapitalCanonical
from .futures_broker_entries import (
    BrokerEntryOrder, BrokerEntryObservation, _check, _check_cumulative,
    observe_broker_entry, observe_broker_prices,
)
from .futures_broker_funding import (
    BrokerFundingBill, BrokerFundingBatch, record_broker_funding, milliseconds, TOLERANCE,
)
from .futures_broker_margin import BrokerMarginBaseline
from .futures_broker_plan import CapitalBrokerPlan
from .futures_broker_stop import check_stop_baseline
from .futures_ledger import LedgerMark, number, timestamp
from .futures_replay_journal import _sha
from .models import precise

D = Decimal


def native_entry_average(quote, quantity):
    """Finite native Decimal bounds; rounding remains far below a money quantum."""
    with localcontext() as ctx:
        ctx.prec = 30
        average = quote/quantity
    if average.as_tuple().exponent < -30:
        with localcontext() as ctx:
            ctx.prec = 48
            average = average.quantize(D("1e-30"))
    return average


@dataclass(frozen=True)
class BrokerEntryMarket(CapitalCanonical):
    trade: tuple[LedgerMark, ...]
    marks: tuple[LedgerMark, ...]
    observed_at: datetime
    source_digest: str

    def __post_init__(self):
        timestamp(self.observed_at); _sha(self.source_digest)
        if any(type(rows) is not tuple or not rows or any(type(r) is not LedgerMark for r in rows)
               for rows in (self.trade,self.marks)):
            raise ValueError("complete native entry valuation required")


@dataclass(frozen=True)
class BrokerEntryRecovery(CapitalCanonical):
    book_digest: str
    baseline: BrokerMarginBaseline
    snapshot: BrokerMarginBaseline
    observation: BrokerEntryObservation
    quote_volume: Decimal
    reported_average: Decimal
    bills: tuple[BrokerFundingBill, ...]
    observed_at: datetime
    evidence_digest: str
    market: BrokerEntryMarket | None = None

    def __post_init__(self):
        _sha(self.book_digest); _sha(self.evidence_digest)
        number(self.quote_volume, positive=True); number(self.reported_average, positive=True)
        timestamp(self.observed_at)
        if (type(self.baseline) is not BrokerMarginBaseline or type(self.snapshot) is not BrokerMarginBaseline
                or type(self.observation) is not BrokerEntryObservation
                or self.observation.order_digest != self.baseline.order_digest
                or (self.baseline.order_digest, self.baseline.intent_digest) !=
                   (self.snapshot.order_digest, self.snapshot.intent_digest)
                or self.observation.native_updated_ms is None
                or not self.baseline.observed_ms <= self.observation.native_updated_ms <= self.snapshot.start_ms
                or self.observation.funding_through_ms != self.snapshot.observed_ms
                or not 0 <= milliseconds(self.observed_at)-self.snapshot.start_ms <= 5000
                or self.market is not None and type(self.market) is not BrokerEntryMarket
                or type(self.bills) is not tuple or len(self.bills)>800
                or any(type(b) is not BrokerFundingBill for b in self.bills)):
            raise ValueError("complete native exact-quote entry receipt required")


@precise
def recover_broker_entry(book, recovery, expected_revision, at):
    at = _check(book, expected_revision, at)
    order, obs = book.pending, recovery.observation
    if (type(recovery) is not BrokerEntryRecovery or recovery.book_digest != book.state_digest
            or type(book.signal.profile.plan) is not CapitalBrokerPlan
            or type(order) is not BrokerEntryOrder or obs.order_digest != order.order_digest
            or obs.state != "filled" or obs.quantity != order.request.quantity or not obs.reconcilable
            or obs.native_order_digest is None or obs.signed_fee > 0
            or not order.prepared_at <= obs.observed_at <= recovery.observed_at <= at
            or at-obs.observed_at > timedelta(seconds=5)
            or at-recovery.observed_at > timedelta(seconds=5)):
        raise ValueError("original unresolved full entry and fresh native receipt required")
    previous = book.observation
    if previous is not None:
        if previous.reconcilable or (
                previous.state, previous.quantity, previous.native_order_digest,
                previous.native_updated_ms, previous.signed_fee) != (
                obs.state, obs.quantity, obs.native_order_digest, obs.native_updated_ms, obs.signed_fee):
            raise ValueError("only unchanged unresolved native execution can be refined")
        _check_cumulative(order.request.quantity, previous,
                          replace(obs, average_price=previous.average_price))
        if previous.average_price != recovery.reported_average:
            raise ValueError("original rounded native average must be retained")
    plan = book.signal.profile.plan
    tick = plan.grid_rules[plan.symbols.index(order.request.symbol)].price_tick
    unit = min(D(1).scaleb(recovery.reported_average.as_tuple().exponent), tick)
    if (obs.average_price != native_entry_average(recovery.quote_volume,obs.quantity)
            or abs(obs.average_price-recovery.reported_average)>unit):
        raise ValueError("native quote volume must corroborate rounded order price")
    ledger = book.signal.economic.ledger
    check_stop_baseline(recovery.baseline, ledger)
    before = {p.symbol:p for p in recovery.baseline.positions}
    after = {p.symbol:p for p in recovery.snapshot.positions}
    target = order.request.symbol
    old = before.get(target)
    new = after.get(target)
    target_bills = tuple(b for b in recovery.bills if b.symbol==target)
    # Fixed2x/no-auto-margin, complete bills, and native quote corroboration:
    # only fully isolated funding debits AFTER the full order are recoverable.
    # Other allocations, credits or pre-fill target funding remain unknown.
    if any(b.amount>0 or milliseconds(b.settled_at)<=obs.native_updated_ms
           or b.quantity!=(order.before_quantity+obs.quantity) or b.cycle!=order.cycle
           for b in target_bills):
        raise ValueError("target funding requires post-fill isolated debit proof")
    funding = sum((b.amount for b in target_bills), D(0))
    principal = new.allocated_margin-(old.allocated_margin if old else D(0))-funding if new else D(-1)
    if (new is None or principal<=0 or abs(principal-obs.posted_margin)>TOLERANCE
            or abs(principal-recovery.quote_volume/D(2))>TOLERANCE):
        raise ValueError("native allocated delta and isolated funding must corroborate stage principal")
    # The old rounded observation remains in the original journal prefix.
    # Refine it only within this independently checked atomic recovery event.
    candidate = book
    market = recovery.market
    if market is not None:
        if not book.as_of <= market.observed_at <= obs.observed_at or (
                obs.observed_at-market.observed_at)>timedelta(seconds=5):
            raise ValueError("fresh original native recovery valuation required")
        candidate = observe_broker_prices(book,market.trade,market.marks,
            "recovery-quote-"+market.source_digest,book.revision,market.observed_at)
    if any(not timedelta(0)<=obs.observed_at-b.marked_at<=timedelta(seconds=30)
           for b in candidate.signal.economic.ledger.baskets):
        raise ValueError("fresh genuine marks required before delayed entry recognition")
    candidate = replace(candidate, observation=None)
    # Actual distinct source clocks preserve entry-before-post-fill-funding
    # ordering inside this single atomic commit, without invented timestamps.
    result = observe_broker_entry(candidate, obs, candidate.revision, obs.observed_at)
    snapshot = replace(recovery.snapshot, order_digest=result.state_digest)
    batch = BrokerFundingBatch(result.state_digest, recovery.baseline.observed_ms,
        snapshot.observed_ms, recovery.observed_at, snapshot, recovery.bills, recovery.evidence_digest)
    return record_broker_funding(result, batch, result.revision, at)
