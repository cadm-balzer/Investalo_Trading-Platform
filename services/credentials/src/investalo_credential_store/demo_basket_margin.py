"""Fixed native read producer; original before-image lives in the attempt journal."""
import os
import threading
import time

from investalo_bitget import parse
from investalo_bitget.models import BitgetRejected
from investalo_bitget.futures_demo import DemoRejected
from investalo_bitget.futures_demo_margin import (
    MAX_PAGES, capture_margin_baseline, parse_bill_page, reconcile_margin, reconcile_exit,
)
from investalo_bitget.futures_demo_basket import BasketExitIntent
from investalo_bitget.futures_demo_settlement import reconcile_order_funding
from .demo_basket_orders import SignedBasketRequest, BasketMarginEvidence, BasketExitEvidence
from .models import _PrivateImmutable
from investalo_bitget.futures_demo_policy import ApprovedDemoStrategyPolicy


class BasketNativeMarginSource(_PrivateImmutable):
    __slots__ = ("transport", "now", "pid", "_last_start", "_pacing_lock", "policy")

    def __init__(self, *, transport, milliseconds=lambda: time.time_ns() // 1_000_000, policy=None):
        if not callable(transport) or not callable(milliseconds):
            raise DemoRejected("invalid_native_margin_source")
        if policy is not None and type(policy) is not ApprovedDemoStrategyPolicy:
            raise DemoRejected("own_approved_demo_strategy_policy_required")
        for name, value in dict(transport=transport, now=milliseconds, pid=os.getpid(),
                                _last_start=None, _pacing_lock=threading.Lock(), policy=policy).items():
            object.__setattr__(self, name, value)

    def _get(self, lease, intent, operation, guard, **window):
        if self.pid != os.getpid():
            raise DemoRejected("fork_inherited_margin_source")
        if self.policy:
            self.policy.check(intent.binding, lease.spec.credential_revision)
        with self._pacing_lock:
            if self._last_start is not None:
                time.sleep(max(0, .11 - (time.monotonic() - self._last_start)))
            guard()
            object.__setattr__(self, "_last_start", time.monotonic())
            packet = SignedBasketRequest(lease, intent, operation, timestamp_ms=self.now(), **window)
        result = self.transport(packet)
        guard()
        return result

    def capture(self, lease, intent, *, context, expected_positions, guard):
        wallet = self._get(lease, intent, "wallet", guard)
        positions = self._get(lease, intent, "positions", guard)
        return capture_margin_baseline(wallet, positions, intent, context=context,
            now_ms=self.now(), expected_positions=expected_positions, policy=self.policy)

    def resolve(self, lease, intent, observation, positions, *, baseline,
                context, expected_positions, attempted_ms, guard, book=None, order_response=None, entry_market=None):
        if baseline is None or observation.state not in ("filled", "canceled"):
            return None
        try:
            wallet = self._get(lease, intent, "wallet", guard)
            # Fresh response clock bounds a fixed complete bill window, not "latest".
            _, wallet_at = parse.envelope(wallet)
            _, positions_at = parse.envelope(positions)
            from .demo_basket_orders import milliseconds
            end_ms = max(milliseconds(wallet_at), milliseconds(positions_at), observation.response_ms)
            pages, cursor = [], None
            for _ in range(MAX_PAGES):
                page = self._get(lease, intent, "bills", guard, start_ms=baseline.start_ms,
                                 end_ms=end_ms, cursor=cursor)
                pages.append(page)
                _, cursor, _ = parse_bill_page(page, intent, context=context, now_ms=self.now(),
                    start_ms=baseline.start_ms, end_ms=end_ms, cursor=cursor)
                if cursor is None:
                    break
            if order_response is not None and book is not None:
                from investalo_bitget.futures_demo_entry_recovery import entry_recovery
                from investalo_trading.futures_broker_entry_recovery import recover_broker_entry
                from datetime import timedelta
                recovery = entry_recovery(baseline,wallet,positions,tuple(pages),order_response,
                    intent,observation,book,context=context,now_ms=self.now(),
                    expected_positions=expected_positions,attempted_ms=attempted_ms,policy=self.policy,market=entry_market)
                if recovery is not None:
                    recover_broker_entry(book,recovery,book.revision,
                        parse.EPOCH+timedelta(milliseconds=self.now()))
                    return recovery
            reducer = reconcile_exit if type(intent) is BasketExitIntent else reconcile_margin
            result = reducer(baseline, wallet, positions, tuple(pages), intent, observation,
                context=context, now_ms=self.now(), expected_positions=expected_positions,
                attempted_ms=attempted_ms, policy=self.policy)
            if result is None and book is not None:
                return reconcile_order_funding(baseline,wallet,positions,tuple(pages),intent,observation,book,
                    context=context,now_ms=self.now(),expected_positions=expected_positions,
                    attempted_ms=attempted_ms, policy=self.policy)
        except (ValueError, BitgetRejected, OSError):
            # The order fill remains observable with unknown margin. A separate
            # final dispatcher lease/actor guard still prevents revoked publication.
            return None
        if result is None:
            return None
        if type(intent) is BasketExitIntent:
            margin, pnl, source, at = result
            return BasketExitEvidence(intent.order_digest, source, observation.quantity, margin, pnl, at, end_ms)
        margin, source, at = result
        return BasketMarginEvidence(intent.order_digest, source, observation.quantity, margin, at, end_ms)
