"""
backtest_pp.py — how should profit be protected?

Replays the aggressive bot (slow mode: 4h bars, thr 0.75, 96h time stop, 240h trend gate, VVV excluded, 4 slots)
and the intraday bot (slow mode: 4h bars, thr 0.75, 240h gate, flip exit kept, 3 ATR stop, 2 slots) with
different profit-protection settings (PP_BE_ATR / PP_TRAIL_ATR / PP_TRAIL_DIST_ATR) and with an added
partial take-profit (close part of the position once it is up N ATRs, let the rest run).
Rows show net $ at $100/position, profit factor, average winner, max drawdown and three time slices.

NOTE: the replay checks stops once per 4h bar; the live bots check every 30-60 min, so tighter stops
work a little better live than here.

    python backtest_pp.py [--synthetic] [--out results_pp]
"""

import argparse
import os
import sys
import itertools

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
from backtest_replay import Rules, build_market, simulate, stats, fmt

THR = 0.75
CURRENT = dict(be_atr=1.0, trail_atr=2.0, trail_dist=1.0)


def positions_view(tr):
    """Merge partial exits into one row per position so trade counts / win% stay meaningful."""
    if tr.empty:
        return tr
    g = tr.groupby(["coin", "side", "open"], as_index=False).agg(
        pnl=("pnl", "sum"), close=("close", "max"), hours=("hours", "max"))
    return g


def thirds(tr, mk):
    idx = mk["index"]
    lo = idx[min(br.WARMUP, len(idx) - 1)]
    span = (idx[-1] - lo) / 3
    c1, c2 = lo + span, lo + 2 * span
    return [stats(tr[tr.close < c1])["net"], stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"],
            stats(tr[tr.close >= c2])["net"]]


def rules_for(bot, pp, tp=0.0, frac=0.5):
    gate = dict(trend_bars=60, gate_longs=True, gate_shorts=True)   # 240h / 4h bars
    if bot == "aggressive":
        return Rules("a", trail_only=True, max_hold_h=96, exclude=("VVV",), max_positions=4,
                     pp=pp, tp_atr=tp, tp_frac=frac, **gate)
    return Rules("i", max_positions=2, pp={"hard_stop_atr": 3.0, **pp}, tp_atr=tp, tp_frac=frac, **gate)


def label(be, tr_, td, tp, frac):
    s = f"BE {be:g} / trail {tr_:g} / dist {td:g}" if tr_ else f"BE {be:g} / trail off"
    if tp:
        s += f" + take {int(frac * 100)}% at {tp:g} ATR"
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_pp")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw30.items()}
    mk_a = build_market(raw30, factor=8, osc_upper=THR, osc_lower=-THR)
    mk_i = bi.build_market_i(raw1h, hours=4, osc_upper=THR, osc_lower=-THR)
    markets = {"aggressive": mk_a, "intraday": mk_i}

    combos = []
    for be, tr_, td in itertools.product((0.6, 1.0), (1.0, 1.5, 2.0, 0), (0.5, 0.75, 1.0)):
        if tr_ == 0 and td != 1.0:
            continue
        combos.append((be, tr_, td, 0.0, 0.5))
    for tp in (1.0, 1.5, 2.0):
        for be, tr_, td in ((1.0, 2.0, 1.0), (0.6, 1.2, 0.6), (0.6, 1.5, 0.75)):
            combos.append((be, tr_, td, tp, 0.5))
    rows = []
    for bot, mk in markets.items():
        print(f"== {bot}", flush=True)
        for be, tr_, td, tp, frac in combos:
            pp = {"be_atr": be, "trail_atr": tr_, "trail_dist": td}
            tr = simulate(mk, rules_for(bot, pp, tp, frac))
            pv = positions_view(tr)
            s = stats(pv)
            t = thirds(pv, mk)
            wins = pv[pv.pnl > 0].pnl.mean() if len(pv) and (pv.pnl > 0).any() else 0.0
            rows.append({"bot": bot, "setting": label(be, tr_, td, tp, frac), "be": be, "trail": tr_,
                         "dist": td, "tp": tp, **s, "avg_win": wins, "t1": t[0], "t2": t[1], "t3": t[2],
                         "worst": min(t), "current": (be, tr_, td, tp) == (1.0, 2.0, 1.0, 0.0)})
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L = ["# Profit protection settings\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; slow-mode rules as live. BE = break-even activation (ATRs), "
         "trail = trailing activation, dist = trailing distance behind the best price. Partial take-profit closes half "
         "once up N ATRs. Thirds = three equal time slices. The replay checks stops once per 4h bar (live checks every "
         "30-60 min). ~100 days of one market regime: a plateau of similar rows is evidence, one bright row is not.\n"]
    for bot in markets:
        d = df[df.bot == bot].sort_values("net", ascending=False)
        cur = df[(df.bot == bot) & df.current].iloc[0]
        L += [f"## {bot}  (current settings: {fmt(cur.net)}, PF {cur.pf:.2f})\n",
              "| setting | net | trades | win% | PF | avg win | max DD | 1/3 | 2/3 | 3/3 |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for _, x in d.head(14).iterrows():
            tag = " **(current)**" if x.current else ""
            L.append(f"| {x.setting}{tag} | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | {fmt(x.avg_win)} | "
                     f"{x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
        if not d.head(14).current.any():
            x = cur
            L.append(f"| {x.setting} **(current)** | {fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | {fmt(x.avg_win)} | "
                     f"{x.dd:.0f} | {fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
        L.append("")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
