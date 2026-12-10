"""Pre-order checks for a live account shared with personal trading."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from investalo_bitget.futures_live_account import LiveAccountCohort
from investalo_trading.bitget_live_capital import LiveBasketReservation, QUANTUM, new_live_basket_budget
from investalo_trading.futures_broker_margin import native_average_matches
from investalo_trading.models import floor_step, precise

ZERO = Decimal(0)
TWO = Decimal(2)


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


@precise
def assess_live_admission(
    cohort: LiveAccountCohort, *, binding, now, capital, basket_limit,
    owned: tuple[OwnedLiveBasket, ...], unresolved_order: bool,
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
    pending = {order.symbol for order in cohort.pending}
    blockers = []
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
    if not wallet_margin_confirmed(wallet):
        blockers.append("wallet_margin_unconfirmed")
    if blockers:
        return LiveAdmission(tuple(blockers), None, cohort.expires_at)
    if symbol in expected:
        # Existing cycles keep the same terms. Lowering the opening budget
        # cannot change their obligations or force a close.
        return LiveAdmission((), None, cohort.expires_at)
    if capital is None:
        return LiveAdmission(("capital_unset",), None, cohort.expires_at)
    free_margin = floor_step(min(wallet.available, wallet.isolated_max_available), QUANTUM)
    budget = new_live_basket_budget(approved_capital=capital, broker_available=free_margin,
                                    basket_limit=basket_limit,
                                    reservations=tuple(basket.reservation for basket in owned))
    return LiveAdmission((), budget, cohort.expires_at)


def wallet_margin_confirmed(wallet):
    return (wallet.asset_mode == "single" and wallet.assets in ((), None)
            and wallet.available is not None and wallet.isolated_max_available is not None
            and wallet.coupon == ZERO and wallet.grant == ZERO)


def _matches(native, basket):
    return (native.side == "long" and native.quantity == basket.quantity
            and native.available == basket.quantity and native.position_mode == "one_way_mode"
            and native.margin_mode == "isolated" and native.leverage == TWO
            and native_average_matches(native.average_entry, basket.average_entry, basket.quantity, basket.price_tick))
