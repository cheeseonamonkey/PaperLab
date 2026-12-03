# cross_asset_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $105.02 |
| Reserved | $0.00 |
| Realized P&L | $+5.02 |
| Settled wins / losses | 14 / 18 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 52 / 65 |
| Recorded exit fees | $3.8383 |
| Calibration markets | 65 |
| Calibration logit offset | -0.0733 |
| Brier (markets) | 0.1423 (67) |
| ΔBrier vs market | +0.0010 |

[Order ledger](../../data/ledgers/cross_asset_momentum-orders.csv) · [Trade ledger](../../data/ledgers/cross_asset_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 14
    "Losses" : 18
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 15 | $-5.15 |
| 1h | 17 | $+10.17 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
