"""Client init rides out brief Hyperliquid errors (429/504) instead of failing the run."""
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

import hyperliquid_executor as hx


def test_recovers_after_blips():
    calls, waits = [], []
    def fn():
        calls.append(1)
        if len(calls) < 3:
            raise RuntimeError("(429, None, 'null')")
        return "ok"
    assert hx._with_retries(fn, "x", sleep=waits.append) == "ok"
    assert len(calls) == 3 and waits == [5, 10]


def test_gives_up_and_raises_last_error():
    waits = []
    def fn():
        raise RuntimeError("504")
    try:
        hx._with_retries(fn, "x", sleep=waits.append)
        raise AssertionError("should have raised")
    except RuntimeError as e:
        assert str(e) == "504"
    assert waits == [5, 10, 20, 40]


def test_no_retry_when_first_try_works():
    waits = []
    assert hx._with_retries(lambda: 1, "x", sleep=waits.append) == 1 and waits == []


if __name__ == "__main__":
    test_recovers_after_blips(); test_gives_up_and_raises_last_error(); test_no_retry_when_first_try_works()
    print("ok")
