"""Prepare and execute the separately approved first H1 Market entry."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID, uuid5

from investalo_bitget.futures_demo_signals import SYMBOLS, boundary
from investalo_bitget.futures_live_order import LiveMarketLimits, LiveOrderCommand, LiveOrderScope, digest
from investalo_bitget.futures_live_settlement import LiveMoneyBaseline
from investalo_trading.models import precise

from .bitget_live_admission import NATIVE_ENTRY_PRICE_FACTOR, live_first_stage_size
from .bitget_live_h1 import SIGNAL_TTL, LiveH1Observer
from .bitget_live_h1_reconciliation import LiveH1Reconciliation
from .bitget_live_start import LiveStartReceipt

QUOTE_TTL = timedelta(seconds=5)


@dataclass(frozen=True, repr=False)
class LiveFirstOrderApproval:
    """Verified by the first-order consent provider, independently of the start setting."""
    scope: LiveOrderScope
    approval_id: UUID
    start_id: UUID
    symbol: str
    max_planned_notional: Decimal
    expires_at: datetime

    def __post_init__(self):
        if (type(self.scope) is not LiveOrderScope or type(self.approval_id) is not UUID
                or type(self.start_id) is not UUID or self.symbol not in SYMBOLS
                or type(self.max_planned_notional) is not Decimal or not self.max_planned_notional.is_finite()
                or not Decimal(0) < self.max_planned_notional < Decimal("1e12")
                or type(self.expires_at) is not datetime or self.expires_at.tzinfo != timezone.utc):
            raise ValueError("exact first live order approval required")

    def valid_for(self, start, scope, at):
        return (type(start) is LiveStartReceipt and self.scope == scope and self.start_id == start.receipt_id
                and str(start.account_id) == scope.account_id and str(start.connection_id) == scope.trading_connection_id
                and self.symbol in start.symbols and at < self.expires_at)


class LiveH1FirstOrder:
    def __init__(self, *, observer, reconciliation, read_start, read_first_approval, lease, send):
        if type(observer) is not LiveH1Observer or type(reconciliation) is not LiveH1Reconciliation:
            raise ValueError("native H1 source and authenticated live journal required")
        self.observer = observer
        self.reconciliation = reconciliation
        self.outbox = reconciliation.outbox
        self.read_start = read_start
        self.read_first_approval = read_first_approval
        self.lease = lease
        self.send = send
        self.clock = observer.clock

    @precise
    def once(self):
        """A committed attempt ends first-order dispatch, including after a process restart."""
        self.reconciliation.restore_activity()
        if self.outbox.has_attempts:
            return "order_reconciliation" if self.outbox.pending is not None else "first_order_observed"

        now = self.clock()
        hour = boundary(now)
        if now - hour >= SIGNAL_TTL:
            return "waiting_h1_close"
        setup = self.observer.read_setup()
        if setup.account_status == "paused":
            return "account_paused"
        start = self.read_start(setup)
        first = self.read_first_approval()
        scope = self.outbox.scope
        if type(first) is not LiveFirstOrderApproval or not first.valid_for(start, scope, now):
            return "waiting_for_first_order_approval"

        window = self.observer.warmup.collect(start.symbols, hour)
        if (window.end != hour or window.frames[-1].close_time != hour or window.symbols != start.symbols
                or first.symbol not in self.observer._initial_signals(window)):
            return "waiting_h1_signal"
        if not hour <= window.fetched_at <= self.clock() < hour + SIGNAL_TTL:
            return "waiting_h1_close"

        # Fetch market data first. The admission and financial baseline then use
        # one private cohort and share its unextended expiry through the POST.
        market = self.observer.market.read()
        row, = (row for row in market.contracts if row["symbol"] == first.symbol)
        limits = LiveMarketLimits.from_contract(row, first.symbol)
        price = dict(market.asks)[first.symbol]
        tick = self._price_tick(row)
        client, binding = self.observer.account_client(setup)
        cohort, money = client.capture_entry(binding.owner, binding, scope, contract=first.symbol)
        now = self.clock()
        admission = self.outbox.assess_admission(cohort, binding=binding, now=now, capital=start.capital,
                                                 basket_limit=start.basket_limit)
        capital = admission.new_basket_capital
        if admission.blockers or capital is None or not capital:
            return "account_blocked"
        quantity, reason = live_first_stage_size(capital, price, limits)
        planning_price = price * NATIVE_ENTRY_PRICE_FACTOR
        if reason or quantity * planning_price > first.max_planned_notional:
            return reason or "first_order_above_approved_notional"
        if market.earliest_at is None or market.earliest_at > market.observed_at:
            return "entry_evidence_expired"
        expires_at = min(hour + SIGNAL_TTL, market.earliest_at + QUOTE_TTL, money.first_at + QUOTE_TTL,
                         admission.expires_at, first.expires_at)
        if not market.observed_at <= now < expires_at:
            return "entry_evidence_expired"
        command = LiveOrderCommand(scope, str(uuid5(first.approval_id, hour.isoformat())), first.symbol, "buy",
            quantity, Decimal(0), limits, planning_price, capital, start.capital_revision,
            start.credential_revision,
            digest(("bitget-live-h1-entry/1", window.source_digest, market.source_digest,
                    cohort.response_hashes, money.source_sha256)), expires_at)
        baseline = LiveMoneyBaseline(money, tick, 1)
        lease = self.lease(setup, scope, expires_at)

        def authorize(candidate):
            current = self.observer.read_setup()
            at = self.clock()
            if (candidate != command or current != setup or self.read_start(current) != start
                    or self.read_first_approval() != first or at >= expires_at):
                raise ValueError("live H1 approval changed before dispatch")
            cohort.check(binding, self.clock())
            return digest(("bitget-live-first-entry/1", str(first.approval_id), str(start.receipt_id),
                           command.record()))

        self.outbox.dispatch(command, authorize=authorize, lease=lease, money_baseline=baseline,
                             transport=lambda packet: self.send(command, packet), clock=self.clock, first_only=True)
        return "order_reconciliation"

    @staticmethod
    def _price_tick(row):
        places = row.get("pricePlace")
        if type(places) is not str or not places.isdigit() or not 0 <= int(places) <= 12:
            raise ValueError("native live price precision required")
        step = row.get("priceEndStep")
        if type(step) is not str or not step.isdigit() or not 0 < int(step) < 10**9:
            raise ValueError("native live price grid required")
        return Decimal(int(step)).scaleb(-int(places))
