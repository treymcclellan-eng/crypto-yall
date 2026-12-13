"""UT Bot signal behaviour.  python test_ut_bot.py"""
import numpy as np
import pandas as pd
import ut_bot


def frame(closes, spread=0.2):
    c = np.array(closes, float)
    idx = pd.date_range("2026-01-01", periods=len(c), freq="4h")
    return pd.DataFrame({"Open": c, "High": c + spread, "Low": c - spread, "Close": c, "Volume": 1.0}, index=idx)


def test_flips_on_reversal():
    up = list(np.linspace(100, 130, 30))
    down = list(np.linspace(130, 90, 30))
    s = ut_bot.ut_signals(frame(up + down), key=1.0, period=10)
    assert s["Pos"].iloc[25] == 1                         # long during the rise
    assert s["Pos"].iloc[-1] == -1                        # short after the fall
    flips = s.index[s["Sell"]]
    assert len(flips) >= 1 and flips[0] > s.index[29]     # the sell comes after the top, not before


def test_stop_only_ratchets_in_trend():
    s = ut_bot.ut_signals(frame(list(np.linspace(100, 140, 60))), key=1.5, period=10)
    stops = s["Stop"][s["Pos"] == 1].to_numpy()
    assert (np.diff(stops) >= -1e-9).all()                # in an uptrend the stop never moves down


def test_bigger_key_flips_less():
    rng = np.random.default_rng(5)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, 600)))
    f = frame(c, spread=0.3)
    n1 = int(ut_bot.ut_signals(f, key=1.0)["Sell"].sum() + ut_bot.ut_signals(f, key=1.0)["Buy"].sum())
    n3 = int(ut_bot.ut_signals(f, key=3.0)["Sell"].sum() + ut_bot.ut_signals(f, key=3.0)["Buy"].sum())
    assert n3 < n1


def test_warmup_is_flat():
    s = ut_bot.ut_signals(frame(list(np.linspace(100, 110, 30))), key=1.0, period=10)
    assert (s["Pos"].iloc[:9] == 0).all()


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
