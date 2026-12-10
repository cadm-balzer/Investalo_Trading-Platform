"""Verified Classic identity for a Futures-only trading key used on GET routes."""
from . import parse
from .models import READ_AUTHORITIES, BitgetRejected, ClassicIdentity, ErrorCode, address, uid

FUTURES_WRITE = frozenset(("coow", "cpow"))
ALLOWED = FUTURES_WRITE | READ_AUTHORITIES


def futures_trading_permissions(value):
    if (type(value) not in (list, tuple) or not 2 <= len(value) <= len(ALLOWED)
            or any(type(item) is not str or item not in ALLOWED for item in value)
            or len(set(value)) != len(value) or not FUTURES_WRITE.issubset(value)):
        raise BitgetRejected(ErrorCode.PERMISSION_REJECTED)
    return tuple(sorted(value))


def futures_trading_identity(response):
    raw, at = parse.envelope(response)
    if type(raw) is not dict or {"permType", "permissions", "uid", "accountMode", "accountType"} & raw.keys():
        raise BitgetRejected(ErrorCode.MODE_UNSUPPORTED)
    parent = None if raw.get("parentId") is None else uid(raw["parentId"], parent=True)
    # This requires a single explicitly configured IP. A comma-separated list,
    # empty value or omitted field never becomes an unrestricted connection.
    return ClassicIdentity(uid(raw.get("userId")), parent, futures_trading_permissions(raw.get("authorities")),
                           (address(raw.get("ips")),), at)
