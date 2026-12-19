"""
stop_check.py — where is the hard stop for the positions I hold, and how close is price to it?

Read-only (no orders, no secrets). For each position 'COIN:side:entry' it computes the same ATR the bots use (ATR 14 of
the bot's own closed bars) and prints the hard-stop price (entry -/+ hard_stop_atr x ATR), the current price, how far
price has moved against the position in ATRs, and the break-even / trailing trigger distances. Two views:
  4h bars, hard stop 3 ATR   (intraday bot, daily bot guard, and the aggressive bot if still on 4h)
  2h bars, hard stop 6 ATR   (aggressive bot on the 2h setup with protection x2)

    python stop_check.py --positions "BTC:short:44261;NEAR:short:2.2377" [--synthetic] [--out results_stop]
"""

import argparse
import os

import numpy as np
import pandas as pd

import slow_mode
from indicators import average_true_range
from intraday_data_loader import fetch_candles, HL_SYMBOL_MAP

VIEWS = [("4h bars, hard stop 3 ATR (BE 0.6 / trail 1.5)", 4, 3.0, 0.6, 1.5),
         ("2h bars, hard stop 6 ATR (BE 1.2 / trail 3.0)", 2, 6.0, 1.2, 3.0)]


def get_30m(coin, synthetic):
    ticker = f"{coin}-USD"
    HL_SYMBOL_MAP.setdefault(ticker, coin)
    if synthetic:
        rng = np.random.default_rng(1)
        idx = pd.date_range(end=pd.Timestamp.now("UTC").tz_localize(None).floor("30min"), periods=2800, freq="30min")
        c = 100 * np.exp(np.cumsum(rng.normal(0, 0.004, len(idx))))
        return pd.DataFrame({"Open": c, "High": c * 1.002, "Low": c * 0.998, "Close": c, "Volume": 1.0}, index=idx)
    return fetch_candles(ticker, interval="30m", lookback_hours=1400)


def parse(text):
    out = []
    for part in text.split(";"):
        part = part.strip()
        if part:
            c, s, e = [x.strip() for x in part.split(":")]
            out.append((c.upper(), -1 if s.lower().startswith("s") else 1, float(e)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--positions", required=True)
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_stop")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    L = ["# Stop levels for open positions\n",
         "ATR = average true range (14) of the bot's own closed bars, as the bots compute it. The hard stop closes a "
         "position that is down that many ATRs from ITS ENTRY; the bot checks it once an hour on the exchange mid price "
         "and closes at market. There is no stop order on Hyperliquid itself. Break-even and trailing only switch on "
         "after the position has first been that far in profit.\n"]
    for coin, side, entry in parse(a.positions):
        df = get_30m(coin, a.synthetic)
        px = float(df["Close"].iloc[-1])
        move = side * (px - entry)
        L += [f"## {coin} {'long' if side == 1 else 'short'}, entry {entry:g}, price now {px:g} "
              f"({-move / entry * 100:+.2f}% {'against' if move < 0 else 'in favour'})\n",
              "| view | ATR | ATR % of price | hard stop price | distance to stop | P&L in ATRs (+ = in profit) | stop fired? |",
              "|---|---:|---:|---:|---:|---:|---|"]
        for name, bh, hs, be, tr in VIEWS:
            bars = slow_mode.resample_closed(df, bh)
            atr = float(average_true_range(bars["High"], bars["Low"], bars["Close"], period=14).iloc[-1])
            stop = entry - side * hs * atr
            to_stop = side * (px - stop)
            fired = "YES, should be closed" if to_stop <= 0 else "no"
            L.append(f"| {name} | {atr:.5g} | {atr / px * 100:.2f}% | {stop:.5g} | {to_stop / px * 100:+.2f}% of price | "
                     f"{move / atr:+.2f} | {fired} |")
        lo, hi = float(df["Low"].tail(336).min()), float(df["High"].tail(336).max())
        L += ["", f"Range of the last 7 days: {lo:g} to {hi:g}.", ""]
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
