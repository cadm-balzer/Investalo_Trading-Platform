"""Actual broker-triggered full exits; never a simulated host order/attempt."""
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from decimal import Decimal

from .capital_digest import CapitalCanonical, digest
from .futures_broker_entries import BrokerExitRequest, BrokerExitOrder, BrokerExitObservation, observe_broker_exit
from .futures_broker_funding import BrokerFundingBill, TOLERANCE, milliseconds
from .futures_broker_margin import BrokerMarginBaseline, native_average_matches
from .futures_broker_settlement import BrokerOrderFundingSettlement, record_order_funding
from .futures_ledger import timestamp, number
from .futures_replay_journal import _sha
from .models import precise
from .futures_broker_plan import CapitalBrokerPlan

D = Decimal


@dataclass(frozen=True)
class BrokerStopFill(CapitalCanonical):
    symbol: str
    cycle: int
    stop_digest: str
    native_order_digest: str
    trigger_price: Decimal
    quantity: Decimal
    average_price: Decimal
    signed_fee: Decimal
    baseline: BrokerMarginBaseline
    snapshot: BrokerMarginBaseline
    bills: tuple[BrokerFundingBill, ...]
    native_updated_ms: int
    order_observed_at: datetime
    observed_at: datetime
    evidence_digest: str

    def __post_init__(self):
        for v in (self.stop_digest, self.native_order_digest, self.evidence_digest):
            _sha(v)
        for v in (self.trigger_price, self.quantity, self.average_price):
            number(v, positive=True)
        number(self.signed_fee); timestamp(self.observed_at);timestamp(self.order_observed_at)
        if (type(self.cycle) is not int or self.cycle < 1
                or type(self.baseline) is not BrokerMarginBaseline
                or type(self.snapshot) is not BrokerMarginBaseline
                or self.baseline.intent_digest != self.snapshot.intent_digest
                or self.baseline.order_digest != self.snapshot.order_digest
                or not self.baseline.observed_ms <= self.native_updated_ms <= self.snapshot.start_ms
                or not self.native_updated_ms<=milliseconds(self.order_observed_at)<=self.snapshot.start_ms
                or not timedelta(0)<=self.observed_at-self.order_observed_at<=timedelta(seconds=5)
                or not 0 <= milliseconds(self.observed_at)-self.snapshot.start_ms <= 5000
                or type(self.bills) is not tuple or any(type(b) is not BrokerFundingBill for b in self.bills)):
            raise ValueError("complete actual native stop execution required")


@precise
def check_stop_baseline(baseline, ledger):
    """Compare actual snapshot with the whole current owned economic book."""
    owned = {b.symbol: b for b in ledger.baskets if b.quantity}
    native = {p.symbol: p for p in baseline.positions}
    if set(native) != set(owned) or abs(baseline.collateral_without_upl-ledger.unposted_cash
            -sum((b.isolated_balance for b in owned.values()), D(0))) > TOLERANCE:
        raise ValueError("native stop before-image differs from owned book")
    for symbol, b in owned.items():
        p = native[symbol]
        tick = ledger.plan.grid_rules[ledger.plan.symbols.index(symbol)].price_tick
        if (p.quantity != b.quantity or not native_average_matches(
                p.average_entry,b.average_entry,b.quantity,tick)
                or abs(p.allocated_margin-b.isolated_balance) > TOLERANCE
                or abs(p.funding_total-b.funding_net) > TOLERANCE
                or abs(p.deducted_fees-b.entry_fees-b.exit_fees) > TOLERANCE
                or abs(p.realized_pnl-b.realized_price_pnl) > TOLERANCE):
            raise ValueError("native stop original quantities/costs differ")


@precise
def record_stop_fill(book, fill, expected_revision, at):
    """One financial commit, after actual native plan/child/bills verification."""
    if (type(book.signal.profile.plan) is not CapitalBrokerPlan
            or type(fill) is not BrokerStopFill or book.revision != expected_revision or book.pending is not None
            or not fill.observed_at <= timestamp(at) or at-fill.observed_at > timedelta(seconds=5)):
        raise ValueError("fresh native stop and no unresolved host order required")
    signal = book.signal
    i = signal.profile.plan.symbols.index(fill.symbol)
    b, s = signal.economic.ledger.baskets[i], signal.signals[i]
    command_id = "native-stop-"+fill.native_order_digest
    if (not s.protected or s.stop is None or fill.trigger_price < 0 or not b.quantity
            or (b.cycle, b.quantity) != (fill.cycle, fill.quantity)
            or command_id in book.commands):
        raise ValueError("original protected cycle/full native exit required")
    check_stop_baseline(fill.baseline, signal.economic.ledger)
    request = BrokerExitRequest(signal.profile.plan.tenant_id, signal.profile.plan.account_id,
        signal.profile.plan.plan_digest, fill.symbol, b.quantity, fill.trigger_price)
    # This is a read-only settlement scope, not a prepared/sent host order.
    order = BrokerExitOrder(command_id, request, signal.profile.profile_digest, b.cycle,
        b.quantity, b.average_entry, b.isolated_balance, ("protective_stop_crossed",), fill.order_observed_at)
    candidate = replace(book, pending=order, observation=None, as_of=at,
        commands=book.commands.append(command_id))
    obs = BrokerExitObservation(order.order_digest, "filled", fill.quantity, fill.average_price, fill.signed_fee,
        b.isolated_balance, fill.quantity*(fill.average_price-b.average_entry), True, fill.order_observed_at,
        fill.evidence_digest, fill.native_order_digest, fill.native_updated_ms, fill.snapshot.observed_ms)
    if fill.bills:
        # Only scope IDs change for the existing pure reducer. Original native
        # snapshot values and their original source bindings remain in `fill`.
        before = replace(fill.baseline, order_digest=order.order_digest)
        after = replace(fill.snapshot, order_digest=order.order_digest)
        settlement = BrokerOrderFundingSettlement(candidate.state_digest, before, after,
            None, obs, fill.bills, fill.observed_at, fill.evidence_digest)
        result = record_order_funding(candidate, settlement, candidate.revision, at)
    else:
        result = observe_broker_exit(candidate, obs, candidate.revision, at)
    check_stop_baseline(fill.snapshot, result.signal.economic.ledger)
    return result
