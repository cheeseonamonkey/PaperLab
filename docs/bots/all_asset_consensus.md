# all_asset_consensus

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $30.06 |
| Reserved | $0.00 |
| Realized P&L | $-69.94 |
| Settled wins / losses | 5 / 50 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 109 / 148 |
| Recorded exit fees | $12.0096 |
| Calibration markets | 9 |
| Calibration logit offset | -0.0359 |
| Brier (markets) | 0.3624 (9) |
| ΔBrier vs market | -0.2113 |

[Order ledger](../../data/ledgers/all_asset_consensus-orders.csv) · [Trade ledger](../../data/ledgers/all_asset_consensus-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 5
    "Losses" : 50
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 20 | $-24.12 |
| 1h | 35 | $-45.82 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
