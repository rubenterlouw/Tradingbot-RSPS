from bybit.client import session


# =========================================================
# LAST PRICE
# =========================================================

def get_last_price(symbol, category="linear"):
    try:
        response = session.get_tickers(
            category=category,
            symbol=symbol
        )
    except Exception as error:
        print("\n===== PRICE REQUEST ERROR =====")
        print(repr(error))
        return None

    if response.get("retCode") != 0:
        print("\n===== PRICE REQUEST FAILED =====")
        print(response)
        return None

    tickers = response.get("result", {}).get("list", [])
    if not tickers:
        return None

    try:
        return float(tickers[0]["lastPrice"])
    except (KeyError, TypeError, ValueError):
        return None


# =========================================================
# GET CANDLES
# =========================================================

def get_recent_klines(symbol, interval, limit=50):
    try:
        response = session.get_kline(
            category="linear",
            symbol=symbol,
            interval=str(interval),
            limit=limit
        )
    except Exception as error:
        print("\n===== KLINE REQUEST ERROR =====")
        print(repr(error))
        return None

    if response.get("retCode") != 0:
        print("\n===== KLINE REQUEST FAILED =====")
        print(response)
        return None

    raw_klines = response.get("result", {}).get("list", [])
    candles = []

    for candle in raw_klines:
        candles.append({
            "start_time": int(candle[0]),
            "open": float(candle[1]),
            "high": float(candle[2]),
            "low": float(candle[3]),
            "close": float(candle[4]),
            "volume": float(candle[5])
        })

    # Bybit returns newest to oldest; normalize to oldest first.
    candles.sort(key=lambda candle: candle["start_time"])
    return candles


# =========================================================
# LATEST CLOSED CANDLE
# =========================================================

def get_latest_closed_candle(symbol, interval):
    candles = get_recent_klines(
        symbol=symbol,
        interval=interval,
        limit=3
    )

    if candles is None or len(candles) < 2:
        return None

    # Last candle is still open; previous candle is closed.
    return candles[-2]
