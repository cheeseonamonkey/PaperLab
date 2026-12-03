# strike_snap

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $60.21 |
| Reserved | $0.00 |
| Realized P&L | $-25.51 |
| Settled wins / losses | 5 / 18 |
| Open positions | 2 |
| Pending orders | 0 |
| Orders filled / placed | 45 / 74 |
| Recorded exit fees | $7.0084 |
| Calibration markets | 9 |
| Calibration logit offset | -0.0191 |
| Brier (markets) | 0.2039 (9) |
| ΔBrier vs market | -0.0501 |

[Order ledger](../../data/ledgers/strike_snap-orders.csv) · [Trade ledger](../../data/ledgers/strike_snap-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 5
    "Losses" : 18
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 12 | $-15.31 |
| 1h | 11 | $-10.19 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
