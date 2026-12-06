# Aggressive bot: does a reversal exit help slow mode?

$100/position, fees 0.043%/side + 0.01% slippage, VVV excluded, 96h time stop, 240h both-way trend gate. Thirds = three equal time slices. ~100 days of one market regime: look for the same direction across rows and thirds, not one bright cell.

## 4h thr0.75 (live)

| variant | net | vs current | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| current slow mode (no reversal exit) | +98.90 | +0.00 | 49 | 61 | 2.79 | 22 | +30.80 | +43.48 | +24.63 |
| + exit on opposite signal | +98.90 | +0.00 | 49 | 61 | 2.79 | 22 | +30.80 | +43.48 | +24.63 |
| + exit on opposite signal, trend crossed | +98.90 | +0.00 | 49 | 61 | 2.79 | 22 | +30.80 | +43.48 | +24.63 |
| + exit when signal leaves (flat/opp) | +66.37 | -32.53 | 50 | 52 | 1.92 | 24 | +23.03 | +36.32 | +7.02 |
| + exit when signal leaves, trend crossed | +75.80 | -23.11 | 50 | 58 | 2.13 | 24 | +31.28 | +37.49 | +7.02 |

## 4h thr0.5

| variant | net | vs current | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| current slow mode (no reversal exit) | +6.42 | +0.00 | 60 | 53 | 1.05 | 64 | +4.76 | +9.14 | -7.48 |
| + exit on opposite signal | +20.80 | +14.38 | 61 | 54 | 1.17 | 59 | +4.76 | +14.11 | +1.93 |
| + exit on opposite signal, trend crossed | +11.39 | +4.97 | 61 | 54 | 1.09 | 68 | +4.76 | +14.11 | -7.48 |
| + exit when signal leaves (flat/opp) | +22.94 | +16.52 | 63 | 49 | 1.20 | 49 | -5.90 | +16.99 | +11.84 |
| + exit when signal leaves, trend crossed | -3.79 | -10.21 | 63 | 51 | 0.97 | 64 | -10.54 | +13.66 | -6.91 |

## 3h thr0.5

| variant | net | vs current | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| current slow mode (no reversal exit) | +126.26 | +0.00 | 77 | 61 | 2.48 | 37 | +9.26 | +40.35 | +76.64 |
| + exit on opposite signal | +118.16 | -8.10 | 78 | 58 | 2.30 | 31 | +10.92 | +40.35 | +66.88 |
| + exit on opposite signal, trend crossed | +133.14 | +6.89 | 77 | 61 | 2.69 | 33 | +13.34 | +40.35 | +79.45 |
| + exit when signal leaves (flat/opp) | +94.18 | -32.07 | 84 | 52 | 1.88 | 32 | -4.53 | +31.93 | +66.78 |
| + exit when signal leaves, trend crossed | +124.84 | -1.42 | 81 | 58 | 2.52 | 40 | +4.37 | +40.62 | +79.86 |

## Where the reversal exit fired (4h thr0.75 (live), opposite signal + trend crossed): 0 trades, total +0.00

| coin | side | opened | closed | hours | P&L $ |
|---|---|---|---|---:|---:|