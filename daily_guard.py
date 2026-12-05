"""
daily_guard.py — optional "slow reversal exit" for the DAILY bot (OFF by default).

The daily bot only looks at the market once a day, and its protective stop is
wide (3 ATR of a daily bar). This overlay lets the 4-hour oscillator close a
daily position early when the shorter timeframe has clearly turned against it,
without ever holding opposing positions (Hyperliquid nets each coin into one
position, so a second bot taking the other side would just cancel it out).

A daily LONG is closed when the latest completed 4h bar(s) read SHORT
(oscillator beyond -thr) and, if the trend filter is on, price is below its
trend average. A daily SHORT is closed on the mirror image. After such an
exit the coin is blocked in that direction until the daily strategy resets,
exactly like a profit-protection exit. The daily run also skips a NEW entry the 4h
bars already contradict (it would only be closed minutes later, paying fees twice).

Enable with the GitHub repo Variable  DAILY_SLOW_EXIT = on
Revert with DAILY_SLOW_EXIT = off (or delete the variable).

Optional Variables (defaults shown):
    DAILY_EXIT_BAR_HOURS 4      DAILY_EXIT_OSC_THR 0.75    DAILY_EXIT_TREND_HOURS 240
    DAILY_EXIT_TREND 1 (1 = also require the trend filter to agree, 0 = signal only)
    DAILY_EXIT_CONFIRM_BARS 1 (consecutive opposite 4h bars required)

The overlay is evaluated on every daily run and, if the "Daily Guard" workflow
is scheduled (cron-job.org, a few minutes after each 4h bar closes), on each of
those runs too: the guard run ONLY checks this exit, it never opens trades.
"""

import os

import pandas as pd

import slow_mode
from intraday_strategy import generate_intraday_signals


def enabled() -> bool:
    return os.environ.get("DAILY_SLOW_EXIT", "off").strip().lower() == "on"


def settings() -> dict:
    return {
        "bar_hours": slow_mode._f("DAILY_EXIT_BAR_HOURS", 4.0),
        "osc_thr": slow_mode._f("DAILY_EXIT_OSC_THR", 0.75),
        "trend_hours": slow_mode._f("DAILY_EXIT_TREND_HOURS", 240.0),
        "require_trend": slow_mode._f("DAILY_EXIT_TREND", 1.0) >= 0.5,
        "confirm_bars": max(1, int(slow_mode._f("DAILY_EXIT_CONFIRM_BARS", 1))),
    }


def reversal_view(df1h: pd.DataFrame, cfg: dict, now: pd.Timestamp | None = None) -> dict | None:
    """Latest completed-4h-bar read for one coin from its 1h candles:
    {"signals": [last N Signal values, oldest first], "trend_up": bool|None, "bar_ts": str}."""
    if df1h is None or df1h.empty:
        return None
    bars = slow_mode.resample_closed(df1h, cfg["bar_hours"], now)
    if len(bars) < 50:
        return None
    sig = generate_intraday_signals(bars, allow_short=True,
                                    osc_upper=cfg["osc_thr"], osc_lower=-cfg["osc_thr"])
    n = cfg["confirm_bars"]
    return {
        "signals": [int(x) for x in sig["Signal"].iloc[-n:]],
        "trend_up": slow_mode.trend_up(bars, cfg["trend_hours"], cfg["bar_hours"]),
        "bar_ts": str(bars.index[-1]),
    }


def is_reversal(side: int, view: dict | None, cfg: dict) -> bool:
    """side: +1 long / -1 short held. True when the 4h read is clearly opposite."""
    if not view or len(view["signals"]) < cfg["confirm_bars"]:
        return False
    if any(s != -side for s in view["signals"]):
        return False
    if cfg["require_trend"]:
        t = view["trend_up"]
        if t is None:
            return False                      # unknown trend: do not act
        if side == 1 and t:                   # long held: need price below its average
            return False
        if side == -1 and not t:
            return False
    return True


def find_reversal_exits(positions: dict, coin_to_ticker: dict, data1h: dict,
                        cfg: dict | None = None, now: pd.Timestamp | None = None) -> dict:
    """{coin: reason} for managed positions the 4h timeframe has turned against."""
    cfg = cfg or settings()
    out = {}
    for coin, pos in positions.items():
        size = float(pos.get("size", 0))
        if size == 0:
            continue
        ticker = coin_to_ticker.get(coin)
        view = reversal_view(data1h.get(ticker), cfg, now) if ticker else None
        side = 1 if size > 0 else -1
        if is_reversal(side, view, cfg):
            out[coin] = (f"4h reversal exit: {cfg['confirm_bars']} closed {cfg['bar_hours']:g}h "
                         f"bar(s) read {'short' if side == 1 else 'long'} "
                         f"(thr {cfg['osc_thr']:g}"
                         f"{', trend agrees' if cfg['require_trend'] else ''})")
    return out


def find_entry_vetoes(candidates: dict, coin_to_ticker: dict, data1h: dict,
                      cfg: dict | None = None, now: pd.Timestamp | None = None) -> dict:
    """{coin: reason} for planned entries ({coin: +1 long / -1 short}) that the 4h
    timeframe already contradicts. Opening them would just be closed minutes later
    by the reversal exit (paying fees twice), so the daily run skips them."""
    pseudo = {c: {"size": float(side)} for c, side in candidates.items() if side}
    out = find_reversal_exits(pseudo, coin_to_ticker, data1h, cfg, now)
    return {c: r.replace("reversal exit", "entry skipped (4h already against it)") for c, r in out.items()}
