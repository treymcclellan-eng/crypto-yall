"""
backtest_aggr_reversal.py — should the AGGRESSIVE bot (slow mode) also exit on a signal reversal?

Slow mode ignores oscillator-flip exits (they churned in the old replays) and
leaves via break-even / trailing / hard stop / 96h time stop. This replays the
live slow-mode setup (4h bars, threshold 0.75, 240h both-way trend gate, VVV
excluded) and adds reversal exits:

  current slow mode           no reversal exit
  opposite signal             close when the 4h signal turns to the other side
  opposite + trend crossed    ... and price is on the other side of its 240h average
  signal leaves (flat/opp)    plain flip exit (what classic mode does)
  leaves + trend crossed      flat/opposite AND trend crossed

The 4h / 0.5-threshold neighbour is included to check the result is not a lone spike.
Each row is also split into three equal time slices.

    python backtest_aggr_reversal.py [--synthetic] [--out results_aggr_reversal]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
from backtest_replay import Rules, build_market, simulate, stats, fmt

MARKETS = [("4h thr0.75 (live)", 8, 0.75), ("4h thr0.5", 8, 0.5), ("3h thr0.5", 6, 0.5)]
VARIANTS = [
    ("current slow mode (no reversal exit)", ""),
    ("+ exit on opposite signal", "opp"),
    ("+ exit on opposite signal, trend crossed", "opp_trend"),
    ("+ exit when signal leaves (flat/opp)", "away"),
    ("+ exit when signal leaves, trend crossed", "away_trend"),
]


def rules_for(factor, mode):
    return Rules(mode or "base", trail_only=True, max_hold_h=96, trend_bars=int(240 * 2 / factor),
                 gate_longs=True, gate_shorts=True, exclude=("VVV",), rev_mode=mode)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_aggr_reversal")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw = br.synthetic() if a.synthetic else br.fetch_real()
    raw = {t: d for t, d in raw.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw:
        sys.exit("no data")

    rows, keep = [], {}
    for mname, factor, thr in MARKETS:
        print(f"== {mname}", flush=True)
        mk = build_market(raw, factor=factor, osc_upper=thr, osc_lower=-thr)
        idx = mk["index"]
        lo = idx[min(br.WARMUP, len(idx) - 1)]
        span = (idx[-1] - lo) / 3
        c1, c2 = lo + span, lo + 2 * span
        base_net = None
        for vname, mode in VARIANTS:
            tr = simulate(mk, rules_for(factor, mode))
            s = stats(tr)
            t = [stats(tr[tr.close < c1])["net"], stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"],
                 stats(tr[tr.close >= c2])["net"]]
            base_net = s["net"] if base_net is None else base_net
            rows.append({"market": mname, "variant": vname, **s, "vs_base": s["net"] - base_net,
                         "t1": t[0], "t2": t[1], "t3": t[2], "worst": min(t)})
            keep[(mname, mode)] = tr
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)

    L = ["# Aggressive bot: does a reversal exit help slow mode?\n",
         "$100/position, fees 0.043%/side + 0.01% slippage, VVV excluded, 96h time stop, 240h both-way trend gate. "
         "Thirds = three equal time slices. ~100 days of one market regime: look for the same direction across "
         "rows and thirds, not one bright cell.\n"]
    for mname, _, _ in MARKETS:
        L += [f"## {mname}\n",
              "| variant | net | vs current | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for _, x in df[df.market == mname].iterrows():
            L.append(f"| {x.variant} | {fmt(x.net)} | {fmt(x.vs_base)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | "
                     f"{x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
        L.append("")
    live = "4h thr0.75 (live)"
    for mode in ("opp_trend",):
        tr = keep[(live, mode)]
        rv = tr[tr.reason == "reversal exit"]
        L += [f"## Where the reversal exit fired ({live}, opposite signal + trend crossed): {len(rv)} trades, "
              f"total {fmt(rv.pnl.sum()) if len(rv) else '+0.00'}\n",
              "| coin | side | opened | closed | hours | P&L $ |", "|---|---|---|---|---:|---:|"]
        for r in rv.itertuples():
            L.append(f"| {r.coin} | {r.side} | {r.open:%m-%d %H:%M} | {r.close:%m-%d %H:%M} | {r.hours:.0f} | {r.pnl:+.2f} |")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
