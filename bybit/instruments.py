from decimal import Decimal, ROUND_DOWN

from bybit.client import session


# =========================================================
# GET INSTRUMENT RULES
# =========================================================

def get_quantity_rules(symbol, category="linear"):
    try:
        response = session.get_instruments_info(
            category=category,
            symbol=symbol
        )
    except Exception as error:
        print("\n===== INSTRUMENT INFO ERROR =====")
        print(repr(error))
        return None

    if response.get("retCode") != 0:
        print("\n===== INSTRUMENT INFO FAILED =====")
        print(response)
        return None

    instruments = response.get("result", {}).get("list", [])
    if not instruments:
        print(f"\n===== SYMBOL NOT FOUND: {symbol} =====")
        return None

    lot_size = instruments[0].get("lotSizeFilter", {})

    return {
        "qty_step": lot_size.get("qtyStep"),
        "min_qty": lot_size.get("minOrderQty"),
        "max_market_qty": (
            lot_size.get("maxMktOrderQty")
            or lot_size.get("maxOrderQty")
        )
    }


# =========================================================
# GET SPOT INSTRUMENT RULES
# =========================================================

def get_spot_quantity_rules(symbol):
    try:
        response = session.get_instruments_info(
            category="spot",
            symbol=symbol
        )
    except Exception as error:
        print("\n===== SPOT INSTRUMENT INFO ERROR =====")
        print(repr(error))
        return None

    if response.get("retCode") != 0:
        print("\n===== SPOT INSTRUMENT INFO FAILED =====")
        print(response)
        return None

    instruments = response.get("result", {}).get("list", [])
    if not instruments:
        print(f"\n===== SPOT SYMBOL NOT FOUND: {symbol} =====")
        return None

    lot_size = instruments[0].get("lotSizeFilter", {})

    required = (
        lot_size.get("basePrecision"),
        lot_size.get("quotePrecision"),
        lot_size.get("minOrderQty"),
        lot_size.get("minOrderAmt")
    )
    if any(value in (None, "") for value in required):
        print(f"\n===== INCOMPLETE SPOT RULES FOR {symbol} =====")
        print(lot_size)
        return None

    return {
        "base_precision": str(lot_size["basePrecision"]),
        "quote_precision": str(lot_size["quotePrecision"]),
        "min_qty": str(lot_size["minOrderQty"]),
        "min_order_amt": str(lot_size["minOrderAmt"]),
        "max_order_amt": str(lot_size.get("maxOrderAmt") or "0")
    }


# =========================================================
# DECIMAL PRECISION HELPER
# =========================================================

def _round_down_to_increment(value, increment):
    amount = Decimal(str(value))
    step = Decimal(str(increment))

    if amount <= 0 or step <= 0:
        return None

    units = (amount / step).to_integral_value(
        rounding=ROUND_DOWN
    )
    normalized = units * step

    if normalized <= 0:
        return None

    return format(normalized, "f")


# =========================================================
# NORMALIZE LINEAR QUANTITY
# =========================================================

def normalize_quantity(symbol, qty):
    rules = get_quantity_rules(symbol, category="linear")
    if rules is None:
        return None

    try:
        step = Decimal(str(rules["qty_step"]))
        min_qty = Decimal(str(rules["min_qty"]))
        amount = Decimal(str(qty))
    except (KeyError, TypeError, ValueError):
        return None

    if step <= 0 or amount <= 0:
        return None

    steps = (amount / step).to_integral_value(rounding=ROUND_DOWN)
    normalized = steps * step

    if normalized < min_qty:
        print(f"\n===== {symbol} LINEAR QTY BELOW MINIMUM =====")
        return None

    max_qty = rules.get("max_market_qty")
    if max_qty not in (None, "") and normalized > Decimal(str(max_qty)):
        print(f"\n===== {symbol} LINEAR QTY EXCEEDS MARKET MAX =====")
        return None

    return format(normalized, "f")


# =========================================================
# NORMALIZE SPOT QUOTE AMOUNT (USDT BUY)
# =========================================================

def normalize_spot_quote_amount(symbol, quote_amount):
    rules = get_spot_quantity_rules(symbol)
    if rules is None:
        return None

    try:
        amount = Decimal(str(quote_amount))
        precision = Decimal(rules["quote_precision"])
        minimum = Decimal(rules["min_order_amt"])
        maximum = Decimal(rules["max_order_amt"])
    except (KeyError, TypeError, ValueError):
        return None

    normalized_string = _round_down_to_increment(amount, precision)
    if normalized_string is None:
        return None

    normalized = Decimal(normalized_string)

    if normalized < minimum:
        print(f"\n===== {symbol} SPOT BUY BELOW MINIMUM ORDER VALUE =====")
        return None

    if maximum > 0 and normalized > maximum:
        print(f"\n===== {symbol} SPOT BUY EXCEEDS MAX ORDER VALUE =====")
        return None

    return normalized_string


# =========================================================
# NORMALIZE SPOT BASE QUANTITY (COIN SELL)
# =========================================================

def normalize_spot_base_quantity(symbol, qty, price):
    rules = get_spot_quantity_rules(symbol)
    if rules is None:
        return None

    try:
        amount = Decimal(str(qty))
        precision = Decimal(rules["base_precision"])
        min_qty = Decimal(rules["min_qty"])
        min_order_amt = Decimal(rules["min_order_amt"])
    except (KeyError, TypeError, ValueError):
        return None

    normalized_string = _round_down_to_increment(amount, precision)
    if normalized_string is None:
        return None

    normalized = Decimal(normalized_string)

    if normalized < min_qty:
        print(f"\n===== {symbol} SPOT SELL BELOW MINIMUM QTY =====")
        return None

    if normalized * Decimal(str(price)) < min_order_amt:
        print(f"\n===== {symbol} SPOT SELL BELOW MINIMUM ORDER VALUE =====")
        return None

    return normalized_string
