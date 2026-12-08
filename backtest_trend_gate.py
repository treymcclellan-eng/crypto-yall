"""
backtest_trend_gate.py — how long (or whether) should the trend gate be?

Replays the aggressive bot (slow mode: 4h bars, 96h time stop, trailing/stop exits, VVV excluded, 4 slots)
and the intraday bot (slow mode: 4h bars, flip exit kept, 3 ATR stop, 2 slots) with the both-way
trend gate OFF and at 72h / 120h / 240h / 480h, at the live 0.75 threshold and the 0.5 neighbour.
Longs are only allowed above the trend average and shorts only below it.
Each row is split into three equal time slices.

    python backtest_trend_gate.py [--synthetic] [--out results_trend_gate]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
from backtest_replay import Rules, build_market, simulate, stats, fmt

GATES = [0, 72, 120, 240, 480]       # hours; 0 = no gate
THRS = [0.75, 0.5]


def gate_kw(hours, bar_h):
    return dict(trend_bars=max(1, int(hours / bar_h)), gate_longs=True, gate_shorts=True) if hours else {}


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
    ap.add_argument("--out", default="results_trend_gate")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw30.items()}
    rows = []
    for thr in THRS:
        print(f"== thr {thr}", flush=True)
        mk_a = build_market(raw30, factor=8, osc_upper=thr, osc_lower=-thr)
        mk_i = bi.build_market_i(raw1h, hours=4, osc_upper=thr, osc_lower=-thr)
        for g in GATES:
            ra = Rules(f"a{g}", trail_only=True, max_hold_h=96, exclude=("VVV",), max_positions=4,
                       **gate_kw(g, 4))
            ri = Rules(f"i{g}", max_positions=2, pp={"hard_stop_atr": 3.0}, **gate_kw(g, 4))
            for bot, mk, r in (("aggressive", mk_a, ra), ("intraday", mk_i, ri)):
                tr = simulate(mk, r)
                s = stats(tr)
                t = thirds(tr, mk)
                rows.append({"bot": bot, "thr": thr, "gate": g, **s, "t1": t[0], "t2": t[1], "t3": t[2],
                             "worst": min(t)})
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L = ["# Trend gate length (both ways)\n",
         "$100/position, fees 0.043%/side + 0.01% slippage. Gate = longs only above / shorts only below the N-hour average. "
         "Thirds = three equal time slices. ~100 days of one market regime: a plateau of similar rows is evidence, "
         "one bright row is not.\n"]
    for bot in ("aggressive", "intraday"):
        for thr in THRS:
            tag = " (live)" if thr == 0.75 else ""
            L += [f"## {bot}, 4h bars, threshold {thr}{tag}\n",
                  "| gate | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for _, x in df[(df.bot == bot) & (df.thr == thr)].iterrows():
                L.append(f"| {'none' if x.gate == 0 else f'{int(x.gate)}h'} | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | "
                         f"{x.pf:.2f} | {x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
            L.append("")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
