"""Q41–Q43 capital-only research. No RSI authority, broker or durable executor."""
from dataclasses import dataclass, field, replace
from functools import cached_property
from datetime import datetime, timedelta
from decimal import Decimal

from .allocation import identifier, revision
from .futures_economics import LongPosition
from .futures_ledger import (
    ClosedBasket, DailyBasis, EntryFill, ExitFill, FundingSettlement, BrokerFundingPayment,
    BrokerFundingCloseFill, FuturesLedgerState,
    LedgerCommand, LedgerMark, LiquidationSettlement, MarginPosting, MarkBatch, PHASES,
    apply_futures_event, number, start_futures_ledger, timestamp,
)
from .futures_risk import (
    FuturesAssessment, FuturesBudget, FuturesContract, FuturesExposure, FuturesPlan,
    FuturesPurchase, FuturesView, assess_futures_purchase,
)
from .identity_history import IdentityHistory
from .models import floor_step, precise
from .capital_digest import CapitalCanonical, digest

D = Decimal
ZERO = D("0")
VERSION = "isolated-usdt-capital-ladder/1"
DIAGNOSTIC_REASONS = {
    "account_loss_limit", "correlated_account_stress", "isolated_stress_liquidation",
}


@precise
def basket_stage_capitals(principal, quantum):
    weights = tuple(D("1.25") ** stage for stage in range(6))
    return tuple(floor_step(principal * weight / sum(weights), quantum) for weight in weights)


@dataclass(frozen=True)
class CapitalPlan(FuturesPlan, CapitalCanonical):
    capital_policy: str = field(default=VERSION, init=False)

    def __post_init__(self):
        super().__post_init__()
        if self.remainder + sum((b.capital for b in self.budgets), ZERO) != self.initial_equity:
            raise ValueError("complete funded capital allocation required")

    @cached_property
    def plan_digest(self):
        return digest((VERSION, self, "fixed-cycle-leverage", "six-own-capital-stages"))

    @property
    def supports_capital_liquidations(self):
        return True

    @property
    def per_cycle_cost_budgets(self):
        return True

    def ledger_halt_reasons(self, reasons):
        # An unsafe isolated basket awaits settlement, not an account-wide exit.
        return tuple(dict.fromkeys(r for r in reasons if r not in {
            "daily_loss_limit", "initial_loss_limit", "isolated_position_unsafe",
        }))

    @precise
    def stage_capital(self, symbol):
        pool = self.budgets[self.symbols.index(symbol)].margin_capital
        return basket_stage_capitals(pool, self.quantum)

    @precise
    def entry_quantity(self, symbol, capital, leverage, maximum_price):
        contract = self.contracts[self.symbols.index(symbol)]
        return floor_step(capital * leverage / maximum_price, contract.quantity_step)

    def validate_trade_fill(self, payload):
        """Historical profiles retain their declared full-fill assumptions."""


@dataclass(frozen=True)
class CapitalCashPlan(CapitalPlan):
    """Separate corrected research policy; historical CapitalPlan stays frozen."""
    capital_policy: str = field(default="isolated-usdt-capital-cash/2", init=False)

    @cached_property
    def plan_digest(self):
        return digest((self.capital_policy, self, "active-full-range", "own-cash-costs"))

    @precise
    def basket_cost_usage(self, basket):
        # Credits already in isolated cash cover subsequent funding debits.
        # A prior restoration remains actual own cash spent until closure.
        return basket.entry_fees + basket.exit_fees + max(
            basket.cost_restored, -basket.funding_net, ZERO)


@dataclass(frozen=True)
class CapitalRealizedCashPlan(CapitalCashPlan):
    """Q44: only an acknowledged full profitable exit may cover its own overrun."""
    capital_policy: str = field(default="isolated-usdt-capital-realized-cash/3", init=False)

    @precise
    def closing_cost_overrun_covered(self, basket, closed):
        reserve = self.budgets[self.symbols.index(basket.symbol)].cost_reserve
        overrun = self.basket_cost_usage(basket) - reserve
        return (type(closed) is ClosedBasket
                and (closed.symbol, closed.cycle) == (basket.symbol, basket.cycle)
                and overrun > ZERO and closed.net_pnl > ZERO
                and closed.net_pnl >= overrun)


@dataclass(frozen=True)
class CapitalReservedCashPlan(CapitalRealizedCashPlan):
    """Q45: funding uses isolated cash; only actual wallet spending uses its reserve."""
    capital_policy: str = field(default="isolated-usdt-capital-reserved-cash/4", init=False)

    @precise
    def basket_cost_usage(self, basket):
        return (basket.entry_fees + basket.exit_fees + basket.cost_restored
                + getattr(basket, "funding_wallet_cost", ZERO)
                + getattr(basket, "closing_funding_cost_bound", ZERO))

    @precise
    def cost_restoration_capacity(self, basket):
        """Keep remaining regular entry fees and a declared exit fee in own cash.

        Future exit prices are unbounded: this is a current-price planning
        allowance, not a guaranteed fee quote or authority to spend manual cash.
        """
        if not basket.quantity:
            return ZERO
        contract = self.contracts[self.symbols.index(basket.symbol)]
        budget = self.budgets[self.symbols.index(basket.symbol)]
        regular = sum(self.stage_capital(basket.symbol)[:5], ZERO)
        remaining = max(ZERO, regular - basket.margin_committed)
        future_nominal = remaining * basket.broker_leverage
        exit_nominal = max(regular * basket.broker_leverage,
                           basket.quantity * basket.mark + future_nominal)
        fee_backing = (future_nominal * contract.entry_fee_rate
                       + exit_nominal * contract.protective_exit_fee_rate)
        return max(ZERO, budget.cost_reserve - self.basket_cost_usage(basket) - fee_backing)


@precise
def equal_capital_plan(tenant_id, account_id, policy_digest, contracts,
                       initial_equity=D("10000"), cost_ratio=D(".01"), quantum=D(".00000001")):
    """Declared research costs, not broker-calibrated funding or margin terms."""
    if (type(contracts) is not tuple or not 3 <= len(contracts) <= 7
            or any(not isinstance(c, FuturesContract) for c in contracts)):
        raise ValueError("three to seven immutable native contracts required")
    number(initial_equity, positive=True)
    number(cost_ratio, positive=True)
    number(quantum, positive=True)
    if cost_ratio >= 1:
        raise ValueError("invalid cost reserve ratio")
    total = floor_step(initial_equity / len(contracts), quantum)
    principal = floor_step(total / (1 + cost_ratio), quantum)
    return CapitalPlan(
        tenant_id, account_id, policy_digest, initial_equity, quantum,
        initial_equity - len(contracts) * total, contracts,
        tuple(FuturesBudget(c.symbol, total, total - principal) for c in contracts),
    )


@dataclass(frozen=True)
class LeverageDecision(CapitalCanonical):
    symbol: str
    cycle: int
    leverage: Decimal
    decided_at: datetime
    evidence_digest: str

    def __post_init__(self):
        identifier(self.symbol)
        revision(self.cycle)
        number(self.leverage, positive=True)
        timestamp(self.decided_at)
        identifier(self.evidence_digest)
        if not self.cycle or not D("2") <= self.leverage <= D("10"):
            raise ValueError("cycle leverage must be within2–10")


@dataclass(frozen=True)
class StageReceipt(CapitalCanonical):
    symbol: str
    cycle: int
    stage: int
    quantity: Decimal
    price: Decimal
    own_capital: Decimal
    event_id: str

    def __post_init__(self):
        identifier(self.symbol)
        identifier(self.event_id)
        revision(self.cycle)
        if not self.cycle or type(self.stage) is not int or not 1 <= self.stage <= 5:
            raise ValueError("regular full-fill stage required")
        for value in (self.quantity, self.price, self.own_capital):
            number(value, positive=True)


@dataclass(frozen=True)
class StoppedBasket(CapitalCanonical):
    symbol: str
    cycle: int
    unposted_stage_capital: Decimal
    evidence_digest: str

    def __post_init__(self):
        identifier(self.symbol)
        identifier(self.evidence_digest)
        revision(self.cycle)
        number(self.unposted_stage_capital, nonnegative=True)
        if not self.cycle:
            raise ValueError("actual stopped cycle required")


@dataclass(frozen=True)
class CapitalResearchState(CapitalCanonical):
    ledger: FuturesLedgerState
    revision: int
    as_of: datetime
    decisions: tuple[LeverageDecision, ...]
    stages: tuple[StageReceipt, ...]
    stopped: tuple[StoppedBasket, ...]
    event_ids: IdentityHistory
    audit_head: str

    def __post_init__(self):
        if not isinstance(self.ledger.plan, CapitalPlan):
            raise ValueError("own capital policy required; no legacy conversion")
        revision(self.revision)
        timestamp(self.as_of)
        identifier(self.audit_head)
        if self.as_of < self.ledger.as_of:
            raise ValueError("wrapper predates ledger")
        for rows, kind in ((self.decisions, LeverageDecision), (self.stages, StageReceipt),
                           (self.stopped, StoppedBasket)):
            if (type(rows) is not tuple or any(not isinstance(row, kind)
                    or row.symbol not in self.ledger.plan.symbols for row in rows)):
                raise ValueError("immutable own records required")
        if len({(r.symbol, r.cycle) for r in self.decisions}) != len(self.decisions):
            raise ValueError("one leverage decision per cycle")
        if len({r.symbol for r in self.stopped}) != len(self.stopped):
            raise ValueError("stopped basket cannot restart implicitly")
        if not isinstance(self.event_ids, IdentityHistory) or self.event_ids.namespace != "event":
            raise ValueError("full event history required")
        if len(self.event_ids) != self.revision:
            raise ValueError("every acknowledged change needs complete identity evidence")
        keys = {(d.symbol, d.cycle) for d in self.decisions}
        stages_by_cycle = {}
        for r in self.stages:
            key = (r.symbol, r.cycle)
            if r.event_id not in self.event_ids or key not in keys:
                raise ValueError("stage lacks frozen decision or full event evidence")
            stages_by_cycle.setdefault(key, []).append(r.stage)
        for decision in self.decisions:
            if decision.decided_at > self.as_of:
                raise ValueError("future leverage decision")
            stages = stages_by_cycle.get((decision.symbol, decision.cycle), [])
            if stages != list(range(1, len(stages) + 1)):
                raise ValueError("actual regular stages must be consecutive")

    @cached_property
    def state_digest(self):
        return digest((VERSION, self))

    @property
    def warnings(self):
        ledger = self.ledger
        return tuple(r for r, breached in (
            ("daily_loss_limit", ledger.equity <= ledger.day_start_equity * D(".94")),
            ("initial_loss_limit", ledger.equity <= ledger.plan.initial_equity * D(".92")),
        ) if breached)

    @property
    @precise
    def liquidation_required(self):
        result = []
        for b, c in zip(self.ledger.baskets, self.ledger.plan.contracts, strict=True):
            if b.quantity:
                tier = c.schedule.tier_for(b.quantity * max(b.mark, b.average_entry, b.first_fill))
                if b.equity <= b.quantity * b.mark * (
                        tier.maintenance_rate + c.protective_exit_fee_rate):
                    result.append(b.symbol)
        return tuple(result)


@dataclass(frozen=True)
class CapitalAssessment:
    state_digest: str
    request: FuturesPurchase
    stage: int
    allowed: bool
    reasons: tuple[str, ...]
    diagnostics: tuple[str, ...]
    legacy_stress: FuturesAssessment | None
    required_initial_margin: Decimal | None
    execution_enabled: bool = False

    def __post_init__(self):
        if self.execution_enabled is not False:
            raise ValueError("capital assessment cannot enable execution")


def start_capital_research(plan, marks, at, evidence_digest, *, identity_capacity=50000):
    from .futures_broker_plan import CapitalBrokerPlan
    from .futures_capital_grid import CapitalGridPlan
    from .futures_paper_plan import CapitalPaperPoolPlan
    from .futures_paper_profit_plan import CapitalPaperProfitPlan
    if type(plan) not in (CapitalPlan, CapitalCashPlan, CapitalRealizedCashPlan, CapitalReservedCashPlan, CapitalGridPlan, CapitalPaperPoolPlan, CapitalPaperProfitPlan, CapitalBrokerPlan):
        raise ValueError("explicit capital plan required")
    ledger = start_futures_ledger(plan, marks, at, evidence_digest)
    return CapitalResearchState(
        ledger, 0, at, (), (), (), IdentityHistory("event", identity_capacity),
        digest((VERSION, ledger.state_digest)),
    )


def _check(state, expected_revision, at):
    at = timestamp(at)
    revision(expected_revision)
    if expected_revision != state.revision or at < state.as_of:
        raise ValueError("stale revision or backdated capital event")
    return at


def _finish(state, at, event_id, body, **changes):
    events = state.event_ids.append(event_id)
    candidate = replace(state, revision=state.revision + 1, as_of=at,
                        event_ids=events, **changes)
    return replace(candidate, audit_head=digest((
        VERSION, state.audit_head, event_id, body, candidate.state_digest,
    )))


def freeze_basket_leverage(state, symbol, leverage, evidence_digest,
                           event_id, expected_revision, at):
    """Trusted declared research decision; no claim of actual AI validation."""
    at = _check(state, expected_revision, at)
    b = state.ledger.baskets[state.ledger.plan.symbols.index(symbol)]
    if b.quantity or any(r.symbol == symbol for r in state.stopped):
        raise ValueError("cannot change an open or stopped basket leverage")
    decision = LeverageDecision(symbol, b.cycle + 1, leverage, at, evidence_digest)
    if any((r.symbol, r.cycle) == (symbol, decision.cycle) for r in state.decisions):
        raise ValueError("cycle leverage is already frozen")
    return _finish(state, at, event_id, decision, decisions=(*state.decisions, decision))


@precise
def prepare_capital_entry(state, symbol, maximum_price, at):
    """Capital admission only: RSI/rearm/protection and manual authority are separate."""
    at = _check(state, state.revision, at)
    plan = state.ledger.plan
    index = plan.symbols.index(symbol)
    b, contract = state.ledger.baskets[index], plan.contracts[index]
    if any(r.symbol == symbol for r in state.stopped):
        raise ValueError("basket is liquidated; explicit recovery is required")
    cycle = b.cycle if b.quantity else b.cycle + 1
    decisions = tuple(r for r in state.decisions if (r.symbol, r.cycle) == (symbol, cycle))
    if not decisions:
        raise ValueError("freeze leverage before the first entry")
    stage = 1 + sum((r.symbol, r.cycle) == (symbol, cycle) for r in state.stages)
    if stage > 5:
        raise ValueError("sixth stage is manual reserve; no automated admission")
    capital = plan.stage_capital(symbol)[stage - 1]
    number(maximum_price, positive=True)
    quantity = plan.entry_quantity(symbol, capital, decisions[0].leverage, maximum_price)
    if quantity <= 0:
        raise ValueError("planned order rounds to zero")
    request = FuturesPurchase(
        plan.tenant_id, plan.account_id, plan.plan_digest, state.revision,
        symbol, quantity, maximum_price, capital, decisions[0].leverage,
    )
    reasons = []
    from .futures_paper_plan import CapitalPaperPoolPlan
    from .futures_paper_profit_plan import CapitalPaperProfitPlan
    occupied = sum(bool(row.quantity) for row in state.ledger.baskets)
    if isinstance(plan, CapitalPaperProfitPlan):
        occupied += len(state.stopped)
    if (type(plan) in (CapitalPaperPoolPlan, CapitalPaperProfitPlan) and not b.quantity
            and occupied >= plan.simultaneous_limit):
        reasons.append("paper_simultaneous_limit")
    if state.liquidation_required:
        reasons.append("liquidation_requires_settlement")
    if state.ledger.equity <= 0 or state.ledger.unposted_cash < 0:
        reasons.append("account_capital_exhausted")
    if reasons:
        return CapitalAssessment(state.state_digest, request, stage, False, tuple(reasons),
                                 state.warnings, None, None)
    exposures = tuple(FuturesExposure(
        row.symbol, row.mark, row.marked_at,
        LongPosition(row.quantity, row.average_entry, row.first_fill, row.isolated_balance)
        if row.quantity else None, plan.basket_cost_usage(row),
    ) for row in state.ledger.baskets)
    view = FuturesView(
        plan.tenant_id, plan.account_id, plan.plan_digest, state.revision,
        state.ledger.as_of, state.ledger.day_started_at, state.ledger.day_start_equity,
        state.ledger.unposted_cash, exposures, state.ledger.halted,
    )
    legacy = assess_futures_purchase(plan, view, request, at)
    # First-fill anchors belong to stress, not the actual entry basis of an
    # averaged-down position. Retain actual initialmargin and cash checks below.
    reasons = [r for r in legacy.reasons if r not in DIAGNOSTIC_REASONS | {
        "initial_margin_requirement", "insufficient_unposted_cash",
    }]
    # The native first partial day is independently bound to its actual
    # financial snapshot. Never pretend its cash was observed at midnight.
    from .futures_broker_bootstrap import BrokerCurrentLedgerState
    ledger = state.ledger
    if (type(ledger) is BrokerCurrentLedgerState
            and ledger.day_started_at == ledger.financial_started_at
            and at.date() == ledger.financial_started_at.date()):
        reasons = [r for r in reasons if r != "invalid_day_basis"]
    from .futures_broker_plan import CapitalBrokerPlan
    if type(plan) is CapitalBrokerPlan and ledger.day_started_at.date() == at.date():
        reasons = [r for r in reasons if r != "invalid_day_basis"]
    if at == state.ledger.as_of and state.ledger.phase > PHASES[EntryFill]:
        reasons.append("entry_event_ordering")
    if b.quantity and b.broker_leverage != request.requested_leverage:
        reasons.append("basket_leverage_changed")
    basis = b.quantity * b.average_entry + quantity * maximum_price
    initial = max(basis, (b.quantity + quantity) * b.mark) / request.requested_leverage
    # Native funding already deducted from isolated balance is an actual cost,
    # not missing purchase principal. Match the native EntryFill check without
    # restoring the debit in equity, reserves, or maintenance/liquidation.
    native_capital = getattr(plan, "native_entry_margin_uses_own_capital", False)
    margin_basis = b.margin_committed if native_capital else b.isolated_balance
    tolerance = 4 * plan.quantum if native_capital else ZERO
    if margin_basis + capital + tolerance < initial:
        reasons.append("initial_margin_requirement")
    reserves = plan.remainder
    stopped = {r.symbol: r for r in state.stopped}
    for row, budget in zip(state.ledger.baskets, plan.budgets, strict=True):
        if (isinstance(plan, CapitalCashPlan) and not row.quantity
                and row.symbol != symbol and row.symbol not in stopped):
            continue  # No capital claim for an empty, unrequested slot.
        committed = row.margin_committed + (capital if row.symbol == symbol else ZERO)
        fees = plan.basket_cost_usage(row) + (
            quantity * maximum_price * contract.entry_fee_rate if row.symbol == symbol else ZERO)
        reserves += stopped[row.symbol].unposted_stage_capital if row.symbol in stopped else max(
            ZERO, budget.margin_capital - committed)
        reserves += max(ZERO, budget.cost_reserve - fees)
        # Keep principal restoration backing separate from unused cost reserve.
        if isinstance(plan, CapitalCashPlan):
            reserves += max(ZERO, plan.basket_cost_usage(row)
                            - row.entry_fees - row.exit_fees - row.cost_restored
                            - getattr(row, "funding_wallet_cost", ZERO))
        else:
            reserves += max(ZERO, row.margin_committed - row.isolated_balance)
    if legacy.unposted_cash_after < reserves:
        reasons.append("insufficient_unposted_cash")
    diagnostics = tuple(dict.fromkeys((*state.warnings,
        *(r for r in legacy.reasons if r in DIAGNOSTIC_REASONS))))
    return CapitalAssessment(
        state.state_digest, request, stage, not reasons, tuple(dict.fromkeys(reasons)),
        diagnostics, legacy, initial,
    )


@precise
def simulate_capital_fill(state, assessment, price, event_id, expected_revision, at):
    """Explicit full-fill research model. Not a broker receipt/partial-fill API."""
    at = _check(state, expected_revision, at)
    if assessment.state_digest != state.state_digest or not assessment.allowed:
        raise ValueError("stale or rejected capital assessment")
    request = assessment.request
    fresh = prepare_capital_entry(state, request.symbol, request.maximum_fill_price, at)
    if not fresh.allowed or fresh != assessment:
        raise ValueError("capital admission changed")
    number(price, positive=True)
    if price > request.maximum_fill_price:
        raise ValueError("fill exceeds declared price bound")
    c = state.ledger.plan.contracts[state.ledger.plan.symbols.index(request.symbol)]
    payload = EntryFill(
        request.symbol, request.quantity, price, request.posted_margin,
        request.quantity * price * c.entry_fee_rate, request.requested_leverage,
    )
    transition = _book(state, payload, event_id, at)
    b = transition.state.baskets[state.ledger.plan.symbols.index(request.symbol)]
    receipt = StageReceipt(request.symbol, b.cycle, assessment.stage, payload.quantity,
                           price, payload.posted_margin, event_id)
    return _finish(state, at, event_id, payload, ledger=transition.state,
                   stages=(*state.stages, receipt))


def _book(state, payload, event_id, at):
    plan = state.ledger.plan
    plan.validate_trade_fill(payload)
    command = LedgerCommand(
        plan.tenant_id, plan.account_id, plan.plan_digest, state.ledger.revision,
        event_id, at, payload,
    )
    return apply_futures_event(state.ledger, command)


@precise
def record_capital_broker_fill(state, assessment, payload, event_id, expected_revision, at):
    """Book reconciled terminal entry evidence against an earlier admitted order.

    Market VWAP need not be on a price tick or below the planning price.
    Reported margin and fees are evidence, never inferred from model rates.
    The caller owns durable order consumption and pending/partial reconciliation.
    """
    at = _check(state, expected_revision, at)
    if type(assessment) is not CapitalAssessment or not assessment.allowed or type(payload) is not EntryFill:
        raise ValueError("admitted order and actual typed entry fill required")
    plan, request = state.ledger.plan, assessment.request
    if (request.tenant_id, request.account_id, request.plan_digest) != (
            plan.tenant_id, plan.account_id, plan.plan_digest):
        raise ValueError("foreign broker entry")
    index = plan.symbols.index(request.symbol)
    basket = state.ledger.baskets[index]
    cycle = basket.cycle if basket.quantity else basket.cycle + 1
    stage = 1 + sum((r.symbol, r.cycle) == (request.symbol, cycle) for r in state.stages)
    decisions = tuple(r for r in state.decisions if (r.symbol, r.cycle) == (request.symbol, cycle))
    if (stage != assessment.stage or stage > 5 or len(decisions) != 1
            or decisions[0].leverage != request.requested_leverage
            or payload.symbol != request.symbol or payload.quantity > request.quantity
            or payload.broker_leverage != request.requested_leverage or payload.posted_margin <= 0):
        raise ValueError("broker fill differs from admitted stage")
    command = LedgerCommand(
        plan.tenant_id, plan.account_id, plan.plan_digest, state.ledger.revision,
        event_id, at, payload,
    )
    # Research grid validation assumes a single modeled price. Native VWAP can
    # fall between ticks; the ledger still validates actual base quantity.
    transition = apply_futures_event(state.ledger, command)
    receipt = StageReceipt(payload.symbol, cycle, stage, payload.quantity,
                           payload.price, payload.posted_margin, event_id)
    return _finish(state, at, event_id, ("broker-entry", assessment, payload),
                   ledger=transition.state, stages=(*state.stages, receipt))


@precise
def record_capital_event(state, payload, event_id, expected_revision, at):
    """Trusted complete economic evidence; no invented fills, funding or topups."""
    at = _check(state, expected_revision, at)
    if type(payload) not in (MarkBatch, DailyBasis, FundingSettlement, BrokerFundingPayment, BrokerFundingCloseFill, ExitFill,
                            LiquidationSettlement, MarginPosting):
        raise ValueError("unsupported capital event; entries require model admission")
    if isinstance(payload, MarginPosting) and not payload.cost_restoration:
        raise ValueError("extra margin cannot consume reserved entry capital")
    stopped = state.stopped
    if isinstance(payload, LiquidationSettlement):
        b = state.ledger.baskets[state.ledger.plan.symbols.index(payload.symbol)]
        if not b.quantity or any(r.symbol == payload.symbol for r in stopped):
            raise ValueError("own open basket required for terminal liquidation")
        budget = state.ledger.plan.budgets[state.ledger.plan.symbols.index(payload.symbol)]
        stopped += (StoppedBasket(b.symbol, b.cycle,
                                 budget.margin_capital - b.margin_committed,
                                 payload.evidence_digest),)
    transition = _book(state, payload, event_id, at)
    return _finish(state, at, event_id, payload, ledger=transition.state, stopped=stopped)
