"""Fixed Classic Demo position SL operations. Never arbitrary order parameters."""
from dataclasses import dataclass
from decimal import Decimal
import os
import ssl
import threading
from urllib.parse import urlencode
from urllib.request import Request, ProxyHandler, HTTPSHandler, build_opener
from urllib.error import HTTPError
import json
import re

from investalo_bitget.futures_demo import SYMBOLS, DemoRejected
from investalo_bitget.futures_demo_reconcile import native_id
from investalo_bitget.signing import ORIGIN, RedactedHeaders, hmac_sha256_base64
from investalo_bitget.transport import ReadResponse, _NoRedirect, MAX_RESPONSE_BYTES
from .demo_trading_provider import DemoTradingCredentialLease
from .models import _PrivateImmutable


def stop_request(operation, symbol, client, *, trigger=None, order_id=None, cursor=None):
    if symbol not in SYMBOLS or type(client) is not str or re.fullmatch(r"ivs[0-9a-f]{29}",client) is None:
        raise DemoRejected("own_native_stop_scope_required")
    common = dict(symbol=symbol, productType="USDT-FUTURES", marginCoin="USDT")
    if operation in ("place", "modify"):
        if type(trigger) is not Decimal or not trigger.is_finite() or trigger <= 0:
            raise DemoRejected("positive_native_stop_required")
        body = dict(common, clientOid=client, triggerPrice=format(trigger, "f"),
                    triggerType="fill_price", executePrice="0")
        if operation == "place":
            body.update(planType="pos_loss", holdSide="buy")
        else:
            body.update(orderId=native_id(order_id), size="")
        return "POST", "/api/v2/mix/order/"+("place-tpsl-order" if operation=="place" else "modify-tpsl-order"), \
            json.dumps(body, separators=(",", ":")).encode()
    if operation not in ("pending", "history", "detail"):
        raise DemoRejected("unsupported_native_stop_operation")
    if operation == "detail":
        query = dict(symbol=symbol, productType="USDT-FUTURES", orderId=native_id(order_id))
        path = "detail"
    else:
        query = dict(symbol=symbol, productType="USDT-FUTURES", planType="profit_loss", limit="100")
        if operation == "history":
            query["clientOid"] = client
        if cursor is not None:
            query["idLessThan"] = native_id(cursor)
        path = "orders-plan-"+operation
    return "GET", "/api/v2/mix/order/"+path+"?"+urlencode(query), b""


class SignedStopRequest(_PrivateImmutable):
    __slots__=("method","target","body","url","headers","_original","_pid","_used","_lock")

    def __init__(self, lease, operation, symbol, client, now, **terms):
        if type(lease) is not DemoTradingCredentialLease or not now < lease.expires_ms:
            raise DemoRejected("current_native_stop_lease_required")
        method,target,body=stop_request(operation,symbol,client,**terms)
        signature = hmac_sha256_base64(lease.credentials._secret_key,
            str(now).encode()+method.encode()+target.encode()+body)
        headers = RedactedHeaders({"ACCESS-KEY":lease.credentials._api_key,
            "ACCESS-PASSPHRASE":lease.credentials._passphrase,"ACCESS-SIGN":signature,
            "ACCESS-TIMESTAMP":str(now),"paptrading":"1","Content-Type":"application/json","Accept":"application/json"})
        for k,v in dict(method=method,target=target,body=body,url=ORIGIN+target,headers=headers,
                _original=(method,target,body),_pid=os.getpid(),_used=False,_lock=threading.Lock()).items():
            object.__setattr__(self,k,v)

    def consume(self):
        with self._lock:
            if (self._used or self._pid!=os.getpid() or self._original!=(self.method,self.target,self.body)
                    or self.url!=ORIGIN+self.target or self.headers["paptrading"]!="1"):
                raise DemoRejected("native_stop_request_changed_or_used")
            object.__setattr__(self,"_used",True)

    def __repr__(self):
        return "SignedStopRequest(<private>)"


@dataclass(frozen=True)
class HTTPSStopTransport:
    def __call__(self, packet):
        if type(packet) is not SignedStopRequest:
            raise DemoRejected("own_native_stop_packet_required")
        packet.consume()
        tls=ssl.create_default_context();tls.minimum_version=ssl.TLSVersion.TLSv1_2
        try:
            with build_opener(ProxyHandler({}),HTTPSHandler(context=tls),_NoRedirect()).open(
                Request(packet.url,data=packet.body if packet.method=="POST" else None,
                        headers=dict(packet.headers),method=packet.method),timeout=3) as response:
                body=response.read(MAX_RESPONSE_BYTES+1)
                if response.status!=200 or len(body)>MAX_RESPONSE_BYTES:
                    raise ValueError()
                return ReadResponse(response.status,body)
        except HTTPError as error:
            error.close()
            raise DemoRejected("native_stop_transport_unconfirmed") from None
        except Exception:
            raise DemoRejected("native_stop_transport_unconfirmed") from None
