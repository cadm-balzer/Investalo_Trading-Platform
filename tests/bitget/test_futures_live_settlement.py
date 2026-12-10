"""Financial recovery through signed GETs and the actual private outbox."""
from contextlib import contextmanager
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
import json
from types import SimpleNamespace
from uuid import UUID

import pytest

from investalo_bitget.futures_live_account import LiveTradingKeyAccountClient
from investalo_bitget.futures_live_recovery import LiveOrderRecoveryClient
from investalo_bitget.futures_live_settlement import LiveMoneyBaseline, LiveMoneyCancellation
from investalo_bitget.futures_live_targets import BILLS, DETAIL, FILLS
from investalo_bitget.signing import Credentials
from investalo_bitget.transport import ReadResponse
from investalo_workers.bitget_live_h1 import LiveH1Observer, LiveSetup
from investalo_workers.bitget_live_h1_reconciliation import LiveH1Reconciliation
from investalo_workers.bitget_live_outbox import LiveOrderOutbox

from test_futures_live_account import AT, BINDING, Broker, OWNER
from test_futures_live_outbox import KEY, SCOPE, buy, detail, lease

D = Decimal


def position(symbol, *, qty, average, margin, funding="0", fee="0", pnl="0"):
    return dict(symbol=symbol, marginCoin="USDT", holdSide="long", posMode="one_way_mode", marginMode="isolated",
                total=qty, available=qty, locked="0", openPriceAvg=average, leverage="2", marginSize=margin,
                totalFee=funding, deductedFee=fee, achievedProfits=pnl, openDelegateSize="0",
                assetMode="single", autoMargin="off")


def bill(id, kind, symbol, amount, fee):
    return dict(billId=id, businessType=kind, symbol=symbol, coin="USDT", amount=amount, fee=fee,
                feeByCoupon="0", cTime=str(int(AT.timestamp() * 1000)))


class FinancialBroker(Broker):
    def __init__(self, order, *, zero=False, foreign_funding=False, full_exit=False):
        super().__init__()
        self.order, self.zero = order, zero
        self.event_at = AT
        self.allow_blank_grant = False
        self.native_order_id = "71234567890"
        self.trade_bill_id = "512"
        self.cash_basis = D("10000")
        self.clock = AT - timedelta(seconds=1)
        self.identity["authorities"] = ["coow", "cpow", "stor"]
        self.other = foreign_funding
        self.bill_rows = []
        self.fill_price, self.fill_quantity, self.quote, self.fee, self.pnl = "10000", "0.01", "100", "-0.06", "0"
        if order.side == "sell":
            self.fill_price, self.fill_quantity, self.quote, self.fee, self.pnl = "11000", "0.004", "44", "-0.04", "4"
        if full_exit:
            self.fill_quantity, self.quote, self.fee, self.pnl = "0.01", "110", "-0.07", "10"
        self.reset_before()

    def reset_before(self):
        self.positions = []
        if self.order.side == "sell":
            self.positions.append(position("BTCUSDT", qty="0.01", average="10000", margin="50", fee="0.06"))
        if self.other:
            self.positions.append(position("ETHUSDT", qty="2", average="15", margin="15", fee="0.01"))
        self.adjust_wallet("10000")

    def adjust_wallet(self, cash):
        self.wallet.update(accountEquity=str(D(cash) + D("2.13")), unrealizedPL="2.13",
                           isolatedMargin=str(sum(D(p["marginSize"]) for p in self.positions)),
                           crossedMargin="0", locked="0")

    def clear_or_fill(self):
        if self.zero:
            return
        if self.order.side == "buy":
            own = position("BTCUSDT", qty="0.01", average="10000", margin="50", fee="0.06")
        else:
            own = position("BTCUSDT", qty="0.006", average="10000", margin="30", fee="0.10", pnl="4")
        self.positions = [] if self.order.side == "sell" and D(self.fill_quantity) == self.order.quantity else [own]
        self.bill_rows = [bill(self.trade_bill_id, self.order.side, "BTCUSDT", self.pnl, self.fee)]
        cash = self.cash_basis + D(self.pnl) + D(self.fee)
        if self.other:
            self.positions.append(position("ETHUSDT", qty="2", average="15", margin="15", fee="0.01", funding="-0.20"))
            self.bill_rows.append(bill("511", "contract_settle_fee", "ETHUSDT", "-0.20", "0"))
            cash -= D("0.20")
        for row in self.bill_rows:
            row["cTime"] = str(int(self.event_at.timestamp() * 1000))
        self.adjust_wallet(str(cash))

    def transport(self, packet):
        if packet.path not in (DETAIL, FILLS, BILLS):
            return super().transport(packet)
        self.requests.append(packet)
        packet.validate()
        self.assert_read(packet)
        target = dict(packet.parameters)
        if packet.path == DETAIL:
            assert target == {"productType": "USDT-FUTURES", "symbol": self.order.symbol,
                              **({"orderId": self.native_order_id} if "orderId" in target
                                 else {"clientOid": self.order.client_oid})}
            timestamp = str(int(self.event_at.timestamp() * 1000))
            if self.zero:
                return detail(self.order, self.clock, cTime=timestamp, uTime=timestamp, orderId=self.native_order_id)
            return detail(self.order, self.clock, cTime=timestamp, uTime=timestamp, orderId=self.native_order_id, state="filled" if D(self.fill_quantity) == self.order.quantity else "canceled",
                          baseVolume=self.fill_quantity, quoteVolume=self.quote, priceAvg=self.fill_price, fee=self.fee)
        cursor = target.get("idLessThan")
        if packet.path == FILLS:
            assert target["orderId"] == self.native_order_id
            fill = dict(tradeId="228", symbol=self.order.symbol, side=self.order.side, orderId=target["orderId"],
                        baseVolume=self.fill_quantity, price=self.fill_price, quoteVolume=self.quote, profit=self.pnl,
                        posMode="one_way_mode", cTime=str(int(self.event_at.timestamp() * 1000)),
                        feeDetail=[dict(deduction="no", feeCoin="USDT", totalFee=self.fee)])
            data = dict(fillList=None if cursor else [fill], endId=None if cursor else "228")
        else:
            assert target["onlyFunding"] == "no"
            data = dict(bills=[] if cursor else self.bill_rows,
                        endId=None if cursor or not self.bill_rows else min(r["billId"] for r in self.bill_rows))
        return ReadResponse(200, json.dumps(dict(code="00000", requestTime=int(self.clock.timestamp() * 1000),
                                                data=data)).encode())

    def client(self):
        return LiveOrderRecoveryClient(Credentials("synthetic", "synthetic", "synthetic"), OWNER,
            transport=self.transport, now=lambda: self.clock, wait=self.wait,
            monotonic=lambda: (self.clock - AT).total_seconds(), allow_blank_grant=self.allow_blank_grant)


def attempted(path, order, broker, *, cycle=3):
    snapshot = broker.client().capture_money(OWNER, BINDING, SCOPE)
    broker.clock = AT
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, create=True) as journal:
        def lose_ack(packet):
            assert packet.method == "POST" and b"money_baseline" in path.read_bytes()
            raise TimeoutError()
        with pytest.raises(TimeoutError):
            journal.dispatch(order, authorize=lambda _: "b" * 64, lease=lease(), transport=lose_ack,
                             clock=lambda: broker.clock, money_baseline=LiveMoneyBaseline(snapshot, D("0.1"), cycle))
        return journal.receipt


@pytest.mark.parametrize("side,funding", [("buy", False), ("buy", True), ("sell", True)])
def test_money_is_reconciled_once_after_lost_ack_and_original_restore(tmp_path, side, funding):
    order = buy(side=side, before_quantity=D(".01") if side == "sell" else D("0"))
    broker = FinancialBroker(order, foreign_funding=funding)
    path = tmp_path / "live.jsonl"
    original = attempted(path, order, broker)
    broker.wait(2)
    broker.clear_or_fill()
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=original) as journal:
        result = journal.settle_money(client=broker.client(), owner=OWNER, binding=BINDING)
        assert journal.pending is None and journal.settlements == ((order, result),)
        assert result.margin_delta == (D("50") if side == "buy" else D("-20"))
        assert result.realized_pnl == (D(0) if side == "buy" else D("4"))
        assert result.fee == D(broker.fee)
        assert tuple((symbol, amount) for _, symbol, amount in result.account_funding) == (
            (("ETHUSDT", D("-.20")),) if funding else ())
        checkpoint = journal.receipt
        with pytest.raises(ValueError):
            journal.settle_money(client=broker.client(), owner=OWNER, binding=BINDING)
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=checkpoint) as restored:
        assert restored.settlements == ((order, result),) and restored.pending is None
        assert restored.trade_rows() == (dict(native_order_digest=result.native_order_digest,
            symbol="BTCUSDT", side=side, executed_at=AT.isoformat(), quantity=broker.fill_quantity,
            price=broker.fill_price, fee=broker.fee, realized_pnl=broker.pnl if side == "sell" else None,
            cycle=3, closes_cycle=False),)
        assert all(packet.method == "GET" for packet in broker.requests)
        assert sum(packet.path == BILLS for packet in broker.requests) == 2


@pytest.mark.parametrize("failure", ["wallet", "margin", "manual", "missing_bill"])
def test_disagreement_keeps_original_attempt_pending(tmp_path, failure):
    order = buy()
    broker = FinancialBroker(order)
    path = tmp_path / "live.jsonl"
    original = attempted(path, order, broker)
    broker.wait(2)
    broker.clear_or_fill()
    if failure == "wallet":
        broker.wallet["accountEquity"] = "10002.15"
    elif failure == "margin":
        broker.positions[0]["marginSize"] = "50.1"
        broker.wallet["isolatedMargin"] = "50.1"
    elif failure == "manual":
        broker.bill_rows.append(bill("511", "sell", "ETHUSDT", "0", "0"))
    else:
        broker.bill_rows = []
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=original) as journal:
        with pytest.raises(ValueError):
            journal.settle_money(client=broker.client(), owner=OWNER, binding=BINDING)
        assert journal.receipt == original and journal.pending == order and journal.settlements == ()


def test_flat_unfilled_cancellation_has_no_trade_record(tmp_path):
    order = buy()
    broker = FinancialBroker(order, zero=True)
    path = tmp_path / "live.jsonl"
    original = attempted(path, order, broker)
    broker.wait(2)
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=original) as journal:
        result = journal.settle_money(client=broker.client(), owner=OWNER, binding=BINDING)
        assert type(result) is LiveMoneyCancellation
        assert journal.pending is None and journal.settlements == ()
        checkpoint = journal.receipt
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=checkpoint) as restored:
        assert restored.pending is None and restored.trade_rows() == ()


def test_flat_confirmed_exit_closes_the_durable_cycle(tmp_path):
    order = buy(side="sell", before_quantity=D(".01"))
    broker = FinancialBroker(order, full_exit=True)
    path = tmp_path / "live.jsonl"
    original = attempted(path, order, broker)
    broker.wait(2)
    broker.clear_or_fill()
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=original) as journal:
        result = journal.settle_money(client=broker.client(), owner=OWNER, binding=BINDING)
        assert result.margin_delta == D("-50") and result.remaining_quantity == 0
        assert journal.trade_rows()[0]["closes_cycle"] is True


def test_restored_basket_reserves_its_frozen_capital_and_other_contracts_stay_independent(tmp_path):
    order = buy(frozen_capital=D("1600"))
    broker = FinancialBroker(order)
    path = tmp_path / "live.jsonl"
    original = attempted(path, order, broker, cycle=1)
    broker.wait(2)
    broker.clear_or_fill()
    broker.wallet.update(available="4000", isolatedMaxAvailable="4000")
    client = LiveTradingKeyAccountClient(Credentials("synthetic", "synthetic", "synthetic"), OWNER,
        transport=broker.transport, now=lambda: broker.clock, wait=broker.wait,
        monotonic=lambda: (broker.clock - AT).total_seconds())

    def admit(journal, symbol, capital="9000"):
        broker.wait(1)
        cohort = client.capture(OWNER, BINDING, contract=symbol)
        return journal.assess_admission(cohort, binding=BINDING, now=broker.clock,
                                        capital=D(capital), basket_limit=3)

    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=original) as journal:
        assert admit(journal, "ETHUSDT").blockers == ("order_reconciliation",)
        journal.settle_money(client=broker.client(), owner=OWNER, binding=BINDING)
        settled = journal.receipt
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=settled) as restored:
        assert admit(restored, "ETHUSDT").new_basket_capital == D("1225")
        assert admit(restored, "ETHUSDT", capital="1500").new_basket_capital == D(0)
        assert admit(restored, "BTCUSDT", capital="1500").blockers == ()
        broker.positions.append(position("ETHUSDT", qty="2", average="15", margin="15"))
        assert admit(restored, "ETHUSDT").blockers == ("manual_contract_activity",)
        assert admit(restored, "SOLUSDT").new_basket_capital == D("1225")
        broker.positions[0].update(total="0.02", available="0.02")
        assert admit(restored, "SOLUSDT").blockers == ("owned_position_drift",)


def test_h1_recovery_blocks_commit_if_key_changes_during_original_gets(tmp_path):
    order = buy()
    broker = FinancialBroker(order)
    path = tmp_path / "live.jsonl"
    original = attempted(path, order, broker, cycle=1)
    broker.wait(2)
    broker.clear_or_fill()
    setup = LiveSetup("ready", UUID(SCOPE.trading_connection_id), 1, 1, D("50"), 1)
    readings = iter((setup, setup, replace(setup, credential_revision=2, storage_version=2)))
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=original) as journal:
        recovery = LiveH1Reconciliation(account_id=UUID(SCOPE.account_id), outbox=journal,
            read_setup=readings.__next__, account_client=lambda _: (broker.client(), BINDING))
        with pytest.raises(ValueError, match="key changed during live order recovery"):
            recovery.restore_activity()
        assert journal.receipt == original and journal.pending == order and journal.trade_rows() == ()
    assert any(packet.path == DETAIL for packet in broker.requests)
    assert all(packet.method == "GET" for packet in broker.requests)


def test_h1_recovery_republishes_committed_fills_after_lost_database_ack(tmp_path):
    order = buy()
    broker = FinancialBroker(order)
    path = tmp_path / "live.jsonl"
    original = attempted(path, order, broker, cycle=1)
    broker.wait(2)
    broker.clear_or_fill()
    setup = LiveSetup("paused", UUID(SCOPE.trading_connection_id), 1, 1, D("35"), 2)
    writes = []

    def write(sql, params):
        account, connection, rows = params
        assert sql.startswith("SELECT platform.record_bitget_live_trade_fills(")
        assert (str(account), str(connection)) == (SCOPE.account_id, SCOPE.trading_connection_id)
        writes.append(tuple(rows.obj))
        return SimpleNamespace(fetchone=lambda: (len(rows.obj),))

    @contextmanager
    def publish_connection():
        yield SimpleNamespace(execute=write)
        if len(writes) == 1:
            raise OSError("database commit acknowledgement lost")

    def recover(journal, client):
        return LiveH1Reconciliation(account_id=UUID(SCOPE.account_id), outbox=journal,
            read_setup=lambda: setup, account_client=client, publish_connect=publish_connection)

    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=original) as journal:
        restored = recover(journal, lambda _: (broker.client(), BINDING))
        warmup = SimpleNamespace(collect=lambda *_: pytest.fail("recover existing order before consulting H1 market"))
        observer = LiveH1Observer(warmup=warmup, market=None, read_setup=lambda: setup,
                                  account_client=restored.account_client, clock=lambda: broker.clock,
                                  reconciliation=restored)
        with pytest.raises(OSError, match="commit acknowledgement lost"):
            observer.observe(symbols=("BTCUSDT", "ETHUSDT", "LINKUSDT"), basket_limit=3)
        assert journal.pending is None and len(journal.trade_rows()) == 1
        committed = journal.receipt
    request_count = len(broker.requests)
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=committed) as journal:
        worker = recover(journal, lambda _: pytest.fail("a settled order never needs another broker request"))
        worker.restore_activity()
        worker.restore_activity()
        assert writes == [journal.trade_rows(), journal.trade_rows()]
        assert journal.receipt == committed and worker.published == 1
    assert len(broker.requests) == request_count
