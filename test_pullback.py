"""Pullback entry: unit cases, wiring, and agreement with the replay engine.  python test_pullback.py"""
import os, sys, types
import numpy as np
import pandas as pd

he = types.ModuleType("hyperliquid_executor")
he.ASSETS = {"BTC-USD": "BTC", "SOL-USD": "SOL", "AVAX-USD": "AVAX"}
for n in ["get_client", "get_account_equity", "get_open_positions", "get_mid_price", "get_size_decimals",
          "round_size", "_parse_response", "error_text", "wallet_alert", "_send_email", "_send_telegram", "close_position", "apply_exposure_cap"]:
    setattr(he, n, lambda *a, **k: None)
sys.modules["hyperliquid_executor"] = he
bt = types.ModuleType("backtester")
bt.ASSET_PROFILES = {"large_cap": {"allow_short": True}}
bt.get_asset_profile = lambda t: bt.ASSET_PROFILES["large_cap"]
sys.modules["backtester"] = bt

import slow_mode
import intraday_executor as ie

CFG = {"atr": 1.5, "bars": 6}


def frames(closes, side=1, signal_from=1, atr=1.0):
    """closes: list of closes. signal = side from index signal_from on. highs/lows = close +/- 0.1."""
    c = np.array(closes, float)
    idx = pd.date_range("2026-01-01", periods=len(c), freq="4h")
    bars = pd.DataFrame({"Close": c, "High": c + 0.1, "Low": c - 0.1}, index=idx)
    sig = pd.DataFrame({"Signal": [0] * signal_from + [side] * (len(c) - signal_from), "ATR": atr}, index=idx)
    return bars, sig


def test_long_cases():
    # signal starts at idx 1 (close 100), runs to 106, pulls back to 104.4 (1.6 ATR below the 106.1 high), ticks up
    bars, sig = frames([99, 100, 103, 106, 104, 104.4, 104.6])
    assert slow_mode.pullback_side(bars, sig, CFG) == 1
    # not deep enough
    bars, sig = frames([99, 100, 103, 106, 105.5, 105.6, 105.8])
    assert slow_mode.pullback_side(bars, sig, CFG) == 0
    # deep enough but the last bar did not tick up
    bars, sig = frames([99, 100, 103, 106, 104.5, 104.4])
    assert slow_mode.pullback_side(bars, sig, CFG) == 0
    # move failed: price fell more than 0.5 ATR below the signal start price
    bars, sig = frames([99, 100, 100.5, 101, 99.2, 99.4])
    assert slow_mode.pullback_side(bars, sig, {"atr": 1.0, "bars": 6}) == 0
    # too late (signal older than 6 bars)
    bars, sig = frames([99, 100, 103, 106, 106, 106, 106, 106, 104, 104.2])
    assert slow_mode.pullback_side(bars, sig, CFG) == 0
    # fresh signal bar itself is not a pullback
    bars, sig = frames([99, 100, 103, 106, 104, 104.4, 104.6], signal_from=6)
    assert slow_mode.pullback_side(bars, sig, CFG) == 0
    # no signal
    bars, sig = frames([99, 100, 103, 106, 104, 104.4, 104.6], side=0)
    assert slow_mode.pullback_side(bars, sig, CFG) == 0


def test_short_mirror():
    bars, sig = frames([101, 100, 97, 94, 96, 95.6, 95.4], side=-1)
    assert slow_mode.pullback_side(bars, sig, CFG) == -1
    bars, sig = frames([101, 100, 97, 94, 96, 96.2], side=-1)       # bounce still going up -> no tick down
    assert slow_mode.pullback_side(bars, sig, CFG) == 0


def test_settings_switch():
    os.environ.pop("PULLBACK_ENTRY", None)
    assert not slow_mode.pullback_enabled()
    os.environ["PULLBACK_ENTRY"] = "on"
    assert slow_mode.pullback_enabled()
    assert slow_mode.pullback_settings(4.0) == {"atr": 1.5, "hours": 24.0, "bars": 6}      # same as before on 4h bars
    assert slow_mode.pullback_settings(2.0)["bars"] == 12 and slow_mode.pullback_settings(1.0)["bars"] == 24
    os.environ["PULLBACK_ATR"] = "1.0"; os.environ["PULLBACK_HOURS"] = "12"
    assert slow_mode.pullback_settings(2.0) == {"atr": 1.0, "hours": 12.0, "bars": 6}
    for k in ("PULLBACK_ENTRY", "PULLBACK_ATR", "PULLBACK_HOURS"):
        os.environ.pop(k, None)


def test_aggressive_protection_overrides():
    import profit_protection as pp
    keys = [p for n in pp.PP_NAMES for p in (n, "AGG_" + n)]
    saved = {k: os.environ.pop(k, None) for k in keys}
    try:
        os.environ["PP_BE_ATR"] = "0.6"; os.environ["PP_TRAIL_ATR"] = "1.5"
        assert pp.apply_overrides("AGG_") == []                       # nothing set -> shared values stay
        assert pp.settings()["be_atr"] == 0.6
        os.environ["AGG_PP_BE_ATR"] = "1.2"; os.environ["AGG_PP_HARD_STOP_ATR"] = "6"; os.environ["AGG_PP_TRAIL_ATR"] = " "
        assert sorted(pp.apply_overrides("AGG_")) == ["PP_BE_ATR", "PP_HARD_STOP_ATR"]
        s = pp.settings()
        assert s["be_atr"] == 1.2 and s["hard_stop_atr"] == 6.0       # overridden
        assert s["trail_atr"] == 1.5                                  # blank override ignored, shared value kept
    finally:
        for k in keys:
            os.environ.pop(k, None)
            if saved[k] is not None:
                os.environ[k] = saved[k]


def sig(action, signal, osc=0.5, trend=None, pullback=None):
    d = {"action": action, "signal": signal, "price": 100.0, "osc": osc, "atr": 1.0, "high": 101, "low": 99,
         "trend_up": trend}
    if pullback:
        d["pullback"] = pullback
    return d


def test_decide_trades_wiring():
    slow = slow_mode.intraday_settings()
    t = ie.decide_trades({"BTC-USD": sig("hold_long", 1, trend=True, pullback=1)}, {}, 2, {}, slow=slow)
    assert [x["action"] for x in t] == ["open_long"] and t[0]["reason"] == "pullback entry"
    t = ie.decide_trades({"BTC-USD": sig("hold_short", -1, trend=False, pullback=-1)}, {}, 2, {}, slow=slow)
    assert [x["action"] for x in t] == ["open_short"] and t[0]["reason"] == "pullback entry"
    # trend gate still applies
    t = ie.decide_trades({"BTC-USD": sig("hold_long", 1, trend=False, pullback=1)}, {}, 2, {}, slow=slow)
    assert t == []
    # no pullback flag -> a held signal stays a hold
    t = ie.decide_trades({"BTC-USD": sig("hold_long", 1, trend=True)}, {}, 2, {}, slow=slow)
    assert t == []


def test_compute_flag_off_by_default():
    import numpy as np
    rng = np.random.default_rng(3)
    idx = pd.date_range("2026-08-01", periods=1500, freq="1h")
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.008, 1500)))
    df = pd.DataFrame({"Open": c, "High": c * 1.004, "Low": c * 0.996, "Close": c, "Volume": 1.0}, index=idx)
    ie.fetch_all_intraday = lambda tickers, interval, lookback_hours: {t: df for t in tickers}
    os.environ["INTRADAY_MODE"] = "slow"
    os.environ.pop("PULLBACK_ENTRY", None)
    s = ie.compute_intraday_signals({})
    assert all("pullback" not in v for v in s.values())
    os.environ["PULLBACK_ENTRY"] = "on"
    s_on = ie.compute_intraday_signals({})            # runs without error with the switch on
    assert s_on
    os.environ.pop("PULLBACK_ENTRY"); os.environ.pop("INTRADAY_MODE")


def test_matches_replay():
    """Every pullback entry the replay engine takes (2 slots, no protection, flip exits) is a bar where
    slow_mode.pullback_side also says yes."""
    import backtest_replay as br
    raw = br.synthetic()
    mk = br.build_market(raw, factor=8, osc_upper=0.75, osc_lower=-0.75)
    rules = br.Rules("pb", max_positions=2, protect=False, pb_atr=0.5, pb_bars=12)
    base = br.simulate(mk, br.Rules("b", max_positions=2, protect=False))
    tr = br.simulate(mk, rules)
    extra = set()
    seen = {(r.coin, r.open) for r in base.itertuples()}
    for r in tr.itertuples():
        if (r.coin, r.open) not in seen:
            extra.add((r.coin, r.open))
    fired = set()
    for t, d in mk["coins"].items():
        d = d.dropna(subset=["close"])
        bars = pd.DataFrame({"Close": d["close"], "High": d["high"], "Low": d["low"]})
        sg = pd.DataFrame({"Signal": d["signal"], "ATR": d["atr"]})
        for k in range(10, len(d)):
            if d["signal"].iloc[k] and slow_mode.pullback_side(bars.iloc[:k + 1], sg.iloc[:k + 1],
                                                              {"atr": 0.5, "bars": 12}):
                fired.add((br.SHORT[t], d.index[k]))
    # keep only entries on bars that are not a fresh signal bar (slot competition shifts fresh entries too)
    fresh = {(br.SHORT[t], ts) for t, d in mk["coins"].items() for ts in d.index[d["action"].isin(["buy", "enter_short"])]}
    extra = {e for e in extra if e not in fresh}
    assert extra, "replay produced no pullback entries on this data"
    missing = extra - fired
    assert not missing, f"replay entries not reproduced by pullback_side: {sorted(missing)[:5]}"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
