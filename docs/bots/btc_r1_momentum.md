# btc_r1_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $98.61 |
| Reserved | $0.00 |
| Realized P&L | $-1.39 |
| Settled wins / losses | 5 / 10 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 30 / 44 |
| Recorded exit fees | $4.0778 |
| Calibration markets | 9 |
| Calibration logit offset | -0.0418 |
| Brier (markets) | 0.1653 (9) |
| ΔBrier vs market | -0.0115 |

[Order ledger](../../data/ledgers/btc_r1_momentum-orders.csv) · [Trade ledger](../../data/ledgers/btc_r1_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 5
    "Losses" : 10
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 8 | $-0.81 |
| 1h | 7 | $-0.58 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
