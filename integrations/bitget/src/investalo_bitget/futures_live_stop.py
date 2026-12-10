"""Durable Classic live position-loss terms and native plan identity."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from . import parse
from .futures_live_order import LiveOrderCommand, digest
from .futures_live_settlement import LiveMoneyBaseline
from .futures_live_targets import order_id


@dataclass(frozen=True, repr=False)
class LiveNativeStop:
    command: LiveOrderCommand
    baseline: LiveMoneyBaseline
    at: datetime
    trigger: Decimal
    previous: Decimal | None = None
    plan_id: str | None = None
    confirmed: bool = False

    def __post_init__(self):
        if (type(self.command) is not LiveOrderCommand or self.command.side != "sell"
                or type(self.baseline) is not LiveMoneyBaseline or type(self.at) is not datetime
                or self.at >= self.command.expires_at or type(self.confirmed) is not bool
                or self.trigger != self.command.planning_price or self.trigger <= 0
                or self.previous is not None and (self.plan_id is None or not 0 < self.previous < self.trigger)
                or self.confirmed and self.plan_id is None):
            raise ValueError("invalid live native protection")
        if self.plan_id is not None:
            order_id(self.plan_id)
        self.baseline.check(self.command, self.at)

    @property
    def client_oid(self):
        return "ivs" + digest(("bitget-live-native-stop/1", vars(self.command.scope),
                               self.command.symbol, self.baseline.cycle))[:29]

    def record(self):
        return dict(command=self.command.record(), baseline=self.baseline.record(), at=self.at.isoformat(),
                    trigger=str(self.trigger), previous=str(self.previous) if self.previous is not None else None,
                    plan_id=self.plan_id, confirmed=self.confirmed)

    @classmethod
    def from_record(cls, value):
        row = cls(LiveOrderCommand.from_record(value["command"]), LiveMoneyBaseline.from_record(value["baseline"]),
                  datetime.fromisoformat(value["at"]), Decimal(value["trigger"]),
                  Decimal(value["previous"]) if value["previous"] is not None else None,
                  value["plan_id"], value["confirmed"])
        if row.record() != value:
            raise ValueError("invalid native stop journal data")
        return row

    def match(self, raw, *, executed=False):
        if (type(raw) is not dict or raw.get("clientOid") != self.client_oid
                or str(raw.get("symbol", "")).upper() != self.command.symbol
                or raw.get("planType") != "pos_loss" or raw.get("triggerType") != "fill_price"
                or raw.get("planStatus") != ("executed" if executed else "not_trigger")):
            raise ValueError("native stop plan identity changed")
        plan_id = order_id(raw.get("orderId"))
        if self.plan_id is not None and plan_id != self.plan_id:
            raise ValueError("native stop plan id changed")
        trigger = parse.amount(raw.get("triggerPrice"))
        if trigger not in (self.trigger, self.previous) or trigger is None:
            raise ValueError("native stop trigger changed")
        if not executed:
            size = raw.get("size")
            if (str(raw.get("marginCoin", "")).upper() != "USDT"
                    or raw.get("posMode") != "one_way_mode" or raw.get("marginMode") != "isolated"
                    or raw.get("side") != "sell" or raw.get("posSide") not in ("long", "net")
                    or raw.get("executePrice") not in ("", "0", None)
                    or size not in ("", "0", None) and parse.amount(size) != self.command.quantity):
                raise ValueError("native stop plan terms changed")
        return plan_id, trigger
