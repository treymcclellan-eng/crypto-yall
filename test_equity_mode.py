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
h._MODE_SLEEP = lambda s: None

class Info:
    def __init__(self, modes, perp=590.0, spot=2982.0, unreal=-8.0):
        self.modes, self.perp, self.spot, self.unreal, self.calls = list(modes), perp, spot, unreal, 0
    def user_state(self, a):
        return {"marginSummary": {"accountValue": str(self.perp)}, "assetPositions": [{"position": {"unrealizedPnl": str(self.unreal)}}]}
    def post(self, path, payload):
        self.calls += 1
        m = self.modes.pop(0) if len(self.modes) > 1 else self.modes[0]
        if isinstance(m, Exception): raise m
        return m
    def spot_user_state(self, a):
        return {"balances": [{"coin": "USDC", "total": str(self.spot)}]}

eq = lambda info: h.get_account_equity(info, "0xA")
assert abs(eq(Info(["unifiedAccount"])) - 2974.0) < 1e-6                         # normal
i = Info(["default", "default", "unifiedAccount"]); assert abs(eq(i) - 2974.0) < 1e-6 and i.calls == 3   # odd answers, then right
assert abs(eq(Info([RuntimeError("503"), "default", "portfolioMargin"])) - 2974.0) < 1e-6
assert abs(eq(Info(["default"])) - 2974.0) < 1e-6                                # stays wrong: inferred from the balances
# a genuine standard account (value on the perp side, little spot) is untouched
assert eq(Info(["default"], perp=3000.0, spot=0.0, unreal=0.0)) == 3000.0
assert eq(Info(["default"], perp=2900.0, spot=40.0, unreal=0.0)) == 2900.0
print("test_equity_mode OK")
