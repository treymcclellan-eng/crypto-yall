"""
backtest_barsize.py — would 1h or 2h signal bars beat the live 4h bars, with today's other settings?

Replays the aggressive bot (thr 0.75, 96h time stop, 240h trend gate, VVV excluded, 4 slots) and the intraday bot
(thr 0.75, 240h gate, flip exit kept, 3 ATR stop, 2 slots) on 1h, 2h and 4h signal bars, using the live profit
protection (BE 0.6 / trail 1.5 / dist 0.5) with pullback entry off and on (1.5 ATR dip, 24h window).
ATR shrinks on shorter bars, so each bar size is also run with the ATR distances scaled by sqrt(4h / bar) so the
stops sit at about the same price distance as on 4h bars.

CAUTION: the replay checks stops once per bar. The live bots check every 30-60 min whatever the bar size, so
the replay flatters short bars on stop checking and understates 4h bars. Judge close calls accordingly.

    python backtest_barsize.py [--synthetic] [--out results_barsize]
"""

import argparse
import math
import os
import sys

import pandas as pd

import backtest_replay as br
import backtest_intraday as bi
from backtest_replay import Rules, build_market, simulate, stats, fmt

THR = 0.75
BAR_HOURS = (1, 2, 4)
PP = {"be_atr": 0.6, "trail_atr": 1.5, "trail_dist": 0.5, "hard_stop_atr": 3.0}


def thirds(tr, mk):
    idx = mk["index"]
    lo = idx[min(br.WARMUP, len(idx) - 1)]
    span = (idx[-1] - lo) / 3
    c1, c2 = lo + span, lo + 2 * span
    return [stats(tr[tr.close < c1])["net"], stats(tr[(tr.close >= c1) & (tr.close < c2)])["net"],
            stats(tr[tr.close >= c2])["net"]]


def pp_for(bar_h, scaled):
    k = math.sqrt(4.0 / bar_h) if scaled else 1.0
    return {"be_atr": PP["be_atr"] * k, "trail_atr": PP["trail_atr"] * k, "trail_dist": PP["trail_dist"] * k,
            "hard_stop_atr": PP["hard_stop_atr"] * k}


def rules_for(bot, bar_h, scaled, pullback):
    gate = dict(trend_bars=int(240 / bar_h), gate_longs=True, gate_shorts=True)
    pb = dict(pb_atr=1.5, pb_bars=int(24 / bar_h)) if pullback else {}
    pp = pp_for(bar_h, scaled)
    if bot == "aggressive":
        return Rules("a", trail_only=True, max_hold_h=96, exclude=("VVV",), max_positions=4, pp=pp, **gate, **pb)
    return Rules("i", max_positions=2, pp=pp, **gate, **pb)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--out", default="results_barsize")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    raw30 = br.synthetic() if a.synthetic else br.fetch_real()
    raw30 = {t: d for t, d in raw30.items() if d is not None and len(d) > br.WARMUP + 50}
    if not raw30:
        sys.exit("no data")
    raw1h = {t: d.resample("1h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last",
                                      "Volume": "sum"}).dropna(subset=["Close"]) for t, d in raw30.items()}
    rows = []
    for bh in BAR_HOURS:
        print(f"== {bh}h bars", flush=True)
        mks = {"aggressive": build_market(raw30, factor=int(bh * 2), osc_upper=THR, osc_lower=-THR),
               "intraday": bi.build_market_i(raw1h, hours=bh, osc_upper=THR, osc_lower=-THR)}
        for bot, mk in mks.items():
            for scaled in (False, True):
                if bh == 4 and scaled:
                    continue
                for pullback in (False, True):
                    tr = simulate(mk, rules_for(bot, bh, scaled, pullback))
                    s = stats(tr)
                    t = thirds(tr, mk)
                    rows.append({"bot": bot, "bar_h": bh, "scaled": scaled, "pullback": pullback, **s,
                                 "t1": t[0], "t2": t[1], "t3": t[2]})
    df = pd.DataFrame(rows)
    df.to_csv(f"{a.out}/matrix.csv", index=False)
    L = ["# Signal bar size: 1h / 2h / 4h\n",
         "$100/position, fees 0.043%/side + 0.01% slippage; thr 0.75, 240h trend gate, live profit protection "
         "(BE 0.6 / trail 1.5 / dist 0.5). 'scaled' = ATR distances multiplied by sqrt(4h/bar) so stops sit at about the "
         "same price distance as on 4h bars. Pullback = 1.5 ATR dip within 24h. Thirds = three equal time slices. "
         "The replay checks stops once per bar, which flatters short bars (live checks every 30-60 min on any bar size). "
         "~100 days of one market regime.\n"]
    for bot in ("aggressive", "intraday"):
        L += [f"## {bot}\n", "| bars | ATR distances | pullback | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for _, x in df[df.bot == bot].iterrows():
            live = " **(live)**" if (x.bar_h == 4 and not x.pullback) else ""
            L.append(f"| {int(x.bar_h)}h{live} | {'scaled' if x.scaled else 'as live'} | {'on' if x.pullback else 'off'} | "
                     f"{fmt(x.net)} | {int(x.n)} | {x.win:.0f} | {x.pf:.2f} | {x.dd:.0f} | "
                     f"{fmt(x.t1)} | {fmt(x.t2)} | {fmt(x.t3)} |")
        L.append("")
    rep = "\n".join(L)
    open(f"{a.out}/report.md", "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main()
