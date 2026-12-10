"""Private crash-safe Echtgeld attempt log. No service, key provider or broker transport."""
from datetime import datetime
import hmac
import os
from pathlib import Path
from threading import RLock

from investalo_bitget.futures_live_account import LiveAccountCohort
from investalo_bitget.futures_live_order import LiveOrderCommand, LiveOrderScope, canonical, digest, observe_order, sign_order
from investalo_trading.futures_replay_journal import JournalCommitUnknown, _json, _open, _sha

SCHEMA = "investalo-bitget-live-attempts/1"
MAX_BYTES = 4 * 1024 * 1024
MAX_LINE = 8192


class LiveOrderOutbox:
    """Single writer; an unresolved native attempt always resumes with GET only."""

    @classmethod
    def open(cls, path, *, scope, key, create=False, minimum=None):
        if type(scope) is not LiveOrderScope or type(key) is not bytes or len(key) != 32:
            raise ValueError("specific Echtgeld journal scope and key required")
        if minimum is not None and (create or type(minimum) is not tuple or len(minimum) != 2
                or type(minimum[0]) is not int or minimum[0] < 1):
            raise ValueError("invalid Echtgeld restore receipt")
        if minimum is not None:
            _sha(minimum[1])
        path = Path(path).absolute()
        handle = _open(path, create=create)
        try:
            journal = cls(path, handle, scope, key)
            if create:
                journal._write({"kind": "header", "schema": SCHEMA, "scope": vars(scope)})
                parent = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                try:
                    os.fsync(parent)
                finally:
                    os.close(parent)
            else:
                journal._restore(minimum)
            return journal
        except BaseException:
            handle.close()
            raise

    def __init__(self, path, handle, scope, key):
        self._path = path
        self._handle, self._scope, self._key = handle, scope, key
        self._head, self._sequence, self._commands = "0" * 64, 0, set()
        self._pending, self._unknown = None, False
        self._pid, self._lock = os.getpid(), RLock()

    def _guard(self):
        if self._pid != os.getpid() or self._unknown or self._handle.closed:
            raise JournalCommitUnknown("Echtgeld journal requires exclusive full restore")
        try:
            linked, held = self._path.lstat(), os.fstat(self._handle.fileno())
            if ((linked.st_dev, linked.st_ino) != (held.st_dev, held.st_ino) or held.st_nlink != 1
                    or held.st_uid != os.getuid() or (held.st_mode & 0o7777) != 0o600):
                raise OSError()
        except OSError:
            self._unknown = True
            raise JournalCommitUnknown("Echtgeld journal identity changed") from None

    def _mac(self, event):
        return hmac.digest(self._key, SCHEMA.encode("ascii") + b"\0" + canonical(event), "sha256").hex()

    def _envelope(self, event):
        body = {"prior": self._head, "sequence": self._sequence, "event": event}
        return {**body, "mac": self._mac(body)}

    def _write(self, event):
        self._guard()
        value = self._envelope(event)
        wire = canonical(value) + b"\n"
        start = self._handle.seek(0, os.SEEK_END)
        if len(wire) > MAX_LINE or start + len(wire) > MAX_BYTES:
            raise ValueError("live journal capacity reached")
        try:
            if self._handle.write(wire) != len(wire):
                raise OSError()
            os.fsync(self._handle.fileno())
            self._handle.seek(start)
            if self._handle.read(len(wire)) != wire:
                raise OSError()
            self._guard()
        except BaseException:
            self._unknown = True
            raise JournalCommitUnknown("Echtgeld journal write acknowledgement unknown") from None
        self._head, self._sequence = value["mac"], self._sequence + 1

    def _restore(self, minimum):
        if not 0 < os.fstat(self._handle.fileno()).st_size <= MAX_BYTES:
            raise ValueError("invalid Echtgeld journal size")
        matched = minimum is None
        while line := self._handle.readline(MAX_LINE + 1):
            if len(line) > MAX_LINE or not line.endswith(b"\n"):
                raise ValueError("incomplete Echtgeld journal")
            row = _json(line)
            if canonical(row) + b"\n" != line or row != self._envelope(row["event"]):
                raise ValueError("invalid Echtgeld journal chain")
            event = row["event"]
            if self._sequence == 0:
                if event != {"kind": "header", "schema": SCHEMA, "scope": vars(self._scope)}:
                    raise ValueError("wrong Echtgeld journal scope")
            elif event["kind"] == "attempt":
                command = LiveOrderCommand.from_record(event["command"])
                self._check_attempt(command)
                if set(event) != {"kind", "command", "authority_sha256", "attempted_at"}:
                    raise ValueError("invalid Echtgeld attempt")
                _sha(event["authority_sha256"])
                self._attempted_at = datetime.fromisoformat(event["attempted_at"])
                if self._attempted_at >= command.expires_at or self._attempted_at.isoformat() != event["attempted_at"]:
                    raise ValueError("Echtgeld attempt clock mismatch")
                self._pending = command
                self._commands.add(command.command_id)
            elif event["kind"] == "cancel_unfilled":
                if (self._pending is None or event.get("command_id") != self._pending.command_id
                        or set(event) != {"kind", "command_id", "order_sha256", "account_sha256"}):
                    raise ValueError("invalid Echtgeld cancellation")
                _sha(event["order_sha256"])
                _sha(event["account_sha256"])
                self._pending = None
            else:
                raise ValueError("unknown Echtgeld journal event")
            self._head, self._sequence = row["mac"], self._sequence + 1
            if minimum == (self._sequence, self._head):
                matched = True
        if not matched:
            raise ValueError("Echtgeld journal precedes its confirmed restore receipt")

    @property
    def receipt(self):
        self._guard()
        return self._sequence, self._head

    @property
    def pending(self):
        self._guard()
        return self._pending

    def _check_attempt(self, command):
        if (type(command) is not LiveOrderCommand or command.scope != self._scope
                or command.command_id in self._commands or self._pending is not None):
            raise ValueError("live order must reconcile original attempt before dispatch")

    def dispatch(self, command, *, authorize, lease, transport, clock):
        """The caller supplies current broker and durable user consent checks.

        An unknown outcome after fsync is never retried. This port has no installed
        live authorization, credential provider or network sender.
        """
        with self._lock:
            self._guard()
            self._check_attempt(command)
            approval = authorize(command)
            _sha(approval)
            self._check_attempt(command)
            now = clock()
            sign_order(command, lease, at=now)
            self._write({"kind": "attempt", "command": command.record(), "authority_sha256": approval,
                         "attempted_at": now.isoformat()})
            self._pending, self._attempted_at = command, now
            self._commands.add(command.command_id)
            if authorize(command) != approval:
                raise ValueError("live authorization changed after attempt was recorded")
            self._guard()
            packet = sign_order(command, lease, at=clock())
            return transport(packet)

    def recover(self, *, lease, transport, clock):
        """Stable original clientOid; an order ACK or an absent GET never settles it."""
        with self._lock:
            command = self.pending
            if command is None:
                raise ValueError("no attempted live order to observe")
            response = transport(sign_order(command, lease, at=clock(), recovery=True))
            return observe_order(response, command, attempted_at=self._attempted_at, now=clock())

    def recover_executions(self, *, client, owner, binding, price_tick):
        """Read independent native executions for the original durable attempt."""
        from investalo_bitget.futures_live_recovery import LiveOrderRecoveryClient

        with self._lock:
            command = self.pending
            if command is None or type(client) is not LiveOrderRecoveryClient:
                raise ValueError("original attempted live order and live recovery client required")
            return client.recover_executions(owner, binding, command, attempted_at=self._attempted_at,
                                             price_tick=price_tick)

    def cancel_unfilled(self, *, lease, transport, capture, binding, clock):
        """Release only a native zero-fill cancellation with a later matching account cohort."""
        with self._lock:
            observed = self.recover(lease=lease, transport=transport, clock=clock)
            command = self.pending
            if observed.state != "canceled" or observed.quantity or observed.fee is None or observed.fee:
                raise ValueError("live order still needs financial reconciliation")
            cohort = capture(command.symbol)
            if type(cohort) is not LiveAccountCohort:
                raise ValueError("missing fresh live cancellation account evidence")
            cohort.check(binding, clock())
            scope = command.scope
            if ((str(binding.owner.tenant_id), str(binding.owner.user_id)) != (scope.tenant_id, scope.user_id)
                    or (binding.expected_uid, binding.expected_parent_id) != (scope.broker_uid, scope.parent_uid)
                    or cohort.positions_at < observed.observed_at
                    or cohort.contract.symbol != command.symbol
                    or any(order.symbol == command.symbol for order in cohort.pending)):
                raise ValueError("account evidence does not cover the original live cancellation")
            positions = [position for position in cohort.positions if position.symbol == command.symbol]
            if command.before_quantity:
                if len(positions) != 1 or positions[0].side != "long" or positions[0].quantity != command.before_quantity:
                    raise ValueError("live cancellation changed position")
            elif positions:
                raise ValueError("unexpected live position after cancellation")
            self._write({"kind": "cancel_unfilled", "command_id": command.command_id,
                         "order_sha256": observed.response_sha256, "account_sha256": digest(cohort.response_hashes)})
            self._pending = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        with self._lock:
            self._handle.close()
