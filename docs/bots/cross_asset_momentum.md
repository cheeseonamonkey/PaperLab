# cross_asset_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $121.40 |
| Reserved | $0.00 |
| Realized P&L | $+21.40 |
| Settled wins / losses | 14 / 6 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 29 / 33 |
| Recorded exit fees | $0.8226 |
| Calibration markets | 46 |
| Calibration logit offset | -0.1318 |
| Brier (markets) | 0.1282 (48) |
| ΔBrier vs market | +0.0048 |

[Order ledger](../../data/ledgers/cross_asset_momentum-orders.csv) · [Trade ledger](../../data/ledgers/cross_asset_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 14
    "Losses" : 6
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 8 | $+5.16 |
| 1h | 12 | $+16.24 |

## Research

The shared research candidate is evaluated separately; it is not deployed to this account. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
