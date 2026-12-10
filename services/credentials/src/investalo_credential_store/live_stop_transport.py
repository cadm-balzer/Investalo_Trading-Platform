"""Live transport for the same fixed position-loss operations used by Demo."""
from urllib.request import Request, ProxyHandler, HTTPSHandler, build_opener
from urllib.error import HTTPError
import ssl

from investalo_bitget.futures_demo_signals import milliseconds
from investalo_bitget.futures_live_order import LiveTradingCredential
from investalo_bitget.futures_live_stop import LiveNativeStop
from investalo_bitget.signing import ORIGIN, hmac_sha256_base64
from investalo_bitget.transport import _NoRedirect, ReadResponse
from .demo_stop_transport import stop_request


def send_live_position_stop(lease, stop, at):
    if (type(lease) is not LiveTradingCredential or type(stop) is not LiveNativeStop or stop.confirmed
            or stop.command.scope != lease.scope or stop.command.credential_revision != lease.revision
            or not stop.at <= at < min(lease.expires_at, stop.command.expires_at)):
        raise ValueError("current and recorded live stop lease required")
    operation = "modify" if stop.plan_id is not None else "place"
    method, target, body = stop_request(operation, stop.command.symbol, stop.client_oid,
                                       trigger=stop.trigger, order_id=stop.plan_id)
    timestamp = str(milliseconds(at))
    credentials = lease.credentials
    headers = {
        "ACCESS-KEY": credentials._api_key,
        "ACCESS-PASSPHRASE": credentials._passphrase,
        "ACCESS-SIGN": hmac_sha256_base64(credentials._secret_key, (timestamp + method + target).encode() + body),
        "ACCESS-TIMESTAMP": timestamp,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    tls = ssl.create_default_context()
    tls.minimum_version = ssl.TLSVersion.TLSv1_2
    try:
        with build_opener(ProxyHandler({}), HTTPSHandler(context=tls), _NoRedirect()).open(
            Request(ORIGIN + target, data=body, method=method, headers=headers), timeout=4
        ) as response:
            payload = response.read(16_385)
            if response.status != 200 or len(payload) > 16_384:
                raise ValueError()
            return ReadResponse(response.status, payload)
    except HTTPError as exc:
        exc.close()
        raise ValueError("native live protection response unconfirmed") from None
    except Exception:
        raise ValueError("native live protection response unconfirmed") from None
