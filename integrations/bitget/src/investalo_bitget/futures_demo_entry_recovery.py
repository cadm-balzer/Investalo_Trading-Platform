"""Exact native quote-volume evidence plus full actual margin/bill coverage."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal

from . import parse
from .futures_demo_basket import BasketMarketIntent
from .futures_demo_margin import _settlement_sources, MONEY_TOLERANCE
from investalo_trading.capital_digest import digest
from investalo_trading.futures_broker_entry_recovery import BrokerEntryRecovery, native_entry_average
from investalo_trading.futures_broker_entries import BrokerEntryObservation
from investalo_trading.futures_broker_funding import BrokerFundingBill
from investalo_trading.models import precise

D = Decimal


@precise
def entry_recovery(baseline, wallet, positions, pages, order_response, intent, observation, book, *,
                   context, now_ms, expected_positions, attempted_ms, policy=None, market=None):
    if type(intent) is not BasketMarketIntent or observation.state!="filled" or not observation.quantity:
        return None
    raw, _ = parse.envelope(order_response)
    quote = parse.amount(raw.get("quoteVolume"))
    if quote is None or quote<=0:
        return None
    refined = replace(observation, average_price=native_entry_average(quote,observation.quantity))
    unit = min(D(1).scaleb(observation.average_price.as_tuple().exponent), intent.grid.price_tick)
    if abs(refined.average_price-observation.average_price)>unit:
        return None
    sources = _settlement_sources(baseline,wallet,positions,pages,intent,refined,
        context=context,now_ms=now_ms,expected_positions=expected_positions,
        attempted_ms=attempted_ms,policy=policy)
    if sources is None:
        return None
    after,rows,hashes,last_at = sources
    owned = {b.symbol:b for b in book.signal.economic.ledger.baskets if b.quantity}
    trade, funding = [], []
    for row in rows:
        if row["fee"]>0 or row["coupon_fee"] not in (None,D(0)):
            return None
        if row["kind"]=="buy" and row["symbol"]==intent.grid.symbol and row["amount"]==0:
            if row["created_ms"]<observation.created_ms:
                return None
            trade.append(row)
        elif row["kind"]=="contract_settle_fee" and row["symbol"] in owned and row["fee"]==0:
            b = owned[row["symbol"]]
            quantity = b.quantity+observation.quantity if b.symbol==intent.grid.symbol else b.quantity
            funding.append(BrokerFundingBill(
                digest(("bitget-demo-funding-bill/1",intent.binding.record(),row["id"])),
                b.symbol,b.cycle,quantity,row["amount"],
                parse.EPOCH+timedelta(milliseconds=row["created_ms"])))
        else:
            return None
    if not trade or abs(sum((r["fee"] for r in trade),D(0))-observation.reported_fee)>MONEY_TOLERANCE:
        return None
    old = next((p for p in baseline.positions if p.symbol==intent.grid.symbol), None)
    new = next((p for p in after.positions if p.symbol==intent.grid.symbol), None)
    if new is None:
        return None
    target_funding = sum((b.amount for b in funding if b.symbol==intent.grid.symbol), D(0))
    principal = new.allocated_margin-(old.allocated_margin if old else D(0))-target_funding
    proof = digest(("bitget-demo-exact-entry/1",book.state_digest,baseline,after,
        hashes,observation,quote,refined))
    obs = BrokerEntryObservation(intent.order_digest,observation.state,observation.quantity,
        refined.average_price,observation.reported_fee,principal,True,
        parse.EPOCH+timedelta(milliseconds=observation.response_ms),proof,
        digest(("bitget-demo-h1-basket-entry/1",observation.order_id,observation.created_ms)),
        observation.updated_ms,after.observed_ms)
    funding = tuple(sorted(funding,key=lambda b:(b.settled_at,b.symbol,b.id_digest)))
    return BrokerEntryRecovery(book.state_digest,baseline,after,obs,quote,observation.average_price,
        funding,parse.EPOCH+timedelta(milliseconds=last_at),proof,market)
