"""
backtest_30m.py — how does the aggressive bot do on raw 30-minute bars?

Same setup as backtest_scale.py (96h time stop, 240h trend gate, VVV excluded, 4 slots) on 30-minute signal
bars, with the live profit protection (BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3 ATR) multiplied by
2, 2.83 (= same price distance as 4h), 3.5 and 4.5, at thresholds 0.75, 1.0 and 1.25, with pullback
entry off and on (1.5 ATR dip, 24h window). Reference rows from the earlier replay are re-run in the same
data: live 4h, 2h (thr 1.0, x2) and 1h (thr 1.0, x2.5).

CAUTION: stops are checked once per bar here; live checks every 30-60 min, so 30-minute bars are the one
case where the replay matches live checking. Also note 30-minute bars mean many more trades and fees.

    python backtest_30m.py [--synthetic] [--out results_30m]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
from backtest_replay import Rules, build_market, simulate, stats, fmt

BASE = {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0}


def thirds(tr, mk):
    idx = mk["index"]
    lo = idx[min(br.WARMUP, len(idx) - 1)]
    span = (idx[-1] - lo) / 3
    c1, c2 = lo + span, lo + 2 * span
    return [stats(tr[tr.close < c1])["net"], stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"],
            stats(tr[tr.close >= c2])["net"]]


def rules_for(bar_h, k, pullback):
    pb = dict(pb_atr=1.5, pb_bars=int(24 / bar_h)) if pullback else {}
    return Rules("a", trail_only=True, max_hold_h=96, exclude=("VVV",), max_positions=4,
                 pp={key: v * k for key, v in BASE.items()},
                 trend_bars=int(240 / bar_h), gate_longs=True, gate_shorts=True, **pb)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_30m")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    plan = []   # (bar_h, thr, scale)
    for thr in (0.75, 1.0, 1.25):
        for k in (2.0, 2.83, 3.5, 4.5):
            plan.append((0.5, thr, k))
    plan += [(4, 0.75, 1.0), (2, 1.0, 2.0), (1, 1.0, 2.5)]     # references
    rows = []
    mks = {}
    for bh, thr, k in plan:
        key = (bh, thr)
        if key not in mks:
            print(f"== {bh}h bars, thr {thr}", flush=True)
            mks[key] = build_market(raw30, factor=max(1, int(round(bh * 2))), osc_upper=thr, osc_lower=-thr)
        mk = mks[key]
        for pullback in (False, True):
            tr = simulate(mk, rules_for(bh, k, pullback))
            s = stats(tr)
            t = thirds(tr, mk)
            rows.append({"bar_h": bh, "thr": thr, "scale": k, "pullback": pullback, **s,
                         "t1": t[0], "t2": t[1], "t3": t[2]})
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L = ["# Aggressive bot on 30-minute bars\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; 240h trend gate, 96h time stop. 'scale' multiplies the live "
         "protection (BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3 ATR); 2.83 on 30m = same price distance as 4h. "
         "Thirds = three equal time slices. Last three blocks are reference rows re-run on the same data. "
         "~100 days of one market regime.\n",
         "| bars | thr | scale | pullback | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
         "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _, x in df.iterrows():
        name = "30m" if x.bar_h == 0.5 else f"{int(x.bar_h)}h"
        ref = " (ref)" if x.bar_h != 0.5 else ""
        L.append(f"| {name}{ref} | {x.thr:g} | {x.scale:g} | {'on' if x.pullback else 'off'} | {fmt(x.net)} | {int(x.n)} | "
                 f"{x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
