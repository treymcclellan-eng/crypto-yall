import os, slow_mode
import pandas as pd, numpy as np
from intraday_strategy import generate_intraday_signals

for k in ("INTRADAY_OSC_CUTOFF", "INTRADAY_OSC_SMA"):
    os.environ.pop(k, None)
s = slow_mode.intraday_settings()
assert s["osc_cutoff"] == 0.1 and s["osc_sma"] == 20, s       # unchanged by default
os.environ["INTRADAY_OSC_CUTOFF"] = ""; os.environ["INTRADAY_OSC_SMA"] = ""
s = slow_mode.intraday_settings(); assert (s["osc_cutoff"], s["osc_sma"]) == (0.1, 20)   # blank var = default
os.environ["INTRADAY_OSC_CUTOFF"] = "0.3"; os.environ["INTRADAY_OSC_SMA"] = "6"
s = slow_mode.intraday_settings(); assert (s["osc_cutoff"], s["osc_sma"]) == (0.3, 6) and isinstance(s["osc_sma"], int)
os.environ["INTRADAY_OSC_SMA"] = "junk"
assert slow_mode.intraday_settings()["osc_sma"] == 20          # bad value falls back

rng = np.random.default_rng(1)
c = 100 + np.cumsum(rng.normal(0, 1, 400))
df = pd.DataFrame({"Open": c, "High": c + 1, "Low": c - 1, "Close": c, "Volume": 1.0},
                  index=pd.date_range("2026-01-01", periods=400, freq="4h"))
a = generate_intraday_signals(df, osc_upper=0.75, osc_lower=-0.75)
b = generate_intraday_signals(df, osc_upper=0.75, osc_lower=-0.75, bw_cutoff=0.3, sma_period=6)
assert not a["TwoPole_Osc"].equals(b["TwoPole_Osc"])           # the settings really change the oscillator
print("test_intraday_osc OK")
