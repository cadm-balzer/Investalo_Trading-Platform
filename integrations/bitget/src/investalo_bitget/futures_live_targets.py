"""Fixed Classic USDT-M GET requests for live ownership checks."""
import re

from .models import BitgetRejected, ErrorCode

PRODUCT = (("productType", "USDT-FUTURES"),)
POSITIONS = "/api/v2/mix/position/all-position"
ORDERS = "/api/v2/mix/order/orders-pending"
PLANS = "/api/v2/mix/order/orders-plan-pending"
PLAN_HISTORY = "/api/v2/mix/order/orders-plan-history"
CONFIG = "/api/v2/mix/account/account"
FILLS = "/api/v2/mix/order/fills"
DETAIL = "/api/v2/mix/order/detail"
BILLS = "/api/v2/mix/account/bill"
READ_PATHS = frozenset((POSITIONS, ORDERS, PLANS, PLAN_HISTORY, CONFIG, FILLS, DETAIL, BILLS))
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


def fills_target(contract, native_order, start_ms, end_ms, cursor=None):
    if (type(start_ms) is not int or type(end_ms) is not int
            or not 0 < start_ms < end_ms < 10**15 or end_ms - start_ms > 7 * 86400000):
        raise BitgetRejected(ErrorCode.INVALID_REQUEST)
    query = PRODUCT + (("symbol", symbol(contract)), ("orderId", order_id(native_order)),
                       ("startTime", str(start_ms)), ("endTime", str(end_ms)), ("limit", "100"))
    if cursor is not None:
        query += (("idLessThan", order_id(cursor)),)
    return FILLS, query


def order_detail_target(contract, client_oid):
    if type(client_oid) is not str or re.fullmatch("ivl[0-9a-f]{29}", client_oid) is None:
        raise BitgetRejected(ErrorCode.INVALID_REQUEST)
    return DETAIL, PRODUCT + (("symbol", symbol(contract)), ("clientOid", client_oid))


def stop_client_oid(value):
    if type(value) is not str or re.fullmatch("ivs[0-9a-f]{29}", value) is None:
        raise BitgetRejected(ErrorCode.INVALID_REQUEST)
    return value


def stop_plan_target(contract, client, *, history, cursor=None):
    query = PRODUCT + (("symbol", symbol(contract)), ("planType", "profit_loss"), ("limit", "100"))
    if history:
        query += (("clientOid", stop_client_oid(client)),)
    if cursor is not None:
        query += (("idLessThan", order_id(cursor)),)
    return PLAN_HISTORY if history else PLANS, query


def stop_child_target(contract, native_id):
    return DETAIL, PRODUCT + (("symbol", symbol(contract)), ("orderId", order_id(native_id)))


def bills_target(start_ms, end_ms, cursor=None):
    if (type(start_ms) is not int or type(end_ms) is not int
            or not 0 < start_ms < end_ms < 10**15 or end_ms - start_ms > 30 * 86400000):
        raise BitgetRejected(ErrorCode.INVALID_REQUEST)
    query = PRODUCT + (("onlyFunding", "no"), ("startTime", str(start_ms)),
                       ("endTime", str(end_ms)), ("limit", "100"))
    if cursor is not None:
        query += (("idLessThan", order_id(cursor)),)
    return BILLS, query


def validate_live_read(path, parameters):
    if path == POSITIONS:
        if parameters == PRODUCT + (("marginCoin", "USDT"),):
            return
    elif path == CONFIG:
        if parameters and parameters[0][0] == "symbol" and (path, parameters) == config_target(parameters[0][1]):
            return
    elif path == FILLS:
        if len(parameters) in (6, 7):
            start, end = parameters[3][1], parameters[4][1]
            if all(len(value) <= 15 and value.isascii() and value.isdecimal() for value in (start, end)):
                cursor = parameters[6][1] if len(parameters) == 7 else None
                if (path, parameters) == fills_target(parameters[1][1], parameters[2][1],
                                                       int(start), int(end), cursor):
                    return
    elif path == DETAIL:
        if len(parameters) == 3:
            target = stop_child_target if parameters[2][0] == "orderId" else order_detail_target
            if (path, parameters) == target(parameters[1][1], parameters[2][1]):
                return
    elif path == BILLS:
        if len(parameters) in (5, 6):
            start, end = parameters[2][1], parameters[3][1]
            if all(len(value) <= 15 and value.isascii() and value.isdecimal() for value in (start, end)):
                cursor = parameters[5][1] if len(parameters) == 6 else None
                if (path, parameters) == bills_target(int(start), int(end), cursor):
                    return
    elif path == PLAN_HISTORY and len(parameters) in (5, 6):
        cursor = parameters[5][1] if len(parameters) == 6 else None
        if (path, parameters) == stop_plan_target(parameters[1][1], parameters[4][1], history=True, cursor=cursor):
            return
    elif path == PLANS and len(parameters) in (4, 5) and parameters[1][0] == "symbol":
        cursor = parameters[4][1] if len(parameters) == 5 else None
        if (path, parameters) == stop_plan_target(parameters[1][1], None, history=False, cursor=cursor):
            return
    elif len(parameters) in (3, 4):
        family = parameters[1][1]
        cursor = parameters[3][1] if len(parameters) == 4 else None
        if (path, parameters) == pending_target(family, cursor):
            return
    raise BitgetRejected(ErrorCode.INVALID_REQUEST)
