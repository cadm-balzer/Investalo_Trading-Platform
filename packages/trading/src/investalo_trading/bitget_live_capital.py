"""Planning arithmetic for the separate Bitget USDT-M cockpit budget."""
from dataclasses import dataclass
from decimal import Decimal

from .models import floor_step, precise

QUANTUM = Decimal("0.00000001")
ZERO = Decimal(0)


def _cash(value, *, optional_negative=False):
    if (type(value) is not Decimal or not value.is_finite() or abs(value) >= 10**12
            or value.as_tuple().exponent < -8 or not optional_negative and value < 0):
        raise ValueError("invalid USDT amount")


@dataclass(frozen=True)
class LiveBasketReservation:
    total: Decimal
    still_needed_from_free_margin: Decimal

    def __post_init__(self):
        _cash(self.total)
        _cash(self.still_needed_from_free_margin)
        if not ZERO < self.total or self.still_needed_from_free_margin > self.total:
            raise ValueError("invalid frozen basket reservation")


@precise
def new_live_basket_budget(
    *, approved_capital: Decimal, broker_available: Decimal, basket_limit: int,
    reservations: tuple[LiveBasketReservation, ...],
) -> Decimal:
    """Divide capacity left after all open and pending initial-basket reservations.

    The caller provides fresh, reconciled broker free margin. Margin already
    held by Bitget is excluded from that number. Future stages, costs, and
    pending amounts still using free margin must be included in the reservations.
    """
    _cash(approved_capital)
    _cash(broker_available, optional_negative=True)
    if (type(basket_limit) is not int or not 3 <= basket_limit <= 7
            or type(reservations) is not tuple or len(reservations) > 7
            or any(type(item) is not LiveBasketReservation for item in reservations)):
        raise ValueError("invalid basket capacity or reservation")
    slots = basket_limit - len(reservations)
    if slots <= 0:
        return ZERO
    cockpit_remaining = approved_capital - sum(item.total for item in reservations)
    broker_remaining = broker_available - sum(item.still_needed_from_free_margin for item in reservations)
    if min(cockpit_remaining, broker_remaining) <= 0:
        return ZERO
    return floor_step(min(cockpit_remaining, broker_remaining) / slots, QUANTUM)
