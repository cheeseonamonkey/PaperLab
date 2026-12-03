# brti_distance_limit

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $29.28 |
| Reserved | $0.00 |
| Realized P&L | $-70.72 |
| Settled wins / losses | 67 / 118 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 323 / 446 |
| Recorded exit fees | $19.4712 |
| Calibration markets | 65 |
| Calibration logit offset | -0.0623 |
| Brier (markets) | 0.1773 (67) |
| ΔBrier vs market | -0.0340 |

[Order ledger](../../data/ledgers/brti_distance_limit-orders.csv) · [Trade ledger](../../data/ledgers/brti_distance_limit-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 67
    "Losses" : 118
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 90 | $-59.92 |
| 1h | 95 | $-10.80 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
