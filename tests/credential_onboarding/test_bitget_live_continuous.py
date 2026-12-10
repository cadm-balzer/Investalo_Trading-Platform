"""Multiple H1 baskets, exchange-native exits, pause and original journal replay."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
import json

import pytest

from investalo_bitget.futures_demo_signals import milliseconds
from investalo_bitget.futures_live_targets import BILLS, DETAIL, FILLS, PLANS, PLAN_HISTORY
from investalo_workers.bitget_live_outbox import LiveOrderOutbox
from test_bitget_live_h1_orders import Pilot
from test_futures_live_account import AT
from test_futures_live_outbox import KEY, SCOPE, detail
from test_futures_live_settlement import bill, position

D = Decimal


class ParallelPilot(Pilot):
    def __init__(self):
        super().__init__()
        self.start = replace(self.start, symbols=("BTCUSDT", "ETHUSDT", "SOLUSDT"))
        self.approval = None
        self.orders, self.plans = {}, {}
        self.price = {}
        self.wallet_cash = D(10000)
        self.production_reads = self.broker.transport
        self.broker.transport = self.transport

    def market(self, target):
        result = super().market(target)
        data = json.loads(result.body)["data"]
        for row in data:
            if "lastPr" in row and row["symbol"] in self.price:
                row.update({key: self.price[row["symbol"]] for key in ("lastPr", "markPrice", "askPr")})
        return self.reply(data)

    def worker(self, journal):
        worker = super().worker(journal)
        worker.read_continuous = lambda _: self.start
        worker.send_stop = self.send_stop
        return worker

    def send(self, command, packet):
        assert packet.method == "POST" and packet.body == command.placement()[1]
        self.sent.append(command)
        self.fill(command, D(self.price.get(command.symbol, "10000")))
        raise TimeoutError("lost host order response")

    def fill(self, command, price):
        timestamp = milliseconds(self.broker.clock)
        native_id = str(800 + len(self.orders))
        quantity = command.quantity
        quote = quantity * price
        fee = -(quote * D(".0006"))
        pnl = D(0)
        if command.side == "buy":
            assert not command.before_quantity
            self.broker.positions.append(position(command.symbol, qty=str(quantity), average=str(price),
                margin=str(quote / 2), fee=str(-fee)))
        else:
            prior, = (row for row in self.broker.positions if row["symbol"] == command.symbol)
            self.broker.positions.remove(prior)
            pnl = quote - quantity * D(prior["openPriceAvg"])
        self.wallet_cash += fee + pnl
        self.broker.adjust_wallet(str(self.wallet_cash))
        source = bill(str(500 + len(self.orders)), command.side, command.symbol, str(pnl), str(fee))
        source["cTime"] = str(timestamp)
        self.broker.bill_rows.append(source)
        self.orders[native_id] = (command, quantity, price, quote, fee, pnl, timestamp)
        return native_id

    def send_stop(self, _, stop, __):
        symbol = stop.command.symbol
        self.plans[symbol] = dict(clientOid=stop.client_oid, orderId=str(310 + len(self.plans)), symbol=symbol,
            triggerPrice=str(stop.trigger), planStatus="not_trigger", planType="pos_loss", triggerType="fill_price",
            marginCoin="USDT", posMode="one_way_mode", marginMode="isolated", side="sell", posSide="long",
            executePrice="0")
        raise TimeoutError("lost native plan reply")

    def transport(self, packet):
        if packet.path not in (DETAIL, FILLS, BILLS, PLANS, PLAN_HISTORY):
            return self.production_reads(packet)
        self.broker.requests.append(packet)
        packet.validate()
        self.broker.assert_read(packet)
        query = dict(packet.parameters)
        continuing = "idLessThan" in query
        if packet.path == BILLS:
            rows = [row for row in self.broker.bill_rows if int(query["startTime"]) <= int(row["cTime"]) <= int(query["endTime"])]
            rows = [] if continuing else rows
            return self.reply(dict(bills=rows, endId=min((row["billId"] for row in rows), default=None)))
        if packet.path in (PLANS, PLAN_HISTORY):
            rows = [plan for plan in self.plans.values() if query.get("planType") == "profit_loss"
                    and (not query.get("symbol") or query["symbol"] == plan["symbol"])
                    and (plan["planStatus"] == "executed") == (packet.path == PLAN_HISTORY)]
            rows = [] if continuing else rows
            return self.reply(dict(entrustedList=rows, endId=min((row["orderId"] for row in rows), default=None)))
        native_id = query.get("orderId") or next(key for key, terms in self.orders.items()
                                                if terms[0].client_oid == query["clientOid"])
        command, quantity, price, quote, fee, pnl, timestamp = self.orders[native_id]
        if packet.path == DETAIL:
            return detail(command, self.broker.clock, cTime=str(timestamp), uTime=str(timestamp), orderId=native_id,
                          state="filled", baseVolume=str(quantity), quoteVolume=str(quote), priceAvg=str(price), fee=str(fee))
        fill = dict(tradeId=native_id, symbol=command.symbol, side=command.side, orderId=native_id, posMode="one_way_mode",
                    baseVolume=str(quantity), price=str(price), quoteVolume=str(quote), profit=str(pnl), cTime=str(timestamp),
                    feeDetail=[dict(deduction="no", feeCoin="USDT", totalFee=str(fee))])
        return self.reply(dict(fillList=None if continuing else [fill], endId=None if continuing else native_id))


def dispatch(worker):
    with pytest.raises(TimeoutError):
        worker.once()


def test_parallel_protection_batch_pause_and_fresh_cycle(tmp_path):
    pilot = ParallelPilot()
    path = tmp_path / "continuous.jsonl"
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, create=True) as journal:
        worker = pilot.worker(journal)
        dispatch(worker)
        pilot.broker.clock = AT + timedelta(hours=1, seconds=2)
        dispatch(worker)
        assert [command.symbol for command in pilot.sent] == ["BTCUSDT", "ETHUSDT"]
        pilot.broker.clock = AT + timedelta(hours=1, minutes=1)
        assert worker.once() == "running_waiting_h1"
        assert journal.open_symbols == ("BTCUSDT", "ETHUSDT")
        assert len({command.frozen_capital for command in pilot.sent}) == 1

        ongoing_start = pilot.start
        pilot.start = None
        pilot.price.update(BTCUSDT="10600", ETHUSDT="10600")
        dispatch(worker)
        pilot.broker.wait(2)
        dispatch(worker)
        pilot.broker.wait(2)
        assert worker.once() == "buys_paused_positions_managed"
        assert len(journal.native_stops) == 2 and all(stop.confirmed for stop in journal.native_stops)
        for stop in journal.native_stops:
            symbol = stop.command.symbol
            child = pilot.fill(stop.command, D("10400"))
            pilot.plans[symbol].update(planStatus="executed", executeOrderId=child)
        pilot.broker.wait(2)
        assert worker.once() == "order_settled"
        assert journal.open_symbols == () and journal.native_stops == ()
        assert [row["cycle"] for row in journal.trade_rows()] == [1, 1, 1, 1]
        assert sum(row["closes_cycle"] for row in journal.trade_rows()) == 2
        assert worker.once() == "waiting_for_continuous_start"
        checkpoint = journal.receipt

    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=checkpoint) as journal:
        pilot.start = ongoing_start
        pilot.price.clear()
        worker = pilot.worker(journal)
        pilot.broker.clock = AT + timedelta(hours=5, seconds=2)
        dispatch(worker)
        assert pilot.sent[-1].symbol == "BTCUSDT"
        pilot.broker.wait(40)
        worker.once()
        assert [row["cycle"] for row in journal.trade_rows() if row["symbol"] == "BTCUSDT"] == [1, 1, 2]
        assert journal.open_symbols == ("BTCUSDT",)
        assert len(pilot.sent) == 3


def test_native_stop_and_next_market_entry_recover_in_one_wallet_commit(tmp_path):
    pilot = ParallelPilot()
    path = tmp_path / "overlap.jsonl"
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, create=True) as journal:
        worker = pilot.worker(journal)
        dispatch(worker)
        pilot.broker.clock = AT + timedelta(minutes=1)
        pilot.price["BTCUSDT"] = "10600"
        dispatch(worker)
        pilot.broker.wait(2)
        assert worker.once() == "running_waiting_h1"
        stop, = journal.native_stops
        assert stop.confirmed

        pilot.start = replace(pilot.start, symbols=("ETHUSDT", "SOLUSDT", "LINKUSDT"))
        pilot.broker.clock = AT + timedelta(hours=1, seconds=2)
        dispatch(worker)
        assert journal.pending.symbol == "ETHUSDT" and journal.open_symbols == ("BTCUSDT",)
        child = pilot.fill(stop.command, D("10400"))
        pilot.plans["BTCUSDT"].update(planStatus="executed", executeOrderId=child)
        prefix = journal.receipt

    pilot.broker.wait(2)
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=prefix) as journal:
        worker = pilot.worker(journal)
        assert worker.once() == "order_settled"
        assert journal.pending is None and journal.native_stops == ()
        assert journal.open_symbols == ("ETHUSDT",)
        assert [(row["symbol"], row["side"]) for row in journal.trade_rows()] == [
            ("BTCUSDT", "buy"), ("ETHUSDT", "buy"), ("BTCUSDT", "sell")]
        assert len(pilot.sent) == 2
        receipt = journal.receipt
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=receipt) as journal:
        assert journal.receipt == receipt and journal.open_symbols == ("ETHUSDT",)
