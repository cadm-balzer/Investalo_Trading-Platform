"""Publish settled live executions through the worker-bound journal function."""
from uuid import UUID

from psycopg.types.json import Jsonb

from .bitget_live_outbox import LiveOrderOutbox


def publish_live_trades(outbox, *, connect, offset=0):
    if type(outbox) is not LiveOrderOutbox:
        raise ValueError("restored live journal required")
    scope = outbox.scope
    rows = outbox.trade_rows(offset=offset)
    if not rows:
        return offset
    with connect() as db:
        accepted = db.execute("SELECT platform.record_bitget_live_trade_fills(%s,%s,%s)",
                              (UUID(scope.account_id), UUID(scope.trading_connection_id), Jsonb(rows))).fetchone()
        if accepted != (len(rows),):
            raise ValueError("live journal acknowledgement unknown")
    return offset + len(rows)
