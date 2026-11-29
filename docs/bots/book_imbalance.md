# book_imbalance

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $84.06 |
| Reserved | $0.00 |
| Realized P&L | $-15.94 |
| Settled wins / losses | 19 / 38 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 89 / 107 |
| Recorded exit fees | $1.8853 |
| Calibration markets | 31 |
| Calibration logit offset | -0.1500 |
| Brier (markets) | 0.1219 (33) |
| ΔBrier vs market | +0.0027 |

[Order ledger](../../data/ledgers/book_imbalance-orders.csv) · [Trade ledger](../../data/ledgers/book_imbalance-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 19
    "Losses" : 38
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 31 | $-13.59 |
| 1h | 26 | $-2.35 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
