"""Native live plan placement, monotone move and financial recovery via its child order."""
from decimal import Decimal
import json

import pytest

from investalo_bitget.futures_live_targets import PLANS, PLAN_HISTORY
from investalo_bitget.futures_demo_signals import milliseconds
from investalo_credential_store.live_stop_transport import send_live_position_stop
from investalo_workers.bitget_live_outbox import LiveOrderOutbox
from test_bitget_live_h1_orders import Pilot, open_basket
from test_futures_live_outbox import KEY, SCOPE, lease
from test_futures_live_settlement import bill


class ProtectedPilot(Pilot):
    def __init__(self):
        super().__init__()
        self.plan = None
        self.history = None
        self.stop_requests = []
        original = self.broker.transport

        def transport(packet):
            parameters = dict(packet.parameters)
            if packet.path in (PLANS, PLAN_HISTORY) and parameters.get("planType") == "profit_loss":
                self.broker.requests.append(packet)
                packet.validate()
                row = self.history if packet.path == PLAN_HISTORY else self.plan
                if row is not None and parameters.get("idLessThan") is None:
                    return self.reply({"entrustedList": [row], "endId": row["orderId"]})
                return self.reply({"entrustedList": [], "endId": None})
            return original(packet)

        self.broker.transport = transport

    def worker(self, journal):
        runtime = super().worker(journal)

        def send_stop(_, stop, __):
            assert stop == journal.native_stop and not stop.confirmed
            self.stop_requests.append(stop)
            self.plan = {
                "clientOid": stop.client_oid, "orderId": "419", "symbol": stop.command.symbol,
                "triggerPrice": str(stop.trigger), "planStatus": "not_trigger", "planType": "pos_loss",
                "triggerType": "fill_price", "marginCoin": "USDT", "posMode": "one_way_mode",
                "marginMode": "isolated", "side": "sell", "posSide": "long", "executePrice": "0",
            }
            raise TimeoutError("lost stop reply")

        runtime.send_stop = send_stop
        return runtime

    def observe_sell(self, stop):
        broker = self.broker
        self.history = dict(self.plan, planStatus="executed", executeOrderId="71234567893")
        self.plan = None
        broker.native_order_id = "71234567893"
        broker.trade_bill_id = "515"
        broker.order = stop.command
        broker.event_at = broker.clock
        broker.cash_basis = Decimal(broker.wallet["accountEquity"]) - Decimal(broker.wallet["unrealizedPL"])
        broker.fill_price, broker.quote, broker.pnl, broker.fee = "10400", "104", "4", "-0.06"
        broker.clear_or_fill()
        funding = bill("516", "contract_settle_fee", "BTCUSDT", "-0.20", "0")
        funding["cTime"] = str(milliseconds(broker.clock))
        broker.bill_rows.append(funding)
        broker.adjust_wallet(str(broker.cash_basis + Decimal("3.74")))


def test_live_native_stop_recovers_lost_ack_raises_and_books_its_actual_child(tmp_path):
    pilot = ProtectedPilot()
    path = tmp_path / "live.jsonl"
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, create=True) as journal:
        worker = open_basket(pilot, journal)
        pilot.last_price = "10500"
        with pytest.raises(TimeoutError):
            worker.once()
        first = journal.native_stop
        assert first.trigger > Decimal("10000") and first.plan_id is None
        checkpoint = journal.receipt

    pilot.broker.wait(1)
    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=checkpoint) as journal:
        worker = pilot.worker(journal)
        assert worker.once() == "native_stop_active"
        assert journal.native_stop.confirmed and journal.native_stop.plan_id == "419"
        assert len(pilot.stop_requests) == 1
        # A larger native funding debit raises the required breakeven protection.
        pilot.broker.positions[0]["totalFee"] = "-4"
        pilot.broker.adjust_wallet("9995.94")
        pilot.broker.wait(1)
        with pytest.raises(TimeoutError):
            worker.once()
        modified = journal.native_stop
        assert modified.previous == first.trigger and modified.trigger > first.trigger
        assert modified.client_oid == first.client_oid and modified.plan_id == "419"
        assert worker.once() == "native_stop_active" and len(pilot.stop_requests) == 2
        confirmed = journal.native_stop

        pilot.broker.wait(1)
        pilot.last_price = "4000"
        pilot.observe_sell(confirmed)
        assert worker.once() == "native_stop_closed"
        assert journal.native_stop is None and journal.pending is None
        last = journal.trade_rows()[-1]
        assert last["side"] == "sell" and last["closes_cycle"] and Decimal(last["realized_pnl"]) == 4
        assert journal.settlements[-1][1].account_funding[0][1:] == ("BTCUSDT", Decimal("-0.20"))
        assert len(pilot.sent) == 1 and len(pilot.stop_requests) == 2
        checkpoint = journal.receipt

    with LiveOrderOutbox.open(path, scope=SCOPE, key=KEY, minimum=checkpoint) as journal:
        assert pilot.worker(journal).once() == "first_order_observed"
        assert journal.trade_rows()[-1] == last


def test_unconfirmed_live_stop_prevents_host_exit(tmp_path, monkeypatch):
    pilot = ProtectedPilot()
    with LiveOrderOutbox.open(tmp_path / "live.jsonl", scope=SCOPE, key=KEY, create=True) as journal:
        worker = open_basket(pilot, journal)
        pilot.last_price = "10500"
        with pytest.raises(TimeoutError):
            worker.once()
        class Reply:
            status = 200

            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self, _):
                return b'{"code":"00000"}'

        class Opener:
            @staticmethod
            def open(request, *, timeout):
                assert timeout == 4 and request.get_method() == "POST"
                assert request.full_url.endswith("/api/v2/mix/order/place-tpsl-order")
                assert "paptrading" not in {name.lower() for name, _ in request.header_items()}
                body = json.loads(request.data)
                assert (body["planType"], body["triggerType"], body["executePrice"], body["holdSide"]) == (
                    "pos_loss", "fill_price", "0", "buy")
                return Reply()

        monkeypatch.setattr("investalo_credential_store.live_stop_transport.build_opener", lambda *_: Opener())
        assert send_live_position_stop(lease(), journal.native_stop, pilot.broker.clock).status == 200
        pilot.plan = None
        pilot.last_price = "4000"
        assert worker.once() == "native_stop_pending"
        assert len(pilot.stop_requests) == 1 and len(pilot.sent) == 1
