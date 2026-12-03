# cross_asset_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $114.64 |
| Reserved | $0.00 |
| Realized P&L | $+14.64 |
| Settled wins / losses | 14 / 11 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 39 / 50 |
| Recorded exit fees | $2.1298 |
| Calibration markets | 61 |
| Calibration logit offset | -0.0811 |
| Brier (markets) | 0.1433 (63) |
| ΔBrier vs market | +0.0026 |

[Order ledger](../../data/ledgers/cross_asset_momentum-orders.csv) · [Trade ledger](../../data/ledgers/cross_asset_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 14
    "Losses" : 11
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 11 | $-0.32 |
| 1h | 14 | $+14.96 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
