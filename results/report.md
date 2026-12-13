# UT Bot Alerts as entry and exit

$100/position, fees 0.043%/side + 0.01% slippage; aggressive machinery (4 slots, VVV excluded); UT = ATR length 10, stop-and-reverse (exit = the opposite flip). Protection = BE 0.6 / trail 1.5 / dist 0.5 / hard stop 3 ATR scaled by sqrt(4h/bar). Thirds = three equal time slices. ~100 days of one market regime.

| setup | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| oscillator, 4h thr 0.75 (live) | +92.00 | 58 | 59 | 2.41 | 22 | +13.36 | +38.91 | +39.73 |
| oscillator, 2h thr 1.0 prot x2 (planned) | +177.63 | 81 | 56 | 4.55 | 16 | +46.99 | +41.03 | +89.61 |
| UT 1h key 1, gate off, protection off | -5.92 | 1040 | 35 | 0.99 | 158 | -127.17 | +95.45 | +25.81 |
| UT 1h key 1, gate off, protection on | -56.22 | 1228 | 33 | 0.95 | 138 | -106.22 | +50.15 | -0.15 |
| UT 1h key 1, gate 240h, protection off | +69.51 | 757 | 34 | 1.10 | 81 | -6.18 | -3.22 | +78.90 |
| UT 1h key 1, gate 240h, protection on | +10.25 | 846 | 33 | 1.01 | 70 | -30.99 | +26.37 | +14.86 |
| UT 1h key 2, gate off, protection off | +0.94 | 436 | 38 | 1.00 | 154 | -8.01 | -85.05 | +94.00 |
| UT 1h key 2, gate off, protection on | +119.16 | 566 | 38 | 1.19 | 58 | +15.97 | +34.83 | +68.37 |
| UT 1h key 2, gate 240h, protection off | +75.14 | 303 | 39 | 1.19 | 85 | +54.73 | -55.94 | +76.35 |
| UT 1h key 2, gate 240h, protection on | +104.30 | 384 | 35 | 1.26 | 48 | +32.90 | +9.33 | +62.08 |
| UT 1h key 3, gate off, protection off | -23.57 | 248 | 39 | 0.94 | 115 | -27.17 | -59.61 | +63.21 |
| UT 1h key 3, gate off, protection on | +20.48 | 372 | 37 | 1.05 | 66 | +13.91 | +5.56 | +1.01 |
| UT 1h key 3, gate 240h, protection off | +30.95 | 178 | 39 | 1.12 | 70 | -7.43 | -24.00 | +62.37 |
| UT 1h key 3, gate 240h, protection on | +69.48 | 244 | 37 | 1.27 | 58 | +3.40 | +7.00 | +59.08 |
| UT 2h key 1, gate off, protection off | +92.90 | 479 | 38 | 1.15 | 112 | +62.30 | -71.50 | +102.09 |
| UT 2h key 1, gate off, protection on | -53.53 | 594 | 38 | 0.93 | 111 | +10.11 | -35.90 | -27.74 |
| UT 2h key 1, gate 240h, protection off | +120.57 | 342 | 38 | 1.25 | 92 | +105.88 | -40.63 | +55.32 |
| UT 2h key 1, gate 240h, protection on | +19.09 | 395 | 37 | 1.04 | 91 | +40.02 | -10.14 | -10.80 |
| UT 2h key 2, gate off, protection off | +16.26 | 210 | 38 | 1.04 | 106 | +37.32 | -69.48 | +48.42 |
| UT 2h key 2, gate off, protection on | +70.09 | 308 | 40 | 1.19 | 89 | +51.77 | -67.29 | +85.62 |
| UT 2h key 2, gate 240h, protection off | +97.23 | 150 | 45 | 1.39 | 75 | +83.11 | -46.27 | +60.39 |
| UT 2h key 2, gate 240h, protection on | +125.64 | 207 | 45 | 1.54 | 66 | +92.63 | -40.91 | +73.93 |
| UT 2h key 3, gate off, protection off | -174.49 | 130 | 25 | 0.55 | 197 | -66.06 | -90.56 | -17.87 |
| UT 2h key 3, gate off, protection on | -21.10 | 218 | 39 | 0.95 | 128 | +32.09 | -87.33 | +34.13 |
| UT 2h key 3, gate 240h, protection off | -7.10 | 98 | 36 | 0.97 | 102 | -30.85 | -28.19 | +51.94 |
| UT 2h key 3, gate 240h, protection on | +79.43 | 153 | 48 | 1.32 | 66 | +44.88 | -37.70 | +72.25 |
| UT 4h key 1, gate off, protection off | -76.86 | 217 | 37 | 0.79 | 153 | -64.79 | -90.87 | +78.80 |
| UT 4h key 1, gate off, protection on | +75.00 | 279 | 42 | 1.20 | 71 | -14.58 | +10.39 | +79.19 |
| UT 4h key 1, gate 240h, protection off | -60.23 | 168 | 40 | 0.80 | 135 | -60.80 | -55.51 | +56.08 |
| UT 4h key 1, gate 240h, protection on | +73.33 | 194 | 45 | 1.24 | 91 | -20.22 | -0.71 | +94.26 |
| UT 4h key 2, gate off, protection off | -134.11 | 96 | 28 | 0.55 | 153 | -59.39 | -69.65 | -5.07 |
| UT 4h key 2, gate off, protection on | -164.11 | 163 | 36 | 0.54 | 164 | -57.75 | -84.77 | -21.59 |
| UT 4h key 2, gate 240h, protection off | -87.14 | 77 | 31 | 0.66 | 106 | -34.28 | -77.95 | +25.09 |
| UT 4h key 2, gate 240h, protection on | -42.94 | 114 | 39 | 0.80 | 72 | -33.41 | -34.40 | +24.88 |
| UT 4h key 3, gate off, protection off | -43.44 | 39 | 33 | 0.75 | 79 | -0.33 | -55.60 | +12.48 |
| UT 4h key 3, gate off, protection on | -89.09 | 86 | 41 | 0.60 | 98 | -11.88 | -32.90 | -44.31 |
| UT 4h key 3, gate 240h, protection off | -70.35 | 40 | 32 | 0.65 | 138 | +8.35 | -20.91 | -57.80 |
| UT 4h key 3, gate 240h, protection on | -55.52 | 75 | 41 | 0.69 | 86 | -2.81 | -30.28 | -22.43 |