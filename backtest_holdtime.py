"""
backtest_holdtime.py — which time stop is best for the aggressive bot?

Replays the aggressive bot with the time stop at 24 / 48 / 72 / 96 (live) / 120 / 144 / 192 / 240 hours and with none,
on the live 2h setup (thr 1.0, protection x2) and on the older 4h setup (thr 0.75, protection x1). Everything else is as
live: 240h trend gate, pullback on, extra coins ONDO/XLM/TAO/LTC, VVV excluded, 4 slots, ATR hard stop on.
'closed' counts finished trades only; 'open at end' is the unrealized P&L of positions still open when the data ends,
so a setting that simply never closes its losers cannot look good. 'total' = closed + open.

    python backtest_holdtime.py [--synthetic] [--out results_holdtime]
"""

import argparse
import dataclasses
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_newcoins as nc
from backtest_replay import build_market, simulate, stats, fmt
from backtest_aggfast import EXTRA, thirds

HOLDS = (24.0, 48.0, 72.0, 96.0, 120.0, 144.0, 192.0, 240.0, 0.0)
SETUPS = {"2h bars, thr 1.0, protection x2 (live)": (2, 1.0, 2.0, 96.0),
          "4h bars, thr 0.75, protection x1 (older)": (4, 0.75, 1.0, 96.0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_holdtime")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cur = br.synthetic() if a.synthetic else br.fetch_real()
    cur = {t: d for t, d in cur.items() if d is not None and len(d) > br.WARMUP + 50}
    new, _ = nc.synth_new() if a.synthetic else nc.fetch_new()
    for t, sym in nc.NEW.items():
        br.SHORT[t] = sym
    raw = {**cur, **{t: new[t] for t in EXTRA if t in new}}
    if not cur:
        sys.exit("no data")
    L = ["# Time stop length, aggressive bot\n",
         "$100/position, fees 0.043%/side + 0.01% slippage. 'closed' = finished trades; 'open at end' = unrealized P&L of "
         "positions still open when the data ends; 'total' adds them. Thirds = three equal time slices (closed trades). "
         "~100 days of one market regime: a plateau of similar rows is evidence and one bright row is not.\n"]
    for name, (bh, thr, k, live) in SETUPS.items():
        mk = build_market(raw, factor=int(bh * 2), osc_upper=thr, osc_lower=-thr)
        base = nc.agg_rules(bh, k)
        L += [f"## {name}\n", "| time stop | closed | open at end | total | trades | win% | PF | max DD | avg hold h | 1/3 | 2/3 | 3/3 | still open |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for h in HOLDS:
            tr = simulate(mk, dataclasses.replace(base, max_hold_h=h))
            s, t = stats(tr), thirds(tr, mk)
            op = float(tr.attrs.get("open_pnl", 0.0))
            n_open = len(tr.attrs.get("open_positions", []))
            tag = " **(live)**" if h == live else ""
            L.append(f"| {'none' if h == 0 else f'{h:g}h'}{tag} | {fmt(s['net'])} | {fmt(op)} | {fmt(s['net'] + op)} | {s['n']} | "
                     f"{s['win']:.0f} | {s['pf']:.2f} | {s['dd']:.0f} | {tr.hours.mean() if len(tr) else 0:.0f} | "
                     f"{fmt(t[0])} | {fmt(t[1])} | {fmt(t[2])} | {n_open} |")
        L.append("")
        print(f"done {name}", flush=True)
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
