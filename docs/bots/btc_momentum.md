# btc_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $90.27 |
| Reserved | $0.00 |
| Realized P&L | $-9.73 |
| Settled wins / losses | 13 / 25 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 65 / 83 |
| Recorded exit fees | $5.4099 |
| Calibration markets | 61 |
| Calibration logit offset | -0.0792 |
| Brier (markets) | 0.1440 (63) |
| ΔBrier vs market | +0.0019 |

[Order ledger](../../data/ledgers/btc_momentum-orders.csv) · [Trade ledger](../../data/ledgers/btc_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 13
    "Losses" : 25
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 15 | $-7.29 |
| 1h | 23 | $-2.44 |

## Research

Research models are used only by eligible research and fork accounts; other strategies remain independent. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
