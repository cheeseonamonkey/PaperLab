# cross_horizon_carry

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $31.70 |
| Reserved | $0.00 |
| Realized P&L | $-68.30 |
| Settled wins / losses | 4 / 28 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 53 / 74 |
| Recorded exit fees | $6.6573 |
| Calibration markets | 9 |
| Calibration logit offset | +0.0018 |
| Brier (markets) | 0.4755 (9) |
| ΔBrier vs market | -0.3117 |

[Order ledger](../../data/ledgers/cross_horizon_carry-orders.csv) · [Trade ledger](../../data/ledgers/cross_horizon_carry-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 4
    "Losses" : 28
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 14 | $-51.85 |
| 1h | 18 | $-16.45 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
