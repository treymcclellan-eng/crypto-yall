# Faster oscillator: the last 14 days

Intraday bot rules (4h bars, 240h gate, flip exit, 2 slots, live protection, pullback on). Trades opened since 2026-12-01 12:00 UTC, P&L at $100/position (fees and slippage included). Times are UTC. Whole-history replay, so positions carry over correctly. Small sample: two weeks is a handful of trades.

## Summary

| setup | trades opened | closed P&L | still open (unrealized, all open) | wins / losses |
|---|---:|---:|---:|---:|
| live: cutoff 0.1, SMA 20 | 9 | -3.94 | +0.00 | 2 / 7 |
| cutoff 0.3, SMA 6 | 12 | +11.89 | -0.01 | 6 / 5 |
| cutoff 0.3, SMA 10 | 9 | +7.32 | +0.00 | 5 / 4 |
| cutoff 0.5, SMA 6 | 14 | +30.88 | -0.01 | 8 / 5 |
| cutoff 0.2, SMA 14 | 7 | +11.97 | +0.00 | 3 / 4 |
| thr 1.0: cutoff 0.1, SMA 10 | 7 | +7.28 | +0.00 | 3 / 4 |

## live: cutoff 0.1, SMA 20

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| HYPE | short | 12-03 20:00 | 12-04 12:00 | -0.43 | break-even stop |
| SOL | short | 12-03 20:00 | 12-05 00:00 | +13.27 | trailing stop |
| NEAR | short | 12-05 00:00 | 12-05 20:00 | +6.83 | trailing stop |
| VVV | short | 12-08 04:00 | 12-09 16:00 | -2.77 | break-even stop |
| SOL | short | 12-08 16:00 | 12-09 16:00 | -6.96 | signal |
| AVAX | short | 12-10 12:00 | 12-10 20:00 | -0.06 | break-even stop |
| VVV | short | 12-11 12:00 | 12-13 08:00 | -8.45 | signal |
| HYPE | short | 12-11 12:00 | 12-13 20:00 | -4.62 | break-even stop |
| LINK | short | 12-15 04:00 | 12-15 12:00 | -0.75 | break-even stop |

## cutoff 0.3, SMA 6

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| ETH | short | 12-02 00:00 | 12-02 20:00 | -0.99 | signal |
| AVAX | short | 12-02 00:00 | 12-03 00:00 | +1.89 | signal |
| HYPE | short | 12-04 12:00 | 12-05 00:00 | +1.81 | trailing stop |
| VVV | short | 12-06 12:00 | 12-07 08:00 | -5.27 | break-even stop |
| HYPE | short | 12-07 04:00 | 12-08 04:00 | +4.90 | trailing stop |
| BTC | short | 12-07 20:00 | 12-08 08:00 | -0.03 | break-even stop |
| NEAR | short | 12-08 16:00 | 12-09 20:00 | +4.78 | trailing stop |
| XRP | short | 12-10 08:00 | 12-11 16:00 | +5.11 | trailing stop |
| AVAX | short | 12-10 04:00 | 12-11 20:00 | +1.27 | signal |
| LINK | short | 12-12 16:00 | 12-13 08:00 | -0.68 | signal |
| ZEC | short | 12-12 20:00 | 12-13 20:00 | -0.89 | signal |
| HYPE | long | 12-15 16:00 | still open | | |

## cutoff 0.3, SMA 10

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| BTC | short | 12-02 04:00 | 12-02 20:00 | +0.00 | break-even stop |
| AVAX | short | 12-02 04:00 | 12-03 12:00 | +7.58 | trailing stop |
| VVV | short | 12-06 16:00 | 12-07 08:00 | -6.70 | signal |
| NEAR | short | 12-07 08:00 | 12-08 00:00 | -2.47 | break-even stop |
| LINK | short | 12-07 16:00 | 12-08 12:00 | -0.07 | break-even stop |
| ETH | short | 12-08 00:00 | 12-09 12:00 | -0.06 | signal |
| SOL | short | 12-10 08:00 | 12-11 12:00 | +5.16 | trailing stop |
| AVAX | short | 12-10 04:00 | 12-11 20:00 | +1.27 | signal |
| AVAX | short | 12-13 00:00 | 12-15 00:00 | +2.61 | trailing stop |

## cutoff 0.5, SMA 6

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| BTC | short | 12-02 00:00 | 12-03 16:00 | +8.26 | trailing stop |
| SOL | short | 12-04 12:00 | 12-05 00:00 | +13.48 | trailing stop |
| VVV | short | 12-06 08:00 | 12-07 00:00 | -0.21 | break-even stop |
| ZEC | long | 12-06 00:00 | 12-07 04:00 | -3.04 | signal |
| NEAR | short | 12-07 00:00 | 12-08 00:00 | -1.86 | signal |
| XRP | short | 12-08 00:00 | 12-08 12:00 | -1.74 | signal |
| SOL | short | 12-07 04:00 | 12-08 16:00 | +4.19 | signal |
| AVAX | short | 12-08 20:00 | 12-09 12:00 | +0.34 | signal |
| NEAR | short | 12-08 12:00 | 12-09 16:00 | +2.22 | trailing stop |
| SUI | short | 12-10 00:00 | 12-11 12:00 | +3.72 | trailing stop |
| LINK | short | 12-10 04:00 | 12-11 12:00 | +4.39 | trailing stop |
| LINK | short | 12-12 12:00 | 12-13 08:00 | -0.87 | signal |
| ZEC | short | 12-12 16:00 | 12-13 12:00 | +2.00 | signal |
| HYPE | long | 12-15 16:00 | still open | | |

## cutoff 0.2, SMA 14

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| AVAX | short | 12-02 08:00 | 12-03 12:00 | +7.56 | trailing stop |
| BTC | short | 12-02 08:00 | 12-03 16:00 | +9.01 | trailing stop |
| HYPE | short | 12-07 16:00 | 12-08 12:00 | -0.83 | break-even stop |
| SOL | short | 12-08 04:00 | 12-09 12:00 | -2.47 | signal |
| ETH | short | 12-08 12:00 | 12-09 16:00 | -4.81 | signal |
| SOL | short | 12-10 12:00 | 12-11 12:00 | +4.12 | trailing stop |
| BTC | short | 12-10 16:00 | 12-12 04:00 | -0.63 | break-even stop |

## thr 1.0: cutoff 0.1, SMA 10

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| AVAX | short | 12-02 12:00 | 12-03 12:00 | +8.15 | trailing stop |
| BTC | short | 12-02 08:00 | 12-03 16:00 | +9.01 | trailing stop |
| ZEC | short | 12-05 16:00 | 12-09 16:00 | -0.74 | break-even stop |
| SUI | short | 12-08 08:00 | 12-09 16:00 | -3.01 | break-even stop |
| HYPE | short | 12-11 04:00 | 12-12 00:00 | -1.05 | break-even stop |
| VVV | short | 12-11 08:00 | 12-13 08:00 | -9.82 | signal |
| VVV | short | 12-14 20:00 | 12-15 04:00 | +4.73 | trailing stop |
