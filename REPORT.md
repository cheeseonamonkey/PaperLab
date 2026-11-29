# Paper Lab — Polymarket US

Venue: **Polymarket US**, BTC 15m and 1h BRTI Up/Down. All orders **simulated**.
Accounts: **26 independent $100 bankrolls**, not a shared pool. Latest successful observation: **2026-11-29T01:58:00+00:00**.

Research sample: **44 markets tracked / 44 officially settled / 369 settled strategy positions**.

Previous live polling: **1989 attempts / 845 recorded / 1144 skipped**. Last error: ValueError: US book timestamp stale/in future.

Last hourly replay: **2026-11-29T01:00:00+00:00–2026-11-29T02:00:00+00:00 UTC**, 113 historical price observations from 5 markets (0 unavailable).

| Strategy | Paper cash | Realized P&L | Win rate | Brier (markets) | ΔBrier vs market | Settled | Open | Pending limits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [book_imbalance](docs/bots/book_imbalance.md) | $84.06 | $-15.94 | 19/57 (33.3%) | 0.122 (n=33) | +0.003 | 57 | 0 | 0 |
| [brti_distance](docs/bots/brti_distance.md) | $40.62 | $-59.38 | 32/97 (33.0%) | 0.155 (n=43) | -0.021 | 97 | 0 | 0 |
| [brti_distance_limit](docs/bots/brti_distance_limit.md) | $40.62 | $-59.38 | 32/97 (33.0%) | 0.155 (n=43) | -0.021 | 97 | 0 | 0 |
| [btc_momentum](docs/bots/btc_momentum.md) | $113.42 | $+13.42 | 11/17 (64.7%) | 0.129 (n=43) | +0.005 | 17 | 0 | 0 |
| [btc_reversion](docs/bots/btc_reversion.md) | $117.31 | $+17.31 | 15/23 (65.2%) | 0.131 (n=43) | +0.002 | 23 | 0 | 0 |
| [conv_gru](docs/bots/conv_gru.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.216 (n=1) | -0.032 | 1 | 0 | 0 |
| [cross_asset_momentum](docs/bots/cross_asset_momentum.md) | $120.08 | $+20.08 | 13/19 (68.4%) | 0.129 (n=43) | +0.005 | 19 | 0 | 0 |
| [depthwise_tcn](docs/bots/depthwise_tcn.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.244 (n=1) | -0.059 | 1 | 0 | 0 |
| [lstm](docs/bots/lstm.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.284 (n=1) | -0.099 | 1 | 0 | 0 |
| [market_implied](docs/bots/market_implied.md) | $100.00 | $+0.00 | — | 0.134 (n=43) | +0.000 | 0 | 0 | 0 |
| [research_linear](docs/bots/research_linear.md) | $106.15 | $+6.15 | 25/54 (46.3%) | 0.124 (n=27) | +0.006 | 54 | 0 | 0 |
| [skip_gru_2](docs/bots/skip_gru_2.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.256 (n=1) | -0.071 | 1 | 0 | 0 |
| [stacked_rnn](docs/bots/stacked_rnn.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.260 (n=1) | -0.076 | 1 | 0 | 0 |
| [eth_lead_btc](docs/bots/eth_lead_btc.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [sol_lead_btc](docs/bots/sol_lead_btc.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [xrp_lead_btc](docs/bots/xrp_lead_btc.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [btc_r1_momentum](docs/bots/btc_r1_momentum.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [btc_r15_momentum](docs/bots/btc_r15_momentum.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [vol_regime_trend](docs/bots/vol_regime_trend.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [vol_regime_fade](docs/bots/vol_regime_fade.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [strike_snap](docs/bots/strike_snap.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [endgame_converge](docs/bots/endgame_converge.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [flat_tie_bias](docs/bots/flat_tie_bias.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [deep_discount](docs/bots/deep_discount.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [alt_divergence](docs/bots/alt_divergence.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [sp500_context](docs/bots/sp500_context.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |

Market-midpoint benchmark: Brier 0.134 / log loss 0.411 across 43 settled markets.

Win rate is settled simulated fills only. Forecasts estimate Up probability; Brier and log loss use the official outcome.
Forecast losses average snapshots within each market, then average markets. Positive ΔBrier means improvement over the paired market midpoint; lower Brier/log loss is better.
Realized profit is **not** total equity: active positions are not marked to market.
Historical batches use archived display prices, not executable order books. Buy and sell fills are delayed fee-adjusted price proxies; actual liquidity and slippage are unknown.
Legacy live-book limit fills used a later book crossing and displayed size, never proven queue priority. Historic orders retain their original fee assumptions.
Five legacy checkpoint accounts abstain in this fresh-start run; the repository-trained research candidate is evaluated separately.
The remaining seven strategies are explicit deterministic baselines, including a no-trade account.
No authentication, private APIs, real orders, funds or wallets.
