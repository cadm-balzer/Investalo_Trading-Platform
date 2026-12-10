"""Fixed HTTPS sender for an already approved Echtgeld Market order."""
import ssl
from urllib.error import HTTPError
from urllib.request import HTTPSHandler, ProxyHandler, Request, build_opener

from .futures_live_order import LiveOrderCommand, LiveOrderPacket, PLACE
from .models import BitgetRejected, ErrorCode
from .signing import ORIGIN
from .transport import ReadResponse, _NoRedirect

MAX_RESPONSE = 16_384


def send_live_market_order(command, packet):
    if type(command) is not LiveOrderCommand or type(packet) is not LiveOrderPacket:
        raise BitgetRejected(ErrorCode.INVALID_REQUEST)
    if (packet.method != "POST" or packet.url != ORIGIN + PLACE or packet.body != command.placement()[1]
            or set(packet.headers) != {"ACCESS-KEY", "ACCESS-SIGN", "ACCESS-TIMESTAMP", "ACCESS-PASSPHRASE",
                                        "Content-Type", "Accept"}
            or packet.headers["Content-Type"] != "application/json"):
        raise BitgetRejected(ErrorCode.INVALID_REQUEST)

    context = ssl.create_default_context()
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=context), _NoRedirect())
    request = Request(packet.url, method="POST", data=packet.body, headers=dict(packet.headers))
    try:
        with opener.open(request, timeout=4) as response:
            body = response.read(MAX_RESPONSE + 1)
            if response.status != 200 or len(body) > MAX_RESPONSE:
                raise BitgetRejected(ErrorCode.HTTP_FAILURE)
            return ReadResponse(response.status, body)
    except BitgetRejected:
        raise
    except HTTPError as error:
        error.close()
        raise BitgetRejected(ErrorCode.HTTP_FAILURE) from None
    except Exception:
        raise BitgetRejected(ErrorCode.TRANSPORT_FAILURE) from None
