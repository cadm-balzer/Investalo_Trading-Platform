"""Read-only recovery of an order created with the pilot's Futures key."""
from contextlib import contextmanager
from datetime import timedelta

from . import parse
from .futures_demo_signals import SYMBOLS
from .futures_live_account import LiveTradingKeyAccountClient, MAX_AGE
from .futures_live_fills import MAX_PAGES, parse_live_fill_page, reconcile_live_executions
from .futures_live_order import LiveOrderCommand, observe_order
from .futures_live_settlement import (MAX_BILL_PAGES, check_live_scope, live_money_snapshot,
                                      parse_live_bill_page, reconcile_live_money)
from .futures_live_targets import POSITIONS, PRODUCT, bills_target, fills_target, order_detail_target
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

    def recover_executions(self, context, binding, command, *, attempted_at, price_tick):
        """Return terminal execution evidence, or a pending detail and no evidence."""
        if type(command) is not LiveOrderCommand:
            raise BitgetRejected(ErrorCode.CONTEXT_MISMATCH)
        with self._account_reads(context, binding, command.scope) as fetch:
            response = fetch(*order_detail_target(command.symbol, command.client_oid))
            observed = observe_order(response, command, attempted_at=attempted_at, now=self._now())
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

    def recover_money(self, context, binding, command, baseline, *, attempted_at):
        baseline.check(command, attempted_at)
        observation, execution = self.recover_executions(context, binding, command,
            attempted_at=attempted_at, price_tick=baseline.price_tick)
        if execution is None and (observation.state != "canceled" or observation.quantity or observation.fee != 0):
            return None
        with self._account_reads(context, binding, command.scope) as fetch:
            after = self._money_snapshot(fetch, command.scope)
            start, end = baseline.snapshot.first_at, after.last_at
            start_ms, end_ms = ((t - parse.EPOCH) // timedelta(milliseconds=1) for t in (start, end))
            pages, cursor = [], None
            for _ in range(MAX_BILL_PAGES):
                response = fetch(*bills_target(start_ms, end_ms, cursor))
                pages.append(response)
                _, cursor, _ = parse_live_bill_page(response, start=start, end=end, now=self._now(), cursor=cursor)
                if cursor is None:
                    return reconcile_live_money(command, baseline, observation, execution, after, tuple(pages),
                                                attempted_at=attempted_at, now=self._now())
            raise ValueError("live account bills exceed the complete pagination bound")
