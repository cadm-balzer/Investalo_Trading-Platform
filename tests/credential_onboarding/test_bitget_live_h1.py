"""The live observer uses real market codecs and the shared broker account scope."""
from datetime import timedelta
from decimal import Decimal
import json
from uuid import UUID

import pytest

from investalo_bitget.futures_demo_signals import milliseconds
from investalo_bitget.futures_demo_warmup import LiveWarmupSource
from investalo_bitget.futures_live_account import LiveCohortExpired, LiveTradingKeyAccountClient
from investalo_bitget.futures_live_order import LiveMarketLimits
from investalo_bitget.signing import Credentials
from investalo_bitget.transport import ReadResponse
from investalo_credential_store.demo_h1_market import LiveH1MarketSource, TARGETS, UNIVERSE
from investalo_workers.bitget_live_admission import live_first_stage_notional, live_first_stage_size
from investalo_workers.bitget_live_h1 import LiveH1Observer, LiveSetup

from test_futures_demo_signals import rows
from test_futures_live_account import AT, BINDING, Broker, OWNER, position

D = Decimal
SELECTED = ("BTCUSDT", "ETHUSDT", "LINKUSDT")


def observer(setups, *, manual=True):
    broker = Broker()
    broker.identity["authorities"] = ["cpow", "coow", "stor"]
    if manual:
        broker.positions = [position("LINKUSDT", "20")]
    clock = lambda: broker.clock
    key = Credentials("fixture-key", "fixture-secret", "fixture-pass")
    client = LiveTradingKeyAccountClient(key, OWNER, transport=broker.transport, now=clock, wait=broker.wait)

    def reply(values):
        return ReadResponse(200, json.dumps(dict(code="00000", requestTime=milliseconds(clock()),
                                                data=values)).encode())

    def market(target):
        if target == TARGETS[0]:
            return reply([dict(symbol=s, quoteCoin="USDT", supportMarginCoins=["USDT"], symbolStatus="normal",
                               minLever="1", maxLever="50", sizeMultiplier="0.01", minTradeNum="0.01",
                               minTradeUSDT="5", maxMarketOrderQty="10000") for s in UNIVERSE])
        return reply([dict(symbol=s, lastPr="100", markPrice="100", askPr="100") for s in UNIVERSE])

    warmup = LiveWarmupSource(fetch=lambda _symbol, end, **_: reply(rows(end)), clock=clock)
    return broker, LiveH1Observer(warmup=warmup, market=LiveH1MarketSource(market, clock),
                                  read_setup=lambda: next(setups),
                                  account_client=lambda _: (client, BINDING), clock=clock)


def test_real_mode_warmup_and_fresh_account_distinguish_manual_symbol():
    terms = LiveSetup("ready", UUID(int=4), 1, 1, D("5000"), 1)
    broker, worker = observer(iter([terms, terms]))
    result = worker.observe(symbols=SELECTED, basket_limit=3)
    assert result.state == "account_observed"
    assert result.accepted_contracts == ("BTCUSDT", "ETHUSDT")
    assert result.contract_blockers == (("LINKUSDT", ("manual_contract_activity",)),)
    assert result.signal_candidates == SELECTED and result.hour == AT
    assert len(broker.requests) == 11
    assert all(request.method == "GET" for request in broker.requests)


def test_public_h1_without_a_key_does_not_read_the_account_or_renew_old_signal():
    terms = LiveSetup("disconnected", None, None, None, None, 0)
    broker, worker = observer(iter([terms]))
    broker.clock += timedelta(seconds=31)
    result = worker.observe(symbols=SELECTED, basket_limit=3)
    assert result.state == "waiting_for_futures_key"
    assert result.signal_candidates == () and broker.requests == []


def test_capital_change_during_account_capture_blocks_the_observation():
    terms = LiveSetup("ready", UUID(int=4), 1, 1, D("5000"), 1)
    updated = LiveSetup("ready", UUID(int=4), 1, 1, D("3000"), 2)
    _, worker = observer(iter([terms, updated]))
    with pytest.raises(ValueError, match="setup changed"):
        worker.observe(symbols=SELECTED, basket_limit=3)


@pytest.mark.parametrize("grant", ["0", ""])
def test_80_usdt_cannot_fund_first_stage_at_broker_minimum(grant):
    terms = LiveSetup("ready", UUID(int=4), 1, 1, D("5000"), 1)
    broker, worker = observer(iter([terms, terms]), manual=False)
    broker.wallet.update(available="80", isolatedMaxAvailable="80", grant=grant)
    result = worker.observe(symbols=SELECTED, basket_limit=3)
    reasons = (("wallet_margin_unconfirmed",) if grant == "" else ()) + ("first_stage_below_broker_minimum",)
    assert result.state == "account_blocked" and result.accepted_contracts == ()
    assert result.contract_blockers == tuple((asset, reasons) for asset in SELECTED)


def test_first_stage_applies_native_quantity_grid_and_market_cap():
    limits = LiveMarketLimits("BTCUSDT", D("0.01"), D("0.01"), D("5"), D("0.20"))
    assert live_first_stage_notional(D("26.66666666")) == D("4.69013854")
    assert live_first_stage_size(D("30"), D("101"), limits) == (D("0.05"), None)
    assert live_first_stage_size(D("30"), D("99"), limits) == (None, "first_stage_below_broker_minimum")
    assert live_first_stage_size(D("130"), D("100"), limits) == (None, "first_stage_above_broker_maximum")


@pytest.mark.parametrize("blocked,low_margin", [(True, False), (False, False), (False, True)])
def test_expired_multicontract_read_can_only_report_confirmed_global_blockers(blocked, low_margin):
    terms = LiveSetup("ready", UUID(int=4), 1, 1, D("5000"), 1)
    broker, worker = observer(iter([terms, terms]), manual=False)
    if blocked:
        broker.config.update(posMode="hedge_mode", isolatedLongLever=10)
        broker.wallet["grant"] = ""
    if low_margin:
        broker.wallet.update(available="80", isolatedMaxAvailable="80")
    original = worker.account_client

    def expired(*_args, **_kwargs):
        raise LiveCohortExpired()

    def account_client(setup):
        client, binding = original(setup)
        client.capture_contracts = expired
        return client, binding

    worker.account_client = account_client
    if blocked:
        result = worker.observe(symbols=SELECTED, basket_limit=3)
        assert result.state == "account_blocked" and result.accepted_contracts == ()
        assert result.contract_blockers == tuple(
            (asset, ("unsupported_contract_mode", "wallet_margin_unconfirmed")) for asset in SELECTED)
    elif low_margin:
        result = worker.observe(symbols=SELECTED, basket_limit=3)
        assert result.state == "account_blocked" and result.accepted_contracts == ()
        assert result.contract_blockers == tuple((asset, ("first_stage_below_broker_minimum",)) for asset in SELECTED)
    else:
        with pytest.raises(LiveCohortExpired):
            worker.observe(symbols=SELECTED, basket_limit=3)
    assert len(broker.requests) == 3 and all(request.method == "GET" for request in broker.requests)
