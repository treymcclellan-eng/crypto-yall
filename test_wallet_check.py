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

DAY = 86_400_000
NOW = 1_800_000_000_000
class Info:
    def __init__(self, resp=None, boom=False): self.resp, self.boom = resp, boom
    def post(self, path, payload):
        assert path == "/info" and payload["type"] == "extraAgents" and payload["user"] == "0xMAIN"
        if self.boom: raise RuntimeError("503")
        return self.resp
def chk(resp=None, boom=False, signer="0xSIGN"):
    return h.check_api_wallet(Info(resp, boom), signer, "0xMAIN", now_ms=NOW)

assert chk([{"address": "0xsign", "name": "bot", "validUntil": NOW + 90 * DAY}])["state"] == "ok"      # case-insensitive
r = chk([{"address": "0xSIGN", "validUntil": NOW + 10 * DAY}]); assert r["state"] == "expiring" and round(r["days_left"]) == 10, r
assert "expires in 10.0 days" in r["message"]
r = chk([{"address": "0xSIGN", "validUntil": NOW - 2 * DAY}]); assert r["state"] == "missing" and "EXPIRED" in r["message"], r
r = chk([{"address": "0xOTHER", "validUntil": NOW + 90 * DAY}]); assert r["state"] == "missing" and "NOT approved" in r["message"], r
assert chk([])["state"] == "missing"
assert chk(boom=True)["state"] == "unknown"                       # a failed lookup never blocks trading
assert chk("garbage")["state"] == "unknown"
assert h.check_api_wallet(Info(), "0xmain", "0xMAIN")["state"] == "ok"   # main wallet signing: nothing to check
assert chk([{"address": "0xSIGN"}])["state"] == "ok"                 # no expiry reported
print("test_wallet_check OK")
