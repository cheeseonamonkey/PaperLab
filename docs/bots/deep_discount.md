# deep_discount

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $98.68 |
| Reserved | $0.00 |
| Realized P&L | $-1.32 |
| Settled wins / losses | 0 / 1 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 1 / 2 |
| Recorded exit fees | $0.0815 |
| Calibration markets | 2 |
| Calibration logit offset | -0.0495 |
| Brier (markets) | 0.2463 (2) |
| ΔBrier vs market | -0.1580 |

[Order ledger](../../data/ledgers/deep_discount-orders.csv) · [Trade ledger](../../data/ledgers/deep_discount-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 0
    "Losses" : 1
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 1 | $-1.32 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
