from bybit.client import session


# =========================================================
# GET ACCOUNT EQUITY
# =========================================================

def get_account_equity():
    """
    Returns total Unified account equity in USD.
    Returns None if the API request fails.
    """
    try:
        response = session.get_wallet_balance(
            accountType="UNIFIED"
        )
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
        print("\n===== NO ACCOUNT DATA RETURNED =====")
        return None

    try:
        return float(accounts[0]["totalEquity"])
    except (KeyError, TypeError, ValueError):
        print("\n===== INVALID ACCOUNT EQUITY DATA =====")
        print(response)
        return None


# =========================================================
# GET AVAILABLE SPOT COIN BALANCE
# =========================================================

def get_spot_balance(coin):
    """
    Returns the unencumbered amount of a coin in the Unified
    account. The bot uses non-margin Spot orders only.

    Returns:
        {
            "coin": "BTC",
            "wallet_balance": 0.01,
            "locked": 0.0,
            "spot_borrow": 0.0,
            "available": 0.01
        }

    Returns None on API errors or if a Spot borrowing liability
    is detected. The bot deliberately refuses to sell borrowed
    assets or use margin balances.
    """
    try:
        response = session.get_wallet_balance(
            accountType="UNIFIED",
            coin=coin
        )
    except Exception as error:
        print(f"\n===== {coin} SPOT BALANCE REQUEST ERROR =====")
        print(repr(error))
        return None

    if response.get("retCode") != 0:
        print(f"\n===== {coin} SPOT BALANCE REQUEST FAILED =====")
        print(response)
        return None

    accounts = response.get("result", {}).get("list", [])
    if not accounts:
        return {
            "coin": coin,
            "wallet_balance": 0.0,
            "locked": 0.0,
            "spot_borrow": 0.0,
            "available": 0.0
        }

    coins = accounts[0].get("coin", [])
    item = next(
        (entry for entry in coins if entry.get("coin") == coin),
        None
    )

    if item is None:
        return {
            "coin": coin,
            "wallet_balance": 0.0,
            "locked": 0.0,
            "spot_borrow": 0.0,
            "available": 0.0
        }

    try:
        wallet_balance = float(item.get("walletBalance", "0") or 0)
        locked = float(item.get("locked", "0") or 0)
        spot_borrow = float(item.get("spotBorrow", "0") or 0)
    except (TypeError, ValueError):
        print(f"\n===== INVALID {coin} SPOT BALANCE DATA =====")
        print(item)
        return None

    if spot_borrow > 0:
        print(
            f"\n===== {coin} SPOT BORROW DETECTED =====\n"
            "RSPS will not manage borrowed Spot assets."
        )
        return None

    available = max(wallet_balance - locked, 0.0)

    return {
        "coin": coin,
        "wallet_balance": wallet_balance,
        "locked": locked,
        "spot_borrow": spot_borrow,
        "available": available
    }
