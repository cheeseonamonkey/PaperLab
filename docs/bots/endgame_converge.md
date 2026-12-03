# endgame_converge

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $77.05 |
| Reserved | $0.00 |
| Realized P&L | $-22.95 |
| Settled wins / losses | 10 / 8 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 26 / 40 |
| Recorded exit fees | $1.7824 |
| Calibration markets | 5 |
| Calibration logit offset | -0.0433 |
| Brier (markets) | 0.2086 (5) |
| ΔBrier vs market | -0.0143 |

[Order ledger](../../data/ledgers/endgame_converge-orders.csv) · [Trade ledger](../../data/ledgers/endgame_converge-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 10
    "Losses" : 8
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 9 | $-30.01 |
| 1h | 9 | $+7.06 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
