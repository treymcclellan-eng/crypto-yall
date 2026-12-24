"""
intraday_executor.py — Hourly trade executor using the 1h 2-pole oscillator.

Reuses the Hyperliquid client code from hyperliquid_executor but runs on
intraday candles from Hyperliquid's own candle endpoint. Completely
independent state and capital from the daily bot.

Required environment variables (shared with daily bot):
    HL_PRIVATE_KEY / HL_ACCOUNT_ADDRESS / HL_TESTNET
    GIST_TOKEN / INTRADAY_GIST_ID    (separate from daily trading Gist)
    INTRADAY_CAPITAL                  (capital pool dedicated to intraday)
    INTRADAY_MAX_POSITIONS            (defaults to 2)
    INTRADAY_DD_PCT                   (daily drawdown cutoff, e.g. 5)
    INTRADAY_KILL_SWITCH              ("OFF" halts intraday only)
    GMAIL_USER / GMAIL_APP_PASSWORD / NOTIFY_EMAILS
    TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID
"""

import json
import os
import sys
import datetime as dt

import requests

import profit_protection
import halt_guard
import slow_mode
import extra_coins

from intraday_data_loader import fetch_all_intraday, HL_SYMBOL_MAP
from intraday_strategy import generate_intraday_signals, classify_intraday_signal
from hyperliquid_executor import (
    ASSETS,
    get_client,
    get_account_equity,
    get_open_positions,
    get_mid_price,
    get_size_decimals,
    round_size,
    _parse_response,
    wallet_alert,
    error_text,
    _send_email,
    _send_telegram,
    close_position,
    apply_exposure_cap,
)
from backtester import get_asset_profile


INTRA_ASSETS = {**ASSETS, **extra_coins.selected()}     # optional extra coins (EXTRA_COINS variable)
STATE_FILENAME = "intraday_state.json"
POSITION_SIZE_PCT = 0.01


# ── State persistence (separate Gist from daily bot) ────────────────────────

def load_state() -> dict:
    gist_token = os.environ.get("GIST_TOKEN")
    gist_id = os.environ.get("INTRADAY_GIST_ID")
    if not gist_token or not gist_id:
        return {}
    resp = requests.get(
        f"https://api.github.com/gists/{gist_id}",
        headers={"Authorization": f"token {gist_token}"},
        timeout=15,
    )
    if resp.status_code != 200:
        return {}
    files = resp.json().get("files", {})
    if STATE_FILENAME not in files:
        return {}
    try:
        return json.loads(files[STATE_FILENAME]["content"])
    except Exception:
        return {}


def save_state(state: dict):
    gist_token = os.environ.get("GIST_TOKEN")
    gist_id = os.environ.get("INTRADAY_GIST_ID")
    if not gist_token or not gist_id:
        return
    requests.patch(
        f"https://api.github.com/gists/{gist_id}",
        headers={"Authorization": f"token {gist_token}"},
        json={"files": {STATE_FILENAME: {"content": json.dumps(state, indent=2)}}},
        timeout=15,
    )


# ── Signal computation ─────────────────────────────────────────────────────

def compute_intraday_signals(state: dict | None = None) -> dict:
    """Fetch 1h candles and compute signals per asset.

    In slow mode (INTRADAY_MODE=slow) signals come from completed multi-hour
    bars instead, entries fire once per new bar and need the trend gate;
    see slow_mode.py.
    """
    slow = slow_mode.intraday_settings() if slow_mode.intraday_enabled() else None
    all_data = fetch_all_intraday(list(INTRA_ASSETS.keys()), interval="1h",
                                  lookback_hours=1000 if slow is None else 1400)
    last_seen = (state or {}).get("slow_bars", {})
    current = {}

    for ticker in INTRA_ASSETS:
        try:
            df = all_data.get(ticker)
            if df is None or df.empty or len(df) < 50:
                continue

            profile = get_asset_profile(ticker)
            sig_df = df
            if slow is not None:
                sig_df = slow_mode.resample_closed(df, slow["bar_hours"])
                if len(sig_df) < 50:
                    continue
                sig = generate_intraday_signals(
                    sig_df, allow_short=profile["allow_short"],
                    osc_upper=slow["osc_thr"], osc_lower=-slow["osc_thr"],
                    bw_cutoff=slow["osc_cutoff"], sma_period=slow["osc_sma"])
            else:
                sig = generate_intraday_signals(df, allow_short=profile["allow_short"])

            last = int(sig["Signal"].iloc[-1])
            prev = int(sig["Signal"].iloc[-2]) if len(sig) >= 2 else last
            action = classify_intraday_signal(last, prev)
            price = float(df["Close"].iloc[-1])
            osc = float(sig["TwoPole_Osc"].iloc[-1]) if "TwoPole_Osc" in sig.columns else 0.0

            current[ticker] = {
                "signal": last,
                "action": action,
                "price": price,
                "osc": osc,
                "atr": float(sig["ATR"].iloc[-1]) if "ATR" in sig.columns else 0.0,
                "high": float(df["High"].iloc[-1]),
                "low": float(df["Low"].iloc[-1]),
            }
            if slow is not None:
                current[ticker]["trend_up"] = slow_mode.trend_up(
                    sig_df, slow["trend_hours"], slow["bar_hours"])
                slow_mode.apply_bar_freshness(
                    current[ticker], str(sig_df.index[-1]), last_seen, ticker)
                if (slow_mode.pullback_enabled()
                        and last_seen.get(ticker) != current[ticker]["bar_ts"]
                        and current[ticker]["action"] in ("hold_long", "hold_short")):
                    pb = slow_mode.pullback_side(sig_df, sig, slow_mode.pullback_settings(slow["bar_hours"]))
                    if pb:
                        current[ticker]["pullback"] = pb
        except Exception as e:
            print(f"Error on {ticker}: {e}")

    return current


# ── Trade decisions ─────────────────────────────────────────────────────────

def decide_trades(signals: dict, open_positions: dict, max_positions: int,
                   all_open_positions: dict | None = None,
                   extra_exits: dict | None = None,
                   blocked: dict | None = None,
                   cooldown: dict | None = None,
                   slow: dict | None = None) -> list[dict]:
    """Decide trades given new signals vs current HL positions.

    `open_positions` is this bot's OWN tracked/owned positions (used for
    closes). `all_open_positions` is every position currently open on the
    exchange account, regardless of which bot owns it — used to avoid
    opening a new position in a coin another bot already holds. Defaults
    to `open_positions` for backward compatibility.
    """
    trades = []
    extra_exits = extra_exits or {}   # {coin: reason} protective exits
    cooldown = cooldown or {}
    blocked = blocked or {}           # {coin: side} no re-entry until strategy resets
    if all_open_positions is None:
        all_open_positions = open_positions

    # Close out positions that should exit
    for ticker, info in signals.items():
        hl_coin = HL_SYMBOL_MAP[ticker]
        pos = open_positions.get(hl_coin)
        if pos is None:
            continue
        is_long = pos["size"] > 0
        is_short = pos["size"] < 0

        # LEVEL-based exit: if we hold a position the strategy no longer
        # wants, close it. (The old edge-based check only fired on the single
        # bar where the signal changed, so one skipped run left the position
        # open forever.)
        action = info["action"]
        sig_val = info.get("signal", 0)
        if (is_long and sig_val != 1) or (is_short and sig_val != -1):
            trades.append({
                "ticker": ticker, "hl_coin": hl_coin,
                "action": "close",
                "side": "long" if is_long else "short",
                "size": pos["size"],
                "reason": f"strategy no longer {'long' if is_long else 'short'} ({action})",
            })
        elif hl_coin in extra_exits:
            trades.append({
                "ticker": ticker, "hl_coin": hl_coin,
                "action": "close",
                "side": "long" if is_long else "short",
                "size": pos["size"],
                "reason": extra_exits[hl_coin],
                "protect": True,
            })

    closes = {t["hl_coin"] for t in trades if t["action"] == "close"}
    remaining = {c: p for c, p in open_positions.items() if c not in closes}
    slots = max_positions - len(remaining)

    # Coins with an open position ANYWHERE on the account (any bot), minus
    # coins we're closing ourselves this cycle (which frees that coin up).
    all_open_coins = set(all_open_positions.keys()) - closes

    # Open new positions, prioritized by oscillator magnitude
    candidates = []
    for ticker, info in signals.items():
        hl_coin = HL_SYMBOL_MAP[ticker]
        if hl_coin in remaining or hl_coin in all_open_coins:
            continue
        if hl_coin in extra_exits:
            continue  # just closed by a protective exit this run
        action = info["action"]
        pullback = info.get("pullback")
        if pullback == 1 and action == "hold_long":
            action = "buy"            # pullback entry into a running signal (slow_mode.pullback_side)
        elif pullback == -1 and action == "hold_short":
            action = "enter_short"
        if slow is not None and info.get("trend_up") is not None:
            # slow mode trend gate: longs only above the trend average, shorts only below
            if action == "buy" and not info["trend_up"]:
                continue
            if action == "enter_short" and info["trend_up"]:
                continue
        # Open on fresh entry (buy/enter_short) OR sync when strategy
        # says we should be holding but we have no position.
        if action in ("buy",) and blocked.get(hl_coin) != 1 \
                and not profit_protection.in_cooldown(cooldown, hl_coin, 1):
            reason = ("pullback entry" if pullback else "buy signal") if action == "buy" else "sync to hold_long"
            candidates.append({
                "ticker": ticker, "hl_coin": hl_coin,
                "action": "open_long", "side": "long",
                "reason": reason,
                "priority": abs(info["osc"]),
            })
        elif action in ("enter_short",) and blocked.get(hl_coin) != -1 \
                and not profit_protection.in_cooldown(cooldown, hl_coin, -1):
            reason = ("pullback entry" if pullback else "enter_short signal") if action == "enter_short" else "sync to hold_short"
            candidates.append({
                "ticker": ticker, "hl_coin": hl_coin,
                "action": "open_short", "side": "short",
                "reason": reason,
                "priority": abs(info["osc"]),
            })

    candidates.sort(key=lambda c: c["priority"], reverse=True)
    max_same = (slow or {}).get("max_same_dir", 0)
    if max_same:
        n_long = sum(1 for p in remaining.values() if p["size"] > 0)
        n_short = len(remaining) - n_long
        kept = []
        for c in candidates:
            if c["side"] == "long" and n_long >= max_same:
                continue
            if c["side"] == "short" and n_short >= max_same:
                continue
            kept.append(c)
            if c["side"] == "long":
                n_long += 1
            else:
                n_short += 1
        candidates = kept
    trades.extend(candidates[:slots])
    return trades


def execute_trade(info, exchange, trade: dict, capital: float, leverage: float) -> dict:
    coin = trade["hl_coin"]
    if trade["action"] == "close":
        resp = close_position(info, exchange, coin, trade["size"])
        return _parse_response(trade, resp, info, coin)

    mid = get_mid_price(info, coin)
    notional = capital * POSITION_SIZE_PCT * leverage
    raw_size = notional / mid
    sz_decimals = get_size_decimals(info, coin)
    size = round_size(raw_size, sz_decimals)
    if size <= 0:
        return {**trade, "status": "skipped", "reason": "Size rounded to zero"}

    try:
        exchange.update_leverage(int(leverage), coin, True)
    except Exception as e:
        print(f"Leverage warning for {coin}: {e}")

    is_buy = trade["action"] == "open_long"
    resp = exchange.market_open(coin, is_buy, size)
    return _parse_response(trade, resp, info, coin)


# ── Guardrails ──────────────────────────────────────────────────────────────

def kill_switch_off() -> bool:
    return os.environ.get("INTRADAY_KILL_SWITCH", "ON").upper() == "OFF"


def check_daily_drawdown(state: dict, equity: float, threshold: float) -> tuple[bool, dict]:
    today = dt.date.today().isoformat()
    key = f"day_start_{today}"
    start = state.get(key)
    update = {}
    if start is None:
        update[key] = equity
        return False, update
    dd = (equity - start) / start * 100 if start > 0 else 0
    if dd <= -threshold:
        update["halted_today"] = today
        update["halt_reason"] = f"Intraday DD {dd:.2f}% exceeded {-threshold}%"
        return True, update
    return False, update


# ── Main ────────────────────────────────────────────────────────────────────

def main():
    print(f"Intraday executor started at {dt.datetime.now(dt.UTC).isoformat()}")

    if kill_switch_off():
        print("Intraday KILL_SWITCH is OFF — halting")
        sys.exit(0)

    try:
        info, exchange, address = get_client()
    except Exception as e:
        print(f"Client init failed: {e}")
        _send_email([], f"INTRADAY CLIENT INIT FAILED: {e}")
        sys.exit(1)
    wallet_alert(info, address, notify=True)

    state = load_state()
    equity = get_account_equity(info, address)
    threshold = float(os.environ.get("INTRADAY_DD_PCT", "5"))
    today = dt.date.today().isoformat()
    was_halted = state.get("halted_today") == today
    halted, state_update = check_daily_drawdown(state, equity, threshold)
    state.update(state_update)
    entries_halted = halted or was_halted
    if entries_halted:
        print(f"Entries halted today: {state.get('halt_reason')} — exits and stops still run")
        if halted and not was_halted:     # one email, when it first trips
            _send_email([], f"Intraday: new entries halted — {state_update.get('halt_reason')}. "
                            "Exits and stops still run.")

    slow = slow_mode.intraday_settings() if slow_mode.intraday_enabled() else None
    if slow:
        print(f"INTRADAY SLOW MODE on: {slow}")
    signals = compute_intraday_signals(state)
    open_positions = get_open_positions(info, address)
    capital = float(os.environ.get("INTRADAY_CAPITAL", "5000"))
    max_positions = int(os.environ.get("INTRADAY_MAX_POSITIONS", "2"))

    # Filter out assets not listed on this Hyperliquid environment
    mids = info.all_mids()
    available = set(mids.keys())
    signals = {t: s for t, s in signals.items() if HL_SYMBOL_MAP[t] in available}
    skipped = [t for t in INTRA_ASSETS if t not in signals]
    if skipped:
        print(f"Skipping unavailable assets on this env: {skipped}")

    # Ownership tracking: only manage positions this bot opened
    owned_coins = set(state.get("owned_coins", []))

    # Reconcile: drop owned coins that no longer have a position on the exchange
    stale_owned = owned_coins - set(open_positions.keys())
    if stale_owned:
        print(f"Dropping stale owned coins (no position on exchange): {stale_owned}")
        owned_coins -= stale_owned

    managed_positions = {c: p for c, p in open_positions.items() if c in owned_coins}

    # Profit protection: break-even / trailing / hard stop (profit_protection.py)
    peaks = profit_protection.update_peaks(
        state.get("peaks", {}), managed_positions, signals, mids, HL_SYMBOL_MAP)
    blocked = profit_protection.update_blocks(
        state.get("protect_block", {}), signals, HL_SYMBOL_MAP)
    cooldowns = profit_protection.active_cooldowns(state.get("cooldowns", {}))
    if cooldowns:
        print(f"Re-entry cooldown active: "
              f"{ {c: r['side'] for c, r in cooldowns.items()} }")
    extra_exits = profit_protection.find_exits(
        managed_positions, signals, peaks, mids, HL_SYMBOL_MAP)
    for coin, why in extra_exits.items():
        print(f"Profit protection: closing {coin} — {why}")

    trades = decide_trades(signals, managed_positions, max_positions,
                            all_open_positions=open_positions,
                            extra_exits=extra_exits, blocked=blocked,
                            cooldown=cooldowns, slow=slow)
    if entries_halted:
        trades = halt_guard.exits_only(trades)
    trades = apply_exposure_cap(trades, open_positions, equity, info)
    print("Signals: " + profit_protection.summarize_signals(
        signals, HL_SYMBOL_MAP, open_positions, blocked, cooldowns))
    print(f"Decided on {len(trades)} intraday trade(s) (own {len(owned_coins)} position(s))")

    results = []
    for trade in trades:
        leverage = 2.0  # Fixed 2x for intraday; more conservative than daily
        result = execute_trade(info, exchange, trade, capital, leverage)
        results.append(result)
        print(f"  {result['ticker']} {result['action']}: {result.get('status')}{error_text(result)}")

        if result.get("status") == "filled":
            coin = result["hl_coin"]
            if result["action"] == "close":
                owned_coins.discard(coin)
                peaks.pop(coin, None)
                profit_protection.register_stopout(
                    cooldowns, coin, managed_positions.get(coin), mids,
                    bool(trade.get("protect")))
                if trade.get("protect"):
                    blocked[coin] = 1 if trade.get("side") == "long" else -1
            else:
                owned_coins.add(coin)

    history = state.get("history", [])
    for r in results:
        history.append({
            "timestamp": dt.datetime.now(dt.UTC).isoformat(),
            **{k: v for k, v in r.items() if k != "raw"},
        })
    state["history"] = history[-500:]
    state["last_equity"] = equity
    state["last_run"] = dt.datetime.now(dt.UTC).isoformat()
    state["owned_coins"] = sorted(owned_coins)
    state["peaks"] = {c: v for c, v in peaks.items() if c in owned_coins}
    state["protect_block"] = blocked
    if slow:
        state["slow_bars"] = {t: x.get("bar_ts") for t, x in signals.items() if x.get("bar_ts")}
    state["cooldowns"] = profit_protection.active_cooldowns(cooldowns)
    latest = get_open_positions(info, address)
    state["open_positions"] = {c: p for c, p in latest.items() if c in owned_coins}
    state["last_signals"] = signals
    save_state(state)

    summary = f"{len(results)} intraday trade(s) | Equity: ${equity:,.2f}"
    if results:
        _send_email(results, summary)
        _send_telegram(results, summary)
    print("Done")


if __name__ == "__main__":
    main()

