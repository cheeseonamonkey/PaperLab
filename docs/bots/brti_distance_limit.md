# brti_distance_limit

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $32.39 |
| Reserved | $0.00 |
| Realized P&L | $-67.61 |
| Settled wins / losses | 62 / 109 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 300 / 411 |
| Recorded exit fees | $18.1650 |
| Calibration markets | 61 |
| Calibration logit offset | -0.0786 |
| Brier (markets) | 0.1796 (63) |
| ΔBrier vs market | -0.0337 |

[Order ledger](../../data/ledgers/brti_distance_limit-orders.csv) · [Trade ledger](../../data/ledgers/brti_distance_limit-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 62
    "Losses" : 109
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 83 | $-57.76 |
| 1h | 88 | $-9.85 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
