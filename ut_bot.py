"""
ut_bot.py — "UT Bot Alerts" signal (ATR trailing stop that flips long/short).

The widely used TradingView indicator (QuantNomad / HPotter). With key value `key` and ATR length `period`:
  nLoss = key * ATR(period)
  trailing stop ratchets up under price in an uptrend (max(prev, close - nLoss)), down over price in a
  downtrend (min(prev, close + nLoss)); when close crosses it, the stop jumps to the other side.
  Position = +1 after close crosses above the stop, -1 after it crosses below. Buy/Sell = the flip bars.
As a strategy it is always in the market (stop-and-reverse): entry and exit are the same event.
"""

import numpy as np
import pandas as pd


def _rma(x: np.ndarray, n: int) -> np.ndarray:
    """Wilder's moving average (TradingView ta.rma), seeded with the mean of the first n values."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    out[n - 1] = np.nanmean(x[:n])
    a = 1.0 / n
    for i in range(n, len(x)):
        out[i] = a * x[i] + (1 - a) * out[i - 1]
    return out


def ut_signals(df: pd.DataFrame, key: float = 1.0, period: int = 10) -> pd.DataFrame:
    """df: Open/High/Low/Close. Returns DataFrame (same index) with ATR, Stop, Pos (+1/-1/0), Buy, Sell."""
    c = df["Close"].to_numpy(dtype=float)
    h = df["High"].to_numpy(dtype=float)
    lo = df["Low"].to_numpy(dtype=float)
    prev_c = np.concatenate([[c[0]], c[:-1]])
    tr = np.maximum(h - lo, np.maximum(np.abs(h - prev_c), np.abs(lo - prev_c)))
    atr = _rma(tr, period)
    n = len(c)
    stop = np.zeros(n)
    pos = np.zeros(n, dtype=int)
    for i in range(n):
        if i == 0 or np.isnan(atr[i]):
            stop[i] = 0.0
            continue
        loss = key * atr[i]
        ps = stop[i - 1]
        if ps == 0.0:                                   # first valid bar: start on the side price is on
            stop[i] = c[i] - loss
            pos[i] = 1
            continue
        if c[i] > ps and c[i - 1] > ps:
            stop[i] = max(ps, c[i] - loss)
        elif c[i] < ps and c[i - 1] < ps:
            stop[i] = min(ps, c[i] + loss)
        elif c[i] > ps:
            stop[i] = c[i] - loss
        else:
            stop[i] = c[i] + loss
        if c[i - 1] < ps and c[i] > ps:
            pos[i] = 1
        elif c[i - 1] > ps and c[i] < ps:
            pos[i] = -1
        else:
            pos[i] = pos[i - 1]
    out = pd.DataFrame({"ATR": atr, "Stop": stop, "Pos": pos}, index=df.index)
    out["Buy"] = (out["Pos"] == 1) & (out["Pos"].shift(1) != 1)
    out["Sell"] = (out["Pos"] == -1) & (out["Pos"].shift(1) != -1)
    return out
