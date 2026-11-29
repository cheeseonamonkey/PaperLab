# brti_distance_limit

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $37.89 |
| Reserved | $0.00 |
| Realized P&L | $-62.11 |
| Settled wins / losses | 50 / 84 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 235 / 314 |
| Recorded exit fees | $14.7335 |
| Calibration markets | 51 |
| Calibration logit offset | -0.1318 |
| Brier (markets) | 0.1592 (53) |
| ΔBrier vs market | -0.0227 |

[Order ledger](../../data/ledgers/brti_distance_limit-orders.csv) · [Trade ledger](../../data/ledgers/brti_distance_limit-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 50
    "Losses" : 84
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 68 | $-51.37 |
| 1h | 66 | $-10.74 |

## Research

The shared research candidate is evaluated separately; it is not deployed to this account. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
