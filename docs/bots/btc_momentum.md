# btc_momentum

Paper account · simulated orders

| Metric | Value |
|---|---:|
| Cash | $113.42 |
| Reserved | $0.00 |
| Realized P&L | $+13.42 |
| Settled wins / losses | 11 / 6 |
| Open positions | 0 |
| Pending orders | 0 |
| Orders filled / placed | 25 / 28 |
| Recorded exit fees | $0.8096 |
| Calibration markets | 46 |
| Calibration logit offset | -0.1317 |
| Brier (markets) | 0.1282 (48) |
| ΔBrier vs market | +0.0049 |

[Order ledger](../../data/ledgers/btc_momentum-orders.csv) · [Trade ledger](../../data/ledgers/btc_momentum-trades.csv) · [Overview](../../REPORT.md)

```mermaid
pie title Settled simulated trades
    "Wins" : 11
    "Losses" : 6
```

## Results by market horizon

| Horizon | Closed trades | Realized P&L |
|---|---:|---:|
| 15m | 7 | $+6.79 |
| 1h | 10 | $+6.62 |

## Research

The shared research candidate is evaluated separately; it is not deployed to this account. [Latest experiments](../research/latest.md) · [Research plan](../RESEARCH.md)

Historical fills use later displayed prices with modeled fees/slippage; prior live-book crossing fills did not establish queue priority.
