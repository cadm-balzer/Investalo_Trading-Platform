"""Private production-market H1 and pilot-account monitor."""
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import sys
import time

import psycopg

from investalo_bitget import AccountBinding, OwnerContext
from investalo_bitget.futures_demo_signals import SYMBOLS
from investalo_bitget.futures_demo_warmup import LiveWarmupSource
from investalo_bitget.futures_live_order import LiveTradingCredential
from investalo_bitget.futures_live_order_transport import send_live_market_order
from investalo_bitget.futures_live_recovery import LiveOrderRecoveryClient
from investalo_bitget.futures_live_settlement import check_live_scope
from investalo_bitget.transport import HTTPSReadTransport
from investalo_credentials import KEKRing
from investalo_workers.bitget_live_h1 import LiveH1Observer, LiveSetup
from investalo_workers.bitget_live_h1_orders import LiveH1FirstOrder
from investalo_workers.bitget_live_h1_reconciliation import LiveH1Reconciliation
from investalo_workers.bitget_live_start import LiveStartReceipt

from .bitget_live_read_runtime import ROOT, LOGIN, KEY_VERSION, PG_CA, _configuration
from .bitget_payload import decode_credentials
from .demo_h1_market import LiveH1MarketSource
from .demo_h1_runtime import atomic
from .development_runtime import _read
from .futures_credential_store import FuturesCredentialStore
from .models import StoreContext
from .passkey_request_assertion import LIVE_FUTURES_KEY_MODE

STATE = Path("/run/bitget-live-h1-state")
STATUS = "investalo-bitget-live-h1-observation/1"


def clock():
    return datetime.now(timezone.utc)


class LiveH1Runtime:
    def __init__(self, *, outbox=None, publish_connect=None, read_first_approval=None):
        if (os.geteuid() != 10003 or os.getenv("BITGET_LIVE_H1_OBSERVER") != "1"
                or any(name.startswith("PG") for name in os.environ)):
            raise ValueError("private live H1 observer disabled")
        if publish_connect is not None and outbox is None:
            raise ValueError("a restored live outbox is required to publish trades")
        if read_first_approval is not None and (outbox is None or publish_connect is None):
            raise ValueError("first live order requires a restored journal and its scoped publisher")
        index = STATE.lstat()
        if STATE.is_symlink() or index.st_uid != 10003 or index.st_mode & 0o7777 != 0o700:
            raise ValueError("private live observation directory required")
        self.raw = _read(ROOT + "/config", limit=4096)
        self.config = _configuration(self.raw)
        self.owner = OwnerContext(self.config["tenant_id"], self.config["user_id"])
        self.account = self.config["account_id"]
        self.password = _read(ROOT + "/database-password", limit=64, exact=64).decode("ascii")
        _read(PG_CA, limit=32768, owner=None, mode=0o444)
        key = self._pinned("kek", self.config["kek_sha256"])
        self.status_key = _read("/run/bitget-live-h1-status-key", limit=32, exact=32)
        context = StoreContext(tenant_id=self.owner.tenant_id, user_id=self.owner.user_id,
                               expected_login_role=LOGIN)
        self.store = FuturesCredentialStore(context, KEKRing(((KEY_VERSION, key),), active_version=KEY_VERSION),
                                            connect=self.connect, account=self.account)
        reconciliation = None
        if outbox is not None:
            reconciliation = LiveH1Reconciliation(account_id=self.account, outbox=outbox,
                read_setup=self.read_setup, account_client=self.account_client, publish_connect=publish_connect)
        self.observer = LiveH1Observer(warmup=LiveWarmupSource(), market=LiveH1MarketSource(),
                                       read_setup=self.read_setup, account_client=self.account_client, clock=clock,
                                       reconciliation=reconciliation)
        self.first_order = None
        if read_first_approval is not None:
            self.first_order = LiveH1FirstOrder(observer=self.observer, reconciliation=reconciliation,
                read_start=self.read_start, read_first_approval=read_first_approval, lease=self.entry_lease,
                send=send_live_market_order)
        self.read_setup()

    @staticmethod
    def _pinned(name, fingerprint):
        value = _read(ROOT + "/" + name, limit=32, exact=32)
        if hashlib.sha256(value).hexdigest() != fingerprint:
            raise ValueError("private worker material changed")
        return value

    @contextmanager
    def connect(self):
        if _read(ROOT + "/config", limit=4096) != self.raw:
            raise ValueError("private worker scope changed")
        with psycopg.connect(host="postgres", port=5432, dbname="investalo", user=LOGIN, password=self.password,
                              sslmode="verify-full", sslrootcert=PG_CA, connect_timeout=3,
                              autocommit=False, gssencmode="disable",
                              options="-c statement_timeout=4000 -c lock_timeout=2000") as db:
            yield db

    def read_setup(self):
        return LiveSetup(*self.store.worker_context())

    def read_start(self, setup):
        value = self.store.worker_start()
        return None if value is None else LiveStartReceipt.parse(value, account=self.account, setup=setup)

    def _key(self, setup):
        opened = self.store.read(setup.connection_id)
        key = opened.snapshot.binding
        if (key.connection_mode != LIVE_FUTURES_KEY_MODE
                or key.credential_revision != setup.credential_revision
                or opened.snapshot.storage_version != setup.storage_version
                or key.platform_account_id != self.account):
            raise ValueError("current Futures key no longer matches")
        binding = AccountBinding(self.owner, key.broker_uid, key.parent_uid,
                                 expected_egress_ip=self.config["egress_ip"])
        return binding, decode_credentials(opened.payload)

    def account_client(self, setup):
        binding, credentials = self._key(setup)
        client = LiveOrderRecoveryClient(credentials, self.owner, transport=HTTPSReadTransport(timeout_seconds=3))
        return client, binding

    def entry_lease(self, setup, scope, expires_at):
        binding, credentials = self._key(setup)
        check_live_scope(scope, binding)
        if (scope.account_id, scope.trading_connection_id) != (str(self.account), str(setup.connection_id)):
            raise ValueError("original live order account and key required")
        return LiveTradingCredential(scope, setup.credential_revision, credentials, expires_at)

    def once(self):
        try:
            if self.first_order is None:
                data = self.observe()
            else:
                data = {"state": self.first_order.once()}
        except Exception:
            data = {"state": "observation_unavailable"}
        data.update(schema=STATUS, tenant_id=str(self.owner.tenant_id), account_id=str(self.account),
                    at=clock().isoformat(), execution_enabled=False)
        payload = json.dumps(data, sort_keys=True, separators=(",", ":"))
        mac = hmac.digest(self.status_key, (STATUS + "\0" + payload).encode(), "sha256").hex()
        wire = json.dumps({"payload": payload, "mac": mac}, separators=(",", ":")).encode()
        atomic(STATE / "status.json", wire)

    def observe(self):
        read_approval = os.getenv("BITGET_LIVE_START_READER") == "1"
        setup = self.read_setup() if read_approval else None
        approval = self.read_start(setup) if read_approval else None
        result = self.observer.observe(symbols=SYMBOLS, basket_limit=3)
        data = asdict(result)
        data["hour"] = result.hour.isoformat()
        if read_approval:
            if self.read_setup() != setup or self.read_start(setup) != approval:
                raise ValueError("live setup or start approval changed during observation")
            data["start_authorized"] = approval is not None
        return data


def main():
    if sys.argv[1:] != ["--bitget-live-h1-observer"]:
        return 1
    try:
        runtime = LiveH1Runtime()
        while True:
            runtime.once()
            time.sleep(20)
    except KeyboardInterrupt:
        return 0
    except Exception:
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
