"""
halt_guard.py — what a daily-drawdown halt does.

A halt used to stop a bot completely, including the checks that close positions
(profit protection, stops, time stops, signal exits). That left open positions
unwatched for the rest of the day, which is the opposite of protection. Now a
halt blocks NEW positions only; exits keep running. One email is sent when the
halt first trips (not one every 30 minutes).
"""


def exits_only(trades: list) -> list:
    """Keep only trades that reduce risk (closes). Drops opens and pyramids."""
    return [t for t in trades if t.get("action") == "close"]
