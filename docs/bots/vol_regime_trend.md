# vol_regime_trend

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $87.06 |
| Reserved | $0.00 |
| Realized P&L | $-12.94 |
| Settled wins / losses | 0 / 10 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 18 / 24 |
| Recorded exit fees | $1.9471 |
| Calibration markets | 3 |
| Calibration logit offset | -0.0195 |
| Brier (markets) | 0.2887 (3) |
| ΔBrier vs market | -0.0442 |

[Order ledger](../../data/ledgers/vol_regime_trend-orders.csv) · [Trade ledger](../../data/ledgers/vol_regime_trend-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 0
    "Losses" : 10
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 4 | $-6.98 |
| 1h | 6 | $-5.96 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
