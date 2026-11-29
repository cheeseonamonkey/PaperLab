# brti_distance_limit

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $37.27 |
| Reserved | $0.00 |
| Realized P&L | $-62.73 |
| Settled wins / losses | 56 / 98 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 268 / 364 |
| Recorded exit fees | $16.7599 |
| Calibration markets | 56 |
| Calibration logit offset | -0.0394 |
| Brier (markets) | 0.1695 (58) |
| ΔBrier vs market | -0.0278 |

[Order ledger](../../data/ledgers/brti_distance_limit-orders.csv) · [Trade ledger](../../data/ledgers/brti_distance_limit-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 56
    "Losses" : 98
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 77 | $-54.92 |
| 1h | 77 | $-7.82 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
