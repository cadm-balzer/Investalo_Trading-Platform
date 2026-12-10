"""Capture a fresh Classic USDT-M account cohort with signed GETs."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, localcontext
import hashlib
import threading
import time

from . import parse
from .client import ClassicReadClient
from .futures_live_identity import futures_trading_identity
from .futures_live_targets import (ORDER_STATUSES, PLAN_TYPES, POSITIONS, PRODUCT, config_target,
                                   order_id, pending_target, symbol)
from .models import AccountBinding, BitgetRejected, ErrorCode, FuturesAccount, ProductType
from .signing import FUTURES_PATH

MAX_AGE = timedelta(seconds=5)
FUTURE_SKEW = timedelta(seconds=1)
PAGE_LIMIT = 6


class LiveCohortExpired(BitgetRejected):
    def __init__(self):
        super().__init__(ErrorCode.INVALID_RESPONSE)


@dataclass(frozen=True, repr=False)
class LivePosition:
    symbol: str
    side: str
    quantity: Decimal
    available: Decimal
    average_entry: Decimal
    leverage: Decimal
    position_mode: str
    margin_mode: str


@dataclass(frozen=True, repr=False)
class LivePending:
    symbol: str
    native_id: str
    family: str


@dataclass(frozen=True, repr=False)
class LiveContractMode:
    symbol: str
    position_mode: str
    asset_mode: str
    margin_mode: str
    long_leverage: Decimal | None


@dataclass(frozen=True, repr=False)
class LiveAccountCohort:
    binding: AccountBinding
    wallet: FuturesAccount
    positions: tuple[LivePosition, ...]
    positions_at: datetime
    pending: tuple[LivePending, ...]
    contract: LiveContractMode
    captured_at: datetime
    expires_at: datetime
    response_hashes: tuple[str, ...]

    def check(self, binding, at):
        if binding != self.binding or not self.captured_at <= at < self.expires_at:
            raise BitgetRejected(ErrorCode.CONTEXT_MISMATCH)


def _reject():
    raise BitgetRejected(ErrorCode.INVALID_RESPONSE)


def _positions(raw):
    if type(raw) is not list or len(raw) > 1000:
        _reject()
    positions = []
    seen = set()
    for row in raw:
        if type(row) is not dict or row.get("marginCoin") != "USDT":
            _reject()
        contract, side = symbol(row.get("symbol")), row.get("holdSide")
        mode, margin = row.get("posMode"), row.get("marginMode")
        if (side not in ("long", "short") or mode not in ("one_way_mode", "hedge_mode")
                or margin not in ("isolated", "crossed") or (contract, side) in seen):
            _reject()
        seen.add((contract, side))
        total, available, locked = (parse.amount(row.get(field)) for field in ("total", "available", "locked"))
        if total is None or available is None or locked is None:
            _reject()
        with localcontext() as context:
            context.prec = 160
            if total != available + locked:
                _reject()
        if total:
            average = parse.amount(row.get("openPriceAvg"))
            leverage = parse.amount(row.get("leverage"))
            if not average or not leverage:
                _reject()
            positions.append(LivePosition(contract, side, total, available, average, leverage, mode, margin))
    return tuple(positions)


def _contract(raw, contract):
    if type(raw) is not dict or raw.get("symbol", contract) != contract or raw.get("marginCoin") != "USDT":
        _reject()
    leverage = raw.get("isolatedLongLever")
    # Classic's per-contract endpoint also reports leverage as a JSON integer.
    if type(leverage) is int:
        leverage = str(leverage)
    return LiveContractMode(contract, raw.get("posMode"), raw.get("assetMode"), raw.get("marginMode"),
                            parse.amount(leverage))


class ClassicLiveAccountClient(ClassicReadClient):
    """One caller-owned scoped Classic key. Incomplete pending coverage fails closed."""

    def __init__(self, *args, now=None, wait=time.sleep, **kwargs):
        super().__init__(*args, **kwargs)
        self._now = now or (lambda: datetime.now(timezone.utc))
        self._wait = wait
        self._cohort = threading.Lock()

    def capture(self, context, binding, *, contract):
        return self.capture_contracts(context, binding, contracts=(contract,))[0]

    def capture_contracts(self, context, binding, *, contracts):
        return self._capture_guarded(context, binding, contracts)

    def _capture_guarded(self, context, binding, contracts, *, include_sources=False):
        if type(binding) is not AccountBinding or binding.expected_egress_ip is None:
            raise BitgetRejected(ErrorCode.IP_GATE_REQUIRED)
        if (type(contracts) is not tuple or not 1 <= len(contracts) <= 7
                or len(set(map(symbol, contracts))) != len(contracts)):
            raise BitgetRejected(ErrorCode.INVALID_REQUEST)
        if not self._cohort.acquire(blocking=False):
            raise BitgetRejected(ErrorCode.LOCAL_RATE_LIMIT)
        try:
            return self._capture(context, binding, contracts, include_sources=include_sources)
        finally:
            self._cohort.release()

    def _capture(self, context, binding, contracts, *, include_sources=False):
        started = self._now()
        info = self.read_identity(context, binding=binding)
        if info.ip_whitelist != (binding.expected_egress_ip,):
            raise BitgetRejected(ErrorCode.IP_MISMATCH)
        earliest = min(started, info.server_time)
        if not started - MAX_AGE <= info.server_time <= self._now() + FUTURE_SKEW:
            _reject()
        parallel = len(contracts) > 1
        pacing = threading.Lock()
        last_started = None
        hashes = {}

        def get(path, query):
            nonlocal earliest, last_started
            with pacing:
                if not parallel or last_started is None:
                    self._wait(.11)
                else:
                    self._wait(max(0, .11 - (self._monotonic() - last_started)))
                if not started <= self._now() < earliest + MAX_AGE:
                    raise LiveCohortExpired()
                last_started = self._monotonic()
            response = self._get(path, query)
            raw, at = parse.envelope(response)
            now = self._now()
            if not started - MAX_AGE <= at <= now + FUTURE_SKEW:
                _reject()
            with pacing:
                earliest = min(earliest, at)
                hashes[(path, query)] = hashlib.sha256(response.body).hexdigest()
            return response, raw, at

        def read_pending(family):
            orders = []
            seen = set()
            cursor = None
            for _ in range(PAGE_LIMIT):
                _, raw, _ = get(*pending_target(family, cursor))
                if type(raw) is not dict or "endId" not in raw or "entrustedList" not in raw:
                    _reject()
                ending = order_id(raw["endId"], nullable=True)
                values = raw["entrustedList"]
                if ending is None and values in (None, []):
                    return orders
                if type(values) is not list or not 1 <= len(values) <= 100 or ending is None:
                    _reject()
                ids = set()
                for row in values:
                    if type(row) is not dict or (family in ORDER_STATUSES and row.get("status") != family):
                        _reject()
                    native_id = order_id(row.get("orderId"))
                    if native_id in seen or cursor is not None and int(native_id) >= int(cursor):
                        _reject()
                    seen.add(native_id)
                    ids.add(native_id)
                    orders.append(LivePending(symbol(row.get("symbol")), native_id, family))
                if ending not in ids or int(ending) != min(map(int, ids)):
                    _reject()
                cursor = ending
            _reject()

        with ExitStack() as stack:
            run = stack.enter_context(ThreadPoolExecutor(max_workers=3)).map if parallel else map
            targets = ((FUTURES_PATH, PRODUCT), (POSITIONS, PRODUCT + (("marginCoin", "USDT"),)),
                       *(config_target(contract) for contract in contracts))
            wallet, position_packet, *profiles = run(lambda target: get(*target), targets)
            accounts, _ = parse.futures_accounts(wallet[0], ProductType.USDT)
            if len(accounts) != 1 or accounts[0].available is None or accounts[0].account_equity is None:
                _reject()
            _, raw_positions, positions_at = position_packet
            positions = _positions(raw_positions)
            modes = tuple(_contract(profile[1], contract) for profile, contract in zip(profiles, contracts, strict=True))
            orders = tuple(order for batch in run(read_pending, (*ORDER_STATUSES, *PLAN_TYPES)) for order in batch)
        if len({order.native_id for order in orders}) != len(orders):
            _reject()
        observed = self._now()
        expires = earliest + MAX_AGE
        if not started <= observed < expires:
            raise LiveCohortExpired()
        source_hashes = tuple(hashes[key] for key in (sorted(hashes) if parallel else hashes))
        cohorts = tuple(LiveAccountCohort(binding, accounts[0], positions, positions_at, orders, mode,
                                          observed, expires, source_hashes) for mode in modes)
        return (cohorts, wallet[0], position_packet[0]) if include_sources else cohorts


class LiveTradingKeyAccountClient(ClassicLiveAccountClient):
    """Reads the same live account through a previously verified Futures trading key."""

    _parse_identity = staticmethod(futures_trading_identity)
    allow_blank_grant = False

    def read_startup_profile(self, context, binding, *, contract):
        """Read global startup terms without treating the result as an admission cohort."""
        symbol(contract)
        if not self._cohort.acquire(blocking=False):
            raise BitgetRejected(ErrorCode.LOCAL_RATE_LIMIT)
        try:
            started = self._now()
            wallet = self.read_bound_usdt_futures(context, binding)
            self._wait(.11)
            raw, contract_at = parse.envelope(self._get(*config_target(contract)))
            observed = self._now()
            clocks = (started, wallet.identity.server_time, wallet.server_time, contract_at)
            if (len(wallet.accounts) != 1 or not observed - MAX_AGE < min(clocks)
                    or max(clocks) > observed + FUTURE_SKEW):
                raise LiveCohortExpired()
            return wallet.accounts[0], _contract(raw, contract)
        finally:
            self._cohort.release()
