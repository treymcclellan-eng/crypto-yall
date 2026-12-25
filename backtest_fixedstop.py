"""
backtest_fixedstop.py — is a plain % stop better than the ATR hard stop and/or the time stop?

Aggressive bot (live 2h setup: thr 1.0, protection x2, 240h gate, pullback on, extra coins, VVV excluded) and intraday
bot (4h, thr 0.75, osc cutoff 0.3 / SMA 6, 240h gate, flip exit, pullback on, 3 slots). For each: a plain stop of
none / 3 / 4 / 5 / 7 / 10 % from entry, with the live ATR hard stop kept or removed, and (aggressive only) the 96h
time stop kept or removed. The stop is checked at the bar close (like the ATR hard stop here); live it is checked
every 30-60 minutes.

    python backtest_fixedstop.py [--synthetic] [--out results_fixedstop]
"""

import argparse
import dataclasses
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
import backtest_newcoins as nc
from backtest_replay import build_market, simulate, stats, fmt
from backtest_aggfast import EXTRA, thirds

PCTS = (0.0, 3.0, 4.0, 5.0, 7.0, 10.0)
OFF = 99.0          # "ATR hard stop removed"


def run(mk, rules, pct, atr_stop, hold):
    pp = dict(rules.pp)
    if not atr_stop:
        pp["hard_stop_atr"] = OFF
    r = dataclasses.replace(rules, pp=pp, fixed_stop_pct=pct, max_hold_h=hold)
    tr = simulate(mk, r)
    s, t = stats(tr), thirds(tr, mk)
    return {"pct": pct, "atr_stop": atr_stop, "hold": hold, **s, "t1": t[0], "t2": t[1], "t3": t[2],
            "fixed_hits": int((tr.reason == "fixed stop").sum()), "worst_trade": float(tr.pnl.min()) if len(tr) else 0.0}


def table(df, live):
    L = ["| plain stop | ATR stop | time stop | net | trades | win% | PF | max DD | worst trade | stop hits | 1/3 | 2/3 | 3/3 |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _, x in df.iterrows():
        tag = " **(live)**" if (x.pct, x.atr_stop, x.hold) == live else ""
        L.append(f"| {'none' if x.pct == 0 else f'{x.pct:g}%'}{tag} | {'on' if x.atr_stop else 'off'} | "
                 f"{'off' if x.hold == 0 else f'{x.hold:g}h'} | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | "
                 f"{x.dd:.0f} | {fmt(x.worst_trade)} | {int(x.fixed_hits)} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_fixedstop")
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

    L = ["# Plain % stop vs the ATR stop and the time stop\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; ~100 days of one market regime, so a plateau of similar rows is "
         "evidence and one bright row is not. 'plain stop' closes a position once price is that % against its entry. "
         "'ATR stop' is the live hard stop (aggressive 6 ATR of 2h bars, intraday 3 ATR of 4h bars). Stops are checked at "
         "the bar close; the real bots check every 30-60 minutes on the exchange mid price. 'worst trade' is the biggest "
         "single loss; 'stop hits' counts exits by the plain stop.\n"]

    mk = build_market(raw, factor=4, osc_upper=1.0, osc_lower=-1.0)
    base = nc.agg_rules(2, 2.0)
    rows = [run(mk, base, p, atr, h) for p in PCTS for atr in (True, False) for h in (96.0, 0.0)]
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/aggressive.csv", index=False)
    L += ["## Aggressive bot (2h bars, thr 1.0, protection x2)\n"] + table(df, (0.0, True, 96.0)) + [""]
    print("aggressive done", flush=True)

    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw.items()}
    mki = bi.build_market_i(raw1h, hours=4, osc_upper=0.75, osc_lower=-0.75, bw_cutoff=0.3, sma_period=6)
    ri = br.Rules("i", max_positions=3, pp={"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0},
                  trend_bars=60, gate_longs=True, gate_shorts=True, pb_atr=1.5, pb_bars=6)
    rows = [run(mki, ri, p, atr, 0.0) for p in PCTS for atr in (True, False)]
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/intraday.csv", index=False)
    L += ["## Intraday bot (4h bars, thr 0.75, oscillator 0.3 / SMA 6, no time stop)\n"] + table(df, (0.0, True, 0.0)) + [""]
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
