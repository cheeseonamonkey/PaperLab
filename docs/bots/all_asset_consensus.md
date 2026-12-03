# all_asset_consensus

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $51.56 |
| Reserved | $0.00 |
| Realized P&L | $-48.44 |
| Settled wins / losses | 0 / 31 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 62 / 87 |
| Recorded exit fees | $7.2339 |
| Calibration markets | 5 |
| Calibration logit offset | -0.0555 |
| Brier (markets) | 0.4005 (5) |
| ΔBrier vs market | -0.2006 |

[Order ledger](../../data/ledgers/all_asset_consensus-orders.csv) · [Trade ledger](../../data/ledgers/all_asset_consensus-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 0
    "Losses" : 31
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 10 | $-17.17 |
| 1h | 21 | $-31.27 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
