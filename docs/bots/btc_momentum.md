# btc_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $76.98 |
| Reserved | $0.00 |
| Realized P&L | $-23.02 |
| Settled wins / losses | 16 / 37 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 94 / 116 |
| Recorded exit fees | $8.6962 |
| Calibration markets | 65 |
| Calibration logit offset | -0.0720 |
| Brier (markets) | 0.1435 (67) |
| ΔBrier vs market | -0.0002 |

[Order ledger](../../data/ledgers/btc_momentum-orders.csv) · [Trade ledger](../../data/ledgers/btc_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 16
    "Losses" : 37
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 24 | $-14.02 |
| 1h | 29 | $-9.01 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
