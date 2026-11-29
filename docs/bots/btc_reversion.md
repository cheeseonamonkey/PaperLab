# btc_reversion

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $92.20 |
| Reserved | $0.00 |
| Realized P&L | $-7.80 |
| Settled wins / losses | 15 / 16 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 39 / 45 |
| Recorded exit fees | $1.5042 |
| Calibration markets | 56 |
| Calibration logit offset | -0.0358 |
| Brier (markets) | 0.1407 (58) |
| ΔBrier vs market | +0.0010 |

[Order ledger](../../data/ledgers/btc_reversion-orders.csv) · [Trade ledger](../../data/ledgers/btc_reversion-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 15
    "Losses" : 16
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 11 | $-15.36 |
| 1h | 20 | $+7.56 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
