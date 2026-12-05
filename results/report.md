# Daily bot: does a 4h reversal exit help?

Data: Hyperliquid 1h candles 2026-07-25 to 2026-12-05 (~133 days), 11 coins. $100 per trade, fees+slippage included.
Small sample: the daily bot trades rarely, so one or two trades can swing every number here.

| variant | trades | total $ | win % | profit factor | avg $/trade | worst $ | 1st half $ | 2nd half $ |
|---|---|---|---|---|---|---|---|---|
| baseline (daily bot as is) | 24 | -47.62 | 38% | 0.62 | -1.98 | -26.63 | +33.65 | -81.28 |
| +4h reversal exit, trend agrees (planned default) | 26 | +44.42 | 42% | 1.79 | +1.71 | -9.69 | +51.83 | -7.41 |
| +4h reversal exit, signal only | 26 | +40.87 | 31% | 2.38 | +1.57 | -8.92 | +61.82 | -20.95 |
| +4h reversal exit, trend agrees, 2 bars | 26 | +46.74 | 46% | 1.87 | +1.80 | -9.69 | +51.07 | -4.34 |
| +4h reversal exit, signal only, 2 bars | 26 | +43.28 | 46% | 2.69 | +1.66 | -8.75 | +60.93 | -17.65 |
| +4h reversal exit, thr 1.0, trend agrees | 26 | +25.58 | 38% | 1.35 | +0.98 | -19.42 | +47.81 | -22.23 |

## Baseline daily-bot trades (what actually happened in the replay)

| coin | side | opened | closed | hours | P&L $ | exit |
|---|---|---|---|---|---|---|
| VVV-USD | long | 08-15 00:00 | 08-17 00:00 | 48 | -3.16 | daily signal exit |
| HYPE32196-USD | long | 08-15 00:00 | 08-18 00:00 | 72 | +5.09 | daily signal exit |
| ETH-USD | long | 08-11 00:00 | 08-20 00:00 | 216 | +20.24 | daily signal exit |
| VVV-USD | long | 08-18 00:00 | 08-29 00:00 | 264 | +20.82 | protection: trailing stop |
| BTC-USD | short | 09-15 00:00 | 09-19 00:00 | 96 | -3.60 | protection: break-even stop |
| SOL-USD | short | 09-15 00:00 | 09-19 00:00 | 96 | -10.06 | protection: break-even stop |
| LINK-USD | short | 09-05 00:00 | 09-19 00:00 | 336 | -5.21 | protection: break-even stop |
| ETH-USD | short | 09-18 00:00 | 09-20 00:00 | 48 | -7.72 | daily signal exit |
| SUI20947-USD | long | 09-20 00:00 | 09-24 00:00 | 96 | +11.66 | protection: trailing stop |
| HYPE32196-USD | long | 09-19 00:00 | 09-25 00:00 | 144 | -0.68 | protection: break-even stop |
| AVAX-USD | short | 10-10 00:00 | 10-17 00:00 | 168 | +3.56 | daily signal exit |
| LINK-USD | short | 10-09 00:00 | 10-17 00:00 | 192 | +2.71 | daily signal exit |
| ZEC-USD | short | 10-06 00:00 | 10-23 00:00 | 408 | +8.87 | daily signal exit |
| VVV-USD | long | 10-22 00:00 | 10-30 00:00 | 192 | -17.50 | daily signal exit |
| ETH-USD | short | 10-11 00:00 | 11-05 00:00 | 600 | +3.14 | protection: trailing stop |
| HYPE32196-USD | long | 10-30 00:00 | 11-06 00:00 | 168 | -14.00 | daily signal exit |
| ZEC-USD | long | 10-29 00:00 | 11-12 00:00 | 336 | -26.63 | daily signal exit |
| AVAX-USD | long | 11-13 00:00 | 11-14 00:00 | 24 | -1.67 | daily signal exit |
| VVV-USD | long | 11-19 00:00 | 11-21 00:00 | 48 | -4.54 | daily signal exit |
| SOL-USD | long | 11-29 00:00 | 11-30 00:00 | 24 | +1.09 | daily signal exit |
| VVV-USD | long | 11-22 00:00 | 12-01 00:00 | 216 | -2.43 | protection: break-even stop |
| SOL-USD | long | 12-01 00:00 | 12-02 00:00 | 24 | -0.24 | daily signal exit |
| LINK-USD | long | 11-28 00:00 | 12-05 00:00 | 168 | -19.42 | protection: hard stop |
| HYPE32196-USD | long | 12-05 00:00 | 12-05 12:00 | 12 | -7.96 | still open (marked) |

## Where the guard fired (+4h reversal exit, trend agrees (planned default))

| coin | side | opened | closed | hours | P&L $ |
|---|---|---|---|---|---|
| SOL-USD | short | 09-15 00:00 | 09-17 16:00 | 64 | +1.13 |
| LINK-USD | short | 09-05 00:00 | 09-18 04:00 | 316 | -1.19 |
| BTC-USD | short | 09-15 00:00 | 09-18 04:00 | 76 | +0.96 |
| ETH-USD | short | 09-18 00:00 | 09-18 04:00 | 4 | -1.42 |
| AVAX-USD | short | 10-10 00:00 | 10-11 20:00 | 44 | -5.57 |
| ZEC-USD | short | 10-06 00:00 | 10-12 08:00 | 152 | +1.23 |
| VVV-USD | long | 10-22 00:00 | 10-24 08:00 | 56 | -9.69 |
| ZEC-USD | long | 10-29 00:00 | 10-30 00:00 | 24 | -6.78 |
| HYPE32196-USD | long | 10-30 00:00 | 11-04 04:00 | 124 | -7.14 |
| AVAX-USD | long | 11-13 00:00 | 11-13 04:00 | 4 | -3.68 |
| VVV-USD | long | 11-19 00:00 | 11-20 16:00 | 40 | -8.92 |
| SOL-USD | long | 11-29 00:00 | 11-29 04:00 | 4 | -0.37 |
| VVV-USD | long | 11-22 00:00 | 11-30 08:00 | 200 | +0.96 |
| LINK-USD | long | 11-28 00:00 | 11-30 20:00 | 68 | -4.15 |
| HYPE32196-USD | long | 12-05 00:00 | 12-05 00:00 | 0 | -0.11 |
