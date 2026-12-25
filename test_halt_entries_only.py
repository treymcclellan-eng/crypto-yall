"""A drawdown halt blocks new entries but exits still run.  python test_halt_entries_only.py"""
import os, sys, types

he = types.ModuleType("hyperliquid_executor")
he.ASSETS = {"AVAX-USD": "AVAX", "NEAR-USD": "NEAR"}
for n in ["get_client", "get_account_equity", "get_open_positions", "get_mid_price", "get_size_decimals",
          "round_size", "_parse_response", "error_text", "wallet_alert", "_send_email", "_send_telegram", "close_position", "apply_exposure_cap"]:
    setattr(he, n, lambda *a, **k: None)
sys.modules["hyperliquid_executor"] = he
bt = types.ModuleType("backtester")
bt.ASSET_PROFILES = {"large_cap": {"allow_short": True, "max_bull_leverage": 3.0}}
bt.get_asset_profile = lambda t: bt.ASSET_PROFILES["large_cap"]
sys.modules["backtester"] = bt

import datetime as dt
import halt_guard
import aggressive_executor as ae
from intraday_data_loader import HL_SYMBOL_MAP

TODAY = dt.date.today().isoformat()


def sig(action, signal, price=100.0):
    return {"action": action, "signal": signal, "price": price, "atr": 2.0, "osc": 1.0, "high": price + 1,
            "low": price - 1, "pyramid_added": False, "bull_conf": 0.5, "bear_conf": 0.1}


def test_exits_only():
    ts = [{"action": "close"}, {"action": "open_long"}, {"action": "open_short"}, {"action": "pyramid_long"}]
    assert halt_guard.exits_only(ts) == [{"action": "close"}]
    assert halt_guard.exits_only([]) == []


def run(state, equity):
    saved, executed, emails = [], [], []
    ae.kill_switch_off = lambda: False
    ae.get_client = lambda: (types.SimpleNamespace(all_mids=lambda: {"AVAX": "100", "NEAR": "100"}), object(), "0x")
    ae.load_state = lambda: dict(state)
    ae.save_state = lambda s: saved.append(s)
    ae.get_account_equity = lambda info, addr: equity
    # NEAR is held and owned, signal says exit; AVAX is a fresh entry candidate
    ae.compute_aggressive_signals = lambda st: {"NEAR-USD": sig("sell_exit", 0), "AVAX-USD": sig("buy", 1)}
    ae.get_open_positions = lambda info, addr: {"NEAR": {"size": 5.0, "entry_px": 100.0}}
    ae.apply_exposure_cap = lambda trades, *a, **k: trades
    ae.get_asset_profile = lambda t: bt.ASSET_PROFILES["large_cap"]
    def fake_exec(info, ex, trade, cap, lev, mult):
        executed.append(trade)
        return {"ticker": trade["ticker"], "hl_coin": trade["hl_coin"], "action": trade["action"], "status": "filled"}
    ae.execute_trade = fake_exec
    ae._send_email = lambda results, summary: emails.append(summary)
    ae._send_telegram = lambda *a, **k: None
    ae.main()
    return saved, executed, emails


def test_halted_run_still_exits_but_never_opens():
    os.environ.pop("AGGRESSIVE_MODE", None)
    state = {f"day_start_{TODAY}": 3000.0, "owned_coins": ["NEAR"], "peaks": {}, "history": []}
    # equity 2,900 = -3.33% vs 3,000 start, threshold 3 -> trips on this run
    saved, executed, emails = run(state, 2900.0)
    assert [(t["hl_coin"], t["action"]) for t in executed] == [("NEAR", "close")], executed
    assert not any(t["action"] == "open_long" for t in executed)
    assert saved and saved[0]["halted_today"] == TODAY
    assert sum("entries halted" in e for e in emails) == 1      # one halt email (the trade email is separate)
    # next run the same day: halted already, still exits only, and no second halt email
    state2 = dict(saved[0]); state2["owned_coins"] = ["NEAR"]
    saved, executed, emails = run(state2, 2900.0)
    assert [(t["hl_coin"], t["action"]) for t in executed] == [("NEAR", "close")]
    assert not any("entries halted" in e for e in emails)


def test_not_halted_opens_normally():
    state = {f"day_start_{TODAY}": 3000.0, "owned_coins": ["NEAR"], "peaks": {}, "history": []}
    saved, executed, emails = run(state, 2990.0)
    acts = sorted((t["hl_coin"], t["action"]) for t in executed)
    assert acts == [("AVAX", "open_long"), ("NEAR", "close")], acts
    assert "halted_today" not in saved[0] or saved[0].get("halted_today") != TODAY


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
