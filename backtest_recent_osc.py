"""
backtest_recent_osc.py — how would faster oscillator settings have traded the last two weeks?

Replays the intraday bot (4h bars, thr 0.75 unless noted, 240h trend gate, flip exit, 2 slots, live protection,
pullback on) over the whole history so positions carry over correctly, then lists the trades each setting opened
in the last N days with their P&L at $100/position. Live = cutoff 0.1, SMA 20. No orders, no secrets.

    python backtest_recent_osc.py [--synthetic] [--days 14] [--out results_recent_osc]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
from backtest_replay import Rules, simulate, fmt

BASE = {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0}
SETUPS = [("live: cutoff 0.1, SMA 20", 0.75, 0.1, 20), ("cutoff 0.3, SMA 6", 0.75, 0.3, 6),
          ("cutoff 0.3, SMA 10", 0.75, 0.3, 10), ("cutoff 0.5, SMA 6", 0.75, 0.5, 6),
          ("cutoff 0.2, SMA 14", 0.75, 0.2, 14), ("thr 1.0: cutoff 0.1, SMA 10", 1.0, 0.1, 10)]
SHIFT = pd.Timedelta(hours=4)      # bars are labelled by their open time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--out", default="results_recent_osc")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw30.items()}
    end = max(d.index[-1] for d in raw1h.values())
    since = end - pd.Timedelta(days=a.days)
    L = [f"# Faster oscillator: the last {a.days} days\n",
         f"Intraday bot rules (4h bars, 240h gate, flip exit, 2 slots, live protection, pullback on). Trades opened "
         f"since {since:%Y-%m-%d %H:%M} UTC, P&L at $100/position (fees and slippage included). Times are UTC. "
         "Whole-history replay, so positions carry over correctly. Small sample: two weeks is a handful of trades.\n",
         "## Summary\n", "| setup | trades opened | closed P&L | still open (unrealized, all open) | wins / losses |",
         "|---|---:|---:|---:|---:|"]
    detail = []
    for name, thr, cut, sma in SETUPS:
        mk = bi.build_market_i(raw1h, hours=4, osc_upper=thr, osc_lower=-thr, bw_cutoff=cut, sma_period=sma)
        r = Rules("i", max_positions=2, pp=dict(BASE), trend_bars=60, gate_longs=True, gate_shorts=True,
                  pb_atr=1.5, pb_bars=6)
        tr = simulate(mk, r)
        rec = tr[tr.open >= since - SHIFT]
        openp = [p for p in tr.attrs.get("open_positions", []) if p["open"] >= since - SHIFT]
        wins = int((rec.pnl > 0).sum())
        L.append(f"| {name} | {len(rec) + len(openp)} | {fmt(rec.pnl.sum())} | {fmt(tr.attrs.get('open_pnl', 0.0))} | "
                 f"{wins} / {len(rec) - wins} |")
        d = [f"## {name}\n"]
        if len(rec) or openp:
            d += ["| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |", "|---|---|---|---|---:|---|"]
            for x in rec.itertuples():
                d.append(f"| {x.coin} | {x.side} | {x.open + SHIFT:%m-%d %H:%M} | {x.close + SHIFT:%m-%d %H:%M} | "
                         f"{x.pnl:+.2f} | {x.reason} |")
            for p in openp:
                d.append(f"| {p['coin']} | {p['side']} | {p['open'] + SHIFT:%m-%d %H:%M} | still open | | |")
        else:
            d.append("No trades opened in the window.")
        detail.append("\n".join(d) + "\n")
    rep = "\n".join(L) + "\n\n" + "\n".join(detail)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
