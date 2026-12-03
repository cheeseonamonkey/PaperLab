# vol_regime_fade

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $110.00 |
| Reserved | $0.00 |
| Realized P&L | $+10.00 |
| Settled wins / losses | 8 / 5 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 24 / 41 |
| Recorded exit fees | $4.7863 |
| Calibration markets | 7 |
| Calibration logit offset | -0.0354 |
| Brier (markets) | 0.1265 (7) |
| ΔBrier vs market | +0.0122 |

[Order ledger](../../data/ledgers/vol_regime_fade-orders.csv) · [Trade ledger](../../data/ledgers/vol_regime_fade-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 8
    "Losses" : 5
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 7 | $+5.70 |
| 1h | 6 | $+4.30 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
