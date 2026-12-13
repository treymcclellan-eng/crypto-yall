"""
backtest_vvv.py — should VVV be added back to the aggressive bot?

Aggressive bot, pullback on (1.5 ATR dip, 24h window), 240h trend gate, 96h time stop, 4 slots, with VVV
excluded (live) versus included, in two setups:
  A) 4h bars, thr 0.75, shared protection (BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3 ATR)   -- what is live
  B) 2h bars, thr 1.0, protection x2 (BE 1.2 / trail 3.0 / dist 1.0 / hard stop 6)            -- the planned switch
Also shows VVV's own trades in the 'included' runs, and how much price history VVV has.

    python backtest_vvv.py [--synthetic] [--out results_vvv]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
from backtest_replay import Rules, build_market, simulate, stats, fmt

BASE = {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0}
SETUPS = {"A: 4h, thr 0.75, shared protection (live)": (4, 0.75, 1.0),
          "B: 2h, thr 1.0, protection x2 (planned)": (2, 1.0, 2.0)}


def thirds(tr, mk):
    idx = mk["index"]
    lo = idx[min(br.WARMUP, len(idx) - 1)]
    span = (idx[-1] - lo) / 3
    c1, c2 = lo + span, lo + 2 * span
    return [stats(tr[tr.close < c1])["net"], stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"],
            stats(tr[tr.close >= c2])["net"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_vvv")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    L = ["# VVV in the aggressive bot\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; pullback on, 240h trend gate, 96h time stop, 4 slots. "
         "~100 days of one market regime.\n"]
    if "VVV-USD" in raw30:
        v = raw30["VVV-USD"]
        L.append(f"VVV price history in this data: {v.index[0]:%Y-%m-%d} to {v.index[-1]:%Y-%m-%d} "
                 f"({(v.index[-1] - v.index[0]).days} days; the other coins have "
                 f"{max((d.index[-1] - d.index[0]).days for d in raw30.values())}).\n")
    rows, vvv_rows = [], []
    for name, (bh, thr, k) in SETUPS.items():
        mk = build_market(raw30, factor=int(bh * 2), osc_upper=thr, osc_lower=-thr)
        for label, excl in (("VVV excluded", ("VVV",)), ("VVV included", ())):
            r = Rules("a", trail_only=True, max_hold_h=96, exclude=excl, max_positions=4,
                      pp={key: v * k for key, v in BASE.items()},
                      trend_bars=int(240 / bh), gate_longs=True, gate_shorts=True,
                      pb_atr=1.5, pb_bars=int(24 / bh))
            tr = simulate(mk, r)
            s = stats(tr)
            t = thirds(tr, mk)
            rows.append({"setup": name, "run": label, **s, "t1": t[0], "t2": t[1], "t3": t[2]})
            if not excl:
                vt = tr[tr.coin == "VVV"]
                sv = stats(vt)
                vvv_rows.append({"setup": name, **sv})
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L += ["| setup | run | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _, x in df.iterrows():
        L.append(f"| {x.setup} | {x.run} | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | "
                 f"{fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
    L += ["", "## VVV's own trades in the 'included' runs\n", "| setup | net | trades | win% | PF | long | short |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for x in vvv_rows:
        L.append(f"| {x['setup']} | {fmt(x['net'])} | {int(x['n'])} | {x['win']:.0f} | {x['pf']:.2f} | "
                 f"{fmt(x['long'])} | {fmt(x['short'])} |")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
