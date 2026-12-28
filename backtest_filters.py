"""
backtest_filters.py — would an extra entry filter have improved the entries?

Each filter is tested alone against the live setup (baseline), on both bots:
  aggressive: 2h bars, thr 1.0, protection x2, 144h time stop, pullback, extra coins, VVV excluded, 4 slots
  intraday:   4h bars, thr 0.75, oscillator 0.3 / SMA 6, flip exit, pullback, 3 slots
A filter only decides whether an entry the strategy already wants is allowed; exits are unchanged. All filters use
only data available at the entry bar.
  BTC regime   long only if BTC is above its moving average (short only if below): 240h and 72h averages
  volatility   skip when ATR% is above its 90th / 80th percentile of the last 14 days
  ADX          skip when ADX(14) is above 30 / 25 (strong trend; reversals fail there)
  volume       require the bar's volume >= 1.0x / 1.5x its 20-bar average
  extension    require price stretched from its 50-bar average: long needs it >= 1 / 2 ATR below, short above

    python backtest_filters.py [--synthetic] [--out results_filters]
"""

import argparse
import dataclasses
import os
import sys

import numpy as np
import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
import backtest_newcoins as nc
from backtest_replay import build_market, simulate, stats, fmt
from backtest_aggfast import EXTRA, thirds


def adx(d, n=14):
    up, dn = d["high"].diff(), -d["low"].diff()
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
    prev = d["close"].shift()
    tr = pd.concat([d["high"] - d["low"], (d["high"] - prev).abs(), (d["low"] - prev).abs()], axis=1).max(axis=1)
    a = 1 / n
    atr = tr.ewm(alpha=a, adjust=False).mean()
    pdi = 100 * pd.Series(pdm, index=d.index).ewm(alpha=a, adjust=False).mean() / atr
    ndi = 100 * pd.Series(ndm, index=d.index).ewm(alpha=a, adjust=False).mean() / atr
    dx = 100 * (pdi - ndi).abs() / (pdi + ndi).replace(0, np.nan)
    return dx.ewm(alpha=a, adjust=False).mean()


def make_filter(mk, kind, param, bar_h):
    """Return (coin, side, ti) -> bool built from the market frames. NaN inputs allow the entry."""
    coins, idx = mk["coins"], mk["index"]
    ok = {}                                   # coin -> (ok_long array, ok_short array)
    btc = coins.get("BTC-USD")
    if kind == "btc":
        n = int(param / bar_h)
        up = (btc["close"] > btc["close"].rolling(n, min_periods=n // 2).mean()).astype(float)
        up = up.where(btc["close"].rolling(n, min_periods=n // 2).mean().notna())
    for t, d in coins.items():
        if kind == "btc":
            u = up.reindex(idx)
            lo, sh = (u != 0.0), (u != 1.0)            # NaN passes both
        elif kind == "vol":
            w = int(336 / bar_h)
            pct = d["atr"] / d["close"]
            thr = pct.rolling(w, min_periods=w // 2).quantile(param)
            lo = sh = ~(pct > thr)
        elif kind == "adx":
            a = adx(d)
            lo = sh = ~(a > param)
        elif kind == "volume":
            ratio = d["vol"] / d["vol"].rolling(20, min_periods=10).mean()
            lo = sh = ~(ratio < param)
        elif kind == "ext":
            ma = d["close"].rolling(50, min_periods=25).mean()
            z = (d["close"] - ma) / d["atr"].replace(0, np.nan)
            lo, sh = ~(z > -param), ~(z < param)       # long needs z <= -param, short needs z >= param
        else:
            raise ValueError(kind)
        ok[t] = (lo.fillna(True).to_numpy(), sh.fillna(True).to_numpy())

    def f(t, side, ti):
        arr = ok.get(t)
        return True if arr is None else bool(arr[0][ti] if side == 1 else arr[1][ti])
    return f


FILTERS = [("baseline (live)", None, None),
           ("BTC regime, 240h avg", "btc", 240), ("BTC regime, 72h avg", "btc", 72),
           ("volatility cap, 90th pct", "vol", 0.9), ("volatility cap, 80th pct", "vol", 0.8),
           ("ADX max 30", "adx", 30), ("ADX max 25", "adx", 25),
           ("volume >= 1.0x avg", "volume", 1.0), ("volume >= 1.5x avg", "volume", 1.5),
           ("extension >= 1 ATR", "ext", 1.0), ("extension >= 2 ATR", "ext", 2.0)]


def run_bot(title, mk, rules, bar_h, L, outcsv):
    rows = []
    for name, kind, param in FILTERS:
        r = rules if kind is None else dataclasses.replace(rules, entry_filter=make_filter(mk, kind, param, bar_h))
        tr = simulate(mk, r)
        s, t = stats(tr), thirds(tr, mk)
        op = float(tr.attrs.get("open_pnl", 0.0))
        rows.append({"filter": name, **s, "open": op, "total": s["net"] + op, "t1": t[0], "t2": t[1], "t3": t[2]})
    df = pd.DataFrame(rows)
    df.to_csv(outcsv, index=False)
    base = df.iloc[0]
    L += [f"## {title}\n", "| filter | closed net | open at end | total | vs baseline | trades | avg $/trade | win% | PF | max DD | 1/3 | 2/3 | 3/3 | slices better than baseline |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for i, x in df.iterrows():
        better = sum(1 for k in ("t1", "t2", "t3") if x[k] > base[k]) if i else "-"
        L.append(f"| {x['filter']} | {fmt(x.net)} | {fmt(x.open)} | {fmt(x.total)} | {fmt(x.total - base.total) if i else '-'} | "
                 f"{int(x.n)} | {x.avg:+.2f} | {x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} | {better} |")
    L.append("")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_filters")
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
    L = ["# Entry filters\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; each filter alone vs the live setup. A filter only vetoes entries "
         "the strategy already wanted; exits are unchanged. 'total' = closed + unrealized P&L of positions still open. "
         "'slices better' counts how many of the three equal time slices beat the baseline. ~100 days of one market regime: "
         "a filter that helps in all three slices and keeps most trades is evidence; one that wins by skipping most trades "
         "or in a single slice is not.\n"]
    mk = build_market(raw, factor=4, osc_upper=1.0, osc_lower=-1.0)
    run_bot("Aggressive bot (2h bars, thr 1.0, protection x2, 144h time stop)", mk,
            dataclasses.replace(nc.agg_rules(2, 2.0), max_hold_h=144.0), 2, L, f"{a.out}/aggressive.csv")
    print("aggressive done", flush=True)
    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw.items()}
    mki = bi.build_market_i(raw1h, hours=4, osc_upper=0.75, osc_lower=-0.75, bw_cutoff=0.3, sma_period=6)
    ri = br.Rules("i", max_positions=3, pp={"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0},
                  trend_bars=60, gate_longs=True, gate_shorts=True, pb_atr=1.5, pb_bars=6)
    run_bot("Intraday bot (4h bars, thr 0.75, oscillator 0.3 / SMA 6)", mki, ri, 4, L, f"{a.out}/intraday.csv")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
