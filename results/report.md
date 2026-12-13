# Pullback entry

$100/position, fees 0.043%/side + 0.01% slippage; slow-mode rules as live. 'window' = how many 4h bars after a signal started we may still enter; 'dip' = how many ATRs price must have pulled back from its best point since the signal began. Thirds = three equal time slices. ~100 days of one market regime: a plateau of similar rows is evidence, one bright row is not.

## aggressive, current protection

| pullback entry | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| none (live) | +72.69 | 50 | 56 | 2.25 | 21 | +7.47 | +51.13 | +14.09 |
| 6 bars window, 0.5 ATR dip | +47.36 | 55 | 53 | 1.55 | 42 | +7.47 | +41.87 | -1.98 |
| 6 bars window, 1 ATR dip | +66.33 | 54 | 56 | 1.95 | 31 | +7.47 | +50.22 | +8.64 |
| 6 bars window, 1.5 ATR dip | +78.33 | 52 | 58 | 2.35 | 21 | +7.47 | +51.79 | +19.06 |
| 12 bars window, 0.5 ATR dip | +35.51 | 61 | 51 | 1.33 | 49 | -0.84 | +45.94 | -9.60 |
| 12 bars window, 1 ATR dip | +62.90 | 58 | 53 | 1.80 | 39 | +7.47 | +54.41 | +1.02 |
| 12 bars window, 1.5 ATR dip | +69.34 | 56 | 54 | 2.04 | 28 | +7.47 | +50.42 | +11.44 |
| 24 bars window, 0.5 ATR dip | +70.80 | 67 | 55 | 1.68 | 49 | -0.84 | +75.36 | -3.72 |
| 24 bars window, 1 ATR dip | +62.10 | 64 | 55 | 1.69 | 39 | +6.95 | +48.18 | +6.96 |
| 24 bars window, 1.5 ATR dip | +71.99 | 61 | 51 | 2.05 | 28 | +6.95 | +53.59 | +11.44 |

## aggressive, tighter protection

| pullback entry | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| none (live) | +78.53 | 54 | 59 | 2.21 | 22 | +12.73 | +38.91 | +26.89 |
| 6 bars window, 0.5 ATR dip | +66.07 | 64 | 56 | 1.70 | 36 | +12.73 | +43.66 | +9.68 |
| 6 bars window, 1 ATR dip | +89.28 | 60 | 58 | 2.18 | 26 | +12.73 | +47.25 | +29.31 |
| 6 bars window, 1.5 ATR dip | +91.37 | 56 | 59 | 2.40 | 22 | +12.73 | +38.91 | +39.73 |
| 12 bars window, 0.5 ATR dip | +31.92 | 70 | 53 | 1.24 | 44 | +5.82 | +24.04 | +2.06 |
| 12 bars window, 1 ATR dip | +80.95 | 62 | 56 | 1.96 | 33 | +12.73 | +46.53 | +21.69 |
| 12 bars window, 1.5 ATR dip | +82.46 | 59 | 56 | 2.11 | 23 | +12.73 | +37.62 | +32.11 |
| 24 bars window, 0.5 ATR dip | +49.03 | 76 | 53 | 1.35 | 44 | +5.82 | +41.93 | +1.28 |
| 24 bars window, 1 ATR dip | +70.31 | 70 | 53 | 1.68 | 33 | +12.57 | +40.16 | +17.57 |
| 24 bars window, 1.5 ATR dip | +67.13 | 65 | 51 | 1.75 | 23 | +12.57 | +22.44 | +32.11 |

## intraday, current protection

| pullback entry | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| none (live) | -8.16 | 36 | 47 | 0.90 | 30 | -6.35 | +3.90 | -5.71 |
| 6 bars window, 0.5 ATR dip | -19.90 | 40 | 45 | 0.80 | 47 | -6.35 | +9.99 | -23.55 |
| 6 bars window, 1 ATR dip | +5.75 | 39 | 49 | 1.06 | 27 | -6.35 | +9.99 | +2.11 |
| 6 bars window, 1.5 ATR dip | +10.09 | 38 | 50 | 1.12 | 22 | -6.35 | +3.90 | +12.53 |
| 12 bars window, 0.5 ATR dip | -33.96 | 48 | 44 | 0.72 | 54 | -14.75 | +12.39 | -31.60 |
| 12 bars window, 1 ATR dip | -3.74 | 44 | 48 | 0.96 | 39 | -6.35 | +12.39 | -9.79 |
| 12 bars window, 1.5 ATR dip | +9.70 | 43 | 51 | 1.11 | 30 | -6.35 | +17.00 | -0.96 |
| 24 bars window, 0.5 ATR dip | -33.66 | 56 | 39 | 0.73 | 43 | -21.87 | +9.32 | -21.11 |
| 24 bars window, 1 ATR dip | -38.11 | 54 | 35 | 0.73 | 55 | -34.10 | -3.74 | -0.26 |
| 24 bars window, 1.5 ATR dip | +0.19 | 49 | 43 | 1.00 | 30 | -21.35 | +12.97 | +8.56 |

## intraday, tighter protection

| pullback entry | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| none (live) | +9.31 | 39 | 51 | 1.10 | 30 | -2.93 | +14.06 | -1.81 |
| 6 bars window, 0.5 ATR dip | -11.39 | 46 | 46 | 0.90 | 52 | -2.93 | +21.59 | -30.05 |
| 6 bars window, 1 ATR dip | +16.48 | 45 | 49 | 1.16 | 29 | -2.93 | +23.80 | -4.39 |
| 6 bars window, 1.5 ATR dip | +22.16 | 41 | 51 | 1.24 | 24 | -2.93 | +14.06 | +11.03 |
| 12 bars window, 0.5 ATR dip | -19.51 | 52 | 46 | 0.85 | 54 | -5.88 | +17.70 | -31.32 |
| 12 bars window, 1 ATR dip | +7.15 | 50 | 46 | 1.06 | 40 | -3.05 | +26.49 | -16.29 |
| 12 bars window, 1.5 ATR dip | +11.60 | 46 | 50 | 1.11 | 27 | -2.93 | +17.00 | -2.46 |
| 24 bars window, 0.5 ATR dip | +2.45 | 61 | 46 | 1.02 | 49 | -13.00 | +42.65 | -27.20 |
| 24 bars window, 1 ATR dip | +15.05 | 60 | 47 | 1.12 | 40 | -10.57 | +30.54 | -4.91 |
| 24 bars window, 1.5 ATR dip | +6.66 | 55 | 42 | 1.06 | 27 | -10.55 | +8.30 | +8.92 |
