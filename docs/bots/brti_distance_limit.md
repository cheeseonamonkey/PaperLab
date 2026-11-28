# brti_distance_limit

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $50.70 |
| Reserved | $0.00 |
| Realized P&L | $-49.30 |
| Settled wins / losses | 21 / 44 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 107 / 136 |
| Recorded exit fees | $7.1114 |
| Calibration markets | 36 |
| Calibration logit offset | -0.1473 |
| Brier (markets) | 0.1467 (38) |
| ΔBrier vs market | -0.0171 |

[Order ledger](../../data/ledgers/brti_distance_limit-orders.csv) · [Trade ledger](../../data/ledgers/brti_distance_limit-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 21
    "Losses" : 44
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 37 | $-43.44 |
| 1h | 28 | $-5.85 |

## Research

The shared research candidate is evaluated separately; it is not deployed to this account. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
