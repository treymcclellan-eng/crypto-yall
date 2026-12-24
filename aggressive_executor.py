"""
aggressive_executor.py — 30-min trade executor with pyramiding.

Higher trade frequency than the standard intraday bot. Tighter stops,
tighter drawdown halt, more max positions. Operates on a completely
separate capital pool and state Gist.

Required environment variables:
    HL_PRIVATE_KEY / HL_ACCOUNT_ADDRESS / HL_TESTNET
    GIST_TOKEN / AGGRESSIVE_GIST_ID    (separate from daily & intraday Gists)
    AGGRESSIVE_CAPITAL                  (capital pool, e.g. 3000)
    AGGRESSIVE_MAX_POSITIONS            (defaults to 4)
    AGGRESSIVE_DD_PCT                   (defaults to 3 — tighter than others)
    AGGRESSIVE_KILL_SWITCH              ("OFF" halts aggressive only)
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
from aggressive_strategy import generate_aggressive_signals, classify_aggressive_signal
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
from backtester import get_asset_profile, ASSET_PROFILES


STATE_FILENAME = "aggressive_state.json"
POSITION_SIZE_PCT = 0.015  # 1.5% per trade — higher than standard intraday
LARGE_CAP_SIZE_MULT = float(os.environ.get("AGGRESSIVE_LARGE_CAP_SIZE_MULT") or 0.5)
PYRAMID_SIZE_PCT = 0.005   # 0.5% extra per pyramid add (max 2 adds)

# Coins the AGGRESSIVE bot must not trade (comma-separated HL symbols, e.g. "VVV").
# Default empty = no change. Only affects this bot; daily/intraday are untouched.
# NOTE: close any open aggressive position in an excluded coin first, because the
# bot stops managing (and stopping out) a coin once it is excluded.
EXCLUDE_COINS = {c.strip().upper() for c in (os.environ.get("AGGRESSIVE_EXCLUDE") or "").split(",") if c.strip()}
EXTRA_ASSETS = extra_coins.selected()      # optional extra coins (EXTRA_COINS variable), see extra_coins.py
AGG_ASSETS = {t: n for t, n in {**ASSETS, **EXTRA_ASSETS}.items()
              if HL_SYMBOL_MAP.get(t, "").upper() not in EXCLUDE_COINS}


# ── State persistence (separate Gist) ───────────────────────────────────────

def load_state() -> dict:
    gist_token = os.environ.get("GIST_TOKEN")
    gist_id = os.environ.get("AGGRESSIVE_GIST_ID")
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
    gist_id = os.environ.get("AGGRESSIVE_GIST_ID")
    if not gist_token or not gist_id:
        return
    requests.patch(
        f"https://api.github.com/gists/{gist_id}",
        headers={"Authorization": f"token {gist_token}"},
        json={"files": {STATE_FILENAME: {"content": json.dumps(state, indent=2)}}},
        timeout=15,
    )


# ── Signal computation ─────────────────────────────────────────────────────

def compute_aggressive_signals(state: dict | None = None) -> dict:
    """Fetch 30-min candles and compute aggressive signals per asset.

    In slow mode (AGGRESSIVE_MODE=slow) signals come from completed multi-hour
    bars instead; see slow_mode.py.
    """
    slow = slow_mode.settings() if slow_mode.enabled() else None
    all_data = fetch_all_intraday(list(AGG_ASSETS.keys()), interval="30m",
                                  lookback_hours=1000 if slow is None else 1400)
    last_seen = (state or {}).get("slow_bars", {})
    current = {}

    for ticker in AGG_ASSETS:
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
                sig = generate_aggressive_signals(
                    sig_df, allow_short=profile["allow_short"],
                    osc_upper=slow["osc_thr"], osc_lower=-slow["osc_thr"])
            else:
                sig = generate_aggressive_signals(df, allow_short=profile["allow_short"])

            last = int(sig["Signal"].iloc[-1])
            prev = int(sig["Signal"].iloc[-2]) if len(sig) >= 2 else last
            action = classify_aggressive_signal(last, prev)
            price = float(df["Close"].iloc[-1])
            osc = float(sig["TwoPole_Osc"].iloc[-1]) if "TwoPole_Osc" in sig.columns else 0.0
            pyramid = int(sig["Pyramid"].iloc[-1]) if "Pyramid" in sig.columns else 0
            prev_pyramid = int(sig["Pyramid"].iloc[-2]) if len(sig) >= 2 and "Pyramid" in sig.columns else pyramid

            current[ticker] = {
                "signal": last,
                "action": action,
                "price": price,
                "osc": osc,
                "pyramid": pyramid,
                "pyramid_added": pyramid > prev_pyramid,  # fresh pyramid this bar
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
                  pyramid_state: dict, all_open_positions: dict | None = None,
                  extra_exits: dict | None = None,
                  blocked: dict | None = None,
                   cooldown: dict | None = None,
                  slow: dict | None = None,
                  time_exits: dict | None = None) -> list[dict]:
    """Decide trades, including pyramid adds on existing winners.

    `open_positions` is this bot's OWN tracked/owned positions (used for
    closes and pyramid adds). `all_open_positions` is every position
    currently open on the exchange account, regardless of which bot owns
    it — used to avoid opening a new position in a coin another bot
    already holds. Defaults to `open_positions` for backward compatibility.
    """
    trades = []
    extra_exits = extra_exits or {}   # {coin: reason} protective exits
    cooldown = cooldown or {}
    time_exits = time_exits or {}     # slow mode: {coin: reason} time-stop exits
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
        if slow is None and ((is_long and sig_val != 1) or (is_short and sig_val != -1)):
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
        elif hl_coin in time_exits:
            trades.append({
                "ticker": ticker, "hl_coin": hl_coin,
                "action": "close",
                "side": "long" if is_long else "short",
                "size": pos["size"],
                "reason": time_exits[hl_coin],
            })

    closes = {t["hl_coin"] for t in trades if t["action"] == "close"}
    remaining = {c: p for c, p in open_positions.items() if c not in closes}

    # Pyramid adds on existing winners — these don't count toward max_positions
    for ticker, info in signals.items():
        hl_coin = HL_SYMBOL_MAP[ticker]
        if hl_coin not in remaining:
            continue
        if not info.get("pyramid_added"):
            continue
        # Limit pyramid count
        current_pyramid = pyramid_state.get(hl_coin, 0)
        if current_pyramid >= 2:
            continue
        side = "long" if remaining[hl_coin]["size"] > 0 else "short"
        trades.append({
            "ticker": ticker, "hl_coin": hl_coin,
            "action": f"pyramid_{side}",
            "side": side,
            "reason": f"pyramid add #{current_pyramid + 1} (osc re-entry)",
        })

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


def execute_trade(info, exchange, trade: dict, capital: float, leverage: float,
                  size_mult: float = 1.0) -> dict:
    coin = trade["hl_coin"]
    if trade["action"] == "close":
        resp = close_position(info, exchange, coin, trade["size"])
        return _parse_response(trade, resp, info, coin)

    mid = get_mid_price(info, coin)
    # Pyramid adds use smaller size
    size_pct = PYRAMID_SIZE_PCT if trade["action"].startswith("pyramid_") else POSITION_SIZE_PCT
    notional = capital * size_pct * leverage * size_mult
    raw_size = notional / mid
    sz_decimals = get_size_decimals(info, coin)
    size = round_size(raw_size, sz_decimals)
    if size <= 0:
        return {**trade, "status": "skipped", "reason": "Size rounded to zero"}

    try:
        exchange.update_leverage(int(leverage), coin, True)
    except Exception as e:
        print(f"Leverage warning for {coin}: {e}")

    is_buy = trade["action"] in ("open_long", "pyramid_long")
    resp = exchange.market_open(coin, is_buy, size)
    return _parse_response(trade, resp, info, coin)


# ── Guardrails ──────────────────────────────────────────────────────────────

def kill_switch_off() -> bool:
    return os.environ.get("AGGRESSIVE_KILL_SWITCH", "ON").upper() == "OFF"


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
        update["halt_reason"] = f"Aggressive DD {dd:.2f}% exceeded {-threshold}%"
        return True, update
    return False, update


# ── Main ────────────────────────────────────────────────────────────────────

def main():
    print(f"Aggressive executor started at {dt.datetime.now(dt.UTC).isoformat()}")
    if EXTRA_ASSETS:
        print(f"Extra coins enabled: {sorted(t.split('-')[0] for t in EXTRA_ASSETS)}")
    pp_over = profit_protection.apply_overrides("AGG_")
    if pp_over:
        print(f"Aggressive profit-protection overrides in use: {profit_protection.settings()}")

    if kill_switch_off():
        print("Aggressive KILL_SWITCH is OFF — halting")
        sys.exit(0)

    try:
        info, exchange, address = get_client()
    except Exception as e:
        print(f"Client init failed: {e}")
        _send_email([], f"AGGRESSIVE CLIENT INIT FAILED: {e}")
        sys.exit(1)
    wallet_alert(info, address, notify=False)   # the intraday bot sends the email; this just logs it

    state = load_state()
    equity = get_account_equity(info, address)
    threshold = float(os.environ.get("AGGRESSIVE_DD_PCT", "3"))
    today = dt.date.today().isoformat()
    was_halted = state.get("halted_today") == today
    halted, state_update = check_daily_drawdown(state, equity, threshold)
    state.update(state_update)
    entries_halted = halted or was_halted
    if entries_halted:
        print(f"Entries halted today: {state.get('halt_reason')} — exits and stops still run")
        if halted and not was_halted:     # one email, when it first trips
            _send_email([], f"Aggressive: new entries halted — {state_update.get('halt_reason')}. "
                            "Exits and stops still run.")

    slow = slow_mode.settings() if slow_mode.enabled() else None
    if slow:
        print(f"SLOW MODE on: {slow}")
    signals = compute_aggressive_signals(state)
    open_positions = get_open_positions(info, address)
    capital = float(os.environ.get("AGGRESSIVE_CAPITAL", "3000"))
    max_positions = int(os.environ.get("AGGRESSIVE_MAX_POSITIONS", "4"))

    # Filter assets to those listed on this Hyperliquid environment
    mids = info.all_mids()
    available = set(mids.keys())
    signals = {t: s for t, s in signals.items() if HL_SYMBOL_MAP[t] in available}
    skipped = [t for t in AGG_ASSETS if t not in signals]
    if skipped:
        print(f"Skipping unavailable assets on this env: {skipped}")

    # Ownership tracking with stale-position reconciliation
    owned_coins = set(state.get("owned_coins", []))
    stale_owned = owned_coins - set(open_positions.keys())
    if stale_owned:
        print(f"Dropping stale owned coins (no position on exchange): {stale_owned}")
        owned_coins -= stale_owned

    managed_positions = {c: p for c, p in open_positions.items() if c in owned_coins}

    # Per-coin pyramid state (persisted across runs)
    pyramid_state = state.get("pyramid_state", {})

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

    opened_at = state.get("opened_at", {})
    time_stop = {}
    if slow:
        now_ts = slow_mode.utc_now()
        for coin in managed_positions:
            opened_at.setdefault(coin, now_ts.isoformat())
        time_stop = slow_mode.time_exits(managed_positions, opened_at, now_ts, slow["max_hold_h"])
        for coin, why in time_stop.items():
            print(f"Slow mode: closing {coin} — {why}")

    trades = decide_trades(signals, managed_positions, max_positions, pyramid_state,
                            all_open_positions=open_positions,
                            extra_exits=extra_exits, blocked=blocked,
                            cooldown=cooldowns, slow=slow, time_exits=time_stop)
    if entries_halted:
        trades = halt_guard.exits_only(trades)
    trades = apply_exposure_cap(trades, open_positions, equity, info)
    print("Signals: " + profit_protection.summarize_signals(
        signals, HL_SYMBOL_MAP, open_positions, blocked, cooldowns))
    print(f"Decided on {len(trades)} aggressive trade(s) (own {len(owned_coins)} position(s))")

    results = []
    for trade in trades:
        # Aggressive leverage: 4x for large cap (capped at 3x by HL), 1.5x for mid cap
        profile = get_asset_profile(trade["ticker"])
        leverage = min(4.0, profile["max_bull_leverage"] * 1.33)  # bumped from standard
        # Large caps (BTC/ETH) trade at 3x leverage, which made them ~2x the size
        # of mid-cap trades. Scale their notional down (default 0.5 => ~same as mid caps).
        size_mult = LARGE_CAP_SIZE_MULT if profile is ASSET_PROFILES["large_cap"] else 1.0
        result = execute_trade(info, exchange, trade, capital, leverage, size_mult)
        results.append(result)
        print(f"  {result['ticker']} {result['action']}: {result.get('status')}{error_text(result)}")

        if result.get("status") == "filled":
            coin = result["hl_coin"]
            if result["action"] == "close":
                owned_coins.discard(coin)
                opened_at.pop(coin, None)
                pyramid_state.pop(coin, None)
                peaks.pop(coin, None)
                profit_protection.register_stopout(
                    cooldowns, coin, managed_positions.get(coin), mids,
                    bool(trade.get("protect")))
                if trade.get("protect"):
                    blocked[coin] = 1 if trade.get("side") == "long" else -1
            elif result["action"].startswith("pyramid_"):
                pyramid_state[coin] = pyramid_state.get(coin, 0) + 1
            else:
                owned_coins.add(coin)
                opened_at[coin] = dt.datetime.now(dt.UTC).replace(tzinfo=None).isoformat()
                pyramid_state[coin] = 0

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
    state["pyramid_state"] = pyramid_state
    state["peaks"] = {c: v for c, v in peaks.items() if c in owned_coins}
    state["protect_block"] = blocked
    state["opened_at"] = {c: t for c, t in opened_at.items() if c in owned_coins}
    if slow:
        state["slow_bars"] = {t: s.get("bar_ts") for t, s in signals.items() if s.get("bar_ts")}
    state["cooldowns"] = profit_protection.active_cooldowns(cooldowns)
    latest = get_open_positions(info, address)
    state["open_positions"] = {c: p for c, p in latest.items() if c in owned_coins}
    state["last_signals"] = signals
    save_state(state)

    summary = f"{len(results)} aggressive trade(s) | Equity: ${equity:,.2f}"
    if results:
        _send_email(results, summary)
        _send_telegram(results, summary)
    print("Done")


if __name__ == "__main__":
    main()

