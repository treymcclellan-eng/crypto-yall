"""
slow_mode.py — optional "slow" mode for the aggressive bot (OFF by default).

Backtests (backtest_replay.py / backtest_round2.py) showed the 30-minute
oscillator churns: most losses came from short trades and oscillator-flip
exits. Slow mode keeps the same strategy but:

  * computes signals on completed 2-hour bars (resampled from 30-min candles)
  * a new entry can only fire once per newly closed bar
  * longs only when price is above its ~5-day average, shorts only when below
  * ignores oscillator-flip exits; positions leave via the profit-protection
    rules (break-even / trailing / hard stop) or a time stop (default 72h)

Enable with the GitHub repo Variable  AGGRESSIVE_MODE = slow
Revert with AGGRESSIVE_MODE = classic (or delete the variable).

Pullback entry (both slow-mode bots, OFF by default): PULLBACK_ENTRY = on, with optional
PULLBACK_ATR 1.5 and PULLBACK_HOURS 24. See pullback_side().

Optional Variables (defaults shown):
    SLOW_BAR_HOURS 2        SLOW_OSC_THR 0.25      SLOW_MAX_HOLD_H 72
    SLOW_TREND_HOURS 120    SLOW_MAX_SAME_DIR 0 (0 = no cap)
"""

import datetime as dt
import math
import os

import pandas as pd


def _f(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or str(raw).strip() == "":
        return default
    try:
        return float(str(raw).strip())
    except ValueError:
        print(f"WARNING: {name}={raw!r} is not a number; using default {default}")
        return default


def enabled() -> bool:
    return os.environ.get("AGGRESSIVE_MODE", "classic").strip().lower() == "slow"


def settings() -> dict:
    return {
        "bar_hours": _f("SLOW_BAR_HOURS", 2.0),
        "osc_thr": _f("SLOW_OSC_THR", 0.25),
        "max_hold_h": _f("SLOW_MAX_HOLD_H", 72.0),
        "trend_hours": _f("SLOW_TREND_HOURS", 120.0),
        "max_same_dir": int(_f("SLOW_MAX_SAME_DIR", 0)),
    }


def intraday_enabled() -> bool:
    """Intraday bot slow mode: repo Variable INTRADAY_MODE = slow (default classic)."""
    return os.environ.get("INTRADAY_MODE", "classic").strip().lower() == "slow"


def intraday_settings() -> dict:
    """Defaults are the settings the intraday replay (backtest_intraday.py) favoured:
    4h bars, 0.75 entry threshold, both-way trend gate on a 10-day average.
    The oscillator-flip exit stays ON (the replay showed exit style barely matters)."""
    return {
        "bar_hours": _f("INTRADAY_SLOW_BAR_HOURS", 4.0),
        "osc_thr": _f("INTRADAY_SLOW_OSC_THR", 0.75),
        "trend_hours": _f("INTRADAY_SLOW_TREND_HOURS", 240.0),
        "max_same_dir": int(_f("INTRADAY_SLOW_MAX_SAME_DIR", 0)),
        # oscillator speed (replay: backtest_fastosc.py). Defaults 0.1 / 20 = unchanged behaviour.
        "osc_cutoff": _f("INTRADAY_OSC_CUTOFF", 0.1),
        "osc_sma": int(_f("INTRADAY_OSC_SMA", 20)),
    }


def pullback_enabled() -> bool:
    """Pullback entry (both slow-mode bots): repo Variable PULLBACK_ENTRY = on (default off)."""
    return os.environ.get("PULLBACK_ENTRY", "off").strip().lower() == "on"


def pullback_settings(bar_hours: float = 4.0) -> dict:
    """Defaults are what backtest_pullback.py favoured: a signal that started at most 24 hours ago and price
    pulled back at least 1.5 ATR from its best point since. The window is set in hours (PULLBACK_HOURS) so it
    means the same on any bar size; "bars" is that window in bars of the bot's slow mode."""
    hours = _f("PULLBACK_HOURS", 24.0)
    return {"atr": _f("PULLBACK_ATR", 1.5), "hours": hours, "bars": max(1, int(round(hours / bar_hours)))}


def pullback_side(bars: pd.DataFrame, sig: pd.DataFrame, cfg: dict) -> int:
    """+1 / -1 if the running signal on the last closed bar qualifies for a pullback entry, else 0.

    Same rules as the replay (backtest_replay.py, Rules.pb_atr): the signal started 1..cfg["bars"] bars ago;
    since it started price pulled back at least cfg["atr"] ATRs from its best point (highest high for
    a long, lowest low for a short); the move has not failed (price no more than 0.5 ATR beyond the
    signal's start price against us); and the last bar closed back in our direction.
    `bars` holds High/Low/Close of the closed bars, `sig` the Signal and ATR columns on the same index.
    """
    try:
        sv = sig["Signal"].astype(int).to_numpy()
        n = len(sv)
        if n < 3:
            return 0
        side = int(sv[-1])
        if side == 0:
            return 0
        i = n - 1
        while i > 0 and sv[i - 1] == side:
            i -= 1
        if i == 0:
            return 0                       # signal began before our data: start unknown
        since = n - 1 - i
        if not (1 <= since <= int(cfg["bars"])):
            return 0
        close = bars["Close"].to_numpy(dtype=float)
        atr = float(sig["ATR"].iloc[-1])
        if not (math.isfinite(atr) and atr > 0):
            return 0
        start_px = close[i]
        if side == 1:
            ext = max(start_px, float(bars["High"].iloc[i + 1:].max()))
        else:
            ext = min(start_px, float(bars["Low"].iloc[i + 1:].min()))
        price, prev = close[-1], close[-2]
        depth = side * (ext - price)
        if (depth >= cfg["atr"] * atr
                and side * (price - start_px) > -0.5 * atr
                and side * (price - prev) > 0):
            return side
    except Exception as e:
        print(f"pullback check skipped: {e}")
    return 0


def utc_now() -> pd.Timestamp:
    return pd.Timestamp(dt.datetime.now(dt.UTC).replace(tzinfo=None))


def resample_closed(df30: pd.DataFrame, bar_hours: float, now: pd.Timestamp | None = None) -> pd.DataFrame:
    """Resample 30-min candles to bar_hours bars, dropping any bar not yet closed."""
    now = now if now is not None else utc_now()
    minutes = int(round(bar_hours * 60))
    out = df30.resample(f"{minutes}min").agg(
        {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"})
    out = out.dropna(subset=["Close"])
    if out.empty:
        return out
    closed = out.index + pd.Timedelta(minutes=minutes) <= now
    return out[closed]


def trend_up(closed: pd.DataFrame, trend_hours: float, bar_hours: float):
    """True if the last close is above its trend_hours average, False if below,
    None if there is not enough history to say."""
    bars = max(2, int(round(trend_hours / bar_hours)))
    if len(closed) < max(2, bars // 2):
        return None
    ma = closed["Close"].rolling(bars, min_periods=bars // 2).mean().iloc[-1]
    last = closed["Close"].iloc[-1]
    if not (math.isfinite(ma) and math.isfinite(last)):
        return None
    return bool(last > ma)


def apply_bar_freshness(info: dict, bar_ts: str, last_seen: dict, ticker: str) -> dict:
    """Entries and pyramid adds are only allowed on the first run after a new
    bar closes; later runs inside the same bar see them downgraded to holds."""
    info["bar_ts"] = bar_ts
    if last_seen.get(ticker) == bar_ts:
        if info["action"] == "buy":
            info["action"] = "hold_long"
        elif info["action"] == "enter_short":
            info["action"] = "hold_short"
        info["pyramid_added"] = False
    return info


def time_exits(managed: dict, opened_at: dict, now: pd.Timestamp, max_hold_h: float) -> dict:
    """{coin: reason} for managed positions held at least max_hold_h hours."""
    if max_hold_h <= 0:
        return {}
    out = {}
    for coin in managed:
        ts = opened_at.get(coin)
        if not ts:
            continue
        try:
            held = (now - pd.Timestamp(ts)).total_seconds() / 3600
        except Exception:
            continue
        if held >= max_hold_h:
            out[coin] = f"time stop: held {held:.0f}h (limit {max_hold_h:g}h)"
    return out
