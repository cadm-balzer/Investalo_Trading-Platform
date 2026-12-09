"""Separate scoped Live AEAD, synthetic keys and fixed native read requests."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import unittest
from uuid import UUID

from investalo_bitget import Credentials
from investalo_bitget.futures_live_order import LiveOrderScope
from investalo_bitget.signing import FUTURES_PATH, INFO_PATH
from investalo_bitget.transport import ReadResponse
from investalo_credentials import AADBinding, EnvelopeRejected, KEKRing, open_envelope, seal
from investalo_credential_store.bitget_payload import encode_credentials
from investalo_credential_store.live_trading_secret import (
    LiveTradingSecretRejected, live_order_read_lease, open_live_trading_key, seal_live_trading_key, verify_live_trading_key,
)
from investalo_credential_store.models import OpenedCredential, StoredSnapshot

AT = datetime(2026, 12, 9, 19, tzinfo=timezone.utc)
RING = KEKRing((("fixture-live-wrap", bytes(range(32))),), active_version="fixture-live-wrap")
READ = Credentials("readonly-fixture", "readonly-secret", "readonly-pass")
TRADE = Credentials("trade-fixture", "trading-secret", "trading-pass")
SCOPE = LiveOrderScope(str(UUID(int=1)), str(UUID(int=2)), str(UUID(int=3)), str(UUID(int=4)), "123", None)
BINDING = AADBinding(tenant_id=UUID(int=1), user_id=UUID(int=2), platform_account_id=UUID(int=3),
                     connection_id=UUID(int=5), broker_uid="123", parent_uid=None, credential_revision=1)
PAYLOAD = encode_credentials(READ)
SEALED_READ = seal(PAYLOAD, BINDING, RING)
OPENED_READ = OpenedCredential(StoredSnapshot(BINDING, 1, SEALED_READ), PAYLOAD)


class LiveTradingSecretTests(unittest.TestCase):
    def verify(self, *, trade=TRADE, **patch):
        calls = []

        def transport(request):
            request.validate()
            self.assertEqual(request.method, "GET")
            self.assertFalse("paptrading" in request.headers)
            calls.append(request.path)
            if request.path == INFO_PATH:
                raw = {"userId": "123", "parentId": None, "authorities": ["coow", "cpow", "stor"],
                       "ips": "192.0.2.2", **patch}
            else:
                raw = [{"marginCoin": "USDT", "available": "10000", "accountEquity": "10000"}]
            return ReadResponse(200, json.dumps({"data": raw, "code": "00000",
                "requestTime": int(AT.timestamp() * 1000)}).encode())

        spec = verify_live_trading_key(scope=SCOPE, active_readonly=OPENED_READ, credentials=trade,
            egress_ip="192.0.2.2", transport=transport, trading_revision=1, clock=lambda: AT)
        self.assertEqual(calls, [INFO_PATH, FUTURES_PATH])
        return spec

    def test_address_permissions_and_envelope_domains_are_exact(self):
        spec = self.verify()
        envelope = seal_live_trading_key(TRADE, spec, RING)
        expires = AT + timedelta(seconds=30)
        self.assertEqual(open_live_trading_key(envelope, spec, RING, expires_at=expires).scope, SCOPE)
        with self.assertRaises(EnvelopeRejected):
            open_envelope(envelope, BINDING, RING)
        with self.assertRaises(LiveTradingSecretRejected):
            open_live_trading_key(SEALED_READ, spec, RING, expires_at=expires)
        with self.assertRaises(LiveTradingSecretRejected):
            open_live_trading_key(envelope, replace(spec, trading_revision=2), RING, expires_at=expires)
        with self.assertRaises(LiveTradingSecretRejected):
            seal_live_trading_key(READ, spec, RING)

    def test_recovery_can_read_without_a_trading_lease(self):
        expires = AT + timedelta(seconds=10)
        read = live_order_read_lease(scope=SCOPE, active_readonly=OPENED_READ, expires_at=expires)
        self.assertEqual(read.scope, SCOPE)
        self.assertEqual(read.expires_at, expires)
        with self.assertRaises(LiveTradingSecretRejected):
            live_order_read_lease(scope=replace(SCOPE, broker_uid="124"),
                                  active_readonly=OPENED_READ, expires_at=expires)

    def test_reject_foreign_key_and_missing_or_extra_rights(self):
        with self.assertRaises(LiveTradingSecretRejected):
            self.verify(trade=READ)
        for patch in ({"userId": "124"}, {"parentId": 0}, {"ips": "192.0.2.2,192.0.2.3"},
                      {"authorities": ["coor", "stor"]},
                      {"authorities": ["coow", "cpow", "stow"]},
                      {"authorities": ["coow", "cpow", "wtow"]}):
            with self.subTest(patch=patch), self.assertRaises(LiveTradingSecretRejected):
                self.verify(**patch)


if __name__ == "__main__":
    unittest.main()
