# endgame_converge

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $78.94 |
| Reserved | $0.00 |
| Realized P&L | $-21.06 |
| Settled wins / losses | 12 / 10 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 32 / 56 |
| Recorded exit fees | $2.4534 |
| Calibration markets | 9 |
| Calibration logit offset | -0.0334 |
| Brier (markets) | 0.1614 (9) |
| ΔBrier vs market | -0.0075 |

[Order ledger](../../data/ledgers/endgame_converge-orders.csv) · [Trade ledger](../../data/ledgers/endgame_converge-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 12
    "Losses" : 10
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 13 | $-28.12 |
| 1h | 9 | $+7.06 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
