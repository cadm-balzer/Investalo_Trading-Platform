"""Project fills from verified journal transitions without changing the financial fold."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from .models import precise

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


@precise
def confirmed_trade(before, command, after):
    kind, args = command["kind"], command["arguments"]
    ledger = before.book.signal.economic.ledger
    if kind == "native_stop_exit":
        observation = args["fill"]
        symbol, cycle, side = observation["symbol"], observation["cycle"], "sell"
        basket = ledger.baskets[ledger.plan.symbols.index(symbol)]
        pnl = str(Decimal(observation["quantity"]) * (Decimal(observation["average_price"]) - basket.average_entry))
    elif kind in {"observe", "observe_exit", "settle_order_funding", "recover_entry"}:
        if before.book.pending is None or after.book.pending is not None:
            return None
        if kind == "settle_order_funding":
            settled = args["settlement"]
            observation = settled["entry"] or settled["exit"]
        elif kind == "recover_entry":
            observation = args["recovery"]["observation"]
        else:
            observation = args["observation"]
        symbol, cycle = before.book.pending.request.symbol, before.book.pending.cycle
        pnl = observation.get("realized_pnl")
        side = "sell" if "realized_pnl" in observation else "buy"
    else:
        return None
    # A cancellation without execution and old non-native fixture observations
    # have no confirmed native trade to publish.
    if not observation["native_order_digest"] or Decimal(observation["quantity"]) == 0:
        return None
    basket = after.book.signal.economic.ledger.baskets[ledger.plan.symbols.index(symbol)]
    return {
        "native_order_digest": observation["native_order_digest"], "symbol": symbol, "side": side,
        "executed_at": (EPOCH + timedelta(milliseconds=observation["native_updated_ms"])).isoformat(),
        "quantity": observation["quantity"], "price": observation["average_price"],
        "fee": observation["signed_fee"], "realized_pnl": pnl, "cycle": cycle,
        "closes_cycle": side == "sell" and basket.quantity == 0,
    }


class BrokerTradeView:
    """In-memory projection bounded by the underlying journal's command limit."""

    def __init__(self):
        self.fills = []
        self.failed = False

    def record(self, before, command, after):
        if self.failed:
            return
        try:
            fill = confirmed_trade(before, command, after)
            if fill is not None:
                self.fills.append(fill)
        except Exception:
            # The read model can be reconstructed on restart. The durable
            # financial commit must still be acknowledged to the caller.
            self.failed = True
