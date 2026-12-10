"""Classic Echtgeld wire contract, independent of the Demo key and order domains."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, localcontext
import hashlib
import json
import re
from urllib.parse import urlencode
from uuid import UUID

from . import parse
from .futures_live_targets import order_detail_target, order_id, symbol
from .models import uid
from .signing import ORIGIN, RedactedHeaders, hmac_sha256_base64, Credentials

SCHEMA = "bitget-classic-live-order/1"
PLACE = "/api/v2/mix/order/place-order"


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def _decimal(value, *, zero=False):
    if (type(value) is not Decimal or not value.is_finite() or not 0 <= value < Decimal("1e30")
            or not zero and not value or len(value.as_tuple().digits) > 48
            or not -30 <= value.as_tuple().exponent <= 30):
        raise ValueError("invalid live order amount")
    return format(value, "f")


@dataclass(frozen=True, repr=False)
class LiveOrderScope:
    tenant_id: str
    user_id: str
    account_id: str
    trading_connection_id: str
    broker_uid: str
    parent_uid: str | None

    def __post_init__(self):
        for value in (self.tenant_id, self.user_id, self.account_id, self.trading_connection_id):
            if type(value) is not str or str(UUID(value)) != value:
                raise ValueError("canonical live connection identifiers required")
        uid(self.broker_uid)
        if self.parent_uid not in (None, "0"):
            uid(self.parent_uid)


@dataclass(frozen=True)
class LiveMarketLimits:
    symbol: str
    quantity_step: Decimal
    minimum_quantity: Decimal
    minimum_notional: Decimal
    market_maximum: Decimal

    def __post_init__(self):
        symbol(self.symbol)
        for value in (self.quantity_step, self.minimum_quantity, self.minimum_notional, self.market_maximum):
            _decimal(value)
        if self.minimum_quantity > self.market_maximum:
            raise ValueError("invalid Bitget Market quantity range")

    @classmethod
    def from_contract(cls, row, contract):
        if type(row) is not dict or row.get("symbol") != symbol(contract) or row.get("symbolStatus") != "normal":
            raise ValueError("live Bitget contract is unavailable")
        fields = ("sizeMultiplier", "minTradeNum", "minTradeUSDT", "maxMarketOrderQty")
        return cls(contract, *(parse.amount(row.get(field)) for field in fields))

    def record(self):
        return {key: value if key == "symbol" else _decimal(value) for key, value in vars(self).items()}


@dataclass(frozen=True, repr=False)
class LiveOrderCommand:
    scope: LiveOrderScope
    command_id: str
    symbol: str
    side: str
    quantity: Decimal
    before_quantity: Decimal
    limits: LiveMarketLimits
    planning_price: Decimal
    frozen_capital: Decimal
    capital_revision: int
    credential_revision: int
    admission_sha256: str
    expires_at: datetime

    def __post_init__(self):
        if type(self.scope) is not LiveOrderScope or str(UUID(self.command_id)) != self.command_id:
            raise ValueError("specific Echtgeld command and connection required")
        symbol(self.symbol)
        if self.side not in ("buy", "sell"):
            raise ValueError("unsupported live order side")
        for value in (self.quantity, self.planning_price, self.frozen_capital):
            _decimal(value)
        _decimal(self.before_quantity, zero=True)
        if (type(self.capital_revision) is not int or self.capital_revision < 1
                or type(self.credential_revision) is not int or self.credential_revision < 1
                or type(self.admission_sha256) is not str or not re.fullmatch("[0-9a-f]{64}", self.admission_sha256)
                or type(self.expires_at) is not datetime or self.expires_at.utcoffset() != timedelta(0)):
            raise ValueError("frozen live admission and revisions required")
        with localcontext() as context:
            context.prec = 160
            if (type(self.limits) is not LiveMarketLimits or self.limits.symbol != self.symbol
                    or self.quantity % self.limits.quantity_step
                    or self.quantity > self.limits.market_maximum):
                raise ValueError("off-grid or oversized live Market quantity")
            if self.side == "buy" and (
                self.quantity < self.limits.minimum_quantity
                or self.quantity * self.planning_price < self.limits.minimum_notional
                or self.quantity * self.planning_price > self.frozen_capital * 2
            ):
                raise ValueError("live entry outside native limits or frozen capital")
        if self.side == "sell" and self.quantity != self.before_quantity:
            raise ValueError("live exit must reduce the exact confirmed position")

    @property
    def client_oid(self):
        return "ivl" + digest((SCHEMA, vars(self.scope), self.command_id))[:29]

    def record(self):
        return {**vars(self), "scope": dict(vars(self.scope)),
                "quantity": _decimal(self.quantity), "before_quantity": _decimal(self.before_quantity, zero=True),
                "limits": self.limits.record(), "planning_price": _decimal(self.planning_price),
                "frozen_capital": _decimal(self.frozen_capital),
                "expires_at": self.expires_at.isoformat()}

    @classmethod
    def from_record(cls, value):
        fields = dict(value)
        fields["scope"] = LiveOrderScope(**fields["scope"])
        fields["limits"] = LiveMarketLimits(**{
            key: value if key == "symbol" else Decimal(value) for key, value in fields["limits"].items()
        })
        for name in ("quantity", "before_quantity", "planning_price", "frozen_capital"):
            fields[name] = Decimal(fields[name])
        fields["expires_at"] = datetime.fromisoformat(fields["expires_at"])
        result = cls(**fields)
        if result.record() != value:
            raise ValueError("noncanonical live command")
        return result

    def placement(self):
        request_body = dict(symbol=self.symbol, productType="USDT-FUTURES", marginCoin="USDT",
                            marginMode="isolated", size=_decimal(self.quantity), side=self.side,
                            orderType="market", reduceOnly="YES" if self.side == "sell" else "NO",
                            clientOid=self.client_oid)
        return PLACE, canonical(request_body)

    def detail(self):
        path, parameters = order_detail_target(self.symbol, self.client_oid)
        return path + "?" + urlencode(parameters)


@dataclass(frozen=True, repr=False)
class LiveTradingCredential:
    """Private lease for a separate verified trading key, supplied by a future provider."""
    scope: LiveOrderScope
    revision: int
    credentials: Credentials
    expires_at: datetime

    def __post_init__(self):
        if (type(self.scope) is not LiveOrderScope or type(self.revision) is not int or self.revision < 1
                or type(self.credentials) is not Credentials or type(self.expires_at) is not datetime
                or self.expires_at.utcoffset() != timedelta(0)):
            raise ValueError("verified live trading lease required")

    def __reduce_ex__(self, protocol):
        raise TypeError("Live credentials serialization denied")


@dataclass(frozen=True, repr=False)
class LiveOrderReadCredential:
    """Orders can still be inspected with the active read key after trading is revoked."""
    scope: LiveOrderScope
    credentials: Credentials
    expires_at: datetime

    def __post_init__(self):
        if (type(self.scope) is not LiveOrderScope or type(self.credentials) is not Credentials
                or type(self.expires_at) is not datetime or self.expires_at.utcoffset() != timedelta(0)):
            raise ValueError("verified live order read lease required")

    def __reduce_ex__(self, protocol):
        raise TypeError("Live credentials serialization denied")


@dataclass(frozen=True, repr=False)
class LiveOrderPacket:
    url: str
    method: str
    body: bytes
    headers: RedactedHeaders

    def __reduce_ex__(self, protocol):
        raise TypeError("Live order packet serialization denied")


def sign_order(command, lease, *, at, recovery=False):
    expected_lease = LiveOrderReadCredential if recovery is True else LiveTradingCredential
    if (type(command) is not LiveOrderCommand or type(lease) is not expected_lease
            or command.scope != lease.scope or type(recovery) is not bool
            or type(at) is not datetime or at.utcoffset() != timedelta(0) or at >= lease.expires_at
            or not recovery and (command.credential_revision != lease.revision
                                 or not at < command.expires_at <= at + timedelta(seconds=5))):
        raise ValueError("live order signing scope expired or changed")
    endpoint, body = (command.detail(), b"") if recovery else command.placement()
    method = "GET" if recovery else "POST"
    timestamp = str((at - datetime(1970, 1, 1, tzinfo=timezone.utc)) // timedelta(milliseconds=1))
    key = lease.credentials
    signature = hmac_sha256_base64(key._secret_key, f"{timestamp}{method}{endpoint}".encode("ascii") + body)
    return LiveOrderPacket(ORIGIN + endpoint, method, body, RedactedHeaders({
        "ACCESS-KEY": key._api_key, "ACCESS-SIGN": signature, "ACCESS-TIMESTAMP": timestamp,
        "ACCESS-PASSPHRASE": key._passphrase, "Content-Type": "application/json", "Accept": "application/json",
    }))


@dataclass(frozen=True, repr=False)
class LiveOrderObservation:
    native_id: str
    state: str
    quantity: Decimal
    average: Decimal | None
    fee: Decimal | None
    observed_at: datetime
    response_sha256: str
    quote_volume: Decimal | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


def observe_order(response, command, *, attempted_at, now, stop_child_id=None):
    """Match native order detail to the attempt. An ACK alone carries no fill evidence."""
    raw, observed = parse.envelope(response)
    if type(raw) is not dict or not timedelta(0) <= now - observed <= timedelta(seconds=5):
        raise ValueError("fresh live order detail required")
    identity = {"clientOid": command.client_oid}
    if stop_child_id is not None:
        if command.side != "sell":
            raise ValueError("native stop must close the recorded long")
        identity = {"orderId": order_id(stop_child_id)}
    expected = {"symbol": command.symbol, **identity, "marginCoin": "USDT",
                "marginMode": "isolated", "posMode": "one_way_mode", "orderType": "market",
                "side": command.side, "reduceOnly": "YES" if command.side == "sell" else "NO"}
    for key, value in expected.items():
        actual = raw.get(key)
        if key in ("symbol", "marginCoin", "reduceOnly") and type(actual) is str and actual.isascii():
            actual = actual.upper()
        if actual != value:
            raise ValueError("live order identity mismatch")
    if (raw.get("posSide") not in ("net", "long") or parse.amount(raw.get("leverage")) != Decimal(2)
            or parse.amount(raw.get("size")) != command.quantity):
        raise ValueError("live order terms mismatch")
    state = raw.get("state")
    quantity, average = parse.amount(raw.get("baseVolume")), parse.amount(raw.get("priceAvg"))
    fee = parse.amount(raw.get("fee"), signed=True)
    if (state not in ("live", "partially_filled", "filled", "canceled")
            or quantity is None or quantity > command.quantity
            or state == "live" and quantity != 0
            or state == "filled" and quantity != command.quantity
            or state == "partially_filled" and not 0 < quantity < command.quantity
            or state == "canceled" and quantity == command.quantity
            or quantity and not average or not quantity and average not in (None, Decimal(0))):
        raise ValueError("live order cumulative fill mismatch")
    with localcontext() as context:
        context.prec = 160
        if quantity % command.limits.quantity_step:
            raise ValueError("off-grid live fill")
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    started_ms = (attempted_at - epoch) // timedelta(milliseconds=1)
    observed_ms = (observed - epoch) // timedelta(milliseconds=1)
    created_ms = parse.timestamp_ms(raw.get("cTime"))
    updated_ms = parse.timestamp_ms(raw.get("uTime"))
    if not started_ms <= created_ms <= updated_ms <= observed_ms:
        raise ValueError("live order clock mismatch")
    quote = parse.amount(raw.get("quoteVolume"))
    return LiveOrderObservation(order_id(raw.get("orderId")), state, quantity, average, fee, observed,
                                hashlib.sha256(response.body).hexdigest(), quote,
                                epoch + timedelta(milliseconds=created_ms),
                                epoch + timedelta(milliseconds=updated_ms))
