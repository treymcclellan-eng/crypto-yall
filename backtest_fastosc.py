"""
backtest_fastosc.py — would a faster oscillator help the intraday bot?

The intraday signal is Butterworth(close, cutoff) minus its SMA(period), z-scored; live uses cutoff 0.1 and SMA 20
on 4h bars, which is slow to react to a fast spike-and-drop. This replays the intraday bot (4h bars, 240h trend gate,
flip exit kept, 2 slots, live protection BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3 ATR, pullback on) with faster
filter cutoffs (0.1 live, 0.2, 0.3, 0.5) and shorter SMA periods (20 live, 14, 10, 6) at thresholds 0.5, 0.75 and 1.0.
Also reports 2h bars for the same grid at the live threshold.

    python backtest_fastosc.py [--synthetic] [--out results_fastosc]
"""

import argparse
import itertools
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
from backtest_replay import Rules, simulate, stats, fmt

BASE = {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0}
CUTOFFS = (0.1, 0.2, 0.3, 0.5)
SMAS = (20, 14, 10, 6)
THRS = (0.5, 0.75, 1.0)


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
    ap.add_argument("--out", default="results_fastosc")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw30.items()}
    rows = []
    for bh, thrs in ((4, THRS), (2, (0.75,))):
        for thr in thrs:
            for cut, sma in itertools.product(CUTOFFS, SMAS):
                mk = bi.build_market_i(raw1h, hours=bh, osc_upper=thr, osc_lower=-thr, bw_cutoff=cut, sma_period=sma)
                r = Rules("i", max_positions=2, pp=dict(BASE), trend_bars=int(240 / bh), gate_longs=True,
                          gate_shorts=True, pb_atr=1.5, pb_bars=int(24 / bh))
                tr = simulate(mk, r)
                s = stats(tr)
                t = thirds(tr, mk)
                rows.append({"bar_h": bh, "thr": thr, "cutoff": cut, "sma": sma, **s,
                             "t1": t[0], "t2": t[1], "t3": t[2], "worst": min(t),
                             "live": (bh, thr, cut, sma) == (4, 0.75, 0.1, 20)})
            print(f"done {bh}h thr {thr}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L = ["# Faster oscillator for the intraday bot\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; 240h trend gate, flip exit, 2 slots, live protection, "
         "pullback on. cutoff = Butterworth cutoff (higher = faster); sma = SMA length of the oscillator (shorter = "
         "faster). Live = 4h bars, thr 0.75, cutoff 0.1, SMA 20. Thirds = three equal time slices. ~100 days of one "
         "market regime: a plateau of similar rows is evidence, one bright row is not.\n"]

    def table(d, title, n=None):
        L.extend([f"## {title}\n", "| bars | thr | cutoff | SMA | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
        for _, x in (d.head(n) if n else d).iterrows():
            tag = " **(live)**" if x.live else ""
            L.append(f"| {int(x.bar_h)}h{tag} | {x.thr:g} | {x.cutoff:g} | {int(x.sma)} | {fmt(x.net)} | {int(x.n)} | "
                     f"{x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
        L.append("")

    d4 = df[df.bar_h == 4]
    live = d4[d4.live]
    top = d4.sort_values("net", ascending=False)
    table(pd.concat([live, top[~top.live].head(14)]), "4h bars: live and the 14 best settings")
    for thr in THRS:
        d = d4[d4.thr == thr]
        L += [f"## 4h, threshold {thr:g}: net by cutoff (rows) and SMA (columns)\n",
              "| cutoff | " + " | ".join(f"SMA {s}" for s in SMAS) + " |", "|---|" + "---:|" * len(SMAS)]
        for cut in CUTOFFS:
            L.append(f"| {cut:g} | " + " | ".join(
                fmt(d[(d.cutoff == cut) & (d.sma == s)].net.iloc[0]) for s in SMAS) + " |")
        L.append("")
    d2 = df[df.bar_h == 2].sort_values("net", ascending=False)
    table(d2, "2h bars at thr 0.75: best settings", 8)
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
