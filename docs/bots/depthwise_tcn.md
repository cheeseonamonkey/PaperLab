# depthwise_tcn

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $95.00 |
| Reserved | $0.00 |
| Realized P&L | $-5.00 |
| Settled wins / losses | 0 / 1 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 0 / 0 |
| Recorded exit fees | $0.0000 |
| Calibration markets | 0 |
| Calibration logit offset | +0.0000 |
| Brier (markets) | 0.2440 (1) |
| ΔBrier vs market | -0.0594 |

[Order ledger](../../data/ledgers/depthwise_tcn-orders.csv) · [Trade ledger](../../data/ledgers/depthwise_tcn-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 0
    "Losses" : 1
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 1 | $-5.00 |
| 1h | 0 | $+0.00 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
