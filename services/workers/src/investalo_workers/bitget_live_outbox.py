"""Private crash-safe Echtgeld attempt log. No service, key provider or broker transport."""
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
import hmac
import os
from pathlib import Path
from threading import RLock

from investalo_bitget.futures_live_account import LiveAccountCohort
from investalo_bitget.futures_live_order import LiveOrderCommand, LiveOrderScope, canonical, digest, observe_order, sign_order
from investalo_bitget.futures_live_settlement import (
    LiveMoneyBaseline, LiveMoneyCancellation, LiveSettlement, check_live_scope,
)
from investalo_bitget.futures_live_stop import LiveNativeStop
from investalo_trading.bitget_live_capital import LiveBasketReservation
from investalo_trading.futures_broker_margin import native_average_matches
from investalo_trading.futures_replay_journal import JournalCommitUnknown, _json, _open, _sha
from investalo_trading.models import precise

from .bitget_live_admission import OwnedLiveBasket, assess_live_admission

SCHEMA = "investalo-bitget-live-attempts/1"
MAX_BYTES = 4 * 1024 * 1024
MAX_LINE = 8192
ZERO = Decimal(0)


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
        self._last_attempt = None
        self._baseline = None
        self._settlements = []
        self._protected = set()
        self._native_stop = None
        self._native_orders, self._funding = set(), set()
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
                fields = {"kind", "command", "authority_sha256", "attempted_at"}
                if set(event) not in (fields, fields | {"money_baseline"}):
                    raise ValueError("invalid Echtgeld attempt")
                _sha(event["authority_sha256"])
                self._attempted_at = datetime.fromisoformat(event["attempted_at"])
                if self._attempted_at >= command.expires_at or self._attempted_at.isoformat() != event["attempted_at"]:
                    raise ValueError("Echtgeld attempt clock mismatch")
                self._baseline = LiveMoneyBaseline.from_record(event["money_baseline"]) if "money_baseline" in event else None
                if self._baseline is not None:
                    self._baseline.check(command, self._attempted_at)
                self._pending = command
                self._last_attempt = command
                self._commands.add(command.command_id)
            elif event["kind"] == "cancel_unfilled":
                if (self._pending is None or self._baseline is not None or event.get("command_id") != self._pending.command_id
                        or set(event) != {"kind", "command_id", "order_sha256", "account_sha256"}):
                    raise ValueError("invalid Echtgeld cancellation")
                _sha(event["order_sha256"])
                _sha(event["account_sha256"])
                self._pending = None
            elif event["kind"] in ("settle_fill", "settle_empty"):
                if (self._pending is None or event.get("command_id") != self._pending.command_id
                        or set(event) != {"kind", "command_id", "settlement"}):
                    raise ValueError("invalid Echtgeld settlement")
                settlement = (LiveSettlement.from_record(event["settlement"]) if event["kind"] == "settle_fill"
                              else LiveMoneyCancellation(**event["settlement"]))
                self._check_settlement(settlement)
                self._apply_settlement(settlement)
            elif event["kind"] == "lock_add_ons":
                self._check_protection(event)
                self._protected.add((event["symbol"], event["cycle"]))
            elif event["kind"] == "native_stop":
                if set(event) != {"kind", "stop"}:
                    raise ValueError("invalid native stop record")
                stop = LiveNativeStop.from_record(event["stop"])
                self._check_native_stop(stop)
                self._native_stop = stop
            elif event["kind"] == "native_stop_fill":
                if set(event) != {"kind", "settlement"}:
                    raise ValueError("invalid native stop fill record")
                result = LiveSettlement.from_record(event["settlement"])
                self._check_native_stop_fill(result)
                self._apply_native_stop_fill(result)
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
    def has_attempts(self):
        with self._lock:
            self._guard()
            return bool(self._commands)

    @property
    def last_attempt(self):
        with self._lock:
            self._guard()
            return self._last_attempt

    @property
    def pending(self):
        self._guard()
        return self._pending

    @property
    def scope(self):
        self._guard()
        return self._scope

    @property
    def settlements(self):
        with self._lock:
            self._guard()
            return tuple((command, result) for command, result, _ in self._settlements)

    def _check_protection(self, event):
        if set(event) != {"kind", "symbol", "cycle", "source_sha256"} or self._pending is not None:
            raise ValueError("live protection needs a settled original basket")
        _sha(event["source_sha256"])
        key = event["symbol"], event["cycle"]
        latest = next((result for command, result, _ in reversed(self._settlements)
                       if command.symbol == key[0]), None)
        if (type(key[1]) is not int or latest is None or latest.cycle != key[1]
                or latest.remaining_quantity <= ZERO or key in self._protected):
            raise ValueError("invalid or repeated live protection latch")

    def lock_add_ons(self, symbol, cycle, source_sha256):
        with self._lock:
            self._guard()
            key = symbol, cycle
            if key not in self._protected:
                event = {"kind": "lock_add_ons", "symbol": symbol, "cycle": cycle, "source_sha256": source_sha256}
                self._check_protection(event)
                self._write(event)
                self._protected.add(key)

    def add_ons_locked(self, symbol, cycle):
        with self._lock:
            self._guard()
            return (symbol, cycle) in self._protected

    @property
    def native_stop(self):
        with self._lock:
            self._guard()
            return self._native_stop

    def _check_native_stop(self, stop):
        if type(stop) is not LiveNativeStop or stop.command.scope != self._scope or self._pending is not None:
            raise ValueError("original entire owned stop is required")
        rows = [(command, fill) for command, fill, _ in self._settlements if command.symbol == stop.command.symbol]
        if not rows or (stop.command.symbol, stop.baseline.cycle) not in self._protected:
            raise ValueError("unprotected live position cannot register a stop")
        previous, after = self._native_stop, rows[-1][1]
        if (stop.command.before_quantity != after.remaining_quantity or stop.baseline.cycle != after.cycle
                or stop.command.frozen_capital != rows[-1][0].frozen_capital):
            raise ValueError("native stop differs from settled basket")
        if previous is None:
            if stop.confirmed or stop.plan_id is not None:
                raise ValueError("native stop requires its original arm")
            return
        if previous.client_oid != stop.client_oid or stop.at < previous.at or (
                previous.plan_id is not None and stop.plan_id != previous.plan_id):
            raise ValueError("native stop identity changed")
        if previous.confirmed:
            if stop.confirmed and stop.trigger == previous.trigger and stop.at > previous.at:
                return  # New accepted before-image for the unchanged active plan.
            if not stop.confirmed and stop.previous == previous.trigger and stop.trigger > previous.trigger:
                return
        elif stop == replace(previous, plan_id=stop.plan_id, confirmed=True, previous=None):
            return
        raise ValueError("unknown live stop cannot be rearmed or lowered")

    def record_native_stop(self, stop):
        with self._lock:
            self._guard()
            self._check_native_stop(stop)
            self._write({"kind": "native_stop", "stop": stop.record()})
            self._native_stop = stop

    def _check_native_stop_fill(self, result):
        stop = self._native_stop
        if (stop is None or self._pending is not None or type(result) is not LiveSettlement
                or result.quantity != stop.command.before_quantity or result.remaining_quantity != ZERO
                or result.cycle != stop.baseline.cycle):
            raise ValueError("complete original native stop fill required")
        result.check(stop.command, stop.at)
        self._check_financial_identity(result)

    def _apply_native_stop_fill(self, result):
        stop = self._native_stop
        self._settlements.append((stop.command, result, stop.baseline))
        self._native_orders.add(result.native_order_digest)
        self._funding.update(bill for bill, _, _ in result.account_funding)
        self._native_stop = None

    def settle_native_stop(self, *, client, owner, binding, history, before_commit):
        with self._lock:
            self._guard()
            stop = self._native_stop
            result = client.recover_native_stop(owner, binding, stop, history)
            if result is None:
                return None
            self._check_native_stop_fill(result)
            before_commit()
            self._write({"kind": "native_stop_fill", "settlement": result.record()})
            self._apply_native_stop_fill(result)
            return result

    @precise
    def assess_admission(self, cohort, *, binding, now, capital, basket_limit, allow_blank_grant=False, native_stop_id=None):
        """Compare native positions with settled CBT ownership and frozen budgets."""
        with self._lock:
            self._guard()
            check_live_scope(self._scope, binding)
            owned = {}
            cycles = {}
            for command, result, baseline in self._settlements:
                symbol = command.symbol
                previous = owned.get(symbol)
                native_before = baseline.snapshot.target(symbol)
                if previous is None:
                    if (command.side != "buy" or command.before_quantity or native_before is not None
                            or result.cycle != cycles.get(symbol, 0) + 1):
                        raise ValueError("live basket must originate with a confirmed flat-to-long fill")
                    average, margin = ZERO, ZERO
                else:
                    basket, margin, frozen = previous
                    if (command.before_quantity != basket.quantity or command.frozen_capital != frozen
                            or result.cycle != cycles[symbol] or baseline.price_tick != basket.price_tick
                            or native_before is None or native_before.margin != margin
                            or not native_average_matches(native_before.average, basket.average_entry,
                                                          basket.quantity, basket.price_tick)):
                        raise ValueError("live settlement changed original basket terms")
                    native_before.require_owned_long()
                    average = basket.average_entry
                cycles[symbol] = result.cycle
                margin += result.margin_delta
                if result.remaining_quantity == ZERO and margin == ZERO:
                    del owned[symbol]
                    continue
                if result.remaining_quantity <= ZERO or margin <= ZERO:
                    raise ValueError("live basket margin and remaining position disagree")
                if command.side == "buy":
                    average = (average * command.before_quantity + result.quote) / result.remaining_quantity
                frozen = command.frozen_capital
                reservation = LiveBasketReservation(max(frozen, margin), max(ZERO, frozen - margin))
                owned[symbol] = (OwnedLiveBasket(symbol, result.remaining_quantity, average, baseline.price_tick,
                                                reservation), margin, frozen)
            return assess_live_admission(cohort, binding=binding, now=now, capital=capital, basket_limit=basket_limit,
                                         owned=tuple(basket for basket, _, _ in owned.values()),
                                         unresolved_order=self._pending is not None, allow_blank_grant=allow_blank_grant,
                                         native_stop_id=native_stop_id)

    @precise
    def trade_rows(self, *, offset=0, limit=100):
        if type(offset) is not int or offset < 0 or type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError("bounded live journal batch required")
        return tuple(dict(native_order_digest=result.native_order_digest, symbol=command.symbol, side=command.side,
                          executed_at=result.executed_at.isoformat(), quantity=format(result.quantity, "f"),
                          price=format(result.quote / result.quantity, "f"), fee=format(result.fee, "f"),
                          realized_pnl=format(result.realized_pnl, "f") if command.side == "sell" else None,
                          cycle=result.cycle, closes_cycle=command.side == "sell" and result.remaining_quantity == 0)
                      for command, result in self.settlements[offset:offset + limit])

    def _check_attempt(self, command):
        if (type(command) is not LiveOrderCommand or command.scope != self._scope
                or command.command_id in self._commands or self._pending is not None or self._native_stop is not None):
            raise ValueError("live order must reconcile original attempt before dispatch")

    def dispatch(self, command, *, authorize, lease, transport, clock, money_baseline=None, first_only=False):
        """The caller supplies current broker and durable user consent checks.

        An unknown outcome after fsync is never retried. This port has no installed
        live authorization, credential provider or network sender.
        """
        with self._lock:
            self._guard()
            if type(first_only) is not bool or first_only and self._commands:
                raise ValueError("the first live order has already been attempted")
            self._check_attempt(command)
            approval = authorize(command)
            _sha(approval)
            self._check_attempt(command)
            now = clock()
            sign_order(command, lease, at=now)
            event = {"kind": "attempt", "command": command.record(), "authority_sha256": approval,
                     "attempted_at": now.isoformat()}
            if money_baseline is not None:
                if type(money_baseline) is not LiveMoneyBaseline:
                    raise ValueError("live money baseline required")
                money_baseline.check(command, now)
                event["money_baseline"] = money_baseline.record()
            self._write(event)
            self._baseline = money_baseline
            self._pending, self._attempted_at = command, now
            self._last_attempt = command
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

    def _check_settlement(self, result):
        if (self._pending is None or self._baseline is None
                or type(result) not in (LiveSettlement, LiveMoneyCancellation)):
            raise ValueError("original unsettled live money attempt required")
        result.check(self._pending, self._attempted_at)
        if type(result) is LiveSettlement and result.cycle != self._baseline.cycle:
            raise ValueError("live settlement changed the original basket cycle")
        self._check_financial_identity(result)

    def _check_financial_identity(self, result):
        _sha(result.native_order_digest)
        _sha(result.source_sha256)
        funding = result.account_funding if type(result) is LiveSettlement else ()
        bills = {bill for bill, _, _ in funding}
        for bill in bills:
            _sha(bill)
        if (result.native_order_digest in self._native_orders or bills & self._funding
                or len(bills) != len(funding)):
            raise ValueError("live financial evidence was already booked")

    def _apply_settlement(self, result):
        self._native_orders.add(result.native_order_digest)
        if type(result) is LiveSettlement:
            self._settlements.append((self._pending, result, self._baseline))
            self._funding.update(bill for bill, _, _ in result.account_funding)
        self._pending, self._baseline = None, None

    def settle_money(self, *, client, owner, binding, before_commit=None):
        """Recover and book the original confirmed cash/margin changes once."""
        from investalo_bitget.futures_live_recovery import LiveOrderRecoveryClient

        with self._lock:
            command = self.pending
            if command is None or self._baseline is None or type(client) is not LiveOrderRecoveryClient:
                raise ValueError("original live money attempt and recovery client required")
            settlement = client.recover_money(owner, binding, command, self._baseline, attempted_at=self._attempted_at)
            if settlement is None:
                return None
            self._check_settlement(settlement)
            if before_commit is not None:
                before_commit()
            if type(settlement) is LiveSettlement:
                event = {"kind": "settle_fill", "settlement": settlement.record()}
            else:
                event = {"kind": "settle_empty", "settlement": vars(settlement)}
            self._write({**event, "command_id": command.command_id})
            self._apply_settlement(settlement)
            return settlement

    def cancel_unfilled(self, *, lease, transport, capture, binding, clock):
        """Release only a native zero-fill cancellation with a later matching account cohort."""
        with self._lock:
            if self._baseline is not None:
                raise ValueError("live money attempt requires financial cancellation evidence")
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
