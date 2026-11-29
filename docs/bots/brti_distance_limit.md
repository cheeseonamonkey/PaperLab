# brti_distance_limit

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $47.21 |
| Reserved | $0.00 |
| Realized P&L | $-52.79 |
| Settled wins / losses | 41 / 69 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 193 / 260 |
| Recorded exit fees | $12.5408 |
| Calibration markets | 46 |
| Calibration logit offset | -0.1313 |
| Brier (markets) | 0.1485 (48) |
| ΔBrier vs market | -0.0154 |

[Order ledger](../../data/ledgers/brti_distance_limit-orders.csv) · [Trade ledger](../../data/ledgers/brti_distance_limit-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 41
    "Losses" : 69
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 55 | $-43.00 |
| 1h | 55 | $-9.79 |

## Research

The shared research candidate is evaluated separately; it is not deployed to this account. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
