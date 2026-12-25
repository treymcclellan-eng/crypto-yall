"""Extra coins (EXTRA_COINS): parsing, bot wiring, sizing class.  python test_extra_coins.py"""
import importlib, os, sys, types

# stubs: exchange SDK pieces, and hmmlearn (only needed to import the real backtester offline)
he = types.ModuleType("hyperliquid_executor")
he.ASSETS = {"BTC-USD": "Bitcoin (BTC)", "SOL-USD": "Solana (SOL)", "VVV-USD": "Venice (VVV)"}
for n in ["get_client", "get_account_equity", "get_open_positions", "get_mid_price", "get_size_decimals",
          "round_size", "_parse_response", "error_text", "wallet_alert", "_send_email", "_send_telegram", "close_position", "apply_exposure_cap"]:
    setattr(he, n, lambda *a, **k: None)
sys.modules["hyperliquid_executor"] = he
hm = types.ModuleType("hmmlearn"); hh = types.ModuleType("hmmlearn.hmm"); hh.GaussianHMM = object
sys.modules["hmmlearn"] = hm; sys.modules["hmmlearn.hmm"] = hh

import extra_coins


def clean():
    for k in ("EXTRA_COINS", "AGGRESSIVE_EXCLUDE"):
        os.environ.pop(k, None)


def test_selected():
    clean()
    assert extra_coins.selected() == {}
    os.environ["EXTRA_COINS"] = " ondo, XLM ,,nope, tao "
    s = extra_coins.selected()
    assert list(s) == ["ONDO-USD", "XLM-USD", "TAO-USD"]          # order kept, case/space tolerant, unknown ignored
    assert "QNT" not in os.environ["EXTRA_COINS"].upper() or "QNT-USD" not in s
    clean()


def reload(name):
    sys.modules.pop(name, None)
    return importlib.import_module(name)


def test_bots_pick_up_extras_and_default_off():
    clean()
    ae, ie = reload("aggressive_executor"), reload("intraday_executor")
    assert set(ae.AGG_ASSETS) == set(he.ASSETS) and set(ie.INTRA_ASSETS) == set(he.ASSETS)
    os.environ["EXTRA_COINS"] = "ONDO,LTC"
    os.environ["AGGRESSIVE_EXCLUDE"] = "VVV,LTC"
    ae, ie = reload("aggressive_executor"), reload("intraday_executor")
    assert set(ae.AGG_ASSETS) == {"BTC-USD", "SOL-USD", "ONDO-USD"}       # extras added, excludes still honoured
    assert set(ie.INTRA_ASSETS) == set(he.ASSETS) | {"ONDO-USD", "LTC-USD"}
    assert ae.HL_SYMBOL_MAP["ONDO-USD"] == "ONDO" and ie.HL_SYMBOL_MAP["LTC-USD"] == "LTC"
    clean()
    reload("aggressive_executor"); reload("intraday_executor")


def test_extras_sized_as_mid_caps():
    import backtester
    for t in ("LTC-USD", "XLM-USD", "UNI-USD", "TAO-USD", "HBAR-USD", "ONDO-USD"):
        assert backtester.get_asset_profile(t) is backtester.ASSET_PROFILES["mid_cap"], t
    assert backtester.get_asset_profile("BTC-USD") is backtester.ASSET_PROFILES["large_cap"]


def test_daily_bot_list_untouched():
    src = open("hyperliquid_executor.py").read()
    for sym in ("LTC", "XLM", "UNI", "TAO", "HBAR", "ONDO"):
        assert f'"{sym}-USD"' not in src


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
