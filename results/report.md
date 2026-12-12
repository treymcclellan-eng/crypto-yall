# Profit protection settings

$100/position, fees 0.043%/side + 0.01% slippage; slow-mode rules as live. BE = break-even activation (ATRs), trail = trailing activation, dist = trailing distance behind the best price. Partial take-profit closes half once up N ATRs. Thirds = three equal time slices. The replay checks stops once per 4h bar (live checks every 30-60 min). ~100 days of one market regime: a plateau of similar rows is evidence, one bright row is not.

## aggressive  (current settings: +59.78, PF 1.81)

| setting | net | trades | win% | PF | avg win | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BE 0.6 / trail 1.2 / dist 0.6 + take 50% at 2 ATR | +87.79 | 56 | 59 | 2.41 | +4.55 | 16 | +32.88 | +33.13 | +21.77 |
| BE 0.6 / trail 1.5 / dist 0.75 + take 50% at 2 ATR | +87.15 | 55 | 55 | 2.36 | +5.05 | 18 | +30.72 | +34.44 | +21.99 |
| BE 0.6 / trail 1.5 / dist 0.5 | +86.49 | 58 | 59 | 2.23 | +4.61 | 22 | +29.01 | +30.59 | +26.89 |
| BE 0.6 / trail 1 / dist 0.5 | +86.04 | 58 | 66 | 2.47 | +3.81 | 16 | +22.05 | +22.35 | +41.64 |
| BE 0.6 / trail 2 / dist 0.5 | +85.60 | 55 | 51 | 2.31 | +5.39 | 18 | +26.30 | +35.84 | +23.46 |
| BE 0.6 / trail 1.2 / dist 0.6 + take 50% at 1.5 ATR | +82.59 | 56 | 62 | 2.45 | +3.98 | 16 | +27.31 | +26.31 | +28.97 |
| BE 0.6 / trail 1.5 / dist 0.75 + take 50% at 1.5 ATR | +80.90 | 55 | 60 | 2.40 | +4.21 | 16 | +24.59 | +27.13 | +29.18 |
| BE 0.6 / trail 1.2 / dist 0.6 + take 50% at 1 ATR | +79.35 | 56 | 68 | 2.86 | +3.21 | 15 | +20.64 | +23.21 | +35.50 |
| BE 0.6 / trail 1.5 / dist 0.75 | +78.26 | 55 | 55 | 2.22 | +4.75 | 19 | +22.31 | +34.33 | +21.62 |
| BE 0.6 / trail 1.5 / dist 0.75 + take 50% at 1 ATR | +75.59 | 55 | 67 | 2.77 | +3.20 | 15 | +17.11 | +22.62 | +35.86 |
| BE 0.6 / trail 1.5 / dist 1 | +75.56 | 54 | 54 | 2.18 | +4.82 | 21 | +19.67 | +37.14 | +18.75 |
| BE 1 / trail 1 / dist 0.5 | +74.04 | 55 | 73 | 2.09 | +3.55 | 27 | +5.25 | +26.41 | +42.37 |
| BE 1 / trail 2 / dist 0.5 | +72.93 | 51 | 57 | 1.97 | +5.10 | 28 | +9.50 | +41.18 | +22.25 |
| BE 1 / trail 1.5 / dist 0.5 | +72.35 | 54 | 65 | 1.91 | +4.35 | 25 | +12.22 | +34.46 | +25.68 |
| BE 1 / trail 2 / dist 1 **(current)** | +59.78 | 49 | 57 | 1.81 | +4.78 | 28 | +0.99 | +42.80 | +15.99 |

## intraday  (current settings: +15.32, PF 1.23)

| setting | net | trades | win% | PF | avg win | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BE 0.6 / trail 1.2 / dist 0.6 + take 50% at 2 ATR | +44.47 | 39 | 59 | 1.67 | +4.83 | 15 | +21.35 | +12.73 | +10.39 |
| BE 0.6 / trail 1.5 / dist 0.5 | +39.88 | 40 | 55 | 1.53 | +5.22 | 22 | +19.18 | +14.06 | +6.64 |
| BE 1 / trail 1 / dist 0.5 | +38.26 | 38 | 68 | 1.59 | +3.98 | 19 | +7.83 | +14.02 | +16.41 |
| BE 0.6 / trail 1.2 / dist 0.6 + take 50% at 1.5 ATR | +37.10 | 39 | 62 | 1.57 | +4.25 | 15 | +17.16 | +8.02 | +11.92 |
| BE 0.6 / trail 1 / dist 0.5 | +35.75 | 40 | 60 | 1.50 | +4.45 | 19 | +12.21 | +8.89 | +14.65 |
| BE 0.6 / trail 1.5 / dist 0.75 + take 50% at 2 ATR | +35.33 | 39 | 51 | 1.50 | +5.33 | 17 | +22.30 | +13.16 | -0.13 |
| BE 0.6 / trail 2 / dist 0.5 | +32.90 | 39 | 49 | 1.46 | +5.49 | 20 | +16.46 | +14.06 | +2.37 |
| BE 1 / trail 2 / dist 1 + take 50% at 2 ATR | +30.72 | 35 | 54 | 1.47 | +5.07 | 17 | +16.24 | +12.69 | +1.80 |
| BE 0.6 / trail 1.2 / dist 0.6 + take 50% at 1 ATR | +30.50 | 39 | 69 | 1.51 | +3.34 | 15 | +11.91 | +6.71 | +11.88 |
| BE 1 / trail 1.5 / dist 0.5 | +29.05 | 36 | 61 | 1.42 | +4.46 | 22 | +14.80 | +7.55 | +6.70 |
| BE 0.6 / trail 1.5 / dist 0.75 + take 50% at 1.5 ATR | +28.17 | 39 | 56 | 1.41 | +4.41 | 16 | +17.55 | +7.96 | +2.65 |
| BE 0.6 / trail 1.5 / dist 1 | +27.58 | 39 | 49 | 1.38 | +5.22 | 20 | +13.60 | +9.96 | +4.03 |
| BE 0.6 / trail 1.5 / dist 0.75 | +26.74 | 39 | 49 | 1.37 | +5.18 | 20 | +16.24 | +10.21 | +0.30 |
| BE 0.6 / trail 1 / dist 1 | +26.37 | 39 | 51 | 1.37 | +4.85 | 19 | +11.10 | +9.96 | +5.31 |
| BE 1 / trail 2 / dist 1 **(current)** | +15.32 | 35 | 51 | 1.23 | +4.51 | 20 | +7.33 | +3.90 | +4.09 |
