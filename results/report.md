# Stop levels for open positions

ATR = average true range (14) of the bot's own closed bars, as the bots compute it. The hard stop closes a position that is down that many ATRs from ITS ENTRY; the bot checks it once an hour on the exchange mid price and closes at market. There is no stop order on Hyperliquid itself. Break-even and trailing only switch on after the position has first been that far in profit.

## BTC long, entry 49758, price now 48215 (+3.10% against)

| view | ATR | ATR % of price | hard stop price | distance to stop | P&L in ATRs (+ = in profit) | stop fired? |
|---|---:|---:|---:|---:|---:|---|
| 4h bars, hard stop 3 ATR (BE 0.6 / trail 1.5) | 820.74 | 1.70% | 47296 | +1.91% of price | -1.88 | no |
| 2h bars, hard stop 6 ATR (BE 1.2 / trail 3.0) | 541.13 | 1.12% | 46511 | +3.53% of price | -2.85 | no |

Range of the last 7 days: 44456 to 50665.
