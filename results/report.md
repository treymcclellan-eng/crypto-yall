# TAO: what the slow-mode bots saw, bar by bar

Times are US Central. 'osc' is the oscillator. The strategy is reversal-style: a SHORT fires when osc crosses DOWN through +thr (after being overbought), a LONG when osc crosses UP through -thr (after being oversold). 'vs avg %' is the close relative to the 240h average (shorts need it negative, longs positive). A trade is only placed on the bar the signal first fires, on the first bot run after that bar closes.

## 4h bars, threshold 0.75, filter cutoff 0.1, SMA 20, 240h gate

Entries and exits in this window:

| bar closed | close | action | note |
|---|---:|---|---|
| Mon 12-07 02:00 | 158.26 | buy | long signal BLOCKED: price below its 240h average |
| Tue 12-08 22:00 | 147.96 | sell_exit |  |
| Wed 12-09 02:00 | 148.45 | enter_short | ENTRY SHORT |
| Sat 12-12 06:00 | 146.31 | cover_short |  |
| Tue 12-15 02:00 | 143.09 | enter_short | ENTRY SHORT |

<details><summary>Every bar</summary>

| bar closed | close | osc | signal | 240h avg | vs avg % | action | note |
|---|---:|---:|---:|---:|---:|---|---|
| Sat 12-05 10:00 | 138.71 | -3.24 | +0 | 178.00 | -22.1 | flat |  |
| Sat 12-05 14:00 | 140.50 | -3.34 | +0 | 177.31 | -20.8 | flat |  |
| Sat 12-05 18:00 | 143.95 | -3.32 | +0 | 176.68 | -18.5 | flat |  |
| Sat 12-05 22:00 | 147.47 | -3.18 | +0 | 176.08 | -16.2 | flat |  |
| Sun 12-06 02:00 | 148.97 | -2.93 | +0 | 175.51 | -15.1 | flat |  |
| Sun 12-06 06:00 | 151.52 | -2.60 | +0 | 174.97 | -13.4 | flat |  |
| Sun 12-06 10:00 | 156.46 | -2.20 | +0 | 174.55 | -10.4 | flat |  |
| Sun 12-06 14:00 | 157.95 | -1.75 | +0 | 174.11 | -9.3 | flat |  |
| Sun 12-06 18:00 | 155.25 | -1.27 | +0 | 173.64 | -10.6 | flat |  |
| Sun 12-06 22:00 | 155.05 | -0.82 | +0 | 173.12 | -10.4 | flat |  |
| Mon 12-07 02:00 | 158.26 | -0.40 | +1 | 172.61 | -8.3 | buy | long signal BLOCKED: price below its 240h average |
| Mon 12-07 06:00 | 156.23 | -0.02 | +1 | 172.06 | -9.2 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 10:00 | 155.32 | +0.31 | +1 | 171.58 | -9.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 14:00 | 153.00 | +0.57 | +1 | 171.04 | -10.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 18:00 | 152.59 | +0.75 | +1 | 170.47 | -10.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 22:00 | 152.92 | +0.86 | +1 | 169.90 | -10.0 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Tue 12-08 02:00 | 153.84 | +0.93 | +1 | 169.37 | -9.2 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Tue 12-08 06:00 | 155.44 | +0.97 | +1 | 168.91 | -8.0 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Tue 12-08 10:00 | 151.41 | +0.97 | +1 | 168.38 | -10.1 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Tue 12-08 14:00 | 152.00 | +0.94 | +1 | 167.90 | -9.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Tue 12-08 18:00 | 149.61 | +0.87 | +1 | 167.37 | -10.6 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Tue 12-08 22:00 | 147.96 | +0.75 | +0 | 166.82 | -11.3 | sell_exit |  |
| Wed 12-09 02:00 | 148.45 | +0.61 | -1 | 166.28 | -10.7 | enter_short | ENTRY SHORT |
| Wed 12-09 06:00 | 148.84 | +0.45 | -1 | 165.77 | -10.2 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Wed 12-09 10:00 | 153.52 | +0.31 | -1 | 165.27 | -7.1 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Wed 12-09 14:00 | 148.85 | +0.21 | -1 | 164.64 | -9.6 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Wed 12-09 18:00 | 150.03 | +0.13 | -1 | 164.05 | -8.5 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Wed 12-09 22:00 | 151.12 | +0.08 | -1 | 163.47 | -7.6 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Thu 12-10 02:00 | 153.48 | +0.06 | -1 | 162.95 | -5.8 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Thu 12-10 06:00 | 151.63 | +0.09 | -1 | 162.43 | -6.7 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Thu 12-10 10:00 | 147.70 | +0.13 | -1 | 161.89 | -8.8 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Thu 12-10 14:00 | 146.64 | +0.15 | -1 | 161.38 | -9.1 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Thu 12-10 18:00 | 144.72 | +0.14 | -1 | 160.73 | -10.0 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Thu 12-10 22:00 | 144.07 | +0.10 | -1 | 160.03 | -10.0 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Fri 12-11 02:00 | 141.28 | +0.04 | -1 | 159.30 | -11.3 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Fri 12-11 06:00 | 145.02 | -0.04 | -1 | 158.60 | -8.6 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Fri 12-11 10:00 | 143.45 | -0.11 | -1 | 157.89 | -9.1 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Fri 12-11 14:00 | 144.83 | -0.15 | -1 | 157.20 | -7.9 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Fri 12-11 18:00 | 146.58 | -0.16 | -1 | 156.61 | -6.4 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Fri 12-11 22:00 | 147.26 | -0.13 | -1 | 156.05 | -5.6 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Sat 12-12 02:00 | 147.54 | -0.07 | -1 | 155.49 | -5.1 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Sat 12-12 06:00 | 146.31 | +0.01 | +0 | 154.89 | -5.5 | cover_short |  |
| Sat 12-12 10:00 | 148.15 | +0.10 | +0 | 154.31 | -4.0 | flat |  |
| Sat 12-12 14:00 | 148.36 | +0.19 | +0 | 153.70 | -3.5 | flat |  |
| Sat 12-12 18:00 | 147.72 | +0.28 | +0 | 153.14 | -3.5 | flat |  |
| Sat 12-12 22:00 | 147.88 | +0.36 | +0 | 152.55 | -3.1 | flat |  |
| Sun 12-13 02:00 | 151.02 | +0.44 | +0 | 152.20 | -0.8 | flat |  |
| Sun 12-13 06:00 | 148.81 | +0.52 | +0 | 151.88 | -2.0 | flat |  |
| Sun 12-13 10:00 | 148.41 | +0.60 | +0 | 151.36 | -1.9 | flat |  |
| Sun 12-13 14:00 | 148.92 | +0.65 | +0 | 151.01 | -1.4 | flat |  |
| Sun 12-13 18:00 | 148.26 | +0.70 | +0 | 150.55 | -1.5 | flat |  |
| Sun 12-13 22:00 | 148.57 | +0.73 | +0 | 150.15 | -1.1 | flat |  |
| Mon 12-14 02:00 | 148.93 | +0.75 | +0 | 149.83 | -0.6 | flat |  |
| Mon 12-14 06:00 | 150.85 | +0.77 | +0 | 149.55 | +0.9 | flat |  |
| Mon 12-14 10:00 | 155.93 | +0.81 | +0 | 149.41 | +4.4 | flat |  |
| Mon 12-14 14:00 | 149.30 | +0.87 | +0 | 149.21 | +0.1 | flat |  |
| Mon 12-14 18:00 | 144.47 | +0.89 | +0 | 149.23 | -3.2 | flat |  |
| Mon 12-14 22:00 | 142.97 | +0.84 | +0 | 149.24 | -4.2 | flat |  |
| Tue 12-15 02:00 | 143.09 | +0.73 | -1 | 149.19 | -4.1 | enter_short | ENTRY SHORT |
| Tue 12-15 06:00 | 145.67 | +0.58 | -1 | 149.22 | -2.4 | hold_short | signal on, but not fresh (entry only on the bar it fires) |

</details>

## 4h bars, threshold 0.75, filter cutoff 0.3, SMA 6, 240h gate

Entries and exits in this window:

| bar closed | close | action | note |
|---|---:|---|---|
| Sat 12-05 18:00 | 143.95 | buy | long signal BLOCKED: price below its 240h average |
| Mon 12-07 14:00 | 153.00 | sell_exit |  |
| Fri 12-11 10:00 | 143.45 | buy | long signal BLOCKED: price below its 240h average |
| Mon 12-14 22:00 | 142.97 | sell_exit |  |

<details><summary>Every bar</summary>

| bar closed | close | osc | signal | 240h avg | vs avg % | action | note |
|---|---:|---:|---:|---:|---:|---|---|
| Sat 12-05 10:00 | 138.71 | -1.91 | +0 | 178.00 | -22.1 | flat |  |
| Sat 12-05 14:00 | 140.50 | -1.22 | +0 | 177.31 | -20.8 | flat |  |
| Sat 12-05 18:00 | 143.95 | -0.55 | +1 | 176.68 | -18.5 | buy | long signal BLOCKED: price below its 240h average |
| Sat 12-05 22:00 | 147.47 | +0.24 | +1 | 176.08 | -16.2 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 02:00 | 148.97 | +0.95 | +1 | 175.51 | -15.1 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 06:00 | 151.52 | +1.44 | +1 | 174.97 | -13.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 10:00 | 156.46 | +1.76 | +1 | 174.55 | -10.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 14:00 | 157.95 | +1.95 | +1 | 174.11 | -9.3 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 18:00 | 155.25 | +1.82 | +1 | 173.64 | -10.6 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 22:00 | 155.05 | +1.31 | +1 | 173.12 | -10.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 02:00 | 158.26 | +0.78 | +1 | 172.61 | -8.3 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 06:00 | 156.23 | +0.48 | +1 | 172.06 | -9.2 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 10:00 | 155.32 | +0.25 | +1 | 171.58 | -9.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 14:00 | 153.00 | -0.03 | +0 | 171.04 | -10.5 | sell_exit |  |
| Mon 12-07 18:00 | 152.59 | -0.29 | +0 | 170.47 | -10.5 | flat |  |
| Mon 12-07 22:00 | 152.92 | -0.44 | +0 | 169.90 | -10.0 | flat |  |
| Tue 12-08 02:00 | 153.84 | -0.37 | +0 | 169.37 | -9.2 | flat |  |
| Tue 12-08 06:00 | 155.44 | -0.09 | +0 | 168.91 | -8.0 | flat |  |
| Tue 12-08 10:00 | 151.41 | +0.17 | +0 | 168.38 | -10.1 | flat |  |
| Tue 12-08 14:00 | 152.00 | +0.16 | +0 | 167.90 | -9.5 | flat |  |
| Tue 12-08 18:00 | 149.61 | -0.05 | +0 | 167.37 | -10.6 | flat |  |
| Tue 12-08 22:00 | 147.96 | -0.32 | +0 | 166.82 | -11.3 | flat |  |
| Wed 12-09 02:00 | 148.45 | -0.53 | +0 | 166.28 | -10.7 | flat |  |
| Wed 12-09 06:00 | 148.84 | -0.49 | +0 | 165.77 | -10.2 | flat |  |
| Wed 12-09 10:00 | 153.52 | -0.11 | +0 | 165.27 | -7.1 | flat |  |
| Wed 12-09 14:00 | 148.85 | +0.37 | +0 | 164.64 | -9.6 | flat |  |
| Wed 12-09 18:00 | 150.03 | +0.53 | +0 | 164.05 | -8.5 | flat |  |
| Wed 12-09 22:00 | 151.12 | +0.47 | +0 | 163.47 | -7.6 | flat |  |
| Thu 12-10 02:00 | 153.48 | +0.51 | +0 | 162.95 | -5.8 | flat |  |
| Thu 12-10 06:00 | 151.63 | +0.61 | +0 | 162.43 | -6.7 | flat |  |
| Thu 12-10 10:00 | 147.70 | +0.46 | +0 | 161.89 | -8.8 | flat |  |
| Thu 12-10 14:00 | 146.64 | +0.03 | +0 | 161.38 | -9.1 | flat |  |
| Thu 12-10 18:00 | 144.72 | -0.44 | +0 | 160.73 | -10.0 | flat |  |
| Thu 12-10 22:00 | 144.07 | -0.75 | +0 | 160.03 | -10.0 | flat |  |
| Fri 12-11 02:00 | 141.28 | -0.88 | +0 | 159.30 | -11.3 | flat |  |
| Fri 12-11 06:00 | 145.02 | -0.77 | +0 | 158.60 | -8.6 | flat |  |
| Fri 12-11 10:00 | 143.45 | -0.38 | +1 | 157.89 | -9.1 | buy | long signal BLOCKED: price below its 240h average |
| Fri 12-11 14:00 | 144.83 | +0.04 | +1 | 157.20 | -7.9 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Fri 12-11 18:00 | 146.58 | +0.38 | +1 | 156.61 | -6.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Fri 12-11 22:00 | 147.26 | +0.67 | +1 | 156.05 | -5.6 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sat 12-12 02:00 | 147.54 | +0.83 | +1 | 155.49 | -5.1 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sat 12-12 06:00 | 146.31 | +0.75 | +1 | 154.89 | -5.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sat 12-12 10:00 | 148.15 | +0.57 | +1 | 154.31 | -4.0 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sat 12-12 14:00 | 148.36 | +0.47 | +1 | 153.70 | -3.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sat 12-12 18:00 | 147.72 | +0.44 | +1 | 153.14 | -3.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sat 12-12 22:00 | 147.88 | +0.38 | +1 | 152.55 | -3.1 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-13 02:00 | 151.02 | +0.41 | +1 | 152.20 | -0.8 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-13 06:00 | 148.81 | +0.54 | +1 | 151.88 | -2.0 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-13 10:00 | 148.41 | +0.51 | +1 | 151.36 | -1.9 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-13 14:00 | 148.92 | +0.35 | +1 | 151.01 | -1.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-13 18:00 | 148.26 | +0.23 | +1 | 150.55 | -1.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-13 22:00 | 148.57 | +0.15 | +1 | 150.15 | -1.1 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-14 02:00 | 148.93 | +0.15 | +1 | 149.83 | -0.6 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-14 06:00 | 150.85 | +0.28 | +1 | 149.55 | +0.9 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-14 10:00 | 155.93 | +0.65 | +1 | 149.41 | +4.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-14 14:00 | 149.30 | +0.98 | +1 | 149.21 | +0.1 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-14 18:00 | 144.47 | +0.63 | +1 | 149.23 | -3.2 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-14 22:00 | 142.97 | -0.28 | +0 | 149.24 | -4.2 | sell_exit |  |
| Tue 12-15 02:00 | 143.09 | -1.01 | +0 | 149.19 | -4.1 | flat |  |
| Tue 12-15 06:00 | 145.67 | -1.12 | +0 | 149.22 | -2.4 | flat |  |

</details>

## 4h bars, threshold 0.75, filter cutoff 0.3, SMA 10, 240h gate

Entries and exits in this window:

| bar closed | close | action | note |
|---|---:|---|---|
| Sun 12-06 02:00 | 148.97 | buy | long signal BLOCKED: price below its 240h average |
| Mon 12-07 22:00 | 152.92 | sell_exit |  |
| Mon 12-14 18:00 | 144.47 | enter_short | ENTRY SHORT |

<details><summary>Every bar</summary>

| bar closed | close | osc | signal | 240h avg | vs avg % | action | note |
|---|---:|---:|---:|---:|---:|---|---|
| Sat 12-05 10:00 | 138.71 | -2.63 | +0 | 178.00 | -22.1 | flat |  |
| Sat 12-05 14:00 | 140.50 | -2.21 | +0 | 177.31 | -20.8 | flat |  |
| Sat 12-05 18:00 | 143.95 | -1.71 | +0 | 176.68 | -18.5 | flat |  |
| Sat 12-05 22:00 | 147.47 | -0.95 | +0 | 176.08 | -16.2 | flat |  |
| Sun 12-06 02:00 | 148.97 | -0.08 | +1 | 175.51 | -15.1 | buy | long signal BLOCKED: price below its 240h average |
| Sun 12-06 06:00 | 151.52 | +0.70 | +1 | 174.97 | -13.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 10:00 | 156.46 | +1.33 | +1 | 174.55 | -10.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 14:00 | 157.95 | +1.78 | +1 | 174.11 | -9.3 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 18:00 | 155.25 | +1.92 | +1 | 173.64 | -10.6 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Sun 12-06 22:00 | 155.05 | +1.70 | +1 | 173.12 | -10.4 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 02:00 | 158.26 | +1.39 | +1 | 172.61 | -8.3 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 06:00 | 156.23 | +1.16 | +1 | 172.06 | -9.2 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 10:00 | 155.32 | +0.89 | +1 | 171.58 | -9.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 14:00 | 153.00 | +0.53 | +1 | 171.04 | -10.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 18:00 | 152.59 | +0.14 | +1 | 170.47 | -10.5 | hold_long | signal on, but not fresh (entry only on the bar it fires) |
| Mon 12-07 22:00 | 152.92 | -0.16 | +0 | 169.90 | -10.0 | sell_exit |  |
| Tue 12-08 02:00 | 153.84 | -0.25 | +0 | 169.37 | -9.2 | flat |  |
| Tue 12-08 06:00 | 155.44 | -0.13 | +0 | 168.91 | -8.0 | flat |  |
| Tue 12-08 10:00 | 151.41 | +0.01 | +0 | 168.38 | -10.1 | flat |  |
| Tue 12-08 14:00 | 152.00 | -0.01 | +0 | 167.90 | -9.5 | flat |  |
| Tue 12-08 18:00 | 149.61 | -0.13 | +0 | 167.37 | -10.6 | flat |  |
| Tue 12-08 22:00 | 147.96 | -0.28 | +0 | 166.82 | -11.3 | flat |  |
| Wed 12-09 02:00 | 148.45 | -0.39 | +0 | 166.28 | -10.7 | flat |  |
| Wed 12-09 06:00 | 148.84 | -0.37 | +0 | 165.77 | -10.2 | flat |  |
| Wed 12-09 10:00 | 153.52 | -0.16 | +0 | 165.27 | -7.1 | flat |  |
| Wed 12-09 14:00 | 148.85 | +0.13 | +0 | 164.64 | -9.6 | flat |  |
| Wed 12-09 18:00 | 150.03 | +0.24 | +0 | 164.05 | -8.5 | flat |  |
| Wed 12-09 22:00 | 151.12 | +0.26 | +0 | 163.47 | -7.6 | flat |  |
| Thu 12-10 02:00 | 153.48 | +0.40 | +0 | 162.95 | -5.8 | flat |  |
| Thu 12-10 06:00 | 151.63 | +0.60 | +0 | 162.43 | -6.7 | flat |  |
| Thu 12-10 10:00 | 147.70 | +0.59 | +0 | 161.89 | -8.8 | flat |  |
| Thu 12-10 14:00 | 146.64 | +0.29 | +0 | 161.38 | -9.1 | flat |  |
| Thu 12-10 18:00 | 144.72 | -0.10 | +0 | 160.73 | -10.0 | flat |  |
| Thu 12-10 22:00 | 144.07 | -0.40 | +0 | 160.03 | -10.0 | flat |  |
| Fri 12-11 02:00 | 141.28 | -0.60 | +0 | 159.30 | -11.3 | flat |  |
| Fri 12-11 06:00 | 145.02 | -0.66 | +0 | 158.60 | -8.6 | flat |  |
| Fri 12-11 10:00 | 143.45 | -0.52 | +0 | 157.89 | -9.1 | flat |  |
| Fri 12-11 14:00 | 144.83 | -0.30 | +0 | 157.20 | -7.9 | flat |  |
| Fri 12-11 18:00 | 146.58 | -0.05 | +0 | 156.61 | -6.4 | flat |  |
| Fri 12-11 22:00 | 147.26 | +0.27 | +0 | 156.05 | -5.6 | flat |  |
| Sat 12-12 02:00 | 147.54 | +0.54 | +0 | 155.49 | -5.1 | flat |  |
| Sat 12-12 06:00 | 146.31 | +0.67 | +0 | 154.89 | -5.5 | flat |  |
| Sat 12-12 10:00 | 148.15 | +0.67 | +0 | 154.31 | -4.0 | flat |  |
| Sat 12-12 14:00 | 148.36 | +0.68 | +0 | 153.70 | -3.5 | flat |  |
| Sat 12-12 18:00 | 147.72 | +0.68 | +0 | 153.14 | -3.5 | flat |  |
| Sat 12-12 22:00 | 147.88 | +0.61 | +0 | 152.55 | -3.1 | flat |  |
| Sun 12-13 02:00 | 151.02 | +0.59 | +0 | 152.20 | -0.8 | flat |  |
| Sun 12-13 06:00 | 148.81 | +0.63 | +0 | 151.88 | -2.0 | flat |  |
| Sun 12-13 10:00 | 148.41 | +0.60 | +0 | 151.36 | -1.9 | flat |  |
| Sun 12-13 14:00 | 148.92 | +0.48 | +0 | 151.01 | -1.4 | flat |  |
| Sun 12-13 18:00 | 148.26 | +0.38 | +0 | 150.55 | -1.5 | flat |  |
| Sun 12-13 22:00 | 148.57 | +0.33 | +0 | 150.15 | -1.1 | flat |  |
| Mon 12-14 02:00 | 148.93 | +0.31 | +0 | 149.83 | -0.6 | flat |  |
| Mon 12-14 06:00 | 150.85 | +0.37 | +0 | 149.55 | +0.9 | flat |  |
| Mon 12-14 10:00 | 155.93 | +0.61 | +0 | 149.41 | +4.4 | flat |  |
| Mon 12-14 14:00 | 149.30 | +0.86 | +0 | 149.21 | +0.1 | flat |  |
| Mon 12-14 18:00 | 144.47 | +0.64 | -1 | 149.23 | -3.2 | enter_short | ENTRY SHORT |
| Mon 12-14 22:00 | 142.97 | +0.02 | -1 | 149.24 | -4.2 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Tue 12-15 02:00 | 143.09 | -0.52 | -1 | 149.19 | -4.1 | hold_short | signal on, but not fresh (entry only on the bar it fires) |
| Tue 12-15 06:00 | 145.67 | -0.67 | -1 | 149.22 | -2.4 | hold_short | signal on, but not fresh (entry only on the bar it fires) |

</details>
