# Signal bar size: 1h / 2h / 4h

$100/position, fees 0.043%/side + 0.01% slippage; thr 0.75, 240h trend gate, live profit protection (BE 0.6 / trail 1.5 / dist 0.5). 'scaled' = ATR distances multiplied by sqrt(4h/bar) so stops sit at about the same price distance as on 4h bars. Pullback = 1.5 ATR dip within 24h. Thirds = three equal time slices. The replay checks stops once per bar, which flatters short bars (live checks every 30-60 min on any bar size). ~100 days of one market regime.

## aggressive

| bars | ATR distances | pullback | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1h | as live | off | +5.99 | 234 | 47 | 1.03 | 32 | +3.93 | +3.26 | -1.20 |
| 1h | as live | on | +30.16 | 258 | 48 | 1.17 | 28 | +8.93 | +12.66 | +8.58 |
| 1h | scaled | off | +151.87 | 183 | 42 | 2.00 | 29 | +51.10 | +30.47 | +70.30 |
| 1h | scaled | on | +165.09 | 204 | 43 | 1.95 | 29 | +52.89 | +32.78 | +79.42 |
| 2h | as live | off | +68.94 | 121 | 52 | 1.76 | 25 | +44.54 | -6.98 | +31.37 |
| 2h | as live | on | +65.22 | 129 | 52 | 1.63 | 35 | +45.14 | -17.26 | +37.34 |
| 2h | scaled | off | +133.45 | 110 | 51 | 2.48 | 25 | +54.95 | -11.25 | +89.75 |
| 2h | scaled | on | +130.36 | 119 | 51 | 2.17 | 30 | +46.76 | -15.02 | +98.61 |
| 4h **(live)** | as live | off | +79.16 | 56 | 59 | 2.22 | 22 | +13.36 | +38.91 | +26.89 |
| 4h | as live | on | +92.00 | 58 | 59 | 2.41 | 22 | +13.36 | +38.91 | +39.73 |

## intraday

| bars | ATR distances | pullback | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1h | as live | off | -18.04 | 192 | 43 | 0.89 | 52 | -3.76 | +1.19 | -15.48 |
| 1h | as live | on | +10.66 | 236 | 45 | 1.06 | 45 | +7.17 | +1.40 | +2.10 |
| 1h | scaled | off | +29.40 | 157 | 36 | 1.17 | 28 | +9.53 | +18.59 | +1.28 |
| 1h | scaled | on | +9.49 | 201 | 37 | 1.04 | 46 | +12.70 | +8.07 | -11.28 |
| 2h | as live | off | -32.87 | 97 | 43 | 0.78 | 66 | +20.79 | -36.06 | -17.60 |
| 2h | as live | on | -28.81 | 109 | 46 | 0.82 | 76 | +26.14 | -42.84 | -12.11 |
| 2h | scaled | off | +38.78 | 86 | 42 | 1.28 | 45 | +45.94 | -38.58 | +31.42 |
| 2h | scaled | on | +33.95 | 100 | 44 | 1.21 | 55 | +47.77 | -47.58 | +33.76 |
| 4h **(live)** | as live | off | +9.95 | 41 | 51 | 1.11 | 30 | -2.30 | +14.06 | -1.81 |
| 4h | as live | on | +22.79 | 43 | 51 | 1.25 | 23 | -2.30 | +14.06 | +11.03 |
