# Research experiments

Status: **trained**. Markets: 3564. Rows: 20883.

Training sources (archive backfill included as its own labeled source, 45-day rolling window): {'archive': 14994, 'bootstrap': 5700, 'historical_price_proxy': 189}.

Candidates are evaluated chronologically. The baseline is never auto-promoted; a non-baseline candidate that clears the predeclared fork policy (margin, sample, 3-run streak, roster caps) spawns a frozen fork paper account — see the fork status in data/training/status.json.

| Candidate | Brier | Market Brier | Validation markets |
|---|---:|---:|---:|
| linear | 0.1564 | 0.1538 | 9 |
| market_only | 0.1532 | 0.1538 | 9 |
| linear_p1_e25 | 0.1564 | 0.1538 | 9 |
| linear_p1_e75 | 0.1557 | 0.1538 | 9 |
| linear_p10_e25 | 0.1562 | 0.1538 | 9 |
| linear_p10_e75 | 0.1555 | 0.1538 | 9 |
| tanh_returns_p1_e25 | 0.1557 | 0.1538 | 9 |
| tanh_returns_p1_e75 | 0.1561 | 0.1538 | 9 |
| tanh_returns_p10_e25 | 0.1555 | 0.1538 | 9 |
| tanh_returns_p10_e75 | 0.1556 | 0.1538 | 9 |
| interactions_p1_e25 | 0.1563 | 0.1538 | 9 |
| interactions_p1_e75 | 0.1556 | 0.1538 | 9 |
| interactions_p10_e25 | 0.1561 | 0.1538 | 9 |
| interactions_p10_e75 | 0.1554 | 0.1538 | 9 |
| horizon_split_p1_e25 | 0.1562 | 0.1538 | 9 |
| horizon_split_p1_e75 | 0.1553 | 0.1538 | 9 |
| horizon_split_p10_e25 | 0.1560 | 0.1538 | 9 |
| horizon_split_p10_e75 | 0.1552 | 0.1538 | 9 |
| squares_p1_e25 | 0.1562 | 0.1538 | 9 |
| squares_p1_e75 | 0.1562 | 0.1538 | 9 |
| squares_p10_e25 | 0.1560 | 0.1538 | 9 |
| squares_p10_e75 | 0.1558 | 0.1538 | 9 |

## Baseline by horizon and source

| Horizon / source | Markets | Brier | Market Brier | Log loss | Market log loss |
|---|---:|---:|---:|---:|---:|
| 15m:historical_price_proxy | 7 | 0.1752 | 0.1719 | 0.5073 | 0.5012 |
| 1h:historical_price_proxy | 2 | 0.0905 | 0.0904 | 0.3035 | 0.3041 |

Validation is repeatedly reused; small groups are descriptive and do not establish an edge.
