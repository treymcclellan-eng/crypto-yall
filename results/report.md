# What the live rules say the bots should have done in the last 7 days

Data ends 2026-12-08 11:30 UTC; window starts 2026-12-01 11:00 UTC. $100 per trade, fees+slippage included. Times are when each 4h bar CLOSED (UTC); the live bots act on the first run after that. Position slots and ownership by other bots are simplified, so a taken/not-taken label is a guide, not a certainty.

## Aggressive bot (slow mode)

**Trades the rules say should have opened since 2026-12-01 11:00 UTC: 3**

| coin | side | opened (UTC) | closed (UTC) | P&L $ at $100 | exit |
|---|---|---|---|---:|---|
| AVAX | short | 12-03 04:00 | 12-03 16:00 | +1.72 | trailing stop |
| SUI | short | 12-03 08:00 | 12-03 16:00 | -3.81 | break-even stop |
| NEAR | short | 12-05 00:00 | 12-05 20:00 | +6.83 | trailing stop |

Fresh entry signals in the window: 13

| bar (UTC) | coin | side | outcome |
|---|---|---|---|
| 12-02 20:00 | SOL | short | blocked: trend gate |
| 12-03 00:00 | HYPE | short | blocked: trend gate |
| 12-03 04:00 | AVAX | short | TAKEN |
| 12-03 04:00 | ZEC | short | blocked: trend gate |
| 12-03 08:00 | NEAR | short | blocked: trend gate |
| 12-03 08:00 | SUI | short | TAKEN |
| 12-05 00:00 | NEAR | short | TAKEN |
| 12-06 00:00 | ZEC | short | blocked: trend gate |
| 12-07 08:00 | BTC | long | blocked: trend gate |
| 12-07 08:00 | ETH | long | blocked: trend gate |
| 12-07 08:00 | XRP | long | blocked: trend gate |
| 12-07 12:00 | LINK | long | blocked: trend gate |
| 12-08 04:00 | VVV | short | blocked: coin excluded |

## Intraday bot (slow mode)

**Trades the rules say should have opened since 2026-12-01 11:00 UTC: 2**

| coin | side | opened (UTC) | closed (UTC) | P&L $ at $100 | exit |
|---|---|---|---|---:|---|
| NEAR | short | 12-05 00:00 | 12-05 20:00 | +6.83 | trailing stop |
| VVV | short | 12-08 04:00 | still open | | |

Fresh entry signals in the window: 12

| bar (UTC) | coin | side | outcome |
|---|---|---|---|
| 12-02 20:00 | SOL | short | blocked: trend gate |
| 12-03 00:00 | HYPE | short | blocked: trend gate |
| 12-03 04:00 | ZEC | short | blocked: trend gate |
| 12-03 08:00 | NEAR | short | blocked: trend gate |
| 12-05 00:00 | NEAR | short | TAKEN |
| 12-06 00:00 | ZEC | short | blocked: trend gate |
| 12-07 04:00 | SUI | long | blocked: trend gate |
| 12-07 08:00 | BTC | long | blocked: trend gate |
| 12-07 08:00 | ETH | long | blocked: trend gate |
| 12-07 08:00 | XRP | long | blocked: trend gate |
| 12-07 12:00 | LINK | long | blocked: trend gate |
| 12-08 04:00 | VVV | short | TAKEN |

## Daily bot (with the 4h reversal exit)

**Trades the rules say should have opened since 2026-12-01 11:00 UTC: 2**

| coin | side | opened (UTC) | closed (UTC) | P&L $ at $100 | exit |
|---|---|---|---|---:|---|
| HYPE32196-USD | long | 12-05 00:00 | 12-05 00:00 | -0.11 | 4h reversal exit |
| ZEC-USD | long | 12-08 00:00 | 12-08 00:00 | -0.11 | 4h reversal exit |

Note: the daily replay ignores coins held by the other bots, so it can show trades the live daily bot would have skipped.
