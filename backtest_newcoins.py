"""
backtest_newcoins.py — would adding QNT, LTC, XLM, UNI, TAO, HBAR and ONDO help?

First checks which of the coins Hyperliquid actually returns candles for (and how many days), then replays:
  aggressive bot, pullback on, 240h trend gate, 96h time stop, 4 slots, VVV excluded (as live), in two setups
    A) 4h bars, thr 0.75, shared protection (BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3)  -- live
    B) 2h bars, thr 1.0, protection x2                                                      -- planned
  and the intraday bot (4h bars, thr 0.75, 240h gate, flip exit kept, 2 slots, same protection)
with: the 10 current coins only; each new coin added one at a time; all available new coins added together.
Also shows each new coin's own trades in the "all added" run.

    python backtest_newcoins.py [--synthetic] [--out results_newcoins]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
from backtest_replay import Rules, build_market, simulate, stats, fmt

NEW = {"QNT-USD": "QNT", "LTC-USD": "LTC", "XLM-USD": "XLM", "UNI-USD": "UNI",
       "TAO-USD": "TAO", "HBAR-USD": "HBAR", "ONDO-USD": "ONDO"}
BASE = {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0}
SETUPS = {"A: 4h, thr 0.75 (live)": (4, 0.75, 1.0), "B: 2h, thr 1.0, protection x2 (planned)": (2, 1.0, 2.0)}


def thirds(tr, mk):
    idx = mk["index"]
    lo = idx[min(br.WARMUP, len(idx) - 1)]
    span = (idx[-1] - lo) / 3
    c1, c2 = lo + span, lo + 2 * span
    return [stats(tr[tr.close < c1])["net"], stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"],
            stats(tr[tr.close >= c2])["net"]]


def fetch_new():
    from intraday_data_loader import fetch_candles, HL_SYMBOL_MAP
    got, status = {}, {}
    for t, sym in NEW.items():
        HL_SYMBOL_MAP[t] = sym
        try:
            df = fetch_candles(t, interval="30m", lookback_hours=2500).iloc[:-1]
            if df is None or len(df) < br.WARMUP + 50:
                status[sym] = f"not usable ({0 if df is None else len(df)} candles)"
                continue
            got[t] = df
            status[sym] = f"{(df.index[-1] - df.index[0]).days} days of 30m candles"
        except Exception as e:
            status[sym] = f"not available on Hyperliquid ({str(e)[:60]})"
    return got, status


def synth_new():
    import numpy as np
    out = {}
    for i, t in enumerate(NEW):
        base = br.synthetic()["BTC-USD"]
        rng = np.random.default_rng(100 + i)
        c = 100 * np.exp(np.cumsum(rng.normal(0, 0.004, len(base))))
        out[t] = pd.DataFrame({"Open": c, "High": c * 1.002, "Low": c * 0.998, "Close": c, "Volume": 1.0},
                              index=base.index)
    return out, {s: "synthetic" for s in NEW.values()}


def agg_rules(bh, k):
    return Rules("a", trail_only=True, max_hold_h=96, exclude=("VVV",), max_positions=4,
                 pp={key: v * k for key, v in BASE.items()}, trend_bars=int(240 / bh), gate_longs=True,
                 gate_shorts=True, pb_atr=1.5, pb_bars=int(24 / bh))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_newcoins")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cur = br.synthetic() if a.synthetic else br.fetch_real()
    cur = {t: d for t, d in cur.items() if d is not None and len(d) > br.WARMUP + 50}
    new, status = synth_new() if a.synthetic else fetch_new()
    for t, sym in NEW.items():
        br.SHORT[t] = sym
    if not cur:
        sys.exit("no data")

    L = ["# Adding QNT, LTC, XLM, UNI, TAO, HBAR, ONDO\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; pullback on, 240h trend gate, VVV excluded as live. "
         "~100 days of one market regime.\n", "## Availability on Hyperliquid\n", "| coin | result |", "|---|---|"]
    for sym, st in status.items():
        L.append(f"| {sym} | {st} |")
    L.append("")
    if not new:
        rep = "\n".join(L + ["No new coin returned usable candles, so there is nothing to replay."])
        open(f"{a.out}/report.md", "w").write(rep)
        print(rep)
        return

    rows, own = [], []
    for name, (bh, thr, k) in SETUPS.items():
        def run(extra):
            raw = {**cur, **{t: new[t] for t in extra}}
            mk = build_market(raw, factor=int(bh * 2), osc_upper=thr, osc_lower=-thr)
            tr = simulate(mk, agg_rules(bh, k))
            return tr, mk
        variants = [("current coins only", [])] + [(f"+ {NEW[t]}", [t]) for t in new] + \
                   [("+ all " + str(len(new)) + " new", list(new))]
        for label, extra in variants:
            tr, mk = run(extra)
            s = stats(tr)
            t3 = thirds(tr, mk)
            rows.append({"bot": "aggressive", "setup": name, "run": label, **s, "t1": t3[0], "t2": t3[1], "t3": t3[2]})
            if label.startswith("+ all"):
                for t in new:
                    vs = stats(tr[tr.coin == NEW[t]])
                    own.append({"setup": name, "coin": NEW[t], **vs})
    # intraday bot, 4h
    raw1h_cur = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                          "Volume": "sum"}).dropna(subset=["Close"]) for t, d in cur.items()}
    for label, extra in (("current coins only", []), ("+ all " + str(len(new)) + " new", list(new))):
        raw1h = dict(raw1h_cur)
        for t in extra:
            raw1h[t] = new[t].resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                                  "Volume": "sum"}).dropna(subset=["Close"])
        mk = bi.build_market_i(raw1h, hours=4, osc_upper=0.75, osc_lower=-0.75)
        r = Rules("i", max_positions=2, pp=dict(BASE), trend_bars=60, gate_longs=True, gate_shorts=True,
                  pb_atr=1.5, pb_bars=6)
        tr = simulate(mk, r)
        s = stats(tr)
        t3 = thirds(tr, mk)
        rows.append({"bot": "intraday", "setup": "4h, thr 0.75 (live)", "run": label, **s,
                     "t1": t3[0], "t2": t3[1], "t3": t3[2]})
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    for bot in ("aggressive", "intraday"):
        for setup in df[df.bot == bot].setup.unique():
            L += [f"## {bot}: {setup}\n", "| coins | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for _, x in df[(df.bot == bot) & (df.setup == setup)].iterrows():
                L.append(f"| {x.run} | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | "
                         f"{fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
            L.append("")
    L += ["## Each new coin's own trades in the 'all added' aggressive run\n",
          "| setup | coin | net | trades | win% | PF |", "|---|---|---:|---:|---:|---:|"]
    for x in own:
        L.append(f"| {x['setup']} | {x['coin']} | {fmt(x['net'])} | {int(x['n'])} | {x['win']:.0f} | {x['pf']:.2f} |")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
