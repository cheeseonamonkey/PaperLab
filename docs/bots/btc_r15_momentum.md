# btc_r15_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $76.87 |
| Reserved | $0.00 |
| Realized P&L | $-18.94 |
| Settled wins / losses | 0 / 5 |
| Open positions | 2 |
| Pending orders | 0 |
| Orders filled / placed | 7 / 14 |
| Recorded exit fees | $1.1673 |
| Calibration markets | 9 |
| Calibration logit offset | -0.0402 |
| Brier (markets) | 0.1646 (9) |
| ΔBrier vs market | -0.0108 |

[Order ledger](../../data/ledgers/btc_r15_momentum-orders.csv) · [Trade ledger](../../data/ledgers/btc_r15_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 0
    "Losses" : 5
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 5 | $-18.94 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
