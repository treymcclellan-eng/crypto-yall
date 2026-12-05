"""
backtest_daily_guard.py — would a 4h "reversal exit" have helped the DAILY bot?

Replays the daily bot's real signals (indicators + causal HMM + strategy, same
code as hyperliquid_executor.compute_all_signals) over the period covered by
Hyperliquid 1h candles (~130 days), then compares:

  baseline          the daily bot as it runs today (decisions once a day at
                    00:00 UTC: signal-level exits, profit protection, fresh entries)
  + 4h reversal     the same bot, plus daily_guard's exit checked at every 4h
                    bar close: close a daily position when the completed 4h bar(s)
                    read the opposite way (optionally also needing the 10-day trend
                    to agree); after the exit the coin stays blocked in that
                    direction until the daily strategy resets (as the live code does)

Mirrors the live rules: profit_protection.check_exit with the daily ATR, peaks
updated only on daily runs, fresh-entry-only opens, MAX_POSITIONS slots ranked
by confidence. $100 notional per trade, fee 0.043%/side + 0.01% slippage, no
compounding. Treat the result as a small-sample sanity check, not a promise.

    python backtest_daily_guard.py [--synthetic] [--out results_daily_guard]
"""

import argparse
import os

import numpy as np
import pandas as pd

import daily_guard
import profit_protection as pp
import slow_mode
from intraday_strategy import generate_intraday_signals
from signal_utils import classify_signal

TICKERS = ["BTC-USD", "ETH-USD", "SOL-USD", "AVAX-USD", "LINK-USD", "SUI20947-USD",
           "XRP-USD", "ZEC-USD", "NEAR-USD", "HYPE32196-USD", "VVV-USD"]
NOTIONAL, FEE, SLIP = 100.0, 0.00043, 0.0001
MAX_POSITIONS = 4

VARIANTS = [  # name, guard settings (None = baseline)
    ("baseline (daily bot as is)", None),
    ("+4h reversal exit, trend agrees (planned default)", dict(osc_thr=0.75, require_trend=True, confirm_bars=1)),
    ("+4h reversal exit, signal only", dict(osc_thr=0.75, require_trend=False, confirm_bars=1)),
    ("+4h reversal exit, trend agrees, 2 bars", dict(osc_thr=0.75, require_trend=True, confirm_bars=2)),
    ("+4h reversal exit, signal only, 2 bars", dict(osc_thr=0.75, require_trend=False, confirm_bars=2)),
    ("+4h reversal exit, thr 1.0, trend agrees", dict(osc_thr=1.0, require_trend=True, confirm_bars=1)),
]


# ── data ────────────────────────────────────────────────────────────────────

def daily_frames_real(tickers):
    from data_loader import fetch_data
    from indicators import compute_all
    from hmm_engine import causal_hmm_regimes
    from strategy import generate_signals
    from backtester import get_asset_profile
    out = {}
    for t, raw in fetch_data(tickers=tickers).items():
        try:
            if raw is None or raw.empty:
                continue
            df = compute_all(raw)
            regimes, bull, bear = causal_hmm_regimes(df)
            prof = get_asset_profile(t)
            sig = generate_signals(df, regimes, bull_probs=bull, bear_probs=bear, aggressive=True,
                                   bull_leverage=prof["max_bull_leverage"], allow_short=prof["allow_short"],
                                   atr_mult=prof["atr_mult"])
            out[t] = pd.DataFrame({"Signal": sig["Signal"].astype(int), "Regime": regimes,
                                   "ATR": df["ATR"], "Bull": bull, "Bear": bear}).dropna(subset=["ATR"])
            print(f"daily signals {t}: {len(out[t])} days")
        except Exception as e:
            print(f"daily signals failed for {t}: {e}")
    return out


def hourly_real(tickers, hours=3200):
    from intraday_data_loader import fetch_all_intraday
    return {t: d for t, d in fetch_all_intraday(tickers, interval="1h", lookback_hours=hours).items() if len(d) > 500}


def synthetic(n_hours=3000, seed=7):
    from indicators import average_true_range
    rng = np.random.default_rng(seed)
    hourly, daily = {}, {}
    idx = pd.date_range("2026-07-01", periods=n_hours, freq="1h")
    for i, t in enumerate(TICKERS[:5]):
        c = 100 * np.exp(np.cumsum(rng.normal(0.0001 * (i - 2), 0.009, n_hours)))
        h = pd.DataFrame({"Open": c, "High": c * 1.004, "Low": c * 0.996, "Close": c, "Volume": 1.0}, index=idx)
        hourly[t] = h
        d = h.resample("1D").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"})
        atr = average_true_range(d["High"], d["Low"], d["Close"], 14) if True else None
        fast, slow_ = d["Close"].rolling(3).mean(), d["Close"].rolling(10).mean()
        sig = np.where(fast > slow_ * 1.01, 1, np.where(fast < slow_ * 0.99, -1, 0))
        daily[t] = pd.DataFrame({"Signal": sig, "Regime": "Chop", "ATR": atr, "Bull": 0.5, "Bear": 0.5}).dropna()
    return daily, hourly


# ── 4h reads ────────────────────────────────────────────────────────────────

def four_h(df1h, thr, bar_hours=4.0, trend_hours=240.0):
    """Per completed 4h bar: signal, trend_up. Index = bar open time."""
    now = df1h.index[-1] + pd.Timedelta(hours=1)
    bars = slow_mode.resample_closed(df1h, bar_hours, now)
    sig = generate_intraday_signals(bars, allow_short=True, osc_upper=thr, osc_lower=-thr)
    n = max(2, int(round(trend_hours / bar_hours)))
    ma = bars["Close"].rolling(n, min_periods=n // 2).mean()
    trend = pd.Series(np.where(ma.isna(), np.nan, (bars["Close"] > ma).astype(float)), index=bars.index)
    return pd.DataFrame({"Signal": sig["Signal"].astype(int), "Trend": trend}, index=bars.index)


# ── simulation ──────────────────────────────────────────────────────────────

def simulate(daily, hourly, guard):
    cfg_pp = pp.settings()
    reads = {}
    if guard:
        reads = {t: four_h(hourly[t], guard["osc_thr"]) for t in hourly}
    coins = [t for t in hourly if t in daily]
    start = max(h.index[0] for h in hourly.values()) + pd.Timedelta(days=12)   # warm-up for the 4h indicators
    end = min(h.index[-1] for h in hourly.values())
    times = pd.date_range(start.ceil("1D"), end, freq="4h")
    pos, peaks, blocked, trades = {}, {}, {}, []

    def close(t, T, p, reason):
        ps = pos.pop(t)
        px = p * (1 - SLIP * ps["side"])
        ret = ps["side"] * (px / ps["entry"] - 1) - 2 * FEE
        trades.append({"coin": t, "side": "long" if ps["side"] == 1 else "short", "open": ps["t_open"], "close": T,
                       "entry": ps["entry"], "exit": px, "pnl": NOTIONAL * ret, "reason": reason,
                       "hours": (T - ps["t_open"]).total_seconds() / 3600})
        peaks.pop(t, None)

    for T in times:
        price = {t: float(hourly[t]["Close"].get(T - pd.Timedelta(hours=1), np.nan)) for t in coins}
        if T.hour == 0:                                            # the daily bot's run
            D = (T - pd.Timedelta(days=1)).normalize()
            cands = []
            for t in coins:
                dd = daily[t]
                if D not in dd.index or np.isnan(price[t]):
                    continue
                i = dd.index.get_loc(D)
                if i < 1:
                    continue
                last, prev = int(dd["Signal"].iloc[i]), int(dd["Signal"].iloc[i - 1])
                regime = dd["Regime"].iloc[i]
                action = classify_signal(last, prev, regime)
                atr, p = float(dd["ATR"].iloc[i]), price[t]
                if blocked.get(t) is not None and last != blocked[t]:
                    blocked.pop(t)                                   # strategy reset
                if t in pos:
                    ps = pos[t]
                    pk = peaks.get(t, ps["entry"])
                    peaks[t] = max(pk, p) if ps["side"] == 1 else min(pk, p)
                    if last != ps["side"]:
                        close(t, T, p, "daily signal exit")
                    elif pp.enabled():
                        why = pp.check_exit(t, {"size": ps["side"], "entry_px": ps["entry"]},
                                            {"atr": atr, "price": p}, {"peak": peaks[t]}, None, cfg_pp)
                        if why:
                            blocked[t] = ps["side"]
                            close(t, T, p, "protection: " + why.split(":")[0])
                    continue
                if action == "buy" and blocked.get(t) != 1:
                    cands.append((float(dd["Bull"].iloc[i]), t, 1, p))
                elif action == "enter_short" and blocked.get(t) != -1:
                    cands.append((float(dd["Bear"].iloc[i]), t, -1, p))
            cands.sort(reverse=True)
            for _, t, side, p in cands[:max(0, MAX_POSITIONS - len(pos))]:
                pos[t] = {"side": side, "entry": p * (1 + SLIP * side), "t_open": T}
                peaks[t] = pos[t]["entry"]
        if guard:                                                  # the 4h guard check
            B = T - pd.Timedelta(hours=4)                          # the bar that just closed
            for t in list(pos):
                r = reads[t]
                if B not in r.index or np.isnan(price[t]):
                    continue
                j = r.index.get_loc(B)
                n = guard["confirm_bars"]
                if j - n + 1 < 0:
                    continue
                tr = r["Trend"].iloc[j]
                view = {"signals": [int(x) for x in r["Signal"].iloc[j - n + 1:j + 1]],
                        "trend_up": None if np.isnan(tr) else bool(tr), "bar_ts": str(B)}
                if daily_guard.is_reversal(pos[t]["side"], view, {**guard, "confirm_bars": n}):
                    blocked[t] = pos[t]["side"]
                    close(t, T, price[t], "4h reversal exit")
    for t in list(pos):                                           # mark open positions to the last price
        p = float(hourly[t]["Close"].iloc[-1])
        close(t, hourly[t].index[-1], p, "still open (marked)")
    return pd.DataFrame(trades)


def summarize(tr):
    if tr.empty:
        return dict(n=0, total=0.0, win=0.0, pf=float("nan"), avg=0.0, worst=0.0)
    g, l = tr.loc[tr.pnl > 0, "pnl"].sum(), -tr.loc[tr.pnl < 0, "pnl"].sum()
    return dict(n=len(tr), total=tr.pnl.sum(), win=(tr.pnl > 0).mean(), pf=(g / l if l > 0 else float("inf")),
                avg=tr.pnl.mean(), worst=tr.pnl.min())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_daily_guard")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.synthetic:
        daily, hourly = synthetic()
    else:
        hourly = hourly_real(TICKERS)
        daily = daily_frames_real(list(hourly))
    span = (min(h.index[0] for h in hourly.values()), max(h.index[-1] for h in hourly.values()))
    results, rows = {}, []
    for name, g in VARIANTS:
        guard = None if g is None else {"bar_hours": 4.0, "trend_hours": 240.0, **g}
        tr = simulate(daily, hourly, guard)
        results[name] = tr
        tr.assign(variant=name).to_csv(os.path.join(a.out, "trades_%d.csv" % len(rows)), index=False)
        mid = tr.close.median() if len(tr) else None
        h1, h2 = (tr[tr.close <= mid], tr[tr.close > mid]) if len(tr) else (tr, tr)
        s = summarize(tr)
        rows.append((name, s, summarize(h1)["total"], summarize(h2)["total"]))
    base = results[VARIANTS[0][0]]
    L = ["# Daily bot: does a 4h reversal exit help?", "",
         f"Data: Hyperliquid 1h candles {span[0]:%Y-%m-%d} to {span[1]:%Y-%m-%d} "
         f"(~{(span[1] - span[0]).days} days), {len(hourly)} coins. $100 per trade, fees+slippage included.",
         "Small sample: the daily bot trades rarely, so one or two trades can swing every number here.", "",
         "| variant | trades | total $ | win % | profit factor | avg $/trade | worst $ | 1st half $ | 2nd half $ |",
         "|---|---|---|---|---|---|---|---|---|"]
    for name, s, h1, h2 in rows:
        L.append(f"| {name} | {s['n']} | {s['total']:+.2f} | {s['win']:.0%} | {s['pf']:.2f} | {s['avg']:+.2f} | "
                 f"{s['worst']:+.2f} | {h1:+.2f} | {h2:+.2f} |")
    L += ["", "## Baseline daily-bot trades (what actually happened in the replay)", "",
          "| coin | side | opened | closed | hours | P&L $ | exit |", "|---|---|---|---|---|---|---|"]
    for r in base.itertuples():
        L.append(f"| {r.coin} | {r.side} | {r.open:%m-%d %H:%M} | {r.close:%m-%d %H:%M} | {r.hours:.0f} | {r.pnl:+.2f} | {r.reason} |")
    guard_name = VARIANTS[1][0]
    gt = results[guard_name]
    L += ["", f"## Where the guard fired ({guard_name})", "",
          "| coin | side | opened | closed | hours | P&L $ |", "|---|---|---|---|---|---|"]
    for r in gt[gt.reason == "4h reversal exit"].itertuples():
        L.append(f"| {r.coin} | {r.side} | {r.open:%m-%d %H:%M} | {r.close:%m-%d %H:%M} | {r.hours:.0f} | {r.pnl:+.2f} |")
    open(os.path.join(a.out, "report.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
