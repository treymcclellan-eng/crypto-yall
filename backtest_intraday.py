"""
backtest_intraday.py — replay the INTRADAY bot (1h 2-pole oscillator) and test
whether smarter rules help it. The intraday bot is the biggest recent drag and
had never been replayed (earlier rounds replayed the aggressive bot).

Reuses the bot's real signal code (intraday_strategy.generate_intraday_signals,
which includes its own 2-ATR stop) and profit_protection, through the same
simulate() engine as the earlier rounds. $100/position, fee 0.043%/side +
0.01% slippage, decisions at bar close, no compounding.

Grid (each cell judged on three equal time slices):
  bar size / entry threshold  x  exit style  x  overlay  x  hard stop  x  sizing
Trust a CLUSTER of neighbouring settings that win in all three slices, never
the single best cell.

    python backtest_intraday.py [--synthetic] [--out results_intraday]
"""

import argparse
import itertools
import os
import sys

import pandas as pd

import backtest_replay as br
from backtest_replay import Rules, simulate, stats, fmt
from intraday_strategy import generate_intraday_signals, classify_intraday_signal

MARKETS = [  # name, bar hours, signal kwargs
    ("1h thr0.5 (current)", 1, {}),
    ("1h thr1.0", 1, dict(osc_upper=1.0, osc_lower=-1.0)),
    ("2h thr0.5", 2, {}),
    ("4h thr0.5", 4, {}),
    ("4h thr0.75", 4, dict(osc_upper=0.75, osc_lower=-0.75)),
]
EXITS = [
    ("flip exit (current)", dict()),
    ("min hold 3h", dict(min_hold_h=3)),
    ("trail/stop only, 48h time stop", dict(trail_only=True, max_hold_h=48)),
    ("trail/stop only, 96h time stop", dict(trail_only=True, max_hold_h=96)),
]
OVERLAYS = [
    ("no overlay", dict()),
    ("trend both ways (240h)", dict(trend_hours=240, gate_longs=True, gate_shorts=True)),
    ("max 2 same-dir", dict(max_same_dir=2)),
]
STOPS = [("hard stop 3 ATR (current)", 3.0), ("hard stop 2 ATR", 2.0), ("hard stop 1.5 ATR", 1.5)]
SIZES = [("flat $100", False), ("volatility-scaled", True)]


def resample_h(df, hours):
    if hours == 1:
        return df
    o = df.resample(f"{hours}h").agg(
        {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"})
    return o.dropna(subset=["Close"])


def build_market_i(raw, hours=1, **sig_kwargs):
    raw = {t: resample_h(d, hours) for t, d in raw.items() if d is not None and len(d)}
    idx = pd.DatetimeIndex(sorted(set().union(*[set(d.index) for d in raw.values() if len(d)])))
    mk = {"index": idx, "coins": {}}
    for t, df in raw.items():
        if len(df) < br.WARMUP + 50:
            continue
        sig = generate_intraday_signals(df, allow_short=True, **sig_kwargs)
        s = sig["Signal"].astype(int)
        act = [classify_intraday_signal(int(s.iloc[i]), int(s.iloc[i - 1]) if i else 0)
               for i in range(len(s))]
        d = pd.DataFrame({"close": df["Close"], "high": df["High"], "low": df["Low"],
                          "atr": sig["ATR"], "osc": sig["TwoPole_Osc"], "signal": s,
                          "pyr": 0, "action": act, "vol": df["Volume"]})
        d["pyr_added"] = False
        mk["coins"][t] = d.iloc[br.WARMUP:].reindex(idx)
    return mk


def fetch_real_1h():
    from intraday_data_loader import fetch_candles
    raw = {}
    for t in br.TICKERS:
        try:
            df = fetch_candles(t, interval="1h", lookback_hours=3200).iloc[:-1]
            raw[t] = df
            print(f"{t}: {len(df)} candles {df.index[0]} -> {df.index[-1]}", flush=True)
        except Exception as e:
            print(f"{t}: FAILED {e}")
    return raw


def synthetic_1h(n=3000, seed=2):
    raw = br.synthetic(n=n, seed=seed)
    return {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min",
                                    "Close": "last", "Volume": "sum"}).dropna() for t, d in raw.items()}


def make_rules(name, hours, exit_kw, over_kw, stop, vol):
    kw = dict(exit_kw)
    kw.update(over_kw)
    th = kw.pop("trend_hours", 0)
    if th:
        kw["trend_bars"] = max(1, int(th / hours))
    kw["pp"] = {"hard_stop_atr": stop}
    return Rules(name, max_positions=4, vol_size=vol, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_intraday")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    raw = synthetic_1h() if a.synthetic else fetch_real_1h()
    raw = {t: d for t, d in raw.items() if d is not None and len(d) > br.WARMUP + 100}
    if not raw:
        sys.exit("no data")

    rows = []
    for mname, hours, sk in MARKETS:
        print(f"== building {mname}", flush=True)
        mk = build_market_i(raw, hours=hours, **sk)
        idx = mk["index"]
        lo = idx[min(br.WARMUP, len(idx) - 1)]
        span = (idx[-1] - lo) / 3
        c1, c2 = lo + span, lo + 2 * span
        for (en, ek), (on, ok), (sn, sv), (zn, zv) in itertools.product(EXITS, OVERLAYS, STOPS, SIZES):
            tr = simulate(mk, make_rules(f"{mname}|{en}|{on}|{sn}|{zn}", hours, ek, ok, sv, zv))
            s = stats(tr)
            t1 = stats(tr[tr.close < c1])["net"]
            t2 = stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"]
            t3 = stats(tr[tr.close >= c2])["net"]
            rows.append({"market": mname, "exit": en, "overlay": on, "stop": sn, "sizing": zn, **s,
                         "t1": t1, "t2": t2, "t3": t3, "worst_third": min(t1, t2, t3)})
        print(f"   done {mname}: {len(rows)} rows", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    base = df[(df.market == MARKETS[0][0]) & (df.exit == EXITS[0][0]) & (df.overlay == OVERLAYS[0][0])
              & (df.stop == STOPS[0][0]) & (df.sizing == SIZES[0][0])].iloc[0]

    def table(d, n):
        out = ["| market | exit | overlay | stop | sizing | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
               "|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for _, x in d.head(n).iterrows():
            out.append(f"| {x.market} | {x.exit} | {x.overlay} | {x.stop} | {x.sizing} | {fmt(x.net)} | {int(x.n)} | "
                       f"{x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
        return "\n".join(out)

    L = [f"# Intraday bot replay ({len(df)} variants)\n",
         f"Baseline (current intraday bot, 4 slots): net {fmt(base.net)}, {int(base.n)} trades, win {base.win:.0f}%, "
         f"PF {base.pf:.2f}, thirds {fmt(base.t1)} / {fmt(base.t2)} / {fmt(base.t3)}.\n",
         "$100/position (volatility-scaled rows average about $100), fees 0.043%/side + 0.01% slippage. "
         "Thirds = three equal time slices.\n",
         "## Top 15 by net P&L\n", table(df.sort_values("net", ascending=False), 15),
         "\n## Top 15 by WORST third (most consistent)\n", table(df.sort_values("worst_third", ascending=False), 15)]
    prof = df[(df.t1 > 0) & (df.t2 > 0) & (df.t3 > 0)].sort_values("net", ascending=False)
    L.append(f"\n## Profitable in ALL three slices: {len(prof)} of {len(df)}\n")
    L.append(table(prof, 20) if len(prof) else "None.")
    L.append("\n## Average net by choice (which settings matter, not just the best row)\n")
    for col in ("market", "exit", "overlay", "stop", "sizing"):
        g = df.groupby(col).agg(avg_net=("net", "mean"), best=("net", "max"), avg_trades=("n", "mean"),
                                avg_pf=("pf", "mean"), avg_worst=("worst_third", "mean")
                                ).sort_values("avg_net", ascending=False)
        L.append(f"\n**By {col}**\n\n| {col} | avg net | best | avg trades | avg PF | avg worst third |\n|---|---:|---:|---:|---:|---:|")
        for k, x in g.iterrows():
            L.append(f"| {k} | {fmt(x.avg_net)} | {fmt(x.best)} | {x.avg_trades:.0f} | {x.avg_pf:.2f} | {fmt(x.avg_worst)} |")
    L.append("\n*Caveats: roughly 4 months, mostly one regime, 360 variants tried, so the single best row is "
             "partly luck. Trust patterns (a whole column that works) and rows that win in all three slices.*")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
