# Stop levels for open positions

ATR = average true range (14) of the bot's own closed bars, as the bots compute it. The hard stop closes a position that is down that many ATRs from ITS ENTRY; the bot checks it once an hour on the exchange mid price and closes at market. There is no stop order on Hyperliquid itself. Break-even and trailing only switch on after the position has first been that far in profit.

## BTC short, entry 44261, price now 46138 (+4.24% against)

| view | ATR | ATR % of price | hard stop price | distance to stop | P&L in ATRs (+ = in profit) | stop fired? |
|---|---:|---:|---:|---:|---:|---|
| 4h bars, hard stop 3 ATR (BE 0.6 / trail 1.5) | 1082.9 | 2.35% | 47510 | +2.97% of price | -1.73 | no |
| 2h bars, hard stop 6 ATR (BE 1.2 / trail 3.0) | 742.45 | 1.61% | 48716 | +5.59% of price | -2.53 | no |

Range of the last 7 days: 42489 to 48700.

## NEAR short, entry 2.2377, price now 2.375 (+6.14% against)

| view | ATR | ATR % of price | hard stop price | distance to stop | P&L in ATRs (+ = in profit) | stop fired? |
|---|---:|---:|---:|---:|---:|---|
| 4h bars, hard stop 3 ATR (BE 0.6 / trail 1.5) | 0.068692 | 2.89% | 2.4438 | +2.90% of price | -2.00 | no |
| 2h bars, hard stop 6 ATR (BE 1.2 / trail 3.0) | 0.046184 | 1.94% | 2.5148 | +5.89% of price | -2.97 | no |

Range of the last 7 days: 2.1193 to 2.5986.
