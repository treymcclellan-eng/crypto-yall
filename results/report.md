# VVV in the aggressive bot

$100/position, fees 0.043%/side + 0.01% slippage; pullback on, 240h trend gate, 96h time stop, 4 slots. ~100 days of one market regime.

VVV price history in this data: 2026-08-31 to 2026-12-13 (104 days; the other coins have 104).

| setup | run | net | trades | win% | PF | max DD | 1/3 | 2/3 | 3/3 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A: 4h, thr 0.75, shared protection (live) | VVV excluded | +92.00 | 58 | 59 | 2.41 | 22 | +13.36 | +38.91 | +39.73 |
| A: 4h, thr 0.75, shared protection (live) | VVV included | +69.09 | 63 | 56 | 1.73 | 34 | +3.06 | +35.55 | +30.48 |
| B: 2h, thr 1.0, protection x2 (planned) | VVV excluded | +177.63 | 81 | 56 | 4.55 | 16 | +46.99 | +41.03 | +89.61 |
| B: 2h, thr 1.0, protection x2 (planned) | VVV included | +215.30 | 88 | 56 | 4.27 | 16 | +70.86 | +34.28 | +110.15 |

## VVV's own trades in the 'included' runs

| setup | net | trades | win% | PF | long | short |
|---|---:|---:|---:|---:|---:|---:|
| A: 4h, thr 0.75, shared protection (live) | -22.91 | 5 | 20 | 0.21 | -16.78 | -6.13 |
| B: 2h, thr 1.0, protection x2 (planned) | +38.14 | 10 | 50 | 3.09 | +27.97 | +10.17 |