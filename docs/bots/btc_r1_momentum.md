# btc_r1_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $100.74 |
| Reserved | $0.00 |
| Realized P&L | $+0.74 |
| Settled wins / losses | 4 / 5 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 18 / 27 |
| Recorded exit fees | $2.1839 |
| Calibration markets | 5 |
| Calibration logit offset | -0.0477 |
| Brier (markets) | 0.2031 (5) |
| ΔBrier vs market | -0.0089 |

[Order ledger](../../data/ledgers/btc_r1_momentum-orders.csv) · [Trade ledger](../../data/ledgers/btc_r1_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 4
    "Losses" : 5
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 4 | $+1.26 |
| 1h | 5 | $-0.52 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
