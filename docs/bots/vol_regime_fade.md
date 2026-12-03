# vol_regime_fade

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $104.06 |
| Reserved | $0.00 |
| Realized P&L | $+4.06 |
| Settled wins / losses | 3 / 3 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 12 / 22 |
| Recorded exit fees | $1.8235 |
| Calibration markets | 3 |
| Calibration logit offset | -0.0186 |
| Brier (markets) | 0.2141 (3) |
| ΔBrier vs market | +0.0304 |

[Order ledger](../../data/ledgers/vol_regime_fade-orders.csv) · [Trade ledger](../../data/ledgers/vol_regime_fade-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 3
    "Losses" : 3
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 3 | $+4.14 |
| 1h | 3 | $-0.08 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
