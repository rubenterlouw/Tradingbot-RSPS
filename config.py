import os
from dotenv import load_dotenv


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()


# =========================================================
# BYBIT
# =========================================================

# Keep True for the Bybit Demo Trading environment.
USE_DEMO = (
    os.getenv("USE_DEMO", "True").lower()
    == "true"
)

BYBIT_API_KEY_DEMO = os.getenv("BYBIT_API_KEY_DEMO")
BYBIT_API_SECRET_DEMO = os.getenv("BYBIT_API_SECRET_DEMO")


# =========================================================
# WEBHOOK
# =========================================================

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")


# =========================================================
# MASTER TRADING SWITCH
# =========================================================

# Keep False during development and demo verification.
TRADING_ENABLED = (
    os.getenv("TRADING_ENABLED", "False").lower()
    == "true"
)


# =========================================================
# STRATEGY SWITCHES
# =========================================================

# False = bearish regime closes RSPS positions and holds cash.
# True  = bearish regime may open BTC/ETH Linear Perpetual shorts.
# Shorts require an explicit opt-in.
ENABLE_SHORTS = (
    os.getenv("ENABLE_SHORTS", "False").lower()
    == "true"
)
