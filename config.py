import os
from dotenv import load_dotenv


# =========================================================
# LOAD ENVIRONMENT VARIABLES
# =========================================================

load_dotenv()


# =========================================================
# BYBIT
# =========================================================

# Keep True for Bybit Demo Trading. The execution layer also
# refuses to send orders if this is False.
USE_DEMO = os.getenv("USE_DEMO", "True").lower() == "true"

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
TRADING_ENABLED = os.getenv("TRADING_ENABLED", "False").lower() == "true"


# =========================================================
# ACCOUNT ISOLATION SAFETY
# =========================================================

# Set True only after the API key is connected to a dedicated
# RSPS-only subaccount containing no PTS positions or manual
# holdings/orders. This is an explicit operator confirmation.
RSPS_ACCOUNT_EXCLUSIVE = (
    os.getenv("RSPS_ACCOUNT_EXCLUSIVE", "False").lower() == "true"
)


# =========================================================
# STRATEGY SWITCHES
# =========================================================

# False = bearish regime closes RSPS positions and holds cash.
# True  = bearish regime may open BTC/ETH Linear Perpetual shorts.
# Shorts require an explicit opt-in.
ENABLE_SHORTS = os.getenv("ENABLE_SHORTS", "False").lower() == "true"
