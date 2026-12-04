# Intraday bot replay (360 variants)

Baseline (current intraday bot, 4 slots): net -9.37, 589 trades, win 42%, PF 0.98, thirds +19.33 / -9.62 / -19.07.

$100/position (volatility-scaled rows average about $100), fees 0.043%/side + 0.01% slippage. Thirds = three equal time slices.

## Top 15 by net P&L

| market | exit | overlay | stop | sizing | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +144.39 | 60 | 58 | 2.69 | 30 | +81.58 | +26.83 | +35.98 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 2 ATR | flat $100 | +133.04 | 61 | 57 | 2.37 | 29 | +78.55 | +25.41 | +29.07 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 2 ATR | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 2 ATR | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 3 ATR (current) | volatility-scaled | +120.35 | 60 | 58 | 2.77 | 24 | +62.38 | +22.35 | +35.62 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +117.48 | 61 | 52 | 2.22 | 26 | +69.39 | +25.08 | +23.01 |
| 4h thr0.75 | trail/stop only, 96h time stop | no overlay | hard stop 3 ATR (current) | volatility-scaled | +116.47 | 108 | 53 | 1.68 | 38 | +91.60 | -5.19 | +30.06 |
| 4h thr0.5 | trail/stop only, 48h time stop | no overlay | hard stop 2 ATR | flat $100 | +115.56 | 138 | 51 | 1.43 | 69 | +112.68 | +54.47 | -51.59 |
| 4h thr0.75 | trail/stop only, 48h time stop | trend both ways (240h) | hard stop 2 ATR | flat $100 | +115.55 | 61 | 51 | 2.12 | 29 | +75.03 | +22.78 | +17.74 |
| 4h thr0.75 | trail/stop only, 48h time stop | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +114.82 | 61 | 51 | 2.10 | 33 | +75.72 | +24.06 | +15.04 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +112.83 | 61 | 51 | 2.14 | 26 | +69.39 | +25.08 | +18.36 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +112.83 | 61 | 51 | 2.14 | 26 | +69.39 | +25.08 | +18.36 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 2 ATR | volatility-scaled | +109.78 | 61 | 57 | 2.39 | 24 | +60.37 | +21.61 | +27.80 |

## Top 15 by WORST third (most consistent)

| market | exit | overlay | stop | sizing | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +144.39 | 60 | 58 | 2.69 | 30 | +81.58 | +26.83 | +35.98 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 2 ATR | flat $100 | +133.04 | 61 | 57 | 2.37 | 29 | +78.55 | +25.41 | +29.07 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 2 ATR | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 2 ATR | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 3 ATR (current) | volatility-scaled | +103.21 | 61 | 56 | 2.24 | 24 | +56.56 | +23.36 | +23.30 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 3 ATR (current) | volatility-scaled | +103.21 | 61 | 56 | 2.24 | 24 | +56.56 | +23.36 | +23.30 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 2 ATR | volatility-scaled | +103.21 | 61 | 56 | 2.24 | 24 | +56.56 | +23.36 | +23.30 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 2 ATR | volatility-scaled | +103.21 | 61 | 56 | 2.24 | 24 | +56.56 | +23.36 | +23.30 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +117.48 | 61 | 52 | 2.22 | 26 | +69.39 | +25.08 | +23.01 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 3 ATR (current) | volatility-scaled | +120.35 | 60 | 58 | 2.77 | 24 | +62.38 | +22.35 | +35.62 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 2 ATR | volatility-scaled | +109.78 | 61 | 57 | 2.39 | 24 | +60.37 | +21.61 | +27.80 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +112.83 | 61 | 51 | 2.14 | 26 | +69.39 | +25.08 | +18.36 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +112.83 | 61 | 51 | 2.14 | 26 | +69.39 | +25.08 | +18.36 |

## Profitable in ALL three slices: 53 of 360

| market | exit | overlay | stop | sizing | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +144.39 | 60 | 58 | 2.69 | 30 | +81.58 | +26.83 | +35.98 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 2 ATR | flat $100 | +133.04 | 61 | 57 | 2.37 | 29 | +78.55 | +25.41 | +29.07 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 2 ATR | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 2 ATR | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +128.21 | 61 | 56 | 2.29 | 29 | +74.74 | +29.05 | +24.42 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 3 ATR (current) | volatility-scaled | +120.35 | 60 | 58 | 2.77 | 24 | +62.38 | +22.35 | +35.62 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +117.48 | 61 | 52 | 2.22 | 26 | +69.39 | +25.08 | +23.01 |
| 4h thr0.75 | trail/stop only, 48h time stop | trend both ways (240h) | hard stop 2 ATR | flat $100 | +115.55 | 61 | 51 | 2.12 | 29 | +75.03 | +22.78 | +17.74 |
| 4h thr0.75 | trail/stop only, 48h time stop | trend both ways (240h) | hard stop 3 ATR (current) | flat $100 | +114.82 | 61 | 51 | 2.10 | 33 | +75.72 | +24.06 | +15.04 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +112.83 | 61 | 51 | 2.14 | 26 | +69.39 | +25.08 | +18.36 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +112.83 | 61 | 51 | 2.14 | 26 | +69.39 | +25.08 | +18.36 |
| 4h thr0.75 | trail/stop only, 96h time stop | trend both ways (240h) | hard stop 2 ATR | volatility-scaled | +109.78 | 61 | 57 | 2.39 | 24 | +60.37 | +21.61 | +27.80 |
| 4h thr0.75 | trail/stop only, 48h time stop | trend both ways (240h) | hard stop 1.5 ATR | flat $100 | +104.27 | 61 | 48 | 2.01 | 26 | +73.10 | +19.49 | +11.68 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 3 ATR (current) | volatility-scaled | +103.21 | 61 | 56 | 2.24 | 24 | +56.56 | +23.36 | +23.30 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 3 ATR (current) | volatility-scaled | +103.21 | 61 | 56 | 2.24 | 24 | +56.56 | +23.36 | +23.30 |
| 4h thr0.75 | min hold 3h | trend both ways (240h) | hard stop 2 ATR | volatility-scaled | +103.21 | 61 | 56 | 2.24 | 24 | +56.56 | +23.36 | +23.30 |
| 4h thr0.75 | flip exit (current) | trend both ways (240h) | hard stop 2 ATR | volatility-scaled | +103.21 | 61 | 56 | 2.24 | 24 | +56.56 | +23.36 | +23.30 |
| 4h thr0.75 | trail/stop only, 96h time stop | no overlay | hard stop 1.5 ATR | volatility-scaled | +86.71 | 117 | 49 | 1.45 | 41 | +65.33 | +1.76 | +19.62 |
| 4h thr0.75 | trail/stop only, 96h time stop | no overlay | hard stop 1.5 ATR | flat $100 | +84.17 | 117 | 49 | 1.35 | 65 | +81.34 | +1.63 | +1.20 |

## Average net by choice (which settings matter, not just the best row)


**By market**

| market | avg net | best | avg trades | avg PF | avg worst third |
|---|---:|---:|---:|---:|---:|
| 4h thr0.75 | +84.38 | +144.39 | 87 | 1.65 | +2.39 |
| 4h thr0.5 | +55.06 | +115.56 | 102 | 1.28 | -20.11 |
| 2h thr0.5 | +40.62 | +86.33 | 234 | 1.15 | -39.36 |
| 1h thr1.0 | +14.86 | +68.93 | 348 | 1.03 | -14.95 |
| 1h thr0.5 (current) | +2.22 | +34.25 | 452 | 1.01 | -13.75 |

**By exit**

| exit | avg net | best | avg trades | avg PF | avg worst third |
|---|---:|---:|---:|---:|---:|
| min hold 3h | +40.39 | +128.21 | 248 | 1.23 | -14.96 |
| trail/stop only, 48h time stop | +39.87 | +115.56 | 241 | 1.22 | -20.00 |
| flip exit (current) | +39.75 | +128.21 | 248 | 1.23 | -15.19 |
| trail/stop only, 96h time stop | +37.70 | +144.39 | 240 | 1.23 | -18.48 |

**By overlay**

| overlay | avg net | best | avg trades | avg PF | avg worst third |
|---|---:|---:|---:|---:|---:|
| no overlay | +43.00 | +116.47 | 322 | 1.16 | -25.15 |
| trend both ways (240h) | +41.94 | +144.39 | 186 | 1.34 | -12.87 |
| max 2 same-dir | +33.34 | +74.32 | 225 | 1.17 | -13.46 |

**By stop**

| stop | avg net | best | avg trades | avg PF | avg worst third |
|---|---:|---:|---:|---:|---:|
| hard stop 1.5 ATR | +41.15 | +117.48 | 252 | 1.22 | -13.92 |
| hard stop 2 ATR | +39.28 | +133.04 | 245 | 1.22 | -17.14 |
| hard stop 3 ATR (current) | +37.85 | +144.39 | 236 | 1.23 | -20.41 |

**By sizing**

| sizing | avg net | best | avg trades | avg PF | avg worst third |
|---|---:|---:|---:|---:|---:|
| flat $100 | +42.94 | +144.39 | 244 | 1.22 | -21.56 |
| volatility-scaled | +35.92 | +120.35 | 244 | 1.23 | -12.75 |

*Caveats: roughly 4 months, mostly one regime, 360 variants tried, so the single best row is partly luck. Trust patterns (a whole column that works) and rows that win in all three slices.*