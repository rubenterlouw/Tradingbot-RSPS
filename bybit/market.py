from bybit.client import session


def get_last_price(symbol, category="linear"):
    try:
        response = session.get_tickers(category=category, symbol=symbol)
    except Exception as error:
        print("\n===== PRICE REQUEST ERROR =====")
        print(repr(error))
        return None

    if response.get("retCode") != 0:
        print(response)
        return None

    tickers = response.get("result", {}).get("list", [])
    if not tickers:
        return None

    try:
        return float(tickers[0]["lastPrice"])
    except (KeyError, TypeError, ValueError):
        return None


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
        print(response)
        return None

    candles = []
    for candle in response.get("result", {}).get("list", []):
        candles.append({
            "start_time": int(candle[0]),
            "open": float(candle[1]),
            "high": float(candle[2]),
            "low": float(candle[3]),
            "close": float(candle[4]),
            "volume": float(candle[5])
        })

    candles.sort(key=lambda item: item["start_time"])
    return candles


def get_latest_closed_candle(symbol, interval):
    candles = get_recent_klines(symbol, interval, limit=3)
    if candles is None or len(candles) < 2:
        return None
    return candles[-2]
