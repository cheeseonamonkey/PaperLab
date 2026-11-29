# cross_asset_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $120.08 |
| Reserved | $0.00 |
| Realized P&L | $+20.08 |
| Settled wins / losses | 13 / 6 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 27 / 30 |
| Recorded exit fees | $0.6554 |
| Calibration markets | 41 |
| Calibration logit offset | -0.0980 |
| Brier (markets) | 0.1293 (43) |
| ΔBrier vs market | +0.0046 |

[Order ledger](../../data/ledgers/cross_asset_momentum-orders.csv) · [Trade ledger](../../data/ledgers/cross_asset_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 13
    "Losses" : 6
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 8 | $+5.16 |
| 1h | 11 | $+14.92 |

## Research

The shared research candidate is evaluated separately; it is not deployed to this account. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
