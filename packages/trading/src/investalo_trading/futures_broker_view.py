"""Read-only positions from confirmed native basket state; no order authority."""
from decimal import Decimal, ROUND_CEILING
from .models import floor_step, precise

D = Decimal


@precise
def basket_positions(state, *, broker_stops=None):
    """Keep frozen budgets, actual stage margin and exact strategy stop."""
    signal = state.book.signal
    plan = signal.profile.plan
    rows = []
    for i, (s, b, budget) in enumerate(zip(signal.signals,
            signal.economic.ledger.baskets, plan.budgets, strict=True)):
        if not b.quantity:
            continue
        stages = tuple(r for r in signal.economic.stages if (r.symbol, r.cycle) == (b.symbol, b.cycle))
        if s.cycle != b.cycle or not stages:
            raise ValueError("confirmed open cycle and actual stage required")
        tick = plan.grid_rules[i].price_tick
        pending = state.book.pending is not None
        if pending:
            next_state = "pending"
        elif s.protected or s.exit_reasons:
            next_state = "protected"
        elif len(stages) >= 5:
            next_state = "manual_only"
        elif not s.rearmed:
            next_state = "waiting_rearm"
        elif s.entry_indicator.rsi is None or s.entry_indicator.rsi >= 30:
            next_state = "waiting_rsi"
        else:
            next_state = "price_and_rsi"
        ceiling = None if next_state in ("protected", "manual_only") else floor_step(stages[-1].price*D(".95"), tick)
        stop = s.stop if s.protected else None
        broker=(broker_stops or {}).get(b.symbol,{})
        if broker.get("cycle")!=b.cycle or D(broker.get("quantity","0"))!=b.quantity:
            broker={}
        protected_price=D(broker["price"]) if broker.get("state")=="confirmed" and broker.get("price") else stop
        secured = percent = None
        if stop is not None and not pending:
            # Same adverse exit-price and fee assumptions as _protect. Include
            # actual cycle fees/funding and any prior partial-close realization.
            exit_price = protected_price*(1-signal.profile.slippage)
            secured = (b.realized_price_pnl + b.quantity*(exit_price-b.average_entry)
                - b.entry_fees - b.exit_fees + b.funding_net
                - b.quantity*exit_price*plan.contracts[i].protective_exit_fee_rate)
            invested_cycle = sum((r.own_capital for r in stages), D(0))
            percent = secured/invested_cycle*100
        text = lambda n: format(n, "f") if n is not None else None
        rows.append(dict(symbol=b.symbol.removeprefix("BITGET:"), quantity=text(b.quantity),
            average_entry=text(b.average_entry), price_tick=text(tick),
            invested_margin=text(b.margin_committed), allocated_capital=text(budget.capital),
            margin_budget=text(budget.margin_capital), cost_reserve=text(budget.cost_reserve),
            entries=len(stages), next_buy_price=text(ceiling), next_buy_state=next_state,
            stop_price=text(stop), secured_profit_usdt=text(secured),
            secured_profit_percent=text(percent),
            activation_price=text((b.average_entry*D("1.05")/tick).to_integral_value(rounding=ROUND_CEILING)*tick),
            broker_stop_price=broker.get("price"),
            broker_stop_state=broker.get("state","inactive")))
    return rows
