"""Original H1 candles, shared native capture, once-only HTTPS attempt and financial replay."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
import json
from uuid import UUID

import pytest

from investalo_bitget import BitgetRejected
from investalo_bitget.futures_demo_signals import milliseconds
from investalo_bitget.futures_demo_warmup import LiveWarmupSource
from investalo_bitget.futures_live_order import sign_order
from investalo_bitget.futures_live_order_transport import send_live_market_order
from investalo_bitget.futures_live_targets import POSITIONS
from investalo_bitget.signing import FUTURES_PATH
from investalo_bitget.transport import ReadResponse
from investalo_credential_store.demo_h1_market import LiveH1MarketSource, TARGETS, UNIVERSE
from investalo_workers.bitget_live_h1 import LiveH1Observer, LiveSetup
from investalo_workers.bitget_live_h1_orders import LiveFirstOrderApproval, LiveH1FirstOrder
from investalo_workers.bitget_live_h1_reconciliation import LiveH1Reconciliation
from investalo_workers.bitget_live_outbox import LiveOrderOutbox
from investalo_workers.bitget_live_start import LiveStartReceipt

from test_futures_demo_signals import rows
from test_futures_live_account import AT, BINDING
from test_futures_live_outbox import KEY, SCOPE, buy, lease
from test_futures_live_settlement import FinancialBroker, position

D = Decimal


class Pilot:
    def __init__(self):
        self.broker = FinancialBroker(buy())
        self.broker.clock = AT
        self.setup = LiveSetup("disconnected", UUID(SCOPE.trading_connection_id), 1, 1, D("1800"), 1)
        self.start = LiveStartReceipt(UUID(int=22), 1, UUID(SCOPE.account_id), self.setup.connection_id, 1, 1,
                                      self.setup.capital, 1, milliseconds(AT) // 1000)
        self.approval = LiveFirstOrderApproval(SCOPE, UUID(int=23), self.start.receipt_id,
                                               "BTCUSDT", D("150"), AT + timedelta(hours=1))
        self.sent = []
        self.last_price = "10000"
        self.contract_clock_skew = timedelta(0)
        self.warmup = LiveWarmupSource(fetch=lambda _symbol, end, **_: self.reply(rows(end)),
                                       clock=lambda: self.broker.clock)

    def reply(self, values, *, skew=timedelta(0)):
        return ReadResponse(200, json.dumps(dict(code="00000", requestTime=milliseconds(self.broker.clock - skew),
                                                data=values)).encode())

    def market(self, target):
        if target == TARGETS[0]:
            return self.reply([dict(symbol=s, quoteCoin="USDT", supportMarginCoins=["USDT"], symbolStatus="normal",
                minLever="1", maxLever="50", sizeMultiplier="0.001", minTradeNum="0.001",
                minTradeUSDT="5", maxMarketOrderQty="10000", pricePlace="1", priceEndStep="1") for s in UNIVERSE],
                skew=self.contract_clock_skew)
        return self.reply([dict(symbol=s, lastPr=self.last_price, markPrice=self.last_price, askPr=self.last_price) for s in UNIVERSE])

    def worker(self, journal):
        read_setup = lambda: self.setup
        account_client = lambda _: (self.broker.client(), BINDING)
        reconciliation = LiveH1Reconciliation(account_id=UUID(SCOPE.account_id), outbox=journal,
            read_setup=read_setup, account_client=account_client)
        clock = lambda: self.broker.clock
        observer = LiveH1Observer(warmup=self.warmup, market=LiveH1MarketSource(self.market, clock),
                                  read_setup=read_setup, account_client=account_client, clock=clock,
                                  reconciliation=reconciliation)
        return LiveH1FirstOrder(observer=observer, reconciliation=reconciliation, read_start=lambda _: self.start,
            read_first_approval=lambda: self.approval, lease=lambda *_: lease(), send=self.send)

    def send(self, command, packet):
        assert packet.method == "POST" and packet.body == command.placement()[1]
        assert json.loads(packet.body)["reduceOnly"] == ("YES" if command.side == "sell" else "NO")
        self.sent.append(command)
        self.broker.order = command
        self.broker.event_at = self.broker.clock
        if command.side == "sell":
            self.broker.native_order_id = "71234567891"
            self.broker.trade_bill_id = "513"
            self.broker.cash_basis = D(self.broker.wallet["accountEquity"]) - D(self.broker.wallet["unrealizedPL"])
            self.broker.fill_price, self.broker.quote, self.broker.pnl, self.broker.fee = "4400", "44", "-56", "-0.03"
        self.broker.clear_or_fill()
        raise TimeoutError("lost native order acknowledgement")


def test_h1_single_attempt_restarts_with_get_only_and_confirms_money(tmp_path):
    pilot = Pilot()
    path = tmp_path / "live.jsonl"
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, create=True) as journal:
        with pytest.raises(TimeoutError):
            pilot.worker(journal).once()
        assert journal.pending == pilot.sent[0] and journal.pending.quantity == D("0.01")
        assert journal.trade_rows() == () and b"money_baseline" in path.read_bytes()
        assert sum(request.path == FUTURES_PATH for request in pilot.broker.requests) == 1
        assert sum(request.path == POSITIONS for request in pilot.broker.requests) == 1
        minimum = journal.receipt
    pilot.broker.wait(1)
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=minimum) as restored:
        worker = pilot.worker(restored)
        assert worker.once() == "first_basket_open"
        assert restored.pending is None and restored.has_attempts
        _, result = restored.settlements[0]
        assert (result.cycle, result.quantity, result.quote, result.margin_delta, result.fee) == (
            1, D("0.01"), D(100), D(50), D("-0.06"))
        seen = len(pilot.broker.requests)
        assert worker.once() == "first_basket_open"
        with pytest.raises(ValueError, match="already been attempted"):
            restored.dispatch(buy(), authorize=lambda _: pytest.fail("first order cannot be repeated"),
                lease=lease(), transport=pilot.send, clock=lambda: pilot.broker.clock, first_only=True)
        assert len(pilot.broker.requests) > seen and len(pilot.sent) == 1
        assert all(request.method == "GET" for request in pilot.broker.requests)


@pytest.mark.parametrize("failure,expected", [
    ("no_approval", "waiting_for_first_order_approval"),
    ("expired_hour", "waiting_h1_close"),
    ("above_limit", "first_order_above_approved_notional"),
    ("insufficient_grid", "first_stage_below_broker_minimum"),
    ("stale_market_term", "entry_evidence_expired"),
    ("manual_target", "account_blocked"),
    ("unknown_grant", None),
])
def test_h1_without_current_complete_money_and_consent_never_attempts(tmp_path, failure, expected):
    pilot = Pilot()
    if failure == "no_approval":
        pilot.approval = None
    if failure == "expired_hour":
        pilot.broker.wait(30)
    if failure == "above_limit":
        pilot.approval = replace(pilot.approval, max_planned_notional=D("99.99"))
    if failure == "insufficient_grid":
        pilot.broker.wallet.update(available="80", isolatedMaxAvailable="80")
    if failure == "unknown_grant":
        pilot.broker.wallet["grant"] = ""
    if failure == "stale_market_term":
        pilot.contract_clock_skew = timedelta(seconds=4.9)
    if failure == "manual_target":
        pilot.broker.positions = [position("BTCUSDT", qty="0.01", average="10000", margin="50")]
        pilot.broker.adjust_wallet("10000")
    with LiveOrderOutbox.open(tmp_path / "live.jsonl", scope=SCOPE, key=KEY, create=True) as journal:
        worker = pilot.worker(journal)
        if expected is None:
            with pytest.raises(ValueError):
                worker.once()
        else:
            assert worker.once() == expected
        assert journal.pending is None and not journal.has_attempts and pilot.sent == []


def test_live_https_sender_uses_exact_target_and_never_sends_altered_body(monkeypatch):
    class NativeResponse:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self, _):
            return b'{"code":"00000"}'

    class Opener:
        def open(self, request, *, timeout):
            assert timeout == 4
            sent.append((request.full_url, request.get_method(), request.data))
            return NativeResponse()

    sent = []
    command = buy()
    packet = sign_order(command, lease(), at=AT)
    monkeypatch.setattr("investalo_bitget.futures_live_order_transport.build_opener", lambda *_: Opener())
    response = send_live_market_order(command, packet)
    assert response.status == 200 and sent == [(packet.url, "POST", packet.body)]
    for altered in (replace(packet, body=b"{}"), replace(packet, method="GET"),
                    replace(packet, url="https://wrong.invalid/orders")):
        with pytest.raises(BitgetRejected):
            send_live_market_order(command, altered)
    assert len(sent) == 1


def test_first_owned_basket_can_reduce_only_after_pause_and_capital_change(tmp_path):
    pilot = Pilot()
    path = tmp_path / "live.jsonl"
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, create=True) as journal:
        worker = pilot.worker(journal)
        with pytest.raises(TimeoutError):
            worker.once()
        pilot.broker.wait(1)
        assert worker.once() == "first_basket_open"

        pilot.setup = replace(pilot.setup, account_status="paused", capital=D("90"), capital_revision=2)
        pilot.start = None
        pilot.approval = None
        pilot.last_price = "4400"
        with pytest.raises(TimeoutError):
            worker.once()
        exit_command = journal.pending
        assert exit_command.side == "sell" and exit_command.quantity == D(".01")
        assert exit_command.frozen_capital == pilot.sent[0].frozen_capital
        assert exit_command.placement()[1] == pilot.sent[1].placement()[1]
        checkpoint = journal.receipt

    pilot.broker.wait(1)
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=checkpoint) as recovered:
        assert pilot.worker(recovered).once() == "first_order_observed"
        assert recovered.pending is None
        close = recovered.trade_rows()[-1]
        assert close["closes_cycle"] and D(close["realized_pnl"]) == D("-56")
        assert len(pilot.sent) == 2
