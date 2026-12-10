"""Reconcile a restored Echtgeld journal before evaluating new H1 entries."""
from investalo_bitget.futures_live_settlement import check_live_scope

from .bitget_live_journal import publish_live_trades
from .bitget_live_outbox import LiveOrderOutbox


class LiveH1Reconciliation:
    def __init__(self, *, account_id, outbox, read_setup, account_client, publish_connect=None):
        if type(outbox) is not LiveOrderOutbox or str(account_id) != outbox.scope.account_id:
            raise ValueError("original live account and restored journal required")
        self.outbox = outbox
        self.read_setup = read_setup
        self.account_client = account_client
        self.publish_connect = publish_connect
        self.published = 0

    def _key(self, setup):
        if (str(setup.connection_id) != self.outbox.scope.trading_connection_id
                or setup.credential_revision is None or setup.storage_version is None):
            raise ValueError("the original live journal connection is unavailable")
        return setup.connection_id, setup.credential_revision, setup.storage_version

    def restore_activity(self, *, recover_order=True):
        """Recover the original attempted order via GET, then publish committed rows."""
        setup = self.read_setup()
        key_revision = self._key(setup)

        def guard():
            if self._key(self.read_setup()) != key_revision:
                raise ValueError("the Futures key changed during live order recovery")

        pending = self.outbox.pending
        if pending is not None and recover_order:
            if pending.credential_revision != setup.credential_revision:
                raise ValueError("the live order was attempted with a different key revision")
            client, binding = self.account_client(setup)
            check_live_scope(self.outbox.scope, binding)
            guard()
            self.outbox.settle_money(client=client, owner=binding.owner, binding=binding, before_commit=guard)
        if self.publish_connect is not None:
            guard()
            self.published = publish_live_trades(self.outbox, connect=self.publish_connect, offset=self.published)

    def assess_admission(self, cohort, *, setup, binding, now, basket_limit, allow_blank_grant=False):
        self._key(setup)
        return self.outbox.assess_admission(cohort, binding=binding, now=now, capital=setup.capital,
                                            basket_limit=basket_limit, allow_blank_grant=allow_blank_grant)
