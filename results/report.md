# Entry filters

$100/position, fees 0.043%/side + 0.01% slippage; each filter alone vs the live setup. A filter only vetoes entries the strategy already wanted; exits are unchanged. 'total' = closed + unrealized P&L of positions still open. 'slices better' counts how many of the three equal time slices beat the baseline. ~100 days of one market regime: a filter that helps in all three slices and keeps most trades is evidence; one that wins by skipping most trades or in a single slice is not.

## Aggressive bot (2h bars, thr 1.0, protection x2, 144h time stop)

| filter | closed net | open at end | total | vs baseline | trades | avg $/trade | win% | PF | max DD | 1/3 | 2/3 | 3/3 | slices better than baseline |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline (live) | +197.22 | +4.07 | +201.29 | - | 94 | +2.10 | 57 | 4.46 | 13 | +51.47 | +110.82 | +34.93 | - |
| BTC regime, 240h avg | +153.96 | +0.00 | +153.96 | -47.34 | 82 | +1.88 | 56 | 3.49 | 17 | +29.20 | +97.15 | +27.61 | 0 |
| BTC regime, 72h avg | +142.96 | +0.00 | +142.96 | -58.33 | 68 | +2.10 | 57 | 3.55 | 18 | +29.10 | +86.80 | +27.06 | 0 |
| volatility cap, 90th pct | +188.91 | +4.07 | +192.98 | -8.31 | 86 | +2.20 | 59 | 4.82 | 13 | +54.39 | +102.49 | +32.03 | 1 |
| volatility cap, 80th pct | +140.71 | +4.07 | +144.78 | -56.52 | 77 | +1.83 | 57 | 4.01 | 13 | +57.79 | +51.88 | +31.04 | 1 |
| ADX max 30 | +152.21 | +4.07 | +156.28 | -45.02 | 87 | +1.75 | 56 | 3.09 | 14 | +22.52 | +106.66 | +23.03 | 0 |
| ADX max 25 | +159.18 | +4.07 | +163.25 | -38.04 | 79 | +2.01 | 59 | 3.72 | 14 | +26.13 | +99.64 | +33.41 | 0 |
| volume >= 1.0x avg | +133.50 | +0.00 | +133.50 | -67.79 | 54 | +2.47 | 63 | 7.49 | 7 | +30.32 | +78.21 | +24.98 | 0 |
| volume >= 1.5x avg | +69.99 | +0.00 | +69.99 | -131.30 | 35 | +2.00 | 60 | 5.38 | 7 | +20.58 | +37.17 | +12.24 | 0 |
| extension >= 1 ATR | +68.97 | +0.00 | +68.97 | -132.33 | 21 | +3.28 | 71 | 8.38 | 6 | +20.89 | +19.73 | +28.35 | 0 |
| extension >= 2 ATR | +31.45 | +0.00 | +31.45 | -169.84 | 9 | +3.49 | 67 | 6.99 | 5 | +21.55 | +6.86 | +3.04 | 0 |

## Intraday bot (4h bars, thr 0.75, oscillator 0.3 / SMA 6)

| filter | closed net | open at end | total | vs baseline | trades | avg $/trade | win% | PF | max DD | 1/3 | 2/3 | 3/3 | slices better than baseline |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline (live) | +112.76 | +0.00 | +112.76 | - | 109 | +1.03 | 55 | 2.03 | 17 | +31.68 | +66.22 | +14.87 | - |
| BTC regime, 240h avg | +83.58 | +0.00 | +83.58 | -29.18 | 94 | +0.89 | 54 | 1.88 | 17 | +24.87 | +55.44 | +3.28 | 0 |
| BTC regime, 72h avg | +91.61 | +0.00 | +91.61 | -21.15 | 69 | +1.33 | 59 | 2.39 | 15 | +29.39 | +66.01 | -3.78 | 0 |
| volatility cap, 90th pct | +107.80 | +0.00 | +107.80 | -4.97 | 103 | +1.05 | 56 | 2.08 | 17 | +29.78 | +64.96 | +13.06 | 0 |
| volatility cap, 80th pct | +90.71 | +0.00 | +90.71 | -22.06 | 94 | +0.96 | 55 | 1.99 | 19 | +30.72 | +52.71 | +7.28 | 0 |
| ADX max 30 | +118.40 | +0.00 | +118.40 | +5.64 | 81 | +1.46 | 58 | 2.69 | 19 | +31.46 | +72.57 | +14.37 | 1 |
| ADX max 25 | +106.04 | +0.00 | +106.04 | -6.73 | 69 | +1.54 | 57 | 2.73 | 18 | +27.67 | +62.55 | +15.82 | 1 |
| volume >= 1.0x avg | +46.99 | +0.00 | +46.99 | -65.78 | 48 | +0.98 | 52 | 1.75 | 15 | +4.09 | +37.86 | +5.03 | 0 |
| volume >= 1.5x avg | -1.59 | +0.00 | -1.59 | -114.35 | 26 | -0.06 | 54 | 0.97 | 19 | -0.65 | +5.87 | -6.80 | 0 |
| extension >= 1 ATR | -4.80 | +0.00 | -4.80 | -117.56 | 10 | -0.48 | 50 | 0.73 | 15 | -4.80 | +0.00 | +0.00 | 0 |
| extension >= 2 ATR | -4.80 | +0.00 | -4.80 | -117.56 | 10 | -0.48 | 50 | 0.73 | 15 | -4.80 | +0.00 | +0.00 | 0 |
