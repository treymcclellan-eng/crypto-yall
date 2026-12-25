# Trade review

Times UTC. Prices are 30-minute bars from Hyperliquid. P&L is price move x size, before fees and funding. 'Best' and 'worst' use bar highs and lows, so they are the extreme prices touched.

## NEAR short: 12-18 14:05 to 12-22 09:35 (92h), entry 2.2377, size 200.6

| point | price | when (UTC) | move | P&L |
|---|---:|---|---:|---:|
| best | 2.0769 | 12-22 07:00 | +7.19% | $+32.26 |
| at close | 2.1285 | 12-22 09:30 | +4.88% | $+21.91 |
| worst | 2.4642 | 12-19 05:30 | -10.12% | $-45.44 |

| bot setup | ATR at entry | best move in ATRs | break-even needs | trailing needs | what the rules would have done |
|---|---:|---:|---:|---:|---|
| aggressive live (2h bars, BE 1.2 / trail 3.0 / dist 1.0 / hard 6) | 1.95% | +3.7 | +1.2 ATR (2.3%) | +3 ATR (5.9%) | trailing stop (best +3.4 ATR, gave back 1 ATR) at 12-22 09:00, price 2.1418, P&L $+19.24 |
| intraday / daily (4h bars, BE 0.6 / trail 1.5 / dist 0.5 / hard 3) | 2.97% | +2.4 | +0.6 ATR (1.8%) | +1.5 ATR (4.4%) | hard stop (3 ATR) at 12-19 02:30, price 2.438, P&L $-40.18 |

## NEAR short: 12-23 16:15 to 12-25 08:15 (40h), entry 2.1406, size 209.8

| point | price | when (UTC) | move | P&L |
|---|---:|---|---:|---:|
| best | 2.1388 | 12-23 16:00 | +0.08% | $+0.38 |
| at close | 2.2928 | 12-25 08:00 | -7.11% | $-31.93 |
| worst | 2.2928 | 12-25 08:00 | -7.11% | $-31.93 |

| bot setup | ATR at entry | best move in ATRs | break-even needs | trailing needs | what the rules would have done |
|---|---:|---:|---:|---:|---|
| aggressive live (2h bars, BE 1.2 / trail 3.0 / dist 1.0 / hard 6) | 2.39% | +0.0 | +1.2 ATR (2.9%) | +3 ATR (7.2%) | no protective exit |
| intraday / daily (4h bars, BE 0.6 / trail 1.5 / dist 0.5 / hard 3) | 3.42% | +0.0 | +0.6 ATR (2.1%) | +1.5 ATR (5.1%) | no protective exit |

## BTC short: 12-18 10:05 to 12-22 10:05 (96h), entry 44261, size 0.01014

| point | price | when (UTC) | move | P&L |
|---|---:|---|---:|---:|
| best | 43804 | 12-18 13:30 | +1.03% | $+4.63 |
| at close | 45487 | 12-22 10:00 | -2.77% | $-12.43 |
| worst | 47468 | 12-19 08:00 | -7.25% | $-32.52 |

| bot setup | ATR at entry | best move in ATRs | break-even needs | trailing needs | what the rules would have done |
|---|---:|---:|---:|---:|---|
| aggressive live (2h bars, BE 1.2 / trail 3.0 / dist 1.0 / hard 6) | 1.62% | +0.6 | +1.2 ATR (1.9%) | +3 ATR (4.9%) | no protective exit |
| intraday / daily (4h bars, BE 0.6 / trail 1.5 / dist 0.5 / hard 3) | 2.40% | +0.4 | +0.6 ATR (1.4%) | +1.5 ATR (3.6%) | no protective exit |

## BTC long: 12-24 00:23 to 12-25 00:23 (24h), entry 47092, size 0.01911

| point | price | when (UTC) | move | P&L |
|---|---:|---|---:|---:|
| best | 49945 | 12-24 16:00 | +6.06% | $+54.52 |
| at close | 49170 | 12-25 00:00 | +4.41% | $+39.71 |
| worst | 46915 | 12-24 01:00 | -0.38% | $-3.38 |

| bot setup | ATR at entry | best move in ATRs | break-even needs | trailing needs | what the rules would have done |
|---|---:|---:|---:|---:|---|
| aggressive live (2h bars, BE 1.2 / trail 3.0 / dist 1.0 / hard 6) | 1.38% | +4.4 | +1.2 ATR (1.7%) | +3 ATR (4.1%) | trailing stop (best +4.1 ATR, gave back 1 ATR) at 12-24 18:00, price 48899, P&L $+34.53 |
| intraday / daily (4h bars, BE 0.6 / trail 1.5 / dist 0.5 / hard 3) | 2.12% | +2.9 | +0.6 ATR (1.3%) | +1.5 ATR (3.2%) | trailing stop (best +2.7 ATR, gave back 0.5 ATR) at 12-24 18:00, price 48899, P&L $+34.53 |
