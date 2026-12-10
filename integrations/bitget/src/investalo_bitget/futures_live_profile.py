"""Private profile changes for a flat Classic USDT-M account."""
from datetime import timedelta
from decimal import Decimal
import ssl
from urllib.error import HTTPError
from urllib.request import HTTPSHandler, ProxyHandler, Request, build_opener

from . import parse
from .futures_demo_signals import SYMBOLS
from .futures_live_account import LiveAccountCohort
from .futures_live_order import canonical
from .futures_live_settlement import check_live_scope
from .models import BitgetRejected, ErrorCode
from .signing import Credentials, ORIGIN, hmac_sha256_base64
from .transport import ReadResponse, _NoRedirect

POSITION_PATH = "/api/v2/mix/account/set-position-mode"
MARGIN_PATH = "/api/v2/mix/account/set-margin-mode"
LEVERAGE_PATH = "/api/v2/mix/account/set-leverage"


def profile_change(profile, action):
    if profile.asset_mode != "single" or profile.symbol not in SYMBOLS:
        raise ValueError("single-asset live contract required")
    fields = {"productType": "USDT-FUTURES"}
    if action == "position":
        if profile.position_mode == "one_way_mode":
            return None
        if profile.position_mode != "hedge_mode":
            raise ValueError("unconfirmed live position mode")
        return POSITION_PATH, canonical({**fields, "posMode": "one_way_mode"})
    if profile.position_mode != "one_way_mode":
        raise ValueError("confirm One-Way before changing the contract")
    fields.update(symbol=profile.symbol, marginCoin="USDT")
    if action == "margin":
        if profile.margin_mode == "isolated":
            return None
        if profile.margin_mode != "crossed":
            raise ValueError("unconfirmed live margin mode")
        return MARGIN_PATH, canonical({**fields, "marginMode": "isolated"})
    if action == "leverage" and profile.margin_mode == "isolated":
        if profile.long_leverage == Decimal(2):
            return None
        if profile.long_leverage is None or profile.long_leverage <= 0:
            raise ValueError("unconfirmed live leverage")
        return LEVERAGE_PATH, canonical({**fields, "leverage": "2"})
    raise ValueError("unsupported live profile change")


def change_live_profile(*, action, symbol, scope, binding, credentials, capture, read_profile,
                        guard, commit_attempt, clock, send=None):
    """Require fresh authenticated flatness before a one-time settings POST."""
    check_live_scope(scope, binding)
    if type(credentials) is not Credentials or symbol not in SYMBOLS:
        raise ValueError("current live profile credentials required")
    guard()
    cohort = capture(symbol)
    if (type(cohort) is not LiveAccountCohort or cohort.contract.symbol != symbol
            or cohort.wallet.asset_mode != "single" or cohort.positions or cohort.pending):
        raise ValueError("USDT-M positions and orders must be empty before a profile change")
    cohort.check(binding, clock())
    expected = profile_change(cohort.contract, action)
    if expected is None:
        return False
    path, body = expected
    commit_attempt(action, symbol, cohort, body)
    guard()
    at = clock()
    cohort.check(binding, at)
    timestamp = str((at - parse.EPOCH) // timedelta(milliseconds=1))
    signature = hmac_sha256_base64(credentials._secret_key, f"{timestamp}POST{path}".encode("ascii") + body)
    request = Request(ORIGIN + path, data=body, method="POST", headers={
        "ACCESS-KEY": credentials._api_key, "ACCESS-SIGN": signature,
        "ACCESS-TIMESTAMP": timestamp, "ACCESS-PASSPHRASE": credentials._passphrase,
        "Accept": "application/json", "Content-Type": "application/json",
    })
    failure = None
    try:
        parse.envelope((send or _send_settings)(request))
    except Exception as error:
        failure = error.code.value if isinstance(error, BitgetRejected) else "settings_post_unconfirmed"
    guard()
    profile = read_profile(symbol)
    if profile.symbol != symbol or profile_change(profile, action) is not None:
        raise ValueError(failure or "broker did not confirm the live profile change")
    guard()
    return True


def _send_settings(request):
    tls = ssl.create_default_context()
    tls.minimum_version = ssl.TLSVersion.TLSv1_2
    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=tls), _NoRedirect())
    try:
        with opener.open(request, timeout=4) as response:
            payload = response.read(16_385)
            if response.status != 200 or len(payload) > 16_384:
                raise BitgetRejected(ErrorCode.HTTP_FAILURE)
            return ReadResponse(response.status, payload)
    except HTTPError as error:
        error.close()
        raise BitgetRejected(ErrorCode.HTTP_FAILURE) from None
    except BitgetRejected:
        raise
    except Exception:
        raise BitgetRejected(ErrorCode.TRANSPORT_FAILURE) from None
