"""Read-only recovery of an order created with the pilot's Futures key."""
from contextlib import contextmanager
from datetime import timedelta

from . import parse
from .futures_demo_signals import SYMBOLS
from .futures_live_batch import LiveRecovery, batch_origin, reconcile_live_batch
from .futures_live_account import LiveTradingKeyAccountClient, MAX_AGE
from .futures_live_fills import MAX_PAGES, parse_live_fill_page, reconcile_live_executions
from .futures_live_order import LiveOrderCommand, observe_order
from .futures_live_settlement import (MAX_BILL_PAGES, check_live_scope, live_money_snapshot,
                                      parse_live_bill_page, reconcile_live_money)
from .futures_live_stop import LiveNativeStop
from .futures_live_targets import (POSITIONS, PRODUCT, bills_target, fills_target, order_detail_target,
                                   order_id, stop_child_target, stop_plan_target)
from .models import BitgetRejected, ErrorCode
from .signing import FUTURES_PATH


class LiveOrderRecoveryClient(LiveTradingKeyAccountClient):
    def __init__(self, *args, allow_blank_grant=False, **kwargs):
        if type(allow_blank_grant) is not bool:
            raise ValueError("explicit live bonus policy required")
        super().__init__(*args, **kwargs)
        self.allow_blank_grant = allow_blank_grant

    @contextmanager
    def _account_reads(self, context, binding, scope):
        try:
            check_live_scope(scope, binding)
        except ValueError:
            raise BitgetRejected(ErrorCode.CONTEXT_MISMATCH) from None
        self._context(context, binding)
        if not self._cohort.acquire(blocking=False):
            raise BitgetRejected(ErrorCode.LOCAL_RATE_LIMIT)
        try:
            if self._last_info_started is not None:
                self._wait(max(0, 1 - (self._monotonic() - self._last_info_started)))
            started = self._now()
            identity = self.read_identity(context, binding=binding)
            if (identity.ip_whitelist != (binding.expected_egress_ip,)
                    or not timedelta(seconds=-1) <= started - identity.server_time <= MAX_AGE):
                raise BitgetRejected(ErrorCode.IP_MISMATCH)
            expires = min(started, identity.server_time) + MAX_AGE

            def fetch(path, query):
                self._wait(.11)
                if not started <= self._now() < expires:
                    raise BitgetRejected(ErrorCode.TRANSPORT_FAILURE)
                response = self._get(path, query)
                if not started <= self._now() < expires:
                    raise BitgetRejected(ErrorCode.TRANSPORT_FAILURE)
                return response

            yield fetch
        finally:
            self._cohort.release()

    def recover_executions(self, context, binding, command, *, attempted_at, price_tick, stop_child_id=None):
        """Return terminal execution evidence, or a pending detail and no evidence."""
        if type(command) is not LiveOrderCommand:
            raise BitgetRejected(ErrorCode.CONTEXT_MISMATCH)
        with self._account_reads(context, binding, command.scope) as fetch:
            target = (order_detail_target(command.symbol, command.client_oid) if stop_child_id is None
                      else stop_child_target(command.symbol, stop_child_id))
            response = fetch(*target)
            observed = observe_order(response, command, attempted_at=attempted_at, now=self._now(),
                                     stop_child_id=stop_child_id)
            if observed.state not in ("filled", "canceled") or not observed.quantity:
                return observed, None
            first = (observed.created_at - parse.EPOCH) // timedelta(milliseconds=1)
            last = (observed.updated_at - parse.EPOCH) // timedelta(milliseconds=1)
            pages, cursor = [], None
            for _ in range(MAX_PAGES):
                page = fetch(*fills_target(command.symbol, observed.native_id, first, max(first + 1, last), cursor))
                pages.append(page)
                _, cursor = parse_live_fill_page(page, command, observed, now=self._now(), cursor=cursor)
                if cursor is None:
                    return observed, reconcile_live_executions(
                        tuple(pages), command, observed, now=self._now(), price_tick=price_tick)
            raise ValueError("live executions exceed the complete pagination bound")

    def _money_snapshot(self, fetch, scope):
        wallet = fetch(FUTURES_PATH, PRODUCT)
        positions = fetch(POSITIONS, PRODUCT + (("marginCoin", "USDT"),))
        return live_money_snapshot(wallet, positions, scope, now=self._now(), allow_blank_grant=self.allow_blank_grant)

    def capture_money(self, context, binding, scope):
        with self._account_reads(context, binding, scope) as fetch:
            return self._money_snapshot(fetch, scope)

    def capture_entry(self, context, binding, scope, *, contract):
        """Admit and settle against the exact same native wallet and position replies."""
        check_live_scope(scope, binding)
        if contract not in SYMBOLS:
            raise ValueError("unsupported live entry contract")
        anchor = "BTCUSDT" if contract != "BTCUSDT" else "ETHUSDT"
        cohorts, wallet, positions = self._capture_guarded(context, binding, (contract, anchor), include_sources=True)
        view = cohorts[0]
        now = self._now()
        snapshot = live_money_snapshot(wallet, positions, scope, now=now, allow_blank_grant=self.allow_blank_grant)
        view.check(binding, now)
        return view, snapshot

    def read_stop_plans(self, context, binding, stop, *, history):
        if type(stop) is not LiveNativeStop or type(history) is not bool:
            raise ValueError("original native live stop required")
        cursor, rows, seen = None, [], set()
        with self._account_reads(context, binding, stop.command.scope) as fetch:
            for _ in range(MAX_BILL_PAGES):
                raw, at = parse.envelope(fetch(*stop_plan_target(
                    stop.command.symbol, stop.client_oid, history=history, cursor=cursor)))
                if (type(raw) is not dict or set(raw) != {"entrustedList", "endId"}
                        or not timedelta(0) <= self._now() - at < MAX_AGE):
                    raise ValueError("native stop page unconfirmed")
                values, ending = raw["entrustedList"], order_id(raw["endId"], nullable=True)
                if values in (None, []) and ending is None:
                    return tuple(rows)
                if type(values) is not list or not 1 <= len(values) <= 100 or ending is None:
                    raise ValueError("native stop pages incomplete")
                numbers = []
                for row in values:
                    if type(row) is not dict:
                        raise ValueError("invalid native stop record")
                    identifier = order_id(row.get("orderId"))
                    if identifier in seen or cursor is not None and int(identifier) >= int(cursor):
                        raise ValueError("native stop pagination did not advance")
                    seen.add(identifier)
                    numbers.append(int(identifier))
                    rows.append(row)
                if int(ending) != min(numbers):
                    raise ValueError("native stop cursor mismatch")
                cursor = ending
        raise ValueError("native stop pages exceed the complete bound")

    def recover_native_stop(self, context, binding, stop, history):
        if type(stop) is not LiveNativeStop:
            raise ValueError("original native stop required")
        stop.match(history, executed=True)
        child = order_id(history.get("executeOrderId"))
        return self._recover_money(context, binding, stop.command, stop.baseline,
                                   attempted_at=stop.at, stop_child_id=child)

    def recover_money(self, context, binding, command, baseline, *, attempted_at):
        return self._recover_money(context, binding, command, baseline, attempted_at=attempted_at)

    def _recover_money(self, context, binding, command, baseline, *, attempted_at, stop_child_id=None):
        item = self._recover_order(context, binding, command, baseline, attempted_at, stop_child_id)
        if item is None:
            return None
        with self._account_reads(context, binding, command.scope) as fetch:
            before = baseline.snapshot
            after = self._money_snapshot(fetch, command.scope)
            return reconcile_live_money(command, baseline, item.observation, item.execution, after,
                self._bill_pages(fetch, before, after), attempted_at=attempted_at, now=self._now(),
                native_stop=item.native_stop)

    def _recover_order(self, context, binding, command, baseline, attempted_at, stop_child_id):
        baseline.check(command, attempted_at)
        observation, execution = self.recover_executions(context, binding, command,
            attempted_at=attempted_at, price_tick=baseline.price_tick, stop_child_id=stop_child_id)
        if stop_child_id is not None and (observation.state != "filled" or execution is None
                                         or observation.quantity != command.before_quantity):
            return None
        if execution is None and (observation.state != "canceled" or observation.quantity or observation.fee != 0):
            return None
        return LiveRecovery(command, baseline, attempted_at, observation, execution, stop_child_id is not None)

    def recover_batch(self, context, binding, scope, pending, stops, checkpoint):
        items = []
        if pending is not None:
            command, baseline, attempted_at = pending
            items.append(self._recover_order(context, binding, command, baseline, attempted_at, None))
        for stop, history in stops:
            stop.match(history, executed=True)
            child = order_id(history.get("executeOrderId"))
            items.append(self._recover_order(context, binding, stop.command, stop.baseline, stop.at, child))
        if not items or any(item is None for item in items):
            return None
        before = batch_origin(items, checkpoint)
        with self._account_reads(context, binding, scope) as fetch:
            after = self._money_snapshot(fetch, scope)
            results = reconcile_live_batch(tuple(items), before, after, self._bill_pages(fetch, before, after),
                                           now=self._now())
            return results, after

    def _bill_pages(self, fetch, before, after):
        start, end = before.first_at, after.last_at
        start_ms, end_ms = ((t - parse.EPOCH) // timedelta(milliseconds=1) for t in (start, end))
        pages, cursor = [], None
        for _ in range(MAX_BILL_PAGES):
            response = fetch(*bills_target(start_ms, end_ms, cursor))
            pages.append(response)
            _, cursor, _ = parse_live_bill_page(response, start=start, end=end, now=self._now(), cursor=cursor)
            if cursor is None:
                return tuple(pages)
        raise ValueError("live account bills exceed the complete pagination bound")
