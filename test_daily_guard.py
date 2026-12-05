"""Offline checks for the daily-bot 4h reversal exit.  python test_daily_guard.py"""
import os, sys, types
import numpy as np
import pandas as pd

import daily_guard as dg


def candles(n=1500, seed=3, drift=0.0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2026-08-01", periods=n, freq="1h")
    c = 100 * np.exp(np.cumsum(rng.normal(drift, 0.008, n)))
    return pd.DataFrame({"Open": c, "High": c * 1.004, "Low": c * 0.996, "Close": c, "Volume": 1.0}, index=idx)


def test_settings_and_switch():
    os.environ.pop("DAILY_SLOW_EXIT", None)
    assert not dg.enabled()
    os.environ["DAILY_SLOW_EXIT"] = "on"
    assert dg.enabled()
    s = dg.settings()
    assert s["bar_hours"] == 4.0 and s["osc_thr"] == 0.75 and s["trend_hours"] == 240.0
    assert s["require_trend"] is True and s["confirm_bars"] == 1
    os.environ["DAILY_EXIT_TREND"] = "0"; os.environ["DAILY_EXIT_CONFIRM_BARS"] = "2"
    s = dg.settings()
    assert s["require_trend"] is False and s["confirm_bars"] == 2
    os.environ.pop("DAILY_EXIT_TREND"); os.environ.pop("DAILY_EXIT_CONFIRM_BARS")


def test_is_reversal():
    cfg = dg.settings()
    v = lambda sigs, t: {"signals": sigs, "trend_up": t, "bar_ts": "x"}
    assert dg.is_reversal(1, v([-1], False), cfg)            # long held, 4h short + below trend
    assert not dg.is_reversal(1, v([-1], True), cfg)         # trend disagrees -> hold
    assert not dg.is_reversal(1, v([-1], None), cfg)         # unknown trend -> hold
    assert not dg.is_reversal(1, v([1], False), cfg)         # 4h still long
    assert not dg.is_reversal(1, v([0], False), cfg)         # flat is not a reversal
    assert dg.is_reversal(-1, v([1], True), cfg)             # short held, 4h long + above trend
    assert not dg.is_reversal(-1, v([-1], True), cfg)
    no_trend = {**cfg, "require_trend": False}
    assert dg.is_reversal(1, v([-1], True), no_trend)        # signal-only mode
    c2 = {**cfg, "confirm_bars": 2}
    assert not dg.is_reversal(1, v([-1], False), c2)         # not enough bars of history
    assert not dg.is_reversal(1, v([0, -1], False), c2)      # needs two opposite bars
    assert dg.is_reversal(1, v([-1, -1], False), c2)
    assert not dg.is_reversal(1, None, cfg)


def test_find_reversal_exits_on_real_signal_code():
    cfg = dg.settings()
    data = {"X-USD": candles(1500, seed=5, drift=-0.001)}     # persistent downtrend
    c2t = {"X": "X-USD"}
    hits = 0
    # scan many "now" points: a long must be flagged at least once in a downtrend,
    # a flagged long must never coincide with the 4h signal being long
    for k in range(400, 1500, 4):
        now = data["X-USD"].index[k]
        out = dg.find_reversal_exits({"X": {"size": 1.0}}, c2t, data, cfg, now)
        if out:
            hits += 1
            view = dg.reversal_view(data["X-USD"], cfg, now)
            assert view["signals"][-1] == -1 and view["trend_up"] is False
            assert "4h reversal exit" in out["X"]
    assert hits > 0
    # no data / unknown coin -> never closes
    assert dg.find_reversal_exits({"X": {"size": 1.0}}, c2t, {}, cfg) == {}
    assert dg.find_reversal_exits({"Y": {"size": 1.0}}, c2t, data, cfg) == {}
    assert dg.find_reversal_exits({"X": {"size": 0.0}}, c2t, data, cfg) == {}


def test_entry_vetoes():
    cfg = dg.settings()
    data = {"X-USD": candles(1500, seed=5, drift=-0.001)}
    c2t = {"X": "X-USD"}
    vetoed_long = clear_short = 0
    for k in range(400, 1500, 4):
        now = data["X-USD"].index[k]
        v = dg.find_entry_vetoes({"X": 1}, c2t, data, cfg, now)
        if v:
            vetoed_long += 1
            assert "entry skipped" in v["X"]
        # a short in a clear downtrend must never be vetoed when a long would be
        if v and dg.find_entry_vetoes({"X": -1}, c2t, data, cfg, now):
            raise AssertionError("both sides vetoed at once")
    assert vetoed_long > 0
    assert dg.find_entry_vetoes({"X": 1}, c2t, {}, cfg) == {}


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
