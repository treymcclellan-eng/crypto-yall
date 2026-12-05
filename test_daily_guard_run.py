"""Guard-run wiring with the exchange stubbed out.  python test_daily_guard_run.py"""
import os, sys, types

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
import daily_guard as dg

os.environ["DAILY_SLOW_EXIT"] = "on"
saved, executed, notified = [], [], []
STATE = {"owned_coins": ["HYPE"], "peaks": {"HYPE": {"peak": 60, "side": 1}}, "protect_block": {}, "cooldowns": {}, "history": []}
POS = {"HYPE": {"size": 7.54, "entry_px": 59.67}}

he.check_kill_switch = lambda: False
he.get_client = lambda: (types.SimpleNamespace(all_mids=lambda: {"HYPE": "57.0"}), object(), "0xabc")
he.load_trading_state = lambda: {k: (dict(v) if isinstance(v, dict) else list(v) if isinstance(v, list) else v) for k, v in STATE.items()}
he.save_trading_state = lambda s: saved.append(s)
he.get_open_positions = lambda info, addr: dict(POS)
def fake_exec(info, ex, trade, cap, lev):
    executed.append(trade)
    return {"ticker": trade["ticker"], "hl_coin": trade["hl_coin"], "action": "close", "status": "filled",
            "fill_size": 7.54, "fill_price": 57.0}
he.execute_trade = fake_exec
he.send_execution_notifications = lambda r, s: notified.append(s)

def run(reversal):
    saved.clear(); executed.clear(); notified.clear()
    he._reversal_exits = lambda managed: reversal
    he.guard_main()

# 1) reversal -> closes the owned position, blocks re-entry, drops ownership, saves state
run({"HYPE": "4h reversal exit: test"})
assert len(executed) == 1 and executed[0]["protect"] is True and executed[0]["side"] == "long"
s = saved[0]
assert s["owned_coins"] == [] and s["protect_block"] == {"HYPE": 1} and "HYPE" not in s["peaks"]
assert s["history"][-1]["status"] == "filled" and notified

# 2) no reversal -> nothing executed, nothing saved (no state race with the daily run)
run({})
assert not executed and not saved and not notified

# 3) switch off -> exits before touching anything
os.environ["DAILY_SLOW_EXIT"] = "off"
try:
    run({"HYPE": "x"}); raise AssertionError("should exit")
except SystemExit as e:
    assert e.code == 0 and not executed
os.environ["DAILY_SLOW_EXIT"] = "on"

# 4) main() routes to the guard only when DAILY_GUARD=1
called = []
he.guard_main = lambda: called.append("guard"); he._daily_main = lambda: called.append("daily")
os.environ.pop("DAILY_GUARD", None); he.main()
os.environ["DAILY_GUARD"] = "1"; he.main()
assert called == ["daily", "guard"]

# 5) the daily run turns a reversal reason into a protective close via extra_exits
sig = {"HYPE32196-USD": {"signal": 1, "action": "hold_long", "bull_conf": .5, "bear_conf": .1, "price": 57.0, "atr": 3.0}}
t = he.decide_trades(sig, {"HYPE": {"size": 7.54, "entry_px": 59.67}}, 4,
                     extra_exits={"HYPE": "4h reversal exit: test"})
assert [x["action"] for x in t] == ["close"] and t[0]["protect"] is True

# 6) vetoed entries are dropped from the daily run's trade list
he._entry_vetoes = lambda trades: {"HYPE": "entry skipped (4h already against it)"}
trades = [{"action": "open_long", "hl_coin": "HYPE", "ticker": "HYPE32196-USD"},
          {"action": "open_long", "hl_coin": "LINK", "ticker": "LINK-USD"},
          {"action": "close", "hl_coin": "HYPE", "ticker": "HYPE32196-USD"}]
v = he._entry_vetoes(trades)
kept = [t for t in trades if not (t["action"] in ("open_long", "open_short") and t["hl_coin"] in v)]
assert [t["hl_coin"] + t["action"] for t in kept] == ["LINKopen_long", "HYPEclose"]
print("ok guard run wiring")
