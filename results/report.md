# Trade review

Times UTC. Prices are 30-minute bars from Hyperliquid. P&L is price move x size, before fees and funding. 'Best' and 'worst' use bar highs and lows, so they are the extreme prices touched.

## BTC long: 12-26 00:23 to 12-28 12:30 (60h), entry 49758, size 0.01808

| point | price | when (UTC) | move | P&L |
|---|---:|---|---:|---:|
| best | 50381 | 12-27 17:30 | +1.25% | $+11.26 |
| at close | 48247 | 12-28 12:30 | -3.04% | $-27.32 |
| worst | 47668 | 12-28 07:30 | -4.20% | $-37.79 |

| bot setup | ATR at entry | best move in ATRs | break-even needs | trailing needs | what the rules would have done |
|---|---:|---:|---:|---:|---|
| aggressive live (2h bars, BE 1.2 / trail 3.0 / dist 1.0 / hard 6) | 1.32% | +1.0 | +1.2 ATR (1.6%) | +3 ATR (3.9%) | no protective exit |
| intraday / daily (4h bars, BE 0.6 / trail 1.5 / dist 0.5 / hard 3) | 1.98% | +0.6 | +0.6 ATR (1.2%) | +1.5 ATR (3.0%) | no protective exit |
