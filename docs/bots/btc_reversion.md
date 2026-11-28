# btc_reversion

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $117.31 |
| Reserved | $0.00 |
| Realized P&L | $+17.31 |
| Settled wins / losses | 15 / 8 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 31 / 34 |
| Recorded exit fees | $0.6356 |
| Calibration markets | 36 |
| Calibration logit offset | -0.1436 |
| Brier (markets) | 0.1256 (38) |
| ΔBrier vs market | +0.0039 |

[Order ledger](../../data/ledgers/btc_reversion-orders.csv) · [Trade ledger](../../data/ledgers/btc_reversion-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 15
    "Losses" : 8
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 8 | $-5.67 |
| 1h | 15 | $+22.98 |

## Research

The shared research candidate is evaluated separately; it is not deployed to this account. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
