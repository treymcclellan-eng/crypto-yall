# Faster oscillator for the aggressive bot

$100/position, fees 0.043%/side + 0.01% slippage; 240h trend gate, 96h time stop, trailing exits only, VVV excluded, 4 slots, pullback on, extra coins ONDO/XLM/TAO/LTC included. cutoff = Butterworth cutoff (higher = faster); SMA = oscillator SMA length (shorter = faster). Live oscillator = cutoff 0.1, SMA 20. Thirds = three equal time slices. ~100 days of one market regime: a plateau is evidence, one bright row is not.

## A: 4h, thr 0.75, protection x1: live oscillator and the 8 best

| cutoff | SMA | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.1 **(live)** | 20 | +91.17 | 72 | 61 | 1.94 | 25 | -14.56 | +56.00 | +49.73 |
| 0.3 | 6 | +163.57 | 111 | 59 | 2.40 | 39 | +14.99 | +70.49 | +78.09 |
| 0.5 | 6 | +113.65 | 121 | 51 | 1.68 | 54 | -12.39 | +40.44 | +85.60 |
| 0.2 | 6 | +110.86 | 99 | 57 | 2.11 | 29 | -1.62 | +40.33 | +72.14 |
| 0.1 | 14 | +97.83 | 75 | 56 | 2.38 | 23 | +8.68 | +28.75 | +60.40 |
| 0.5 | 10 | +86.26 | 103 | 54 | 1.51 | 54 | +32.13 | -3.28 | +57.42 |
| 0.3 | 10 | +74.19 | 89 | 55 | 1.68 | 31 | +0.49 | +8.48 | +65.22 |
| 0.5 | 20 | +69.91 | 87 | 59 | 1.74 | 30 | -0.95 | +32.27 | +38.59 |
| 0.3 | 20 | +66.41 | 75 | 52 | 1.76 | 32 | -17.14 | +10.96 | +72.58 |

### A: 4h, thr 0.75, protection x1: net by cutoff (rows) and SMA (columns)

| cutoff | SMA 20 | SMA 14 | SMA 10 | SMA 6 |
|---|---:|---:|---:|---:|
| 0.1 | +91.17 | +97.83 | +61.09 | +11.99 |
| 0.2 | +14.87 | +30.55 | +13.19 | +110.86 |
| 0.3 | +66.41 | +15.43 | +74.19 | +163.57 |
| 0.5 | +69.91 | +43.54 | +86.26 | +113.65 |

## B: 2h, thr 1.0, protection x2: live oscillator and the 8 best

| cutoff | SMA | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.1 **(live)** | 20 | +182.47 | 100 | 55 | 3.09 | 17 | +23.89 | +78.97 | +79.62 |
| 0.1 | 10 | +194.52 | 122 | 50 | 2.59 | 22 | +82.98 | +78.88 | +32.65 |
| 0.1 | 14 | +190.88 | 111 | 50 | 3.35 | 16 | +75.17 | +47.07 | +68.63 |
| 0.5 | 20 | +185.75 | 122 | 44 | 2.34 | 30 | +70.51 | +78.33 | +36.91 |
| 0.5 | 10 | +176.16 | 146 | 48 | 1.66 | 92 | +13.47 | +68.32 | +94.36 |
| 0.5 | 6 | +156.46 | 154 | 44 | 1.66 | 86 | -40.03 | +132.68 | +63.80 |
| 0.2 | 20 | +140.42 | 109 | 49 | 1.96 | 35 | +36.93 | +45.86 | +57.63 |
| 0.3 | 10 | +133.94 | 121 | 48 | 1.69 | 28 | +29.42 | +65.16 | +39.35 |
| 0.2 | 6 | +124.49 | 142 | 46 | 1.57 | 42 | +28.45 | +67.26 | +28.77 |

### B: 2h, thr 1.0, protection x2: net by cutoff (rows) and SMA (columns)

| cutoff | SMA 20 | SMA 14 | SMA 10 | SMA 6 |
|---|---:|---:|---:|---:|
| 0.1 | +182.47 | +190.88 | +194.52 | +105.97 |
| 0.2 | +140.42 | +76.80 | +121.19 | +124.49 |
| 0.3 | +114.44 | +81.16 | +133.94 | +90.85 |
| 0.5 | +185.75 | +85.44 | +176.16 | +156.46 |

## Last 14 days, B: 2h, thr 1.0, protection x2

Trades opened since 2026-12-01 12:30 UTC, P&L at $100/position. Small sample.

| cutoff / SMA | trades opened | closed P&L | wins / losses |
|---|---:|---:|---:|
| 0.1 / 20 (live) | 13 | +31.38 | 8 / 5 |
| 0.3 / 6 | 13 | -5.88 | 6 / 7 |
| 0.3 / 10 | 12 | +13.76 | 7 / 5 |
| 0.1 / 10 | 14 | +28.32 | 7 / 7 |

### 0.1 / 20 (live)

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| ETH | short | 12-02 04:00 | 12-03 02:00 | -0.27 | break-even stop |
| ONDO | short | 12-02 02:00 | 12-03 14:00 | +6.92 | trailing stop |
| BTC | short | 12-02 04:00 | 12-03 14:00 | +12.18 | trailing stop |
| XLM | short | 12-02 04:00 | 12-03 14:00 | +7.07 | trailing stop |
| ZEC | long | 12-03 20:00 | 12-04 06:00 | -1.05 | break-even stop |
| NEAR | short | 12-05 00:00 | 12-06 06:00 | +3.96 | trailing stop |
| AVAX | short | 12-07 22:00 | 12-09 02:00 | -0.71 | break-even stop |
| ONDO | short | 12-07 20:00 | 12-09 08:00 | -0.11 | break-even stop |
| HYPE | short | 12-07 12:00 | 12-09 12:00 | -0.81 | break-even stop |
| SUI | short | 12-07 20:00 | 12-11 20:00 | +2.30 | time stop |
| LINK | short | 12-10 16:00 | 12-12 02:00 | +0.46 | trailing stop |
| BTC | short | 12-10 10:00 | 12-12 04:00 | +0.52 | trailing stop |
| ETH | short | 12-10 12:00 | 12-12 04:00 | +0.94 | trailing stop |

### 0.3 / 6

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| NEAR | long | 12-03 14:00 | 12-03 20:00 | -0.59 | break-even stop |
| ZEC | long | 12-03 16:00 | 12-05 02:00 | -7.75 | break-even stop |
| HYPE | short | 12-04 04:00 | 12-05 18:00 | +5.02 | trailing stop |
| NEAR | long | 12-04 16:00 | 12-06 06:00 | -11.38 | break-even stop |
| HYPE | short | 12-06 04:00 | 12-07 08:00 | -2.40 | break-even stop |
| ONDO | short | 12-06 08:00 | 12-09 08:00 | -1.18 | break-even stop |
| NEAR | short | 12-08 06:00 | 12-10 00:00 | +5.03 | trailing stop |
| SUI | short | 12-06 06:00 | 12-10 06:00 | -6.32 | time stop |
| XRP | short | 12-06 08:00 | 12-10 08:00 | -10.78 | time stop |
| XLM | long | 12-10 20:00 | 12-11 08:00 | +2.61 | trailing stop |
| ETH | short | 12-10 00:00 | 12-11 10:00 | +3.59 | trailing stop |
| ONDO | short | 12-09 20:00 | 12-11 12:00 | +4.07 | trailing stop |
| ZEC | short | 12-12 14:00 | 12-15 00:00 | +14.20 | trailing stop |

### 0.3 / 10

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| AVAX | short | 12-01 14:00 | 12-03 14:00 | +8.10 | trailing stop |
| SOL | short | 12-04 06:00 | 12-05 00:00 | +13.74 | trailing stop |
| NEAR | short | 12-05 00:00 | 12-06 06:00 | +3.96 | trailing stop |
| HYPE | short | 12-04 06:00 | 12-06 10:00 | +0.54 | trailing stop |
| ZEC | long | 12-05 20:00 | 12-08 10:00 | -7.38 | break-even stop |
| HYPE | short | 12-06 18:00 | 12-09 02:00 | +3.04 | trailing stop |
| SOL | short | 12-07 00:00 | 12-09 14:00 | -1.49 | break-even stop |
| XRP | short | 12-06 06:00 | 12-10 06:00 | -9.76 | time stop |
| ONDO | short | 12-09 20:00 | 12-11 12:00 | +4.07 | trailing stop |
| AVAX | short | 12-08 16:00 | 12-11 16:00 | -0.11 | break-even stop |
| LTC | short | 12-09 22:00 | 12-13 10:00 | -13.74 | hard stop |
| ZEC | short | 12-12 18:00 | 12-15 00:00 | +12.78 | trailing stop |

### 0.1 / 10

| coin | side | opened (UTC) | closed (UTC) | P&L $ | exit |
|---|---|---|---|---:|---|
| TAO | short | 12-01 22:00 | 12-02 20:00 | -0.23 | break-even stop |
| AVAX | short | 12-01 22:00 | 12-03 14:00 | +7.85 | trailing stop |
| ONDO | short | 12-02 00:00 | 12-03 14:00 | +7.56 | trailing stop |
| ZEC | long | 12-03 20:00 | 12-04 06:00 | -1.05 | break-even stop |
| NEAR | short | 12-05 00:00 | 12-06 06:00 | +3.96 | trailing stop |
| NEAR | short | 12-07 00:00 | 12-07 22:00 | -0.90 | break-even stop |
| ONDO | short | 12-07 08:00 | 12-08 20:00 | +4.01 | trailing stop |
| ZEC | long | 12-06 04:00 | 12-08 22:00 | -7.68 | break-even stop |
| LINK | short | 12-07 14:00 | 12-09 16:00 | -1.71 | break-even stop |
| ONDO | short | 12-10 00:00 | 12-10 08:00 | -0.15 | break-even stop |
| LINK | short | 12-10 12:00 | 12-11 12:00 | +3.46 | trailing stop |
| XRP | short | 12-07 22:00 | 12-11 22:00 | +2.15 | time stop |
| ETH | short | 12-10 10:00 | 12-12 10:00 | -0.23 | break-even stop |
| ZEC | short | 12-13 00:00 | 12-15 00:00 | +11.28 | trailing stop |
