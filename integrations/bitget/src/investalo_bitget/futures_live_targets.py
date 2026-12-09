"""Fixed Classic USDT-M GET requests for live ownership checks."""
import re

from .models import BitgetRejected, ErrorCode

PRODUCT = (("productType", "USDT-FUTURES"),)
POSITIONS = "/api/v2/mix/position/all-position"
ORDERS = "/api/v2/mix/order/orders-pending"
PLANS = "/api/v2/mix/order/orders-plan-pending"
CONFIG = "/api/v2/mix/account/account"
READ_PATHS = frozenset((POSITIONS, ORDERS, PLANS, CONFIG))
ORDER_STATUSES = ("live", "partially_filled")
PLAN_TYPES = ("normal_plan", "track_plan", "profit_loss")


def symbol(value):
    if type(value) is not str or re.fullmatch("[A-Z0-9]{1,24}USDT", value) is None:
        raise BitgetRejected(ErrorCode.INVALID_RESPONSE)
    return value


def order_id(value, *, nullable=False):
    if nullable and value in (None, ""):
        return None
    if type(value) is not str or re.fullmatch("[1-9][0-9]{0,23}", value) is None:
        raise BitgetRejected(ErrorCode.INVALID_RESPONSE)
    return value


def pending_target(family, cursor=None):
    if family in ORDER_STATUSES:
        path, field = ORDERS, "status"
    elif family in PLAN_TYPES:
        path, field = PLANS, "planType"
    else:
        raise BitgetRejected(ErrorCode.INVALID_REQUEST)
    query = PRODUCT + ((field, family), ("limit", "100"))
    if cursor is not None:
        query += (("idLessThan", order_id(cursor)),)
    return path, query


def config_target(contract):
    return CONFIG, (("symbol", symbol(contract)),) + PRODUCT + (("marginCoin", "USDT"),)


def validate_live_read(path, parameters):
    if path == POSITIONS:
        if parameters == PRODUCT + (("marginCoin", "USDT"),):
            return
    elif path == CONFIG:
        if parameters and parameters[0][0] == "symbol" and (path, parameters) == config_target(parameters[0][1]):
            return
    elif len(parameters) in (3, 4):
        family = parameters[1][1]
        cursor = parameters[3][1] if len(parameters) == 4 else None
        if (path, parameters) == pending_target(family, cursor):
            return
    raise BitgetRejected(ErrorCode.INVALID_REQUEST)
