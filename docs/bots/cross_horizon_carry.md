# cross_horizon_carry

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $63.37 |
| Reserved | $0.00 |
| Realized P&L | $-36.63 |
| Settled wins / losses | 4 / 14 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 32 / 47 |
| Recorded exit fees | $5.1333 |
| Calibration markets | 5 |
| Calibration logit offset | -0.0177 |
| Brier (markets) | 0.4348 (5) |
| ΔBrier vs market | -0.2220 |

[Order ledger](../../data/ledgers/cross_horizon_carry-orders.csv) · [Trade ledger](../../data/ledgers/cross_horizon_carry-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 4
    "Losses" : 14
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 8 | $-27.47 |
| 1h | 10 | $-9.15 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
