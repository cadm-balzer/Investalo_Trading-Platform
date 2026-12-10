"""Private production-market H1 and pilot-account monitor."""
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import sys
import time

import psycopg

from investalo_bitget import AccountBinding, OwnerContext
from investalo_bitget.futures_demo_signals import SYMBOLS
from investalo_bitget.futures_demo_warmup import LiveWarmupSource
from investalo_bitget.futures_live_order import LiveOrderScope, LiveTradingCredential
from investalo_bitget.futures_live_order_transport import send_live_market_order
from investalo_bitget.futures_live_recovery import LiveOrderRecoveryClient
from investalo_bitget.futures_live_settlement import check_live_scope
from investalo_bitget.transport import HTTPSReadTransport
from investalo_credentials import KEKRing
from investalo_workers.bitget_live_h1 import LiveH1Observer, LiveSetup
from investalo_workers.bitget_live_h1_orders import LiveFirstOrderApproval, LiveH1FirstOrder
from investalo_workers.bitget_live_h1_reconciliation import LiveH1Reconciliation
from investalo_workers.bitget_live_outbox import LiveOrderOutbox
from investalo_workers.bitget_live_start import LiveStartReceipt

from .bitget_live_read_runtime import ROOT, LOGIN, KEY_VERSION, PG_CA, _configuration
from .bitget_worker_scope import worker_role
from .bitget_payload import decode_credentials
from .demo_h1_market import LiveH1MarketSource
from .demo_h1_runtime import atomic
from .development_runtime import _read
from .futures_credential_store import FuturesCredentialStore
from .live_stop_transport import send_live_position_stop
from .models import StoreContext
from .passkey_request_assertion import LIVE_FUTURES_KEY_MODE

STATE = Path("/run/bitget-live-h1-state")
STATUS = "investalo-bitget-live-h1-observation/1"
ORDER_CONFIG = Path("/run/bitget-live-order-config")
ORDER_STATE = Path("/run/bitget-live-order-state")
ORDER_WRITER = "investalo_bitget_live_trading_worker"


def clock():
    return datetime.now(timezone.utc)


class LiveH1Runtime:
    def __init__(self, *, outbox=None, publish_connect=None, first_order_enabled=False):
        if (os.geteuid() != 10003 or os.getenv("BITGET_LIVE_H1_OBSERVER") != "1"
                or any(name.startswith("PG") for name in os.environ)):
            raise ValueError("private live H1 observer disabled")
        if publish_connect is not None and outbox is None:
            raise ValueError("a restored live outbox is required to publish trades")
        if type(first_order_enabled) is not bool or first_order_enabled and (outbox is None or publish_connect is None):
            raise ValueError("first live order requires a restored journal and its scoped publisher")
        index = STATE.lstat()
        if STATE.is_symlink() or index.st_uid != 10003 or index.st_mode & 0o7777 != 0o700:
            raise ValueError("private live observation directory required")
        self.raw = _read(ROOT + "/config", limit=4096)
        self.config = _configuration(self.raw)
        self.owner = OwnerContext(self.config["tenant_id"], self.config["user_id"])
        self.account = self.config["account_id"]
        self.login = worker_role("l", self.account, LOGIN)
        self.allow_blank_grant = os.getenv("BITGET_LIVE_ALLOW_BLANK_GRANT") == "1"
        self.password = _read(ROOT + "/database-password", limit=64, exact=64).decode("ascii")
        _read(PG_CA, limit=32768, owner=None, mode=0o444)
        key = self._pinned("kek", self.config["kek_sha256"])
        self.status_key = _read("/run/bitget-live-h1-status-key", limit=32, exact=32)
        context = StoreContext(tenant_id=self.owner.tenant_id, user_id=self.owner.user_id,
                               expected_login_role=self.login)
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
        if first_order_enabled:
            self.first_order = LiveH1FirstOrder(observer=self.observer, reconciliation=reconciliation,
                read_start=self.read_start, read_first_approval=lambda: self.read_first_approval(outbox.scope),
                lease=self.entry_lease,
                send=send_live_market_order, send_stop=send_live_position_stop,
                read_continuous=self.read_continuous_start)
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
        with psycopg.connect(host="postgres", port=5432, dbname="investalo", user=self.login, password=self.password,
                              sslmode="verify-full", sslrootcert=PG_CA, connect_timeout=3,
                              autocommit=False, gssencmode="disable",
                              options="-c statement_timeout=4000 -c lock_timeout=2000") as db:
            yield db

    def read_setup(self):
        return LiveSetup(*self.store.worker_context())

    def read_start(self, setup):
        value = self.store.worker_start()
        return None if value is None else LiveStartReceipt.parse(value, account=self.account, setup=setup)

    def read_continuous_start(self, setup):
        value = self.store.worker_continuous_start()
        return None if value is None else LiveStartReceipt.parse(value, account=self.account, setup=setup)

    def read_first_approval(self, scope):
        if (scope.tenant_id, scope.user_id, scope.account_id) != (
            str(self.owner.tenant_id), str(self.owner.user_id), str(self.account),
        ):
            raise ValueError("wrong first live order scope")
        value = self.store.worker_first_order()
        return None if value is None else LiveFirstOrderApproval.parse(value, scope)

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
        client = LiveOrderRecoveryClient(credentials, self.owner, transport=HTTPSReadTransport(timeout_seconds=3),
                                         allow_blank_grant=self.allow_blank_grant)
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
        armed = self.first_order is not None and data["state"] in (
            "first_basket_open", "order_reconciliation", "native_stop_active", "native_stop_pending",
            "running_waiting_h1", "order_settled",
        )
        data.update(schema=STATUS, tenant_id=str(self.owner.tenant_id), account_id=str(self.account),
                    at=clock().isoformat(), execution_enabled=armed)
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


def order_identity():
    if os.getenv("BITGET_LIVE_FIRST_ORDER_EXECUTOR") != "1":
        raise ValueError("private live H1 order worker disabled")
    observer = LiveH1Runtime()
    setup = observer.read_setup()
    binding, _ = observer._key(setup)
    scope = LiveOrderScope(str(binding.owner.tenant_id), str(binding.owner.user_id), str(observer.account),
        str(setup.connection_id), binding.expected_uid, binding.expected_parent_id)
    for root in (ORDER_CONFIG, ORDER_STATE):
        stat = root.lstat()
        if not root.is_dir() or root.is_symlink() or stat.st_uid != os.geteuid() or stat.st_mode & 0o7777 != 0o700:
            raise ValueError("private live order directory required")
    key = _read(str(ORDER_CONFIG / "journal-key"), limit=32, exact=32)
    return observer, binding, scope, key


def initialize_managed_order_journal():
    if os.environ.get("BITGET_MANAGED_WORKER") != "1" or (ORDER_CONFIG / "minimum-receipt").exists():
        raise ValueError("initial managed journal required")
    _, _, scope, key = order_identity()
    path = ORDER_STATE / "orders.jsonl"
    with LiveOrderOutbox.open(path, scope=scope, key=key, create=not path.exists()) as journal:
        sequence, digest = journal.receipt
        if sequence != 1:
            raise ValueError("original journal has already been used")
        return {"sequence": sequence, "digest": digest}


@contextmanager
def open_order_worker():
    observer, binding, scope, key = order_identity()
    writer_login = worker_role("w", observer.account, ORDER_WRITER)
    checkpoint = json.loads(_read(str(ORDER_CONFIG / "minimum-receipt"), limit=256))
    if (type(checkpoint) is not dict or set(checkpoint) != {"sequence", "digest"}
            or type(checkpoint["sequence"]) is not int or checkpoint["sequence"] < 1
            or type(checkpoint["digest"]) is not str or not re.fullmatch("[0-9a-f]{64}", checkpoint["digest"])):
        raise ValueError("external live journal receipt required")
    password = _read(str(ORDER_CONFIG / "database-password"), limit=64, exact=64).decode("ascii")

    @contextmanager
    def publish_connect():
        with psycopg.connect(host="postgres", port=5432, dbname="investalo", user=writer_login, password=password,
                              sslmode="verify-full", sslrootcert=PG_CA, connect_timeout=3,
                              autocommit=False, gssencmode="disable",
                              options="-c statement_timeout=4000 -c lock_timeout=2000") as db:
            yield db

    with publish_connect() as db:
        writer = db.execute("SELECT SESSION_USER::text, tenant_id, user_id, "
            "has_function_privilege(SESSION_USER,'platform.record_bitget_live_trade_fills(uuid,uuid,jsonb)','EXECUTE') "
            "FROM platform.credential_context()").fetchall()
        if writer != [(writer_login, binding.owner.tenant_id, binding.owner.user_id, True)]:
            raise ValueError("scoped live journal writer required")
    with LiveOrderOutbox.open(ORDER_STATE / "orders.jsonl", scope=scope, key=key,
                              minimum=(checkpoint["sequence"], checkpoint["digest"])) as journal:
        yield LiveH1Runtime(outbox=journal, publish_connect=publish_connect, first_order_enabled=True)


def run_worker(runtime):
    while True:
        runtime.once()
        # Match the existing 30-second H1 admission window while leaving normal
        # off-hour polling on the smaller server at its existing cadence.
        now = clock()
        near_h1 = now.minute == 59 or now.minute == 0 and now.second < 30
        time.sleep(4 if runtime.first_order is not None and near_h1 else 20)


def main():
    try:
        if sys.argv[1:] == ["--bitget-live-h1-observer"]:
            run_worker(LiveH1Runtime())
        elif sys.argv[1:] == ["--bitget-live-h1-orders"]:
            with open_order_worker() as runtime:
                run_worker(runtime)
        elif sys.argv[1:] == ["--init-managed-order-journal"]:
            print(json.dumps(initialize_managed_order_journal()))
        else:
            return 1
    except KeyboardInterrupt:
        return 0
    except Exception:
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
