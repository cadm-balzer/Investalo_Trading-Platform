"""Actual private journal files with a synthetic native transport."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
import json
from pathlib import Path
import tempfile
import unittest
from uuid import UUID, uuid4

from investalo_bitget.futures_live_order import (
    LiveMarketLimits, LiveOrderCommand, LiveOrderReadCredential, LiveOrderScope, LiveTradingCredential,
)
from investalo_bitget.transport import ReadResponse
from investalo_bitget.signing import Credentials
from investalo_workers.bitget_live_outbox import LiveOrderOutbox
from investalo_trading.futures_replay_journal import JournalCommitUnknown
from test_futures_live_account import AT, BINDING, Broker, OWNER

D = Decimal
SCOPE = LiveOrderScope(str(OWNER.tenant_id), str(OWNER.user_id), str(UUID(int=3)), str(UUID(int=4)), "123", None)
KEY = bytes(range(32))


def buy(**updates):
    return replace(LiveOrderCommand(
        SCOPE, str(uuid4()), "BTCUSDT", "buy", D("0.01"), D("0"),
        LiveMarketLimits("BTCUSDT", D("0.001"), D("0.001"), D("5"), D("220")),
        D("10000"), D("1666.66666666"), 1, 1, "a" * 64, AT + timedelta(seconds=5),
    ), **updates)


def lease():
    return LiveTradingCredential(SCOPE, 1, Credentials("synthetic-write-api", "synthetic-key", "synthetic-pass"),
                                 AT + timedelta(hours=2))


def read_lease():
    return LiveOrderReadCredential(SCOPE, Credentials("synthetic-read-api", "synthetic-key", "synthetic-pass"),
                                   AT + timedelta(hours=2))


def detail(command, now, **changes):
    ms = str(int(AT.timestamp() * 1000))
    native = {
        "cTime": ms, "uTime": ms, "symbol": command.symbol, "clientOid": command.client_oid,
        "marginCoin": "USDT", "marginMode": "isolated", "posMode": "one_way_mode", "posSide": "net",
        "orderType": "market", "side": command.side, "reduceOnly": "YES" if command.side == "sell" else "NO",
        "leverage": "2", "size": str(command.quantity), "state": "canceled", "baseVolume": "0",
        "priceAvg": "", "fee": "0", "orderId": "71234567890",
    }
    native.update(changes)
    return ReadResponse(200, json.dumps({"code": "00000", "requestTime": int(now.timestamp() * 1000),
                                         "data": native}).encode())


class LiveOutboxTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "live.jsonl"
        self.packets = []
        self.broker = Broker()

    def journal(self, **kwargs):
        return LiveOrderOutbox.open(self.path, scope=SCOPE, key=KEY, **kwargs)

    def submit(self, journal, order, send, *, authorize=lambda order: "b" * 64):
        return journal.dispatch(order, authorize=authorize, lease=lease(), transport=send, clock=lambda: self.broker.clock)

    def test_market_limits_cannot_be_inferred_from_demo_or_ignored(self):
        source = {"symbol": "BTCUSDT", "symbolStatus": "normal", "sizeMultiplier": "0.0001",
                  "minTradeNum": "0.0001", "minTradeUSDT": "5", "maxMarketOrderQty": "220"}
        limits = LiveMarketLimits.from_contract(source, "BTCUSDT")
        self.assertEqual(buy(limits=limits).limits.market_maximum, D("220"))
        with self.assertRaises(ValueError):
            LiveMarketLimits.from_contract({**source, "maxMarketOrderQty": ""}, "BTCUSDT")
        with self.assertRaises(ValueError):
            buy(quantity=D("221"), limits=limits)
        with self.assertRaises(ValueError):
            buy(frozen_capital=D("40"))
        with self.assertRaises(ValueError):
            buy(limits=replace(limits, symbol="ETHUSDT"))

    def test_restart_after_lost_ack_only_queries_original_client_oid(self):
        order = buy()
        with self.journal(create=True) as journal:
            def send(packet):
                self.assertIn(order.command_id.encode(), self.path.read_bytes())
                self.packets.append(packet)
                raise TimeoutError()
            with self.assertRaises(TimeoutError):
                self.submit(journal, order, send)
            checkpoint = journal.receipt
        self.broker.wait(10)
        with self.journal(minimum=checkpoint) as restored:
            with self.assertRaises(ValueError):
                self.submit(restored, buy(), self.packets.append)

            def status(packet):
                self.packets.append(packet)
                return detail(order, self.broker.clock, state="filled", baseVolume="0.01", priceAvg="100", fee="-0.001")
            with self.assertRaises(ValueError):
                restored.recover(lease=lease(), transport=status, clock=lambda: self.broker.clock)
            observed = restored.recover(lease=read_lease(), transport=status, clock=lambda: self.broker.clock)
            self.assertEqual(observed.quantity, D("0.01"))
            self.assertEqual(restored.pending, order)
            self.assertEqual(restored.receipt, checkpoint)
        self.assertEqual([packet.method for packet in self.packets], ["POST", "GET"])
        self.assertIn("clientOid=" + order.client_oid, self.packets[-1].url)
        self.assertTrue(all("paptrading" not in packet.headers for packet in self.packets))
        self.assertEqual(json.loads(self.packets[0].body)["reduceOnly"], "NO")
        self.assertEqual(self.packets[-1].headers["ACCESS-KEY"], "synthetic-read-api")

    def test_unfilled_cancellation_releases_only_with_its_later_account_evidence(self):
        order = buy()
        with self.journal(create=True) as journal:
            with self.assertRaises(ValueError):
                journal.dispatch(order, authorize=lambda _: "b" * 64, lease=read_lease(),
                                 transport=self.packets.append, clock=lambda: self.broker.clock)
            self.submit(journal, order, self.packets.append)
            self.broker.wait(1)
            clock = lambda: self.broker.clock
            get = lambda _: detail(order, self.broker.clock)
            journal.cancel_unfilled(lease=read_lease(), transport=get, capture=lambda _: self.broker.capture(),
                                    binding=BINDING, clock=clock)
            self.assertIsNone(journal.pending)
            checkpoint = journal.receipt
        with self.journal(minimum=checkpoint) as restored:
            self.assertIsNone(restored.pending)
            with self.assertRaises(ValueError):
                self.submit(restored, order, self.packets.append)
            second = buy(side="sell", before_quantity=D("0.01"))
            self.submit(restored, second, self.packets.append)
            self.assertEqual(json.loads(self.packets[-1].body)["reduceOnly"], "YES")

    def test_changed_consent_keeps_attempt_without_sending(self):
        order = buy()
        with self.journal(create=True) as journal:
            checks = iter(["b" * 64, "c" * 64])
            with self.assertRaises(ValueError):
                self.submit(journal, order, self.packets.append, authorize=lambda _: next(checks))
            self.assertEqual(journal.pending, order)
            self.assertFalse(self.packets)

    def test_original_checkpoint_prevents_restoring_a_truncated_prefix(self):
        with self.journal(create=True) as journal:
            prefix = self.path.read_bytes()
            self.submit(journal, buy(), self.packets.append)
            checkpoint = journal.receipt
        self.path.write_bytes(prefix)
        with self.assertRaises(ValueError):
            self.journal(minimum=checkpoint)
        with self.assertRaises(ValueError):
            LiveOrderOutbox.open(self.path, scope=SCOPE, key=bytes(32))

    def test_replaced_inode_and_wrong_order_identity_fail_closed(self):
        order = buy()
        with self.journal(create=True) as journal:
            self.submit(journal, order, self.packets.append)
            with self.assertRaises(ValueError):
                journal.recover(lease=read_lease(), transport=lambda _: detail(order, AT, clientOid="other"),
                                clock=lambda: AT)
            self.path.rename(self.path.with_suffix(".moved"))
            with self.assertRaises(JournalCommitUnknown):
                _ = journal.pending


if __name__ == "__main__":
    unittest.main()
