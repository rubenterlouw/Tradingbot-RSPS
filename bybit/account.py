from bybit.client import session


def get_account_equity():
    """Return Unified account equity in USD, or None on failure."""
    try:
        response = session.get_wallet_balance(accountType="UNIFIED")
    except Exception as error:
        print("\n===== ACCOUNT EQUITY REQUEST ERROR =====")
        print(repr(error))
        return None

    if response.get("retCode") != 0:
        print("\n===== ACCOUNT EQUITY REQUEST FAILED =====")
        print(response)
        return None

    accounts = response.get("result", {}).get("list", [])
    if not accounts:
        return None

    try:
        return float(accounts[0]["totalEquity"])
    except (KeyError, TypeError, ValueError):
        print("\n===== INVALID ACCOUNT EQUITY DATA =====")
        print(response)
        return None


def get_spot_balance(coin):
    """
    Return the available non-borrowed Unified wallet balance for coin.
    Refuse to proceed if the balance response is ambiguous or borrowed.
    """
    try:
        response = session.get_wallet_balance(
            accountType="UNIFIED",
            coin=coin
        )
    except Exception as error:
        print(f"===== {coin} SPOT BALANCE ERROR =====", repr(error))
        return None

    if response.get("retCode") != 0:
        print(response)
        return None

    accounts = response.get("result", {}).get("list", [])
    if not accounts:
        return None

    coins = accounts[0].get("coin", [])
    item = next((x for x in coins if x.get("coin") == coin), None)
    if item is None:
        return {"coin": coin, "wallet_balance": 0.0, "locked": 0.0,
                "spot_borrow": 0.0, "available": 0.0}

    try:
        wallet = float(item.get("walletBalance") or 0)
        locked = float(item.get("locked") or 0)
        borrowed = float(item.get("spotBorrow") or 0)
    except (TypeError, ValueError):
        return None

    if borrowed > 0:
        print(f"===== {coin}: Spot borrow detected; refusing to manage it. =====")
        return None

    return {
        "coin": coin,
        "wallet_balance": wallet,
        "locked": locked,
        "spot_borrow": borrowed,
        "available": max(wallet - locked, 0.0)
    }
