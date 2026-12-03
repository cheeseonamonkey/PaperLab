# btc_reversion

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $95.37 |
| Reserved | $0.00 |
| Realized P&L | $-4.63 |
| Settled wins / losses | 24 / 28 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 77 / 111 |
| Recorded exit fees | $7.1476 |
| Calibration markets | 65 |
| Calibration logit offset | -0.0747 |
| Brier (markets) | 0.1414 (67) |
| ΔBrier vs market | +0.0019 |

[Order ledger](../../data/ledgers/btc_reversion-orders.csv) · [Trade ledger](../../data/ledgers/btc_reversion-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 24
    "Losses" : 28
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 22 | $-15.61 |
| 1h | 30 | $+10.98 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
