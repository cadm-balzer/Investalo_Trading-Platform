"""Pre-order checks for a live account shared with personal trading."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from investalo_bitget.futures_live_account import LiveAccountCohort
from investalo_bitget.futures_live_order import LiveMarketLimits
from investalo_trading.bitget_live_capital import LiveBasketReservation, QUANTUM, new_live_basket_budget
from investalo_trading.futures_broker_margin import native_average_matches
from investalo_trading.futures_capital_research import basket_stage_capitals
from investalo_trading.models import floor_step, precise

ZERO = Decimal(0)
TWO = Decimal(2)
NATIVE_COST_DIVISOR = Decimal("1.01")
NATIVE_ENTRY_PRICE_FACTOR = Decimal("1.0005")


@dataclass(frozen=True)
class OwnedLiveBasket:
    """Expected open position and remaining cash from the reconciled basket journal."""
    symbol: str
    quantity: Decimal
    average_entry: Decimal
    price_tick: Decimal
    reservation: LiveBasketReservation

    def __post_init__(self):
        for value in (self.quantity, self.average_entry, self.price_tick):
            if type(value) is not Decimal or not value.is_finite() or value <= ZERO:
                raise ValueError("confirmed positive native position terms required")
        if type(self.reservation) is not LiveBasketReservation:
            raise ValueError("frozen reservation required")


@dataclass(frozen=True)
class LiveAdmission:
    blockers: tuple[str, ...]
    new_basket_capital: Decimal | None
    expires_at: datetime
    other_free_margin_reserved: Decimal = ZERO


@precise
def assess_live_admission(
    cohort: LiveAccountCohort, *, binding, now, capital, basket_limit,
    owned: tuple[OwnedLiveBasket, ...], unresolved_order: bool, allow_blank_grant=False, native_stop_id=None, owned_stop_ids=None,
) -> LiveAdmission:
    """Reserve whole budgets and exclude manual exposure by contract.

    The caller still needs current risk and order admission, and independent
    fill and financial reconciliation. Matching the current positions here is
    a necessary check for known ownership, not evidence of a transaction.
    """
    if type(cohort) is not LiveAccountCohort or type(owned) is not tuple or type(unresolved_order) is not bool:
        raise ValueError("live account, journal and recovery state required")
    cohort.check(binding, now)
    if any(type(basket) is not OwnedLiveBasket for basket in owned):
        raise ValueError("original owned basket evidence required")
    expected = {basket.symbol: basket for basket in owned}
    if len(expected) != len(owned):
        raise ValueError("duplicate owned position")
    native = {}
    for position in cohort.positions:
        native.setdefault(position.symbol, []).append(position)
    stop_ids = dict(owned_stop_ids or {})
    if native_stop_id is not None and cohort.contract.symbol in expected:
        stop_ids[cohort.contract.symbol] = native_stop_id
    pending = {order.symbol for order in cohort.pending
               if order.family != "profit_loss" or stop_ids.get(order.symbol) != order.native_id}
    blockers = []
    confirmed_plans = {(order.symbol, order.native_id) for order in cohort.pending if order.family == "profit_loss"}
    if owned_stop_ids and not owned_stop_ids.items() <= confirmed_plans:
        blockers.append("native_stop_reconciliation")
    if unresolved_order:
        blockers.append("order_reconciliation")
    for name, basket in expected.items():
        matches = native.get(name, ())
        if len(matches) != 1 or not _matches(matches[0], basket):
            blockers.append("owned_position_drift")
            break
    if pending.intersection(expected):
        blockers.append("owned_contract_pending_order")

    contract = cohort.contract
    symbol = contract.symbol
    if symbol not in expected and (native.get(symbol) or symbol in pending):
        blockers.append("manual_contract_activity")
    if (contract.asset_mode, contract.position_mode, contract.margin_mode, contract.long_leverage) != (
        "single", "one_way_mode", "isolated", TWO,
    ):
        blockers.append("unsupported_contract_mode")

    wallet = cohort.wallet
    if not wallet_margin_confirmed(wallet, allow_blank_grant=allow_blank_grant):
        blockers.append("wallet_margin_unconfirmed")
    if blockers:
        return LiveAdmission(tuple(blockers), None, cohort.expires_at)
    if symbol in expected:
        # Existing cycles keep the same terms. Lowering the opening budget
        # cannot change their obligations or force a close.
        reserved = sum((basket.reservation.still_needed_from_free_margin
                        for candidate, basket in expected.items() if candidate != symbol), ZERO)
        return LiveAdmission((), None, cohort.expires_at, reserved)
    if capital is None:
        return LiveAdmission(("capital_unset",), None, cohort.expires_at)
    budget = live_wallet_budget(wallet, capital=capital, basket_limit=basket_limit,
                                reservations=tuple(basket.reservation for basket in owned))
    return LiveAdmission((), budget, cohort.expires_at)


@precise
def live_wallet_budget(wallet, *, capital, basket_limit, reservations=()):
    """Budget ceiling; startup diagnostics may show an optimistic ceiling with unconfirmed credit."""
    if capital is None or wallet.available is None or wallet.isolated_max_available is None:
        return None
    free_margin = floor_step(max(ZERO, min(wallet.available, wallet.isolated_max_available)), QUANTUM)
    return new_live_basket_budget(approved_capital=capital, broker_available=free_margin,
                                  basket_limit=basket_limit, reservations=reservations)


@precise
def live_basket_principal(capital):
    return floor_step(capital / NATIVE_COST_DIVISOR, QUANTUM)


@precise
def live_first_stage_notional(capital):
    return basket_stage_capitals(live_basket_principal(capital), QUANTUM)[0] * TWO


@precise
def live_stage_size(capital, ask, limits, *, stage):
    if type(stage) is not int or not 1 <= stage <= 5:
        raise ValueError("automatic live stage must be between one and five")
    if type(limits) is not LiveMarketLimits or type(ask) is not Decimal or not ask.is_finite() or ask <= ZERO:
        raise ValueError("native ask and same contract limits required")
    margin = basket_stage_capitals(live_basket_principal(capital), QUANTUM)[stage - 1]
    quantity = floor_step(margin * TWO / (ask * NATIVE_ENTRY_PRICE_FACTOR), limits.quantity_step)
    label = "first_stage" if stage == 1 else "add_on"
    if quantity < limits.minimum_quantity or quantity * ask < limits.minimum_notional:
        return None, label + "_below_broker_minimum"
    if quantity > limits.market_maximum:
        return None, label + "_above_broker_maximum"
    return quantity, None


def live_first_stage_size(capital, ask, limits):
    return live_stage_size(capital, ask, limits, stage=1)


def wallet_margin_confirmed(wallet, *, allow_blank_grant=False):
    grant_acceptable = wallet.grant == ZERO or (allow_blank_grant is True and wallet.grant is None and wallet.grant_reported_blank)
    return (wallet.asset_mode == "single" and wallet.assets in ((), None)
            and wallet.available is not None and wallet.isolated_max_available is not None
            and wallet.coupon == ZERO and grant_acceptable)


def _matches(native, basket):
    return (native.side == "long" and native.quantity == basket.quantity
            and native.available == basket.quantity and native.position_mode == "one_way_mode"
            and native.margin_mode == "isolated" and native.leverage == TWO
            and native_average_matches(native.average_entry, basket.average_entry, basket.quantity, basket.price_tick))
