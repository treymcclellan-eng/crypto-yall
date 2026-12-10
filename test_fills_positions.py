"""Fills-derived position fallback must not invent phantom positions.  python test_fills_positions.py"""
import sys, types

def stub(name, **attrs):
    m = types.ModuleType(name); m.__dict__.update(attrs); sys.modules[name] = m; return m

stub("eth_account", Account=object)
stub("hyperliquid"); stub("hyperliquid.info", Info=object); stub("hyperliquid.exchange", Exchange=object)
stub("hyperliquid.utils", constants=types.SimpleNamespace(MAINNET_API_URL="", TESTNET_API_URL=""))
sys.modules["hyperliquid.utils.constants"] = sys.modules["hyperliquid.utils"].constants
stub("data_loader", fetch_data=lambda **k: {})
stub("hmm_engine", causal_hmm_regimes=lambda d: (None, None, None))
stub("strategy", generate_signals=lambda *a, **k: None)
stub("backtester", get_asset_profile=lambda t: {"allow_short": True})

import hyperliquid_executor as he


def fill(coin, side, sz, start, t, tid, px=1.0):
    return {"coin": coin, "side": side, "sz": str(sz), "startPosition": str(start), "time": t, "tid": tid, "px": str(px)}


def pos(fills):
    he_info = types.SimpleNamespace(user_fills=lambda addr: fills)
    return he._positions_from_fills(he_info, "0x")


def test_manual_close_in_chunks_with_out_of_order_tids():
    # the real incident: short 18.83 VVV opened, then closed by two chunks at the SAME time;
    # the chunk with the HIGHER tid executed FIRST (start -18.83), the last chunk has the LOWER tid
    f = [fill("VVV", "A", 18.83, 0, 1000, 1),
         fill("VVV", "B", 10.21, -18.83, 5000, 30),
         fill("VVV", "B", 8.62, -8.62, 5000, 29)]
    assert pos(f) == {}, pos(f)


def test_three_chunks_close_out_of_order():
    f = [fill("NEAR", "A", 154.7, 0, 1000, 5),
         fill("NEAR", "B", 55.0, -154.7, 7000, 90),
         fill("NEAR", "B", 40.0, -99.7, 7000, 80),
         fill("NEAR", "B", 59.7, -59.7, 7000, 85)]
    assert pos(f) == {}


def test_real_partial_position_is_kept():
    f = [fill("SOL", "A", 20.0, 0, 1000, 1),
         fill("SOL", "B", 5.0, -20.0, 2000, 7),      # partial close, same time, out of order
         fill("SOL", "B", 5.0, -15.0, 2000, 6)]
    r = pos(f)
    assert abs(r["SOL"]["size"] - (-10.0)) < 1e-9 and r["SOL"]["source"] == "fills"


def test_simple_cases_unchanged():
    f = [fill("ETH", "B", 2.0, 0, 1000, 1)]
    assert pos(f)["ETH"]["size"] == 2.0
    f = [fill("ETH", "B", 2.0, 0, 1000, 1), fill("ETH", "A", 2.0, 2.0, 2000, 2)]
    assert pos(f) == {}
    f = [fill("@107", "B", 5.0, 0, 1000, 1), fill("BTC/USDC", "B", 1.0, 0, 1000, 2)]
    assert pos(f) == {}                                # spot fills ignored
    assert pos([]) == {}


def test_later_timestamp_wins():
    f = [fill("XRP", "A", 100.0, 0, 1000, 1), fill("XRP", "B", 100.0, -100.0, 2000, 2),
         fill("XRP", "A", 50.0, 0, 3000, 3)]
    assert pos(f)["XRP"]["size"] == -50.0


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
