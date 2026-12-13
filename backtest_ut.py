"""
backtest_ut.py — UT Bot Alerts as the entry AND exit signal (stop-and-reverse).

Replays the aggressive bot's machinery (4 slots, VVV excluded, $100/position, fees 0.043%/side + 0.01% slippage)
with the UT Bot signal (ATR length 10) in place of the oscillator: enter when it flips to buy / sell, exit when it flips
back (and re-enter the other way). Grid: bars 1h / 2h / 4h, key value 1 / 2 / 3, 240h trend gate off / on,
profit protection off / on (live numbers BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3 ATR, scaled by sqrt(4h / bar)).
Reference rows: the oscillator bot as live (4h, thr 0.75) and as planned (2h, thr 1.0, protection x2), pullback on.

    python backtest_ut.py [--synthetic] [--out results_ut]
"""

import argparse
import math
import os
import sys

import pandas as pd

import backtest_replay as br
from backtest_replay import Rules, build_market, simulate, stats, fmt, resample
from aggressive_strategy import classify_aggressive_signal
from ut_bot import ut_signals

BASE = {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0}
PERIOD = 10


def build_market_ut(raw: dict, factor: int, key: float) -> dict:
    raw = {t: resample(df, factor) for t, df in raw.items() if df is not None and len(df)}
    idx = pd.DatetimeIndex(sorted(set().union(*[set(df.index) for df in raw.values() if len(df)])))
    mk = {"index": idx, "coins": {}}
    for t, df in raw.items():
        if len(df) < br.WARMUP + 50:
            continue
        u = ut_signals(df, key=key, period=PERIOD)
        s = u["Pos"].astype(int)
        act = [classify_aggressive_signal(int(s.iloc[i]), int(s.iloc[i - 1]) if i else 0) for i in range(len(s))]
        d = pd.DataFrame({
            "close": df["Close"], "high": df["High"], "low": df["Low"], "atr": u["ATR"],
            "osc": (df["Close"] - u["Stop"]) / u["ATR"], "signal": s, "pyr": 0, "action": act})
        d["pyr_added"] = False
        mk["coins"][t] = d.iloc[br.WARMUP:].reindex(idx)
    return mk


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
    ap.add_argument("--out", default="results_ut")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    rows = []

    def add(label, kind, bh, tr, mk, **extra):
        s = stats(tr)
        t = thirds(tr, mk)
        rows.append({"label": label, "kind": kind, "bar_h": bh, **s, "t1": t[0], "t2": t[1], "t3": t[2], **extra})

    # reference: the oscillator bot
    for label, bh, thr, k in (("oscillator, 4h thr 0.75 (live)", 4, 0.75, 1.0),
                              ("oscillator, 2h thr 1.0 prot x2 (planned)", 2, 1.0, 2.0)):
        mk = build_market(raw30, factor=bh * 2, osc_upper=thr, osc_lower=-thr)
        r = Rules("o", trail_only=True, max_hold_h=96, exclude=("VVV",), max_positions=4,
                  pp={key: v * k for key, v in BASE.items()}, trend_bars=int(240 / bh),
                  gate_longs=True, gate_shorts=True, pb_atr=1.5, pb_bars=int(24 / bh))
        add(label, "ref", bh, simulate(mk, r), mk)
    # UT bot grid
    for bh in (1, 2, 4):
        for key in (1.0, 2.0, 3.0):
            print(f"== UT {bh}h key {key}", flush=True)
            mk = build_market_ut(raw30, factor=bh * 2, key=key)
            for gate in (False, True):
                for prot in (False, True):
                    kk = math.sqrt(4.0 / bh)
                    r = Rules("u", exclude=("VVV",), max_positions=4, protect=prot,
                              pp={k2: v * kk for k2, v in BASE.items()},
                              **(dict(trend_bars=int(240 / bh), gate_longs=True, gate_shorts=True) if gate else {}))
                    label = f"UT {bh}h key {key:g}, gate {'240h' if gate else 'off'}, protection {'on' if prot else 'off'}"
                    add(label, "ut", bh, simulate(mk, r), mk, key=key, gate=gate, prot=prot)
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L = ["# UT Bot Alerts as entry and exit\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; aggressive machinery (4 slots, VVV excluded); UT = ATR length 10, "
         "stop-and-reverse (exit = the opposite flip). Protection = BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3 ATR "
         "scaled by sqrt(4h/bar). Thirds = three equal time slices. ~100 days of one market regime.\n",
         "| setup | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for _, x in df.iterrows():
        L.append(f"| {x.label} | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | "
                 f"{fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
