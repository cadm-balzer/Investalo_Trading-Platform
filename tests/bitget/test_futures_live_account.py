"""Classic USDT-M scope, completeness and ownership with a synthetic broker."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from threading import Barrier
import unittest
from uuid import UUID

from investalo_bitget import AccountBinding, BitgetRejected, Credentials, OwnerContext
from investalo_bitget.futures_live_account import ClassicLiveAccountClient, LiveTradingKeyAccountClient, MAX_AGE
from investalo_bitget.futures_live_targets import CONFIG, ORDERS, PLANS, POSITIONS
from investalo_bitget.signing import FUTURES_PATH, INFO_PATH
from investalo_bitget.transport import ReadResponse
from investalo_trading.bitget_live_capital import LiveBasketReservation
from investalo_workers.bitget_live_admission import OwnedLiveBasket, assess_live_admission

D = Decimal
AT = datetime(2026, 12, 9, 19, tzinfo=timezone.utc)
SYMBOL = "BTCUSDT"
OWNER = OwnerContext(UUID(int=1), UUID(int=2))
BINDING = AccountBinding(OWNER, "123", None, expected_egress_ip="192.0.2.2")


def position(symbol, quantity, side="long"):
    return {"symbol": symbol, "marginCoin": "USDT", "holdSide": side,
            "leverage": "2", "total": quantity, "available": quantity, "locked": "0",
            "openPriceAvg": "100.00", "posMode": "one_way_mode", "marginMode": "isolated"}


class Broker:
    def __init__(self):
        self.clock = AT
        self.requests = []
        self.positions = []
        self.pending = {}
        self.wallet = {"marginCoin": "USDT", "assetMode": "single", "available": "10000",
                       "isolatedMaxAvailable": "10000", "accountEquity": "10000", "coupon": "0", "grant": "0"}
        self.config = {"marginCoin": "USDT", "posMode": "one_way_mode", "marginMode": "isolated",
                       "assetMode": "single", "isolatedLongLever": "2"}
        self.identity = {"userId": "123", "parentId": None, "authorities": ["stor", "coor"], "ips": "192.0.2.2"}
        self.offsets = {}

    def wait(self, duration):
        self.clock += timedelta(seconds=duration)

    def transport(self, signed):
        self.requests.append(signed)
        signed.validate()
        self.assert_read(signed)
        path = signed.path
        if path == INFO_PATH:
            data = self.identity
        elif path == FUTURES_PATH:
            data = [self.wallet]
        elif path == CONFIG:
            data = self.config
        elif path == POSITIONS:
            data = self.positions
        else:
            assert path in (ORDERS, PLANS)
            target = dict(signed.parameters)
            family = target.get("status", target.get("planType"))
            data = self.pending.get((family, target.get("idLessThan")),
                                    {"entrustedList": None, "endId": None})
        source_time = self.clock + self.offsets.get(signed.path, timedelta(0))
        return ReadResponse(200, json.dumps({"code": "00000", "data": data,
                                             "requestTime": int(source_time.timestamp() * 1000)}).encode())

    def assert_read(self, signed):
        assert signed.method == "GET"
        assert "paptrading" not in signed.headers

    def capture(self, client_type=ClassicLiveAccountClient):
        client = client_type(Credentials("fixture-key", "fixture-secret", "fixture-pass"),
                                         OWNER, transport=self.transport,
                                         now=lambda: self.clock, wait=self.wait)
        return client.capture(OWNER, BINDING, contract=SYMBOL)


class LiveAccountTests(unittest.TestCase):
    def test_numeric_contract_leverage_is_reported_without_changing_admission(self):
        broker = Broker()
        broker.identity["authorities"] = ["cpow", "coow", "stor"]
        broker.config.update(isolatedLongLever=10, posMode="hedge_mode")
        cohort = broker.capture(LiveTradingKeyAccountClient)
        self.assertEqual(cohort.contract.long_leverage, D("10"))
        result = assess_live_admission(cohort, binding=BINDING, now=broker.clock, capital=D("5000"),
                                       basket_limit=3, owned=(), unresolved_order=False)
        self.assertEqual(result.blockers, ("unsupported_contract_mode",))
        for invalid in (True, 2.5, -2):
            broker.config["isolatedLongLever"] = invalid
            with self.subTest(value=invalid), self.assertRaises(BitgetRejected):
                broker.capture(LiveTradingKeyAccountClient)

    def test_live_account_checks_can_use_the_trading_key_with_get_only(self):
        broker = Broker()
        broker.identity["authorities"] = ["cpow", "coow", "stor"]
        cohort = broker.capture(LiveTradingKeyAccountClient)
        self.assertEqual(cohort.wallet.available, D("10000"))
        self.assertEqual(len(broker.requests), 9)
        broker.identity["authorities"].append("wtow")
        with self.assertRaises(BitgetRejected):
            broker.capture(LiveTradingKeyAccountClient)

    def test_multicontract_cohort_overlaps_native_gets_with_same_expiry(self):
        broker = Broker()
        initial_reads = Barrier(3, timeout=2)
        contracts = ("BTCUSDT", "ETHUSDT", "LINKUSDT")

        def transport(request):
            if request.path in (FUTURES_PATH, POSITIONS) or (request.path == CONFIG and
                    dict(request.parameters)["symbol"] == contracts[0]):
                initial_reads.wait()
            return broker.transport(request)

        client = ClassicLiveAccountClient(Credentials("fixture-key", "fixture-secret", "fixture-pass"), OWNER,
                                          transport=transport, now=lambda: broker.clock, wait=broker.wait)
        snapshots = client.capture_contracts(OWNER, BINDING, contracts=contracts)
        self.assertEqual(tuple(snapshot.contract.symbol for snapshot in snapshots), contracts)
        self.assertTrue(all(snapshot.expires_at == AT + MAX_AGE for snapshot in snapshots))
        self.assertEqual(len(broker.requests), 11)
        self.assertEqual(len({snapshot.response_hashes for snapshot in snapshots}), 1)

    def test_other_contracts_can_be_used_personally_and_restrict_free_margin(self):
        broker = Broker()
        broker.positions = [position("LINKUSDT", "30", "short")]
        broker.wallet["isolatedMaxAvailable"] = "4000.000000009"
        broker.pending["normal_plan", None] = {"endId": "125",
            "entrustedList": [{"symbol": "LINKUSDT", "orderId": "125"}]}
        view = broker.capture()
        self.assertEqual(len(broker.requests), 10)  # identity, wallet, positions, contract, five families, next page
        self.assertEqual(view.expires_at, AT + MAX_AGE)
        out = assess_live_admission(view, binding=BINDING, now=broker.clock, capital=D("5000"),
                                    basket_limit=3, owned=(), unresolved_order=False)
        self.assertEqual(out.blockers, ())
        self.assertEqual(out.new_basket_capital, D("1333.33333333"))

    def test_existing_manual_position_or_trigger_blocks_only_its_contract(self):
        for broker, exposure in (
            (Broker(), {"position": position(SYMBOL, "0.1")}),
            (Broker(), {"trigger": {"symbol": SYMBOL, "orderId": "125"}}),
        ):
            if "position" in exposure:
                broker.positions = [exposure["position"]]
            else:
                broker.pending["profit_loss", None] = {"endId": "125", "entrustedList": [exposure["trigger"]]}
            result = assess_live_admission(broker.capture(), binding=BINDING, now=broker.clock, capital=D("5000"),
                                           basket_limit=3, owned=(), unresolved_order=False)
            self.assertEqual(result.blockers, ("manual_contract_activity",))
            self.assertIsNone(result.new_basket_capital)

    def test_active_basket_is_never_reassigned_after_capital_change(self):
        broker = Broker()
        broker.positions = [position("ETHUSDT", "2")]
        owned = (OwnedLiveBasket("ETHUSDT", D("2"), D("100"), D("0.01"),
                               LiveBasketReservation(D("2000"), D("1800"))),)
        view = broker.capture()
        result = assess_live_admission(view, binding=BINDING, now=broker.clock, capital=D("1500"),
                                       basket_limit=3, owned=owned, unresolved_order=False)
        self.assertEqual(result.new_basket_capital, D("0"))
        self.assertEqual(owned[0].reservation.total, D("2000"))
        broker.positions = [position("ETHUSDT", "3")]
        result = assess_live_admission(broker.capture(), binding=BINDING, now=broker.clock, capital=D("5000"),
                                       basket_limit=3, owned=owned, unresolved_order=True)
        self.assertEqual(result.blockers, ("order_reconciliation", "owned_position_drift"))

    def test_incomplete_pending_pagination_and_stale_cohort_are_rejected(self):
        broker = Broker()
        broker.pending["live", None] = {"endId": None,
            "entrustedList": [{"symbol": SYMBOL, "orderId": "125", "status": "live"}]}
        with self.assertRaises(BitgetRejected):
            broker.capture()
        broker = Broker()
        broker.offsets[POSITIONS] = -timedelta(seconds=6)
        with self.assertRaises(BitgetRejected):
            broker.capture()
        broker = Broker()
        view = broker.capture()
        with self.assertRaises(BitgetRejected):
            assess_live_admission(view, binding=BINDING, now=view.expires_at, capital=D("5000"),
                                  basket_limit=3, owned=(), unresolved_order=False)

    def test_wrong_egress_and_missing_wallet_scope_fail_closed(self):
        broker = Broker()
        broker.identity["ips"] += ",192.0.2.3"
        with self.assertRaises(BitgetRejected):
            broker.capture()
        self.assertEqual(len(broker.requests), 1)
        broker = Broker()
        del broker.wallet["grant"]
        view = broker.capture()
        out = assess_live_admission(view, binding=BINDING, now=broker.clock, capital=D("5000"),
                                    basket_limit=3, owned=(), unresolved_order=False)
        self.assertEqual(out.blockers, ("wallet_margin_unconfirmed",))
        wrong = replace(BINDING, expected_uid="456")
        with self.assertRaises(BitgetRejected):
            assess_live_admission(view, binding=wrong, now=broker.clock, capital=D("5000"),
                                  basket_limit=3, owned=(), unresolved_order=False)


if __name__ == "__main__":
    unittest.main()
