"""
backtest_pullback.py — should the bots buy the dip (sell the bounce) in a signal that is already running?

Replays the aggressive bot (slow mode: 4h bars, thr 0.75, 96h time stop, 240h trend gate, VVV excluded, 4 slots)
and the intraday bot (slow mode: 4h bars, thr 0.75, 240h gate, flip exit kept, 3 ATR stop, 2 slots).
Baseline enters only on the bar a signal first fires. Pullback entry also enters a signal the bot missed (no slot,
coin held by another bot, halted ...) once, within N bars (4h each) of its start, price has pulled back at least X ATRs
from its best point since the signal began, has not fallen more than 0.5 ATR below the signal's start price, and
the bar closes back in our direction. Run with today's profit-protection settings and with the
tighter set (BE 0.6 / trail 1.5 / dist 0.5).

    python backtest_pullback.py [--synthetic] [--out results_pb]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
from backtest_replay import Rules, build_market, simulate, stats, fmt

THR = 0.75
PPS = {"current protection": {}, "tighter protection": {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5}}
BARS = (0, 6, 12, 24)
ATRS = (0.5, 1.0, 1.5)


def thirds(tr, mk):
    idx = mk["index"]
    lo = idx[min(br.WARMUP, len(idx) - 1)]
    span = (idx[-1] - lo) / 3
    c1, c2 = lo + span, lo + 2 * span
    return [stats(tr[tr.close < c1])["net"], stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"],
            stats(tr[tr.close >= c2])["net"]]


def rules_for(bot, pp, bars, atr):
    gate = dict(trend_bars=60, gate_longs=True, gate_shorts=True)
    if bot == "aggressive":
        return Rules("a", trail_only=True, max_hold_h=96, exclude=("VVV",), max_positions=4, pp=pp,
                     pb_bars=bars, pb_atr=atr, **gate)
    return Rules("i", max_positions=2, pp={"hard_stop_atr": 3.0, **pp}, pb_bars=bars, pb_atr=atr, **gate)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_pb")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw30.items()}
    markets = {"aggressive": build_market(raw30, factor=8, osc_upper=THR, osc_lower=-THR),
               "intraday": bi.build_market_i(raw1h, hours=4, osc_upper=THR, osc_lower=-THR)}
    rows = []
    for bot, mk in markets.items():
        for pname, pp in PPS.items():
            print(f"== {bot} / {pname}", flush=True)
            for bars in BARS:
                for atr in ((0.0,) if bars == 0 else ATRS):
                    tr = simulate(mk, rules_for(bot, pp, bars, atr))
                    s = stats(tr)
                    t = thirds(tr, mk)
                    rows.append({"bot": bot, "prot": pname, "bars": bars, "atr": atr, **s,
                                 "t1": t[0], "t2": t[1], "t3": t[2], "worst": min(t)})
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L = ["# Pullback entry\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; slow-mode rules as live. 'window' = how many 4h bars after a signal started we may still enter; 'dip' = how many ATRs price must have pulled back from its best point since the signal began. Thirds = three "
         "equal time slices. ~100 days of one market regime: a plateau of similar rows is evidence, one bright row is not.\n"]
    for bot in markets:
        for pname in PPS:
            d = df[(df.bot == bot) & (df.prot == pname)]
            L += [f"## {bot}, {pname}\n",
                  "| pullback entry | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for _, x in d.iterrows():
                name = "none (live)" if x.bars == 0 else f"{int(x.bars)} bars window, {x.atr:g} ATR dip"
                L.append(f"| {name} | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | "
                         f"{fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
            L.append("")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
