# brti_distance

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $40.62 |
| Reserved | $0.00 |
| Realized P&L | $-59.38 |
| Settled wins / losses | 32 / 65 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 170 / 230 |
| Recorded exit fees | $10.9849 |
| Calibration markets | 41 |
| Calibration logit offset | -0.1057 |
| Brier (markets) | 0.1547 (43) |
| ΔBrier vs market | -0.0208 |

[Order ledger](../../data/ledgers/brti_distance-orders.csv) · [Trade ledger](../../data/ledgers/brti_distance-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 32
    "Losses" : 65
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 50 | $-46.74 |
| 1h | 47 | $-12.64 |

## Research

The shared research candidate is evaluated separately; it is not deployed to this account. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
