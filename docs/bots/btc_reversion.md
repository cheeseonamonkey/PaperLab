# btc_reversion

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $91.03 |
| Reserved | $0.00 |
| Realized P&L | $-8.97 |
| Settled wins / losses | 19 / 25 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 64 / 90 |
| Recorded exit fees | $4.4730 |
| Calibration markets | 61 |
| Calibration logit offset | -0.0854 |
| Brier (markets) | 0.1438 (63) |
| ΔBrier vs market | +0.0020 |

[Order ledger](../../data/ledgers/btc_reversion-orders.csv) · [Trade ledger](../../data/ledgers/btc_reversion-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 19
    "Losses" : 25
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 17 | $-15.84 |
| 1h | 27 | $+6.87 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
