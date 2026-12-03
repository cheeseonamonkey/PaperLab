# vol_regime_trend

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $76.92 |
| Reserved | $0.00 |
| Realized P&L | $-23.08 |
| Settled wins / losses | 1 / 17 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 33 / 41 |
| Recorded exit fees | $3.9754 |
| Calibration markets | 7 |
| Calibration logit offset | -0.0436 |
| Brier (markets) | 0.1743 (7) |
| ΔBrier vs market | -0.0356 |

[Order ledger](../../data/ledgers/vol_regime_trend-orders.csv) · [Trade ledger](../../data/ledgers/vol_regime_trend-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 1
    "Losses" : 17
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 10 | $-14.43 |
| 1h | 8 | $-8.65 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
