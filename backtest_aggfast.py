"""
backtest_aggfast.py — would a faster oscillator help the AGGRESSIVE bot?

Same grid as backtest_fastosc.py (Butterworth cutoff 0.1 live/0.2/0.3/0.5 x SMA 20 live/14/10/6) but on the aggressive bot:
240h trend gate, 96h time stop, trailing/stop exits only, VVV excluded, 4 slots, pullback on, and the extra coins
ONDO/XLM/TAO/LTC that are live. Two setups:
  A) 4h bars, thr 0.75, shared protection (BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3)   -- the old live setup
  B) 2h bars, thr 1.0,  protection x2 (BE 1.2 / trail 3.0 / dist 1.0 / hard stop 6)       -- the 2h setup
Then the last 14 days for the live (0.1/20) setting vs the best and plateau settings of setup B.

    python backtest_aggfast.py [--synthetic] [--days 14] [--out results_aggfast]
"""

import argparse
import itertools
import os
import sys

import pandas as pd

import backtest_replay as br
from backtest_replay import Rules, build_market, simulate, stats, fmt
import backtest_newcoins as nc

EXTRA = ("ONDO-USD", "XLM-USD", "TAO-USD", "LTC-USD")
BASE = {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0}
CUTOFFS = (0.1, 0.2, 0.3, 0.5)
SMAS = (20, 14, 10, 6)
SETUPS = {"A: 4h, thr 0.75, protection x1": (4, 0.75, 1.0), "B: 2h, thr 1.0, protection x2": (2, 1.0, 2.0)}


def thirds(tr, mk):
    idx = mk["index"]
    lo = idx[min(br.WARMUP, len(idx) - 1)]
    span = (idx[-1] - lo) / 3
    c1, c2 = lo + span, lo + 2 * span
    return [stats(tr[tr.close < c1])["net"], stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"],
            stats(tr[tr.close >= c2])["net"]]


def agg_rules(bh, k):
    return nc.agg_rules(bh, k)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--out", default="results_aggfast")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cur = br.synthetic() if a.synthetic else br.fetch_real()
    cur = {t: d for t, d in cur.items() if d is not None and len(d) > br.WARMUP + 50}
    new, status = nc.synth_new() if a.synthetic else nc.fetch_new()
    for t, sym in nc.NEW.items():
        br.SHORT[t] = sym
    raw = {**cur, **{t: new[t] for t in EXTRA if t in new}}
    if not cur:
        sys.exit("no data")

    rows, markets = [], {}
    for name, (bh, thr, k) in SETUPS.items():
        for cut, sma in itertools.product(CUTOFFS, SMAS):
            mk = build_market(raw, factor=int(bh * 2), osc_upper=thr, osc_lower=-thr, bw_cutoff=cut, sma_period=sma)
            tr = simulate(mk, agg_rules(bh, k))
            s, t = stats(tr), thirds(tr, mk)
            rows.append({"setup": name, "cutoff": cut, "sma": sma, **s, "t1": t[0], "t2": t[1], "t3": t[2],
                         "worst": min(t), "live": (cut, sma) == (0.1, 20), "tr": tr})
            markets[(name, cut, sma)] = (bh, tr)
        print(f"done {name}", flush=True)
    df = pd.DataFrame(rows)
    df.drop(columns="tr").to_csv(f"{a.out}/matrix.csv", index=False)

    L = ["# Faster oscillator for the aggressive bot\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; 240h trend gate, 96h time stop, trailing exits only, VVV "
         "excluded, 4 slots, pullback on, extra coins ONDO/XLM/TAO/LTC included. cutoff = Butterworth cutoff (higher = "
         "faster); SMA = oscillator SMA length (shorter = faster). Live oscillator = cutoff 0.1, SMA 20. Thirds = three "
         "equal time slices. ~100 days of one market regime: a plateau is evidence, one bright row is not.\n"]
    for name in SETUPS:
        d = df[df.setup == name]
        top = d.sort_values("net", ascending=False)
        pick = pd.concat([d[d.live], top[~top.live].head(8)])
        L += [f"## {name}: live oscillator and the 8 best\n",
              "| cutoff | SMA | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |", "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for _, x in pick.iterrows():
            tag = " **(live)**" if x.live else ""
            L.append(f"| {x.cutoff:g}{tag} | {int(x.sma)} | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | "
                     f"{x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
        L += ["", f"### {name}: net by cutoff (rows) and SMA (columns)\n",
              "| cutoff | " + " | ".join(f"SMA {s}" for s in SMAS) + " |", "|---|" + "---:|" * len(SMAS)]
        for cut in CUTOFFS:
            L.append(f"| {cut:g} | " + " | ".join(fmt(d[(d.cutoff == cut) & (d.sma == s)].net.iloc[0]) for s in SMAS) + " |")
        L.append("")

    # last N days, setup B (the 2h setup): live oscillator vs the best and the intraday-style picks
    nameB = list(SETUPS)[1]
    dB = df[df.setup == nameB]
    best = dB[~dB.live].sort_values("net", ascending=False).iloc[0]
    picks = [(0.1, 20), (0.3, 6), (0.3, 10), (float(best.cutoff), int(best.sma))]
    picks = list(dict.fromkeys(picks))
    end = max(d.index[-1] for d in raw.values())
    since = end - pd.Timedelta(days=a.days)
    shift = pd.Timedelta(hours=SETUPS[nameB][0])
    L += [f"## Last {a.days} days, {nameB}\n", f"Trades opened since {since:%Y-%m-%d %H:%M} UTC, P&L at $100/position. "
          "Small sample.\n", "| cutoff / SMA | trades opened | closed P&L | wins / losses |", "|---|---:|---:|---:|"]
    det = []
    for cut, sma in picks:
        tr = markets[(nameB, cut, sma)][1]
        rec = tr[tr.open >= since - shift]
        w = int((rec.pnl > 0).sum())
        tag = " (live)" if (cut, sma) == (0.1, 20) else ""
        L.append(f"| {cut:g} / {sma}{tag} | {len(rec)} | {fmt(rec.pnl.sum())} | {w} / {len(rec) - w} |")
        det.append(f"### {cut:g} / {sma}{tag}\n")
        if len(rec):
            det += ["| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |", "|---|---|---|---|---:|---|"]
            det += [f"| {x.coin} | {x.side} | {x.open + shift:%m-%d %H:%M} | {x.close + shift:%m-%d %H:%M} | {x.pnl:+.2f} | {x.reason} |"
                    for x in rec.itertuples()]
        else:
            det.append("No trades opened.")
        det.append("")
    rep = "\n".join(L + [""] + det)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
