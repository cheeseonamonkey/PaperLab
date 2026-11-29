# btc_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $111.60 |
| Reserved | $0.00 |
| Realized P&L | $+11.60 |
| Settled wins / losses | 11 / 8 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 29 / 36 |
| Recorded exit fees | $1.3147 |
| Calibration markets | 56 |
| Calibration logit offset | -0.0354 |
| Brier (markets) | 0.1382 (58) |
| ΔBrier vs market | +0.0035 |

[Order ledger](../../data/ledgers/btc_momentum-orders.csv) · [Trade ledger](../../data/ledgers/btc_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 11
    "Losses" : 8
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 7 | $+6.79 |
| 1h | 12 | $+4.80 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
