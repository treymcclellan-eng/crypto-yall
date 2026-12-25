"""
trade_review.py — what did the price do during a trade, and what would the exit rules have done?

Read-only (no orders, no secrets). For each trade 'COIN,side,open_utc,close_utc,entry,size' (entry may be '-' to use the
30-minute bar open at the open time) it prints: the price path (best and worst point and when), P&L at the best point,
at the actual close and at the worst point, how those moves compare with the bot's ATR, and a replay of the break-even,
trailing and hard-stop rules over the same 30-minute closes (the bots really check once an hour or half hour on the
exchange mid price, so this is an approximation).

    python trade_review.py --trades "BTC,short,2026-12-18T10:05,2026-12-22T10:05,44261,0.01014;..." [--synthetic]
"""

import argparse
import os

import pandas as pd

import slow_mode
from indicators import average_true_range
from stop_check import get_30m

SETUPS = [("aggressive live (2h bars, BE 1.2 / trail 3.0 / dist 1.0 / hard 6)", 2, 1.2, 3.0, 1.0, 6.0),
          ("intraday / daily (4h bars, BE 0.6 / trail 1.5 / dist 0.5 / hard 3)", 4, 0.6, 1.5, 0.5, 3.0)]
FEE = 0.001


def parse(text):
    out = []
    for part in text.split(";"):
        part = part.strip()
        if not part:
            continue
        c, side, o, cl, entry, size = [x.strip() for x in part.split(",")]
        out.append(dict(coin=c.upper(), side=-1 if side.lower().startswith("s") else 1,
                        open=pd.Timestamp(o), close=pd.Timestamp(cl),
                        entry=None if entry in ("-", "") else float(entry), size=float(size)))
    return out


def replay(path, side, entry, atr, be, trail, dist, hard):
    """Walk the 30m closes; return (exit_time, exit_price, why) following the profit-protection rules."""
    best = entry
    for ts, px in path["Close"].items():
        best = max(best, px) if side == 1 else min(best, px)
        prof_best = side * (best - entry)
        if hard and side * (px - entry) <= -hard * atr:
            return ts, px, f"hard stop ({hard:g} ATR)"
        if trail and prof_best >= trail * atr and side * (best - px) >= dist * atr:
            return ts, px, f"trailing stop (best +{prof_best / atr:.1f} ATR, gave back {dist:g} ATR)"
        if be and prof_best >= be * atr and side * (px - entry) <= entry * FEE:
            return ts, px, f"break-even stop (best +{prof_best / atr:.1f} ATR)"
    return None, None, "no protective exit"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trades", required=True)
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_review")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    L = ["# Trade review\n", "Times UTC. Prices are 30-minute bars from Hyperliquid. P&L is price move x size, before "
         "fees and funding. 'Best' and 'worst' use bar highs and lows, so they are the extreme prices touched.\n"]
    for t in parse(a.trades):
        df = get_30m(t["coin"], a.synthetic)
        if a.synthetic:                       # shift the synthetic series so the requested dates exist
            df.index = df.index + (t["close"] + pd.Timedelta(hours=6) - df.index[-1])
        s = t["side"]
        hold = df[(df.index >= t["open"].floor("30min")) & (df.index <= t["close"])]
        if hold.empty:
            L += [f"## {t['coin']}: no candles for that period\n"]
            continue
        entry = t["entry"] if t["entry"] is not None else float(hold["Open"].iloc[0])
        exit_px = float(hold["Close"].iloc[-1])
        best_px = float(hold["Low"].min() if s == -1 else hold["High"].max())
        worst_px = float(hold["High"].max() if s == -1 else hold["Low"].min())
        best_t = hold["Low"].idxmin() if s == -1 else hold["High"].idxmax()
        worst_t = hold["High"].idxmax() if s == -1 else hold["Low"].idxmin()
        pnl = lambda px: s * (px - entry) * t["size"]
        before = df[df.index < t["open"].floor("30min")]
        L += [f"## {t['coin']} {'short' if s == -1 else 'long'}: {t['open']:%m-%d %H:%M} to {t['close']:%m-%d %H:%M} "
              f"({(t['close'] - t['open']).total_seconds() / 3600:.0f}h), entry {entry:g}, size {t['size']:g}\n",
              "| point | price | when (UTC) | move | P&L |", "|---|---:|---|---:|---:|"]
        for name, px, ts in (("best", best_px, best_t), ("at close", exit_px, hold.index[-1]), ("worst", worst_px, worst_t)):
            L.append(f"| {name} | {px:g} | {ts:%m-%d %H:%M} | {s * (px - entry) / entry * 100:+.2f}% | ${pnl(px):+.2f} |")
        L += ["", "| bot setup | ATR at entry | best move in ATRs | break-even needs | trailing needs | what the rules would have done |",
              "|---|---:|---:|---:|---:|---|"]
        for name, bh, be, tr, dist, hard in SETUPS:
            bars = slow_mode.resample_closed(before, bh)
            atr = float(average_true_range(bars["High"], bars["Low"], bars["Close"], period=14).iloc[-1])
            ts, px, why = replay(hold, s, entry, atr, be, tr, dist, hard)
            res = f"{why}" + (f" at {ts:%m-%d %H:%M}, price {px:g}, P&L ${pnl(px):+.2f}" if ts is not None else "")
            L.append(f"| {name} | {atr / entry * 100:.2f}% | {s * (best_px - entry) / atr:+.1f} | "
                     f"+{be:g} ATR ({be * atr / entry * 100:.1f}%) | +{tr:g} ATR ({tr * atr / entry * 100:.1f}%) | {res} |")
        L.append("")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
