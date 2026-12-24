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
import hyperliquid_executor as h
assert h.error_text({"status": "filled"}) == ""
assert h.error_text({"status": "skipped", "reason": "x"}) == ""
assert h.error_text({"status": "error"}) == ""
e = h.error_text({"status": "error", "error": "Order could not immediately match"})
assert e == " -- Order could not immediately match", e
assert len(h.error_text({"status": "error", "error": "x" * 999})) == 304
r = h._parse_response({"ticker": "XLM-USD", "action": "close"}, {"status": "ok", "response": {"data": {"statuses": [{"error": "Reduce only order would increase position"}]}}}, None, "XLM")
assert r["status"] == "error" and "Reduce only" in h.error_text(r)
import ast, sys
for f in ("intraday_executor.py", "aggressive_executor.py", "hyperliquid_executor.py"):
    ast.parse(open(f).read())
print("test_error_text OK")
