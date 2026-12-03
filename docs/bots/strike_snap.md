# strike_snap

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $78.56 |
| Reserved | $0.00 |
| Realized P&L | $-21.44 |
| Settled wins / losses | 4 / 11 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 28 / 52 |
| Recorded exit fees | $3.6385 |
| Calibration markets | 5 |
| Calibration logit offset | -0.0346 |
| Brier (markets) | 0.2617 (5) |
| ΔBrier vs market | -0.0675 |

[Order ledger](../../data/ledgers/strike_snap-orders.csv) · [Trade ledger](../../data/ledgers/strike_snap-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 4
    "Losses" : 11
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 7 | $-14.72 |
| 1h | 8 | $-6.72 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
