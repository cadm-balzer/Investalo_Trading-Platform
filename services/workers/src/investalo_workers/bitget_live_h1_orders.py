"""Private live H1 pilot entry, add-ons and emergency reduction."""
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_CEILING
import re
from uuid import UUID, uuid5

from investalo_bitget import parse
from investalo_bitget.futures_demo_signals import SYMBOLS, boundary
from investalo_bitget.futures_live_order import LiveMarketLimits, LiveOrderCommand, LiveOrderScope, digest
from investalo_bitget.futures_live_settlement import LiveMoneyBaseline
from investalo_bitget.futures_live_stop import LiveNativeStop
from investalo_trading.bitget_live_capital import QUANTUM
from investalo_trading.futures_capital_research import basket_stage_capitals
from investalo_trading.futures_capital_signals import capital_add_on_price_ceiling, capital_protective_stop
from investalo_trading.futures_signals import IndicatorParameters
from investalo_trading.indicators import advance
from investalo_trading.models import IndicatorState, precise

from .bitget_live_admission import NATIVE_ENTRY_PRICE_FACTOR, live_basket_principal, live_first_stage_size, live_stage_size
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

    @classmethod
    def parse(cls, value, scope):
        if type(value) is not dict or set(value) != {
            "purpose", "approval_id", "start_id", "symbol", "max_planned_notional", "expires_at",
        } or value["purpose"] != "bitget-cbt-first-order/1":
            raise ValueError("invalid first live order receipt")
        amount, expires = value["max_planned_notional"], value["expires_at"]
        if (type(amount) is not str or not re.fullmatch(r"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,8})?", amount)
                or Decimal(amount) < 5 or type(expires) is not int or not 1 <= expires <= 253402300799):
            raise ValueError("invalid first live order terms")
        identifier, start = UUID(value["approval_id"]), UUID(value["start_id"])
        if str(identifier) != value["approval_id"] or str(start) != value["start_id"] or identifier != start:
            raise ValueError("first live order approval is not bound to the start receipt")
        return cls(scope, identifier, start, value["symbol"], Decimal(amount),
                   datetime.fromtimestamp(expires, timezone.utc))


class LiveH1FirstOrder:
    def __init__(self, *, observer, reconciliation, read_start, read_first_approval, lease, send, send_stop=None):
        if type(observer) is not LiveH1Observer or type(reconciliation) is not LiveH1Reconciliation:
            raise ValueError("native H1 source and authenticated live journal required")
        self.observer = observer
        self.reconciliation = reconciliation
        self.outbox = reconciliation.outbox
        self.read_start = read_start
        self.read_first_approval = read_first_approval
        self.lease = lease
        self.send = send
        self.send_stop = send_stop
        self.clock = observer.clock

    @precise
    def once(self):
        """A committed attempt ends first-order dispatch, including after a process restart."""
        self.reconciliation.restore_activity()
        if self.outbox.pending is not None:
            return "order_reconciliation"
        if self.outbox.native_stop is not None:
            return self._sync_native_stop(self.outbox.native_stop)
        if self.outbox.has_attempts:
            return self._manage_first_basket()

        now = self.clock()
        hour = boundary(now)
        setup = self.observer.read_setup()
        if setup.account_status == "paused":
            return "account_paused"
        start = self.read_start(setup)
        first = self.read_first_approval()
        scope = self.outbox.scope
        if type(first) is not LiveFirstOrderApproval or not first.valid_for(start, scope, now):
            return "waiting_for_first_order_approval"
        if now - hour >= SIGNAL_TTL:
            return "waiting_h1_close"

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
                                                 basket_limit=start.basket_limit,
                                                 allow_blank_grant=client.allow_blank_grant)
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
        command = LiveOrderCommand(scope, str(uuid5(first.approval_id, "bitget-cbt-first-order/1")), first.symbol, "buy",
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

    def _manage_first_basket(self):
        rows = self.outbox.settlements
        if not rows or not rows[-1][1].remaining_quantity:
            return "first_order_observed"
        opening, first_fill = rows[0]
        _, last = rows[-1]
        prior_attempt = self.outbox.last_attempt
        if (opening.side != "buy" or opening.before_quantity or first_fill.cycle != 1
                or prior_attempt is None or prior_attempt.symbol != opening.symbol
                or any(command.symbol != opening.symbol or fill.cycle != 1 for command, fill in rows)):
            raise ValueError("first live basket ownership is unconfirmed")

        setup = self.observer.read_setup()
        now = self.clock()
        hour = boundary(now)
        start = None
        window = None
        if (prior_attempt.side != "sell" and len(rows) < 5 and setup.account_status != "paused"
                and now - hour < SIGNAL_TTL and not self.outbox.add_ons_locked(opening.symbol, 1)):
            start = self.read_start(setup)
            if start is not None and opening.symbol in start.symbols:
                window = self.observer.warmup.collect(start.symbols, hour)

        market = self.observer.market.read()
        last_price = next(mark.price for mark in market.trade if mark.symbol == opening.symbol)
        client, binding = self.observer.account_client(setup)
        scope = self.outbox.scope
        cohort, money = client.capture_entry(binding.owner, binding, scope, contract=opening.symbol)
        now = self.clock()
        admission = self.outbox.assess_admission(cohort, binding=binding, now=now, capital=None, basket_limit=3,
                                                 allow_blank_grant=client.allow_blank_grant)
        native = money.target(opening.symbol)
        if admission.blockers or native is None or native.margin != sum(fill.margin_delta for _, fill in rows):
            return "exit_account_blocked"
        if prior_attempt.side != "sell" and last_price > first_fill.quote / first_fill.quantity * Decimal(".45"):
            state = self._add_on(rows, setup, start, hour, window, market, last_price, cohort, native, money, binding)
            if state == "basket_add_ons_locked" and self.send_stop is not None:
                return self._protect_native(None)
            return state
        return self._dispatch_exit(rows, setup, market, last_price, cohort, money, binding)

    def _dispatch_exit(self, rows, setup, market, last_price, cohort, money, binding):
        opening, first_fill = rows[0]
        _, last = rows[-1]
        prior_attempt = self.outbox.last_attempt
        scope = self.outbox.scope
        now = self.clock()
        row, = (row for row in market.contracts if row["symbol"] == opening.symbol)
        limits = LiveMarketLimits.from_contract(row, opening.symbol)
        tick = self._price_tick(row)
        if market.earliest_at is None or market.earliest_at > market.observed_at:
            return "exit_evidence_expired"
        expires = min(market.earliest_at + QUOTE_TTL, money.first_at + QUOTE_TTL, cohort.expires_at)
        if not market.observed_at <= now < expires:
            return "exit_evidence_expired"

        command = LiveOrderCommand(scope, str(uuid5(UUID(prior_attempt.command_id), last.native_order_digest)), opening.symbol,
            "sell", last.remaining_quantity, last.remaining_quantity, limits, last_price, opening.frozen_capital,
            opening.capital_revision, setup.credential_revision,
            digest(("bitget-live-emergency-exit/1", first_fill.native_order_digest, last.native_order_digest,
                    market.source_digest, cohort.response_hashes, money.source_sha256)), expires)
        lease = self.lease(setup, scope, expires)

        def authorize(candidate):
            current = self.observer.read_setup()
            if (candidate != command or self.reconciliation._key(current) != self.reconciliation._key(setup)
                    or self.outbox.settlements != rows or self.clock() >= expires):
                raise ValueError("live H1 exit ownership changed before dispatch")
            cohort.check(binding, self.clock())
            return digest(("bitget-live-protective-reduction/1", command.record()))

        self.outbox.dispatch(command, authorize=authorize, lease=lease, money_baseline=LiveMoneyBaseline(money, tick, 1),
                             transport=lambda packet: self.send(command, packet), clock=self.clock)
        return "order_reconciliation"

    def _sync_native_stop(self, stop):
        setup = self.observer.read_setup()
        client, binding = self.observer.account_client(setup)

        def guard():
            if (self.reconciliation._key(self.observer.read_setup()) != self.reconciliation._key(setup)
                    or self.outbox.native_stop != stop):
                raise ValueError("live protection scope changed")

        pending = client.read_stop_plans(binding.owner, binding, stop, history=False)
        guard()
        if pending:
            (plan,) = pending
            plan_id, trigger = stop.match(plan)
            if trigger != stop.trigger:
                return "native_stop_pending"
            if not stop.confirmed:
                stop = replace(stop, plan_id=plan_id, confirmed=True, previous=None)
                self.outbox.record_native_stop(stop)
            return self._protect_native(stop)

        history = client.read_stop_plans(binding.owner, binding, stop, history=True)
        guard()
        matching = [row for row in history if row.get("clientOid") == stop.client_oid]
        if len(matching) != 1 or matching[0].get("planStatus") != "executed":
            return "native_stop_pending"
        result = self.outbox.settle_native_stop(client=client, owner=binding.owner, binding=binding,
                                              history=matching[0], before_commit=guard)
        return "native_stop_closed" if result is not None else "native_stop_pending"

    @precise
    def _protect_native(self, previous):
        if self.send_stop is None:
            return "native_stop_pending"
        rows = self.outbox.settlements
        opening, _ = rows[0]
        _, latest = rows[-1]
        symbol = opening.symbol
        if any(command.side != "buy" for command, _ in rows) or not latest.remaining_quantity:
            raise ValueError("full live basket protection requires the existing owned long")
        now = self.clock()
        window = self.observer.warmup.collect(SYMBOLS, boundary(now))
        indicator = IndicatorState()
        for frame in window.frames:
            indicator = advance(indicator, frame.trade[window.symbols.index(symbol)], IndicatorParameters())
        market = self.observer.market.read()
        trade_price = next(mark.price for mark in market.trade if mark.symbol == symbol)
        setup = self.observer.read_setup()
        client, binding = self.observer.account_client(setup)
        scope = self.outbox.scope
        cohort, money = client.capture_entry(binding.owner, binding, scope, contract=symbol)
        now = self.clock()
        plan_id = previous.plan_id if previous is not None else None
        admission = self.outbox.assess_admission(cohort, binding=binding, now=now, capital=None, basket_limit=3,
            allow_blank_grant=client.allow_blank_grant, native_stop_id=plan_id)
        target = money.target(symbol)
        if (admission.blockers or target is None or target.margin != sum(result.margin_delta for _, result in rows)):
            return "native_stop_account_blocked"
        if plan_id is not None and not any(
                item.symbol == symbol and item.family == "profit_loss" and item.native_id == plan_id
                for item in cohort.pending):
            return "native_stop_pending"
        if market.earliest_at is None or market.earliest_at > market.observed_at:
            return "native_stop_evidence_expired"
        expires = min(market.earliest_at + QUOTE_TTL, money.first_at + QUOTE_TTL, cohort.expires_at)
        if not market.observed_at <= now < expires:
            return "native_stop_evidence_expired"

        row, = (row for row in market.contracts if row["symbol"] == symbol)
        fee = parse.amount(row.get("takerFeeRate"))
        if fee is None or not 0 < fee < 1:
            raise ValueError("live protective exit fee unconfirmed")
        tick = self._price_tick(row)
        quantity = latest.remaining_quantity
        breakeven_quote = sum(result.quote - result.fee for _, result in rows) - target.funding
        old_trigger = previous.trigger if previous else None
        trigger = capital_protective_stop(quantity, breakeven_quote, fee, NATIVE_ENTRY_PRICE_FACTOR - 1,
                                         old_trigger, indicator, trade_price)
        trigger = (trigger / tick).to_integral_value(rounding=ROUND_CEILING) * tick
        if old_trigger is not None and (trigger <= old_trigger or trigger >= trade_price):
            # Confirmed native plan stays authoritative. A refreshed observed
            # before-image keeps the eventual wallet/bills proof bounded.
            same_money = (previous.baseline.snapshot.cash == money.cash
                          and previous.baseline.snapshot.positions == money.positions)
            if same_money and now - previous.at < timedelta(hours=1):
                return "native_stop_active"
            trigger = old_trigger
            refresh = True
        elif trigger >= trade_price:
            return self._dispatch_exit(rows, setup, market, trade_price, cohort, money, binding)
        else:
            refresh = False

        limits = LiveMarketLimits.from_contract(row, symbol)
        command = LiveOrderCommand(scope, str(uuid5(UUID(opening.command_id), money.source_sha256)), symbol,
            "sell", quantity, quantity, limits, trigger, opening.frozen_capital, opening.capital_revision,
            setup.credential_revision,
            digest(("bitget-live-trailing/1", market.source_digest, window.source_digest,
                    cohort.response_hashes, latest.native_order_digest)), expires)
        baseline = LiveMoneyBaseline(money, tick, latest.cycle)
        stop = LiveNativeStop(command, baseline, money.last_at, trigger, None if refresh else old_trigger, plan_id, refresh)
        lease = None if refresh else self.lease(setup, scope, expires)

        def guard(expected):
            if (self.reconciliation._key(self.observer.read_setup()) != self.reconciliation._key(setup)
                    or self.outbox.settlements != rows or self.outbox.native_stop != expected
                    or self.clock() >= expires):
                raise ValueError("live stop scope changed")
            cohort.check(binding, self.clock())

        guard(previous)
        self.outbox.record_native_stop(stop)
        if refresh:
            return "native_stop_active"
        guard(stop)
        self.send_stop(lease, stop, self.clock())
        return "native_stop_pending"

    def _add_on(self, rows, setup, start, hour, window, market, last_price, cohort, native, money, binding):
        opening, _ = rows[0]
        _, last = rows[-1]
        symbol = opening.symbol
        average = sum(fill.quote for _, fill in rows) / last.remaining_quantity
        activation = average * Decimal("1.05")
        if self.outbox.add_ons_locked(symbol, 1):
            return "basket_add_ons_locked"
        if market.earliest_at is None or not market.earliest_at <= market.observed_at <= self.clock() < market.earliest_at + QUOTE_TTL:
            return "entry_evidence_expired"
        if last_price >= activation:
            self.outbox.lock_add_ons(symbol, 1, market.source_digest)
            return "basket_add_ons_locked"
        if window is None or start is None or window.symbols != start.symbols or window.end != hour:
            return "first_basket_open"
        bars = tuple(frame.trade[window.symbols.index(symbol)] for frame in window.frames)
        if (not bars or bars[-1].close_time != hour or bars[0].open_time > last.executed_at
                or not hour <= window.fetched_at <= self.clock() < hour + SIGNAL_TTL):
            return "add_on_history_unconfirmed"
        if any(bar.close_time > last.executed_at and bar.high >= activation for bar in bars):
            self.outbox.lock_add_ons(symbol, 1, window.source_digest)
            return "basket_add_ons_locked"
        if len(rows) >= 5 or not self._rearmed(bars, last.executed_at):
            return "first_basket_open"

        row, = (row for row in market.contracts if row["symbol"] == symbol)
        limits = LiveMarketLimits.from_contract(row, symbol)
        ask = dict(market.asks)[symbol]
        price = ask * NATIVE_ENTRY_PRICE_FACTOR
        if price > capital_add_on_price_ceiling(last.quote / last.quantity):
            return "add_on_price_above_limit"
        stage = len(rows) + 1
        quantity, reason = live_stage_size(opening.frozen_capital, ask, limits, stage=stage)
        if reason:
            return reason
        if not self._funds_cover_add_on(rows, opening.frozen_capital, stage, quantity * price, row, native, cohort.wallet):
            return "add_on_margin_unavailable"
        scope = self.outbox.scope
        command_id = str(uuid5(UUID(opening.command_id), f"add-on/{stage}/{hour.isoformat()}"))
        if self.outbox.last_attempt.command_id == command_id:
            return "waiting_next_h1_close"
        expires_at = min(hour + SIGNAL_TTL, market.earliest_at + QUOTE_TTL,
                         money.first_at + QUOTE_TTL, cohort.expires_at)
        if self.clock() >= expires_at:
            return "entry_evidence_expired"
        command = LiveOrderCommand(scope, command_id, symbol, "buy", quantity, last.remaining_quantity,
            limits, price, opening.frozen_capital, opening.capital_revision, setup.credential_revision,
            digest(("bitget-live-h1-add-on/1", stage, last.native_order_digest, window.source_digest,
                    market.source_digest, cohort.response_hashes, money.source_sha256)), expires_at)
        lease = self.lease(setup, scope, expires_at)

        def authorize(candidate):
            current = self.observer.read_setup()
            if (candidate != command or current != setup or self.read_start(current) != start
                    or self.outbox.settlements != rows or self.outbox.add_ons_locked(symbol, 1)
                    or self.clock() >= expires_at):
                raise ValueError("live add-on terms changed before dispatch")
            cohort.check(binding, self.clock())
            return digest(("bitget-live-cbt-add-on/1", str(start.receipt_id), command.record()))

        baseline = LiveMoneyBaseline(money, self._price_tick(row), 1)
        self.outbox.dispatch(command, authorize=authorize, lease=lease, money_baseline=baseline,
                             transport=lambda packet: self.send(command, packet), clock=self.clock)
        return "order_reconciliation"

    @staticmethod
    def _rearmed(bars, last_fill_at):
        indicator = IndicatorState()
        parameters = IndicatorParameters()
        rearmed = False
        for bar in bars:
            indicator = advance(indicator, bar, parameters)
            if bar.close_time > last_fill_at and indicator.rsi is not None and indicator.rsi > 30:
                rearmed = True
        return rearmed and indicator.rsi is not None and indicator.rsi < 30

    @staticmethod
    def _funds_cover_add_on(rows, frozen, stage, notional, row, native, wallet):
        rate = parse.amount(row.get("takerFeeRate"))
        if rate is None or not Decimal(0) < rate < Decimal(1):
            return False
        principal = live_basket_principal(frozen)
        reserved_cost = frozen - principal
        spent_cost = sum(-fill.fee for _, fill in rows) + max(Decimal(0), -native.funding)
        new_margin = notional / 2
        remaining_margin = new_margin + sum(basket_stage_capitals(principal, QUANTUM)[stage:])
        return (native.margin + remaining_margin <= principal and spent_cost + notional * rate <= reserved_cost
                and remaining_margin + reserved_cost - spent_cost <= min(wallet.available, wallet.isolated_max_available))

    @staticmethod
    def _price_tick(row):
        places = row.get("pricePlace")
        if type(places) is not str or not places.isdigit() or not 0 <= int(places) <= 12:
            raise ValueError("native live price precision required")
        step = row.get("priceEndStep")
        if type(step) is not str or not step.isdigit() or not 0 < int(step) < 10**9:
            raise ValueError("native live price grid required")
        return Decimal(int(step)).scaleb(-int(places))
