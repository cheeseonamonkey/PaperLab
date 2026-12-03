# flat_tie_bias

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $99.51 |
| Reserved | $0.00 |
| Realized P&L | $-0.49 |
| Settled wins / losses | 0 / 1 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 1 / 1 |
| Recorded exit fees | $0.0302 |
| Calibration markets | 2 |
| Calibration logit offset | -0.0250 |
| Brier (markets) | 0.0641 (2) |
| ΔBrier vs market | -0.0264 |

[Order ledger](../../data/ledgers/flat_tie_bias-orders.csv) · [Trade ledger](../../data/ledgers/flat_tie_bias-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 0
    "Losses" : 1
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 1 | $-0.49 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
