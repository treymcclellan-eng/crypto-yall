"""
backtest_scale.py — does the aggressive bot on 1h/2h bars hold up across stop-width scalings?

The bar-size replay showed 1h bars winning only when the ATR distances were scaled up. This checks whether that is
a plateau or one lucky value: aggressive bot (thr 0.75 and 1.0, 96h time stop, 240h trend gate, VVV excluded,
4 slots) on 1h, 2h and the live 4h bars, with the live profit protection (BE 0.6 / trail 1.5 / dist 0.5 /
hard stop 3 ATR) multiplied by 1, 1.5, 2, 2.5 and 3, with pullback entry off and on (1.5 ATR dip, 24h window).
Reference scalings for same price distance as 4h: 2.0 for 1h, 1.41 for 2h.

CAUTION: stops are checked once per bar in the replay; live checks every 30-60 min on any bar size.

    python backtest_scale.py [--synthetic] [--out results_scale]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
from backtest_replay import Rules, build_market, simulate, stats, fmt

THRS = (0.75, 1.0)
BARS = (1, 2, 4)
SCALES = (1.0, 1.5, 2.0, 2.5, 3.0)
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
    ap.add_argument("--out", default="results_scale")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    rows = []
    for thr in THRS:
        for bh in BARS:
            print(f"== thr {thr}, {bh}h bars", flush=True)
            mk = build_market(raw30, factor=int(bh * 2), osc_upper=thr, osc_lower=-thr)
            for k in ((1.0,) if bh == 4 else SCALES):
                for pullback in (False, True):
                    tr = simulate(mk, rules_for(bh, k, pullback))
                    s = stats(tr)
                    t = thirds(tr, mk)
                    rows.append({"thr": thr, "bar_h": bh, "scale": k, "pullback": pullback, **s,
                                 "t1": t[0], "t2": t[1], "t3": t[2], "worst": min(t)})
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L = ["# Aggressive bot: bar size x stop-width scaling\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; 240h trend gate, 96h time stop. 'scale' multiplies the live "
         "protection (BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3 ATR). Same-price-distance scales: 1h = 2.0, 2h = 1.41, "
         "4h = 1.0. Thirds = three equal time slices. Stops are checked once per bar here, every 30-60 min live. "
         "~100 days of one market regime: a plateau of similar rows is evidence, one bright row is not.\n"]
    for thr in THRS:
        tag = " (live)" if thr == 0.75 else ""
        L += [f"## threshold {thr}{tag}\n", "| bars | scale | pullback | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
              "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for _, x in df[df.thr == thr].iterrows():
            live = " **(live)**" if (x.bar_h == 4 and not x.pullback and thr == 0.75) else ""
            L.append(f"| {int(x.bar_h)}h{live} | {x.scale:g} | {'on' if x.pullback else 'off'} | {fmt(x.net)} | {int(x.n)} | "
                     f"{x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
        L.append("")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
