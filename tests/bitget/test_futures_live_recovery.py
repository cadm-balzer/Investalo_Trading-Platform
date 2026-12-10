"""Original attempt, broker order detail, and independent execution evidence."""
from datetime import timedelta
from decimal import Decimal
import json

import pytest

from investalo_bitget.futures_live_recovery import LiveOrderRecoveryClient
from investalo_bitget.futures_live_targets import DETAIL, FILLS
from investalo_bitget.signing import Credentials
from investalo_bitget.transport import ReadResponse
from investalo_workers.bitget_live_outbox import LiveOrderOutbox

from test_futures_live_account import AT, BINDING, Broker, OWNER
from test_futures_live_outbox import KEY, SCOPE, buy, detail, lease

D = Decimal


def broker_for(order, change=None):
    class RecoveryBroker(Broker):
        def transport(self, packet):
            if packet.path not in (DETAIL, FILLS):
                return super().transport(packet)
            self.requests.append(packet)
            packet.validate()
            self.assert_read(packet)
            params = dict(packet.parameters)
            if packet.path == DETAIL:
                assert params["clientOid"] == order.client_oid
                return detail(order, self.clock, state="filled", baseVolume="0.01",
                              quoteVolume="100", priceAvg="10000", fee="-0.06")
            assert params["orderId"] == "71234567890" and params["symbol"] == order.symbol
            fill = dict(tradeId="228", symbol=order.symbol, side="buy", orderId=params["orderId"],
                        baseVolume="0.01", price="10000", quoteVolume="100", profit="0",
                        posMode="one_way_mode", cTime=str(int(AT.timestamp() * 1000)),
                        feeDetail=[dict(deduction="no", feeCoin="USDT", totalFee="-0.06")])
            cursor = params.get("idLessThan")
            rows = None if cursor else [fill if change is None else {**fill, **change}]
            return ReadResponse(200, json.dumps(dict(code="00000", requestTime=int(self.clock.timestamp() * 1000),
                                data=dict(fillList=rows, endId=None if cursor else "228"))).encode())

    broker = RecoveryBroker()
    broker.identity["authorities"] = ["coow", "cpow", "stor"]
    return broker


def client_for(broker):
    return LiveOrderRecoveryClient(Credentials("synthetic", "synthetic", "synthetic"), OWNER,
                                   transport=broker.transport, now=lambda: broker.clock, wait=broker.wait)


def test_restored_order_recovery_uses_same_read_write_key_with_gets_only(tmp_path):
    order = buy()
    broker = broker_for(order)
    sent = []
    journal = tmp_path / "pilot.jsonl"
    with LiveOrderOutbox.open(journal, scope=SCOPE, key=KEY, create=True) as outbox:
        outbox.dispatch(order, authorize=lambda _: "b" * 64, lease=lease(),
                        transport=sent.append, clock=lambda: broker.clock)
        receipt = outbox.receipt
    broker.wait(10)
    with LiveOrderOutbox.open(journal, scope=SCOPE, key=KEY, minimum=receipt) as restored:
        observation, evidence = restored.recover_executions(client=client_for(broker), owner=OWNER,
                                                             binding=BINDING, price_tick=D("0.1"))
        assert observation.native_id == "71234567890"
        assert (evidence.quantity, evidence.average_price, evidence.fee) == (D(".01"), D("10000"), D("-.06"))
        assert len(evidence.fills) == 1
        assert restored.receipt == receipt and restored.pending == order
    assert len(sent) == 1 and sent[0].method == "POST"
    assert [request.path for request in broker.requests][1:] == [DETAIL, FILLS, FILLS]
    assert all(request.method == "GET" for request in broker.requests)


@pytest.mark.parametrize("change", [{"orderId": "123"}, {"side": "sell"}, {"baseVolume": "0.009"},
                                    {"profit": "0.1"}, {"feeDetail": [{"feeCoin": "BTC", "totalFee": "-0.06"}]}])
def test_drifting_native_execution_does_not_settle(change):
    order = buy()
    broker = broker_for(order, change)
    broker.wait(1)
    with pytest.raises(ValueError):
        client_for(broker).recover_executions(OWNER, BINDING, order, attempted_at=AT, price_tick=D(".1"))


def test_fill_window_is_bounded_to_original_order_lifetime():
    order = buy()
    broker = broker_for(order)
    broker.clock = AT + timedelta(days=8)
    _, evidence = client_for(broker).recover_executions(OWNER, BINDING, order, attempted_at=AT, price_tick=D(".1"))
    assert evidence.quantity == D(".01")
    for request in broker.requests:
        if request.path == FILLS:
            window = dict(request.parameters)
            assert int(window["startTime"]) == int(AT.timestamp() * 1000)
            assert int(window["endTime"]) - int(window["startTime"]) == 1
