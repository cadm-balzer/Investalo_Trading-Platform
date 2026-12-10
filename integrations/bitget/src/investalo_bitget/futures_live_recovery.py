"""Read-only recovery of an order created with the pilot's Futures key."""
from datetime import timedelta

from . import parse
from .futures_live_account import LiveTradingKeyAccountClient, MAX_AGE
from .futures_live_fills import MAX_PAGES, parse_live_fill_page, reconcile_live_executions
from .futures_live_order import LiveOrderCommand, observe_order
from .futures_live_targets import fills_target, order_detail_target
from .models import AccountBinding, BitgetRejected, ErrorCode


class LiveOrderRecoveryClient(LiveTradingKeyAccountClient):
    def recover_executions(self, context, binding, command, *, attempted_at, price_tick):
        """Return terminal execution evidence, or a pending detail and no evidence."""
        if (type(command) is not LiveOrderCommand or type(binding) is not AccountBinding
                or binding.expected_egress_ip is None
                or (str(binding.owner.tenant_id), str(binding.owner.user_id),
                    binding.expected_uid, binding.expected_parent_id) != (
                    command.scope.tenant_id, command.scope.user_id, command.scope.broker_uid,
                    command.scope.parent_uid)):
            raise BitgetRejected(ErrorCode.CONTEXT_MISMATCH)
        self._context(context, binding)
        if not self._cohort.acquire(blocking=False):
            raise BitgetRejected(ErrorCode.LOCAL_RATE_LIMIT)
        try:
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
        finally:
            self._cohort.release()
