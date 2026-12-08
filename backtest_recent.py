"""
backtest_recent.py — "what should the bots have done lately?"  (no orders, no secrets)

Replays the three bots with their LIVE settings over the last N days and lists:
  * the trades each bot should have OPENED in that window (and any still open)
  * every fresh entry signal in the window and why it was or wasn't taken
    (taken / trend gate / slot or already-held / blocked)
so the live trade count can be compared with what the rules say it should be.

  aggressive  slow mode: 4h bars, thr 0.75, 240h both-way trend gate, 96h time stop,
              trailing/stop exits only, VVV excluded, 4 slots
  intraday    slow mode: 4h bars, thr 0.75, 240h both-way trend gate, flip exit kept,
              3 ATR stop, 2 slots
  daily       real daily signals + the 4h reversal exit/entry filter (daily_guard defaults)

    python backtest_recent.py [--synthetic] [--days 7] [--out results_recent]
"""

import argparse
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
from backtest_replay import Rules, build_market, simulate

THR, DAYS_DEFAULT = 0.75, 7


def signal_table(mk, rules, tr, since, factor_hours):
    """Fresh entry signals since `since` and what became of them."""
    opened = {(r.coin, r.open) for r in tr.itertuples()}
    opened |= {(p["coin"], p["open"]) for p in tr.attrs.get("open_positions", [])}
    rows = []
    for t, d in mk["coins"].items():
        trend = None
        if rules.trend_bars:
            ma = d["close"].rolling(rules.trend_bars, min_periods=rules.trend_bars // 2).mean()
            trend = (d["close"] > ma).astype(float).where(ma.notna())
        for ts, r in d.iterrows():
            if ts < since or r.action not in ("buy", "enter_short"):
                continue
            side = 1 if r.action == "buy" else -1
            up = None if trend is None else trend.get(ts)
            if (br.SHORT[t], ts) in opened:
                out = "TAKEN"
            elif up is not None and not pd.isna(up) and ((side == 1 and up < 0.5) or (side == -1 and up > 0.5)):
                out = "blocked: trend gate"
            elif br.SHORT[t] in rules.exclude:
                out = "blocked: coin excluded"
            else:
                out = "not opened: slots full / already held / blocked after a stop"
            rows.append((ts, br.SHORT[t], "long" if side == 1 else "short", out))
    return sorted(rows)


def section(name, tr, sigs, since, shift=pd.Timedelta(hours=4), note=""):
    new = tr[tr.open >= since]
    L = [f"## {name}", note,
         f"**Trades the rules say should have opened since {since:%Y-%m-%d %H:%M} UTC: {len(new) + len([p for p in tr.attrs.get('open_positions', []) if p['open'] >= since])}**\n"]
    if len(new):
        L += ["| coin | side | opened (UTC) | closed (UTC) | P&L $ at $100 | exit |", "|---|---|---|---|---:|---|"]
        for r in new.itertuples():
            L.append(f"| {r.coin} | {r.side} | {r.open + shift:%m-%d %H:%M} | {r.close + shift:%m-%d %H:%M} | {r.pnl:+.2f} | {r.reason} |")
    for p in tr.attrs.get("open_positions", []):
        if p["open"] >= since:
            L.append(f"| {p['coin']} | {p['side']} | {p['open'] + shift:%m-%d %H:%M} | still open | | |")
    L += ["", f"Fresh entry signals in the window: {len(sigs)}"]
    if sigs:
        L += ["", "| bar (UTC) | coin | side | outcome |", "|---|---|---|---|"]
        L += [f"| {ts + shift:%m-%d %H:%M} | {c} | {s} | {o} |" for ts, c, s, o in sigs]
    L.append("")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--days", type=int, default=DAYS_DEFAULT)
    ap.add_argument("--out", default="results_recent")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    last = max(d.index[-1] for d in raw30.values())
    since = (last - pd.Timedelta(days=a.days)).floor("h")
    L = [f"# What the live rules say the bots should have done in the last {a.days} days\n",
         f"Data ends {last:%Y-%m-%d %H:%M} UTC; window starts {since:%Y-%m-%d %H:%M} UTC. $100 per trade, fees+slippage "
         "included. Times are when each 4h bar CLOSED (UTC); the live bots act on the first run after that. Position slots and ownership by other bots are simplified, so a taken/"
         "not-taken label is a guide, not a certainty.\n"]

    # aggressive
    mk = build_market(raw30, factor=8, osc_upper=THR, osc_lower=-THR)
    rules = Rules("aggr", trail_only=True, max_hold_h=96, trend_bars=int(240 * 2 / 8), gate_longs=True,
                  gate_shorts=True, exclude=("VVV",), max_positions=4)
    tr = simulate(mk, rules)
    L += section("Aggressive bot (slow mode)", tr, signal_table(mk, rules, tr, since, 4), since)

    # intraday (1h candles built from the 30m data)
    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw30.items()}
    mk2 = bi.build_market_i(raw1h, hours=4, osc_upper=THR, osc_lower=-THR)
    rules2 = Rules("intr", max_positions=2, trend_bars=int(240 / 4), gate_longs=True, gate_shorts=True,
                   pp={"hard_stop_atr": 3.0})
    tr2 = simulate(mk2, rules2)
    L += section("Intraday bot (slow mode)", tr2, signal_table(mk2, rules2, tr2, since, 4), since)

    # daily bot (+ 4h guard)
    try:
        import backtest_daily_guard as dg
        if a.synthetic:
            daily, hourly = dg.synthetic()
        else:
            hourly = dg.hourly_real(dg.TICKERS)
            daily = dg.daily_frames_real(list(hourly))
        g = {"bar_hours": 4.0, "trend_hours": 240.0, "osc_thr": 0.75, "require_trend": True, "confirm_bars": 1}
        trd = dg.simulate(daily, hourly, g)
        new = trd[trd.open >= since]
        L += ["## Daily bot (with the 4h reversal exit)", "",
              f"**Trades the rules say should have opened since {since:%Y-%m-%d %H:%M} UTC: {len(new)}**", ""]
        if len(new):
            L += ["| coin | side | opened (UTC) | closed (UTC) | P&L $ at $100 | exit |", "|---|---|---|---|---:|---|"]
            for r in new.itertuples():
                L.append(f"| {r.coin} | {r.side} | {r.open:%m-%d %H:%M} | {r.close:%m-%d %H:%M} | {r.pnl:+.2f} | {r.reason} |")
        L.append("\nNote: the daily replay ignores coins held by the other bots, so it can show trades the live "
                 "daily bot would have skipped.\n")
    except Exception as e:
        L += ["## Daily bot", f"Replay failed: {e}", ""]

    rep = "\n".join(L)
    open(os.path.join(a.out, "report.md"), "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
