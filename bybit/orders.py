import time

from bybit.client import session
from bybit.instruments import (
    normalize_quantity,
    normalize_spot_quote_amount,
    normalize_spot_base_quantity,
)


def _accepted(response):
    if not isinstance(response, dict) or response.get("retCode") != 0:
        return {"success": False, "error": response}
    order_id = response.get("result", {}).get("orderId")
    if not order_id:
        return {"success": False, "error": "Exchange did not return an order ID"}
    return {"success": True, "order_id": order_id}


def place_market_order(symbol, side, qty, reduce_only=False):
    """Linear perpetual market order. RSPS uses this for shorts/closes only."""
    normalized = normalize_quantity(symbol, qty)
    if normalized is None:
        return {"success": False, "error": "Invalid Linear quantity"}
    try:
        response = session.place_order(
            category="linear", symbol=symbol, side=side,
            orderType="Market", qty=normalized,
            reduceOnly=reduce_only, positionIdx=0
        )
    except Exception as error:
        return {"success": False, "error": str(error)}
    return _accepted(response)


def close_partial_position(symbol, side, qty):
    return place_market_order(symbol, side, qty, reduce_only=True)


def close_position(symbol, side, qty):
    return place_market_order(symbol, side, qty, reduce_only=True)


def place_spot_market_buy(symbol, quote_amount):
    """Buy spot using a USDT quote amount; never uses spot margin."""
    normalized = normalize_spot_quote_amount(symbol, quote_amount)
    if normalized is None:
        return {"success": False, "error": "Invalid Spot quote amount"}
    try:
        response = session.place_order(
            category="spot", symbol=symbol, side="Buy",
            orderType="Market", qty=normalized,
            marketUnit="quoteCoin", isLeverage=0
        )
    except Exception as error:
        return {"success": False, "error": str(error)}
    return _accepted(response)


def place_spot_market_sell(symbol, base_qty, price):
    """Sell available spot base coin; never uses spot margin."""
    normalized = normalize_spot_base_quantity(symbol, base_qty, price)
    if normalized is None:
        return {"success": False, "error": "Invalid Spot base quantity"}
    try:
        response = session.place_order(
            category="spot", symbol=symbol, side="Sell",
            orderType="Market", qty=normalized,
            marketUnit="baseCoin", isLeverage=0
        )
    except Exception as error:
        return {"success": False, "error": str(error)}
    return _accepted(response)


def wait_for_order(category, symbol, order_id, timeout=20, interval=0.5):
    """Return True only when Bybit reports a fully filled market order."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            response = session.get_order_history(
                category=category, symbol=symbol, orderId=order_id
            )
        except Exception:
            time.sleep(interval)
            continue
        if response.get("retCode") == 0:
            orders = response.get("result", {}).get("list", [])
            if orders:
                status = orders[0].get("orderStatus")
                if status == "Filled":
                    return True
                if status in ("Cancelled", "Rejected", "Deactivated"):
                    return False
        time.sleep(interval)
    return False
