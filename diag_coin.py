"""
diag_coin.py — why did (or didn't) the slow-mode bots enter a coin on a given bar?

Prints, for the last ~8 days of closed bars, what the intraday bot sees for one coin: close, oscillator,
signal, the 240h average, whether the trend gate allows the direction, and the resulting decision.
Two views: the intraday bot as live (4h bars, thr 0.75) and the planned aggressive setup (2h bars, thr 1.0).
Read-only: no orders, no secrets.

    python diag_coin.py --coin TAO [--synthetic] [--out results_diag]
"""

import argparse
import os
import sys

import numpy as np
import pandas as pd

import slow_mode
from intraday_strategy import generate_intraday_signals, classify_intraday_signal
from intraday_data_loader import fetch_candles, HL_SYMBOL_MAP

DEFAULT_SETUPS = "4,0.75,0.1,20;2,1.0,0.1,20"      # bar hours, threshold, filter cutoff, SMA length (;-separated)


def parse_setups(text: str) -> list:
    out = []
    for part in (text or DEFAULT_SETUPS).split(";"):
        part = part.strip()
        if part:
            bh, thr, cut, sma = [x.strip() for x in part.split(",")]
            out.append((float(bh), float(thr), float(cut), int(sma)))
    return out


def get_30m(coin: str, synthetic: bool) -> pd.DataFrame:
    ticker = f"{coin}-USD"
    HL_SYMBOL_MAP.setdefault(ticker, coin)
    if synthetic:
        rng = np.random.default_rng(1)
        idx = pd.date_range(end=pd.Timestamp.now('UTC').tz_localize(None).floor("30min"), periods=2800, freq="30min")
        c = 100 * np.exp(np.cumsum(rng.normal(0, 0.004, len(idx))))
        return pd.DataFrame({"Open": c, "High": c * 1.002, "Low": c * 0.998, "Close": c, "Volume": 1.0}, index=idx)
    return fetch_candles(ticker, interval="30m", lookback_hours=1400)


def view(df30, bar_h, thr, trend_h, cutoff=0.1, sma=20, rows=60):
    bars = slow_mode.resample_closed(df30, bar_h)
    sig = generate_intraday_signals(bars, allow_short=True, osc_upper=thr, osc_lower=-thr,
                                    bw_cutoff=cutoff, sma_period=sma)
    n = max(2, int(round(trend_h / bar_h)))
    ma = bars["Close"].rolling(n, min_periods=n // 2).mean()
    out = []
    s = sig["Signal"].astype(int)
    for i in range(max(1, len(bars) - rows), len(bars)):
        sg, pv = int(s.iloc[i]), int(s.iloc[i - 1])
        act = classify_intraday_signal(sg, pv)
        close = float(bars["Close"].iloc[i])
        avg = float(ma.iloc[i]) if np.isfinite(ma.iloc[i]) else float("nan")
        up = close > avg if np.isfinite(avg) else None
        if act == "enter_short":
            note = "ENTRY SHORT" if up is False else "short signal BLOCKED: price above its 240h average"
        elif act == "buy":
            note = "ENTRY LONG" if up else "long signal BLOCKED: price below its 240h average"
        elif act in ("hold_short", "hold_long"):
            note = "signal on, but not fresh (entry only on the bar it fires)"
        else:
            note = ""
        end = bars.index[i] + pd.Timedelta(hours=bar_h)
        out.append({"bar closed (Central)": end.tz_localize("UTC").tz_convert("America/Chicago").strftime("%a %m-%d %H:%M"),
                    "close": close, "osc": float(sig["TwoPole_Osc"].iloc[i]), "signal": sg, "avg240": avg,
                    "vs avg %": (close / avg - 1) * 100 if np.isfinite(avg) else float("nan"), "action": act, "note": note})
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coin", default="TAO")
    ap.add_argument("--setups", default=DEFAULT_SETUPS,
                    help="';'-separated 'bar_hours,threshold,cutoff,sma' (default: live intraday and planned aggressive)")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_diag")
    a = ap.parse_args()
    coin = a.coin.strip().upper()
    os.makedirs(a.out, exist_ok=True)
    df30 = get_30m(coin, a.synthetic)
    if df30 is None or df30.empty:
        sys.exit(f"no candles for {coin}")
    L = [f"# {coin}: what the slow-mode bots saw, bar by bar\n",
         "Times are US Central. 'osc' is the oscillator. The strategy is reversal-style: a SHORT fires when osc crosses DOWN through +thr "
         "(after being overbought), a LONG when osc crosses UP through -thr (after being oversold). "
         "'vs avg %' is the close relative to the 240h average (shorts need it negative, longs positive). "
         "A trade is only placed on the bar the signal first fires, on the first bot run after that bar closes.\n"]
    for bh, thr, cut, sma in parse_setups(a.setups):
        name = f"{int(bh) if bh == int(bh) else bh}h bars, threshold {thr:g}, filter cutoff {cut:g}, SMA {sma}, 240h gate"
        d = view(df30, bh, thr, 240.0, cutoff=cut, sma=sma)
        d.to_csv(f"{a.out}/{coin}_{bh:g}h_{cut:g}_{sma}.csv", index=False)
        ev = d[d.action.isin(["enter_short", "buy", "sell_exit", "cover_short"])]
        L += [f"## {name}\n", "Entries and exits in this window:\n", "| bar closed | close | action | note |", "|---|---:|---|---|"]
        for _, x in ev.iterrows():
            L.append(f"| {x['bar closed (Central)']} | {x.close:.2f} | {x.action} | {x.note} |")
        L += ["", "<details><summary>Every bar</summary>\n",
              "| bar closed | close | osc | signal | 240h avg | vs avg % | action | note |",
              "|---|---:|---:|---:|---:|---:|---|---|"]
        for _, x in d.iterrows():
            L.append(f"| {x['bar closed (Central)']} | {x.close:.2f} | {x.osc:+.2f} | {x.signal:+d} | {x.avg240:.2f} | "
                     f"{x['vs avg %']:+.1f} | {x.action} | {x.note} |")
        L += ["", "</details>", ""]
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
