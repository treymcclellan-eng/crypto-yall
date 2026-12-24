"""Offline checks for intraday slow mode (no network, no Hyperliquid SDK).  python test_intraday_slow.py"""
import os, sys, types
import numpy as np
import pandas as pd

he = types.ModuleType("hyperliquid_executor")
he.ASSETS = {"BTC-USD": "BTC", "SOL-USD": "SOL", "AVAX-USD": "AVAX"}
for n in ["get_client", "get_account_equity", "get_open_positions", "get_mid_price", "get_size_decimals",
          "round_size", "_parse_response", "error_text", "wallet_alert", "_send_email", "_send_telegram", "close_position",
          "apply_exposure_cap"]:
    setattr(he, n, lambda *a, **k: None)
sys.modules["hyperliquid_executor"] = he
bt = types.ModuleType("backtester")
bt.ASSET_PROFILES = {"large_cap": {"allow_short": True}}
bt.get_asset_profile = lambda t: bt.ASSET_PROFILES["large_cap"]
sys.modules["backtester"] = bt

import slow_mode
import intraday_executor as ie


def candles(n=1500, seed=3, start="2026-08-01"):
    rng = np.random.default_rng(seed)
    idx = pd.date_range(start, periods=n, freq="1h")
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.008, n)))
    return pd.DataFrame({"Open": c, "High": c * 1.004, "Low": c * 0.996, "Close": c, "Volume": 1.0}, index=idx)


def test_settings_and_switch():
    os.environ.pop("INTRADAY_MODE", None)
    assert not slow_mode.intraday_enabled()
    os.environ["INTRADAY_MODE"] = "slow"
    assert slow_mode.intraday_enabled()
    s = slow_mode.intraday_settings()
    assert s["bar_hours"] == 4.0 and s["osc_thr"] == 0.75 and s["trend_hours"] == 240.0 and s["max_same_dir"] == 0
    os.environ["INTRADAY_SLOW_OSC_THR"] = "1.0"
    assert slow_mode.intraday_settings()["osc_thr"] == 1.0
    os.environ.pop("INTRADAY_SLOW_OSC_THR")
    # aggressive switch must be untouched by the intraday one
    os.environ.pop("AGGRESSIVE_MODE", None)
    assert not slow_mode.enabled()


def test_compute_slow_and_classic():
    df = candles()
    ie.fetch_all_intraday = lambda tickers, interval, lookback_hours: {t: df for t in tickers}
    os.environ["INTRADAY_MODE"] = "slow"
    s = ie.compute_intraday_signals({})
    assert s and all("trend_up" in v and "bar_ts" in v for v in s.values())
    s2 = ie.compute_intraday_signals({"slow_bars": {t: v["bar_ts"] for t, v in s.items()}})
    assert all(v["action"] not in ("buy", "enter_short") for v in s2.values())   # same bar -> no new entries
    os.environ["INTRADAY_MODE"] = "classic"
    c = ie.compute_intraday_signals({})
    assert c and all("trend_up" not in v for v in c.values())


def sig(action, signal, osc=0.5, trend=None):
    return {"action": action, "signal": signal, "price": 100.0, "osc": osc, "atr": 1.0, "high": 101, "low": 99,
            "trend_up": trend}


def test_decide():
    pos = {"BTC": {"size": 1.0, "entry_px": 100}}
    sigs = {"BTC-USD": sig("sell_exit", 0)}
    slow = slow_mode.intraday_settings()
    # flip exit stays ON in intraday slow mode (and in classic)
    assert [t["action"] for t in ie.decide_trades(sigs, pos, 4)] == ["close"]
    assert [t["action"] for t in ie.decide_trades(sigs, pos, 4, slow=slow)] == ["close"]
    # trend gate both ways
    g = {"BTC-USD": sig("buy", 1, trend=False), "SOL-USD": sig("enter_short", -1, trend=False),
         "AVAX-USD": sig("enter_short", -1, trend=True)}
    out = ie.decide_trades(g, {}, 4, slow=slow)
    assert sorted(t["ticker"] for t in out) == ["SOL-USD"]
    # classic ignores the gate
    assert len(ie.decide_trades(g, {}, 4)) == 3
    # unknown trend (None) does not block
    assert len(ie.decide_trades({"BTC-USD": sig("buy", 1, trend=None)}, {}, 4, slow=slow)) == 1
    # same-direction cap
    sh = {"BTC-USD": sig("enter_short", -1, 0.9, False), "SOL-USD": sig("enter_short", -1, 0.8, False),
          "AVAX-USD": sig("enter_short", -1, 0.7, False)}
    capped = ie.decide_trades(sh, {}, 4, slow={**slow, "max_same_dir": 2})
    assert [t["ticker"] for t in capped] == ["BTC-USD", "SOL-USD"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
