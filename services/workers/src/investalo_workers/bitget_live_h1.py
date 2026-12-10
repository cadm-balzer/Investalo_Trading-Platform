"""Production-market observations and the pilot's read-only startup assessment."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from uuid import UUID

from investalo_bitget.futures_demo_signals import SYMBOLS, boundary
from investalo_bitget.futures_live_account import LiveCohortExpired
from investalo_bitget.futures_live_order import LiveMarketLimits
from investalo_trading.futures_signals import IndicatorParameters
from investalo_trading.indicators import advance
from investalo_trading.models import IndicatorState

from .bitget_live_admission import (
    assess_live_admission, live_first_stage_notional, live_first_stage_size, live_wallet_budget,
    wallet_margin_confirmed,
)
from .bitget_live_h1_reconciliation import LiveH1Reconciliation

SIGNAL_TTL = timedelta(seconds=30)


@dataclass(frozen=True, repr=False)
class LiveSetup:
    account_status: str
    connection_id: UUID | None
    credential_revision: int | None
    storage_version: int | None
    capital: Decimal | None
    capital_revision: int


@dataclass(frozen=True)
class LiveH1Observation:
    hour: datetime
    market_source_digest: str
    accepted_contracts: tuple[str, ...]
    signal_candidates: tuple[str, ...]
    contract_blockers: tuple[tuple[str, tuple[str, ...]], ...]
    state: str


class LiveH1Observer:
    def __init__(self, *, warmup, market, read_setup, account_client, clock, reconciliation=None):
        if reconciliation is not None and type(reconciliation) is not LiveH1Reconciliation:
            raise ValueError("scoped live H1 reconciliation required")
        self.warmup, self.market = warmup, market
        self.read_setup, self.account_client, self.clock = read_setup, account_client, clock
        self.reconciliation = reconciliation
        self._window = None
        self._signals = ()

    def _initial_signals(self, window):
        if self._window == window.source_digest:
            return self._signals
        parameters = IndicatorParameters()
        signals = []
        for index, symbol in enumerate(window.symbols):
            indicator = IndicatorState()
            for frame in window.frames[:-1]:
                indicator = advance(indicator, frame.trade[index], parameters)
            previous = indicator.rsi
            current = advance(indicator, window.frames[-1].trade[index], parameters).rsi
            if previous is not None and current is not None and previous < 30 and current < 30:
                signals.append(symbol)
        self._window, self._signals = window.source_digest, tuple(signals)
        return self._signals

    def observe(self, *, symbols, basket_limit):
        if (type(symbols) is not tuple or not 3 <= len(symbols) <= len(SYMBOLS)
                or len(set(symbols)) != len(symbols) or any(symbol not in SYMBOLS for symbol in symbols)
                or type(basket_limit) is not int or not 3 <= basket_limit <= len(SYMBOLS)):
            raise ValueError("explicit live candidate set and basket limit required")
        if self.reconciliation is not None:
            self.reconciliation.restore_activity()
        hour = boundary(self.clock())
        window = self.warmup.collect(symbols, hour)
        signals = self._initial_signals(window)
        market = self.market.read()
        limits = {row["symbol"]: LiveMarketLimits.from_contract(row, row["symbol"])
                  for row in market.contracts if row["symbol"] in symbols}
        asks = dict(market.asks)
        if set(symbols) != limits.keys() or not set(symbols) <= asks.keys():
            raise ValueError("live contract limits unavailable")

        def result(state, accepted=(), blockers=()):
            elapsed = self.clock() - hour
            if not timedelta(0) <= elapsed < timedelta(hours=1):
                raise ValueError("live observation crossed H1 boundary")
            return LiveH1Observation(hour, market.source_digest, tuple(accepted),
                                     signals if elapsed <= SIGNAL_TTL else (), tuple(blockers), state)

        setup = self.read_setup()
        if setup.account_status == "paused":
            return result("account_paused")
        if setup.connection_id is None:
            return result("waiting_for_futures_key")

        def minimum_blocker(wallet, symbol):
            if wallet.asset_mode != "single" or wallet.assets not in ((), None):
                return ()
            ceiling = live_wallet_budget(wallet, capital=setup.capital, basket_limit=basket_limit)
            if ceiling is not None and live_first_stage_notional(ceiling) < limits[symbol].minimum_notional:
                return ("first_stage_below_broker_minimum",)
            return ()

        client, binding = self.account_client(setup)
        try:
            cohorts = client.capture_contracts(binding.owner, binding, contracts=symbols)
        except LiveCohortExpired:
            wallet, profile = client.read_startup_profile(binding.owner, binding, contract=symbols[0])
            if self.read_setup() != setup:
                raise ValueError("live setup changed during startup assessment") from None
            blockers = []
            if (profile.asset_mode, profile.position_mode) != ("single", "one_way_mode"):
                blockers.append("unsupported_contract_mode")
            if not wallet_margin_confirmed(wallet, allow_blank_grant=client.allow_blank_grant):
                blockers.append("wallet_margin_unconfirmed")
            confirmed = tuple((symbol, tuple(blockers) + minimum_blocker(wallet, symbol)) for symbol in symbols)
            confirmed = tuple((symbol, reasons) for symbol, reasons in confirmed if reasons)
            if not confirmed:
                raise
            return result("account_blocked", blockers=confirmed)
        if self.read_setup() != setup:
            raise ValueError("live setup changed during startup assessment")
        blockers = []
        accepted = []
        now = self.clock()
        for cohort in cohorts:
            if self.reconciliation is None:
                admission = assess_live_admission(cohort, binding=binding, now=now, capital=setup.capital,
                                                  basket_limit=basket_limit, owned=(), unresolved_order=False,
                                                  allow_blank_grant=client.allow_blank_grant)
            else:
                admission = self.reconciliation.assess_admission(cohort, setup=setup, binding=binding, now=now,
                                                                  basket_limit=basket_limit,
                                                                  allow_blank_grant=client.allow_blank_grant)
            symbol = cohort.contract.symbol
            if admission.blockers:
                blockers.append((symbol, admission.blockers + minimum_blocker(cohort.wallet, symbol)))
            elif admission.new_basket_capital is not None and admission.new_basket_capital > 0:
                _, reason = live_first_stage_size(admission.new_basket_capital, asks[symbol], limits[symbol])
                if reason:
                    blockers.append((symbol, (reason,)))
                else:
                    accepted.append(symbol)
            else:
                blockers.append((symbol, ("no_available_basket_capital",)))
        state = "account_observed" if accepted else "account_blocked"
        return result(state, accepted, blockers)
