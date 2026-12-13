"""
extra_coins.py — optional extra coins for the aggressive and intraday bots (OFF by default).

Repo Variable  EXTRA_COINS = ONDO,XLM,TAO,LTC   (comma-separated Hyperliquid symbols)

The daily bot is NOT affected (its signal model was never tested on these coins). Supported symbols are the
ones in CATALOG, which backtest_newcoins.py replayed; anything else in the list is ignored with a warning.
Extra coins are sized like the other mid caps. To stop trading one, remove it from the variable (close any
open position in it first: a bot stops managing a coin once it is no longer listed).
"""

import os

CATALOG = {
    "LTC": ("LTC-USD", "Litecoin (LTC)"),
    "XLM": ("XLM-USD", "Stellar (XLM)"),
    "UNI": ("UNI-USD", "Uniswap (UNI)"),
    "TAO": ("TAO-USD", "Bittensor (TAO)"),
    "HBAR": ("HBAR-USD", "Hedera (HBAR)"),
    "ONDO": ("ONDO-USD", "Ondo (ONDO)"),
}


def selected(var: str = "EXTRA_COINS") -> dict:
    """{ticker: display name} for the coins named in the variable, in the order given."""
    out = {}
    for raw in (os.environ.get(var) or "").split(","):
        sym = raw.strip().upper()
        if not sym:
            continue
        if sym in CATALOG:
            ticker, name = CATALOG[sym]
            out[ticker] = name
        else:
            print(f"WARNING: {var} lists {sym!r}, which is not a supported extra coin "
                  f"({', '.join(CATALOG)}); ignoring it")
    return out
