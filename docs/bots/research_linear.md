# research_linear

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $106.15 |
| Reserved | $0.00 |
| Realized P&L | $+6.15 |
| Settled wins / losses | 25 / 29 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 56 / 65 |
| Recorded exit fees | $0.0650 |
| Calibration markets | 27 |
| Calibration logit offset | -0.1500 |
| Brier (markets) | 0.1241 (27) |
| ΔBrier vs market | +0.0055 |

[Order ledger](../../data/ledgers/research_linear-orders.csv) · [Trade ledger](../../data/ledgers/research_linear-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 25
    "Losses" : 29
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 29 | $-17.64 |
| 1h | 25 | $+23.78 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
