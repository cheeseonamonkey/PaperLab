# Paper Lab — Polymarket US

Venue: **Polymarket US**, BTC 15m and 1h BRTI Up/Down. All orders **simulated**.
Accounts: **28 independent $100 bankrolls**, not a shared pool. Latest successful observation: **2026-12-03T20:54:00+00:00**.

Research sample: **10 markets tracked / 9 officially settled / 808 settled strategy positions**.

Previous live polling: **1989 attempts / 845 recorded / 1144 skipped**. Last error: ValueError: US book timestamp stale/in future.

Last hourly replay: **2026-12-03T20:00:00+00:00–2026-12-03T21:00:00+00:00 UTC**, 93 historical price observations from 5 markets (0 unavailable).

| Strategy | Paper cash | Realized P&L | Win rate | Brier (markets) | ΔBrier vs market | Settled | Open | Pending limits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [all_asset_consensus](docs/bots/all_asset_consensus.md) | $30.06 | $-69.94 | 5/55 (9.1%) | 0.362 (n=9) | -0.211 | 55 | 0 | 0 |
| [alt_divergence](docs/bots/alt_divergence.md) | $100.00 | $+0.00 | — | 0.572 (n=6) | -0.327 | 0 | 0 | 0 |
| [book_imbalance](docs/bots/book_imbalance.md) | $84.06 | $-15.94 | 19/57 (33.3%) | 0.122 (n=33) | +0.003 | 57 | 0 | 0 |
| [brti_distance](docs/bots/brti_distance.md) | $29.28 | $-70.72 | 67/185 (36.2%) | 0.177 (n=67) | -0.034 | 185 | 0 | 0 |
| [brti_distance_limit](docs/bots/brti_distance_limit.md) | $29.28 | $-70.72 | 67/185 (36.2%) | 0.177 (n=67) | -0.034 | 185 | 0 | 0 |
| [btc_momentum](docs/bots/btc_momentum.md) | $76.98 | $-23.02 | 16/53 (30.2%) | 0.143 (n=67) | -0.000 | 53 | 0 | 0 |
| [btc_r15_momentum](docs/bots/btc_r15_momentum.md) | $76.87 | $-18.94 | 0/5 (0.0%) | 0.165 (n=9) | -0.011 | 5 | 2 | 0 |
| [btc_r1_momentum](docs/bots/btc_r1_momentum.md) | $98.61 | $-1.39 | 5/15 (33.3%) | 0.165 (n=9) | -0.011 | 15 | 0 | 0 |
| [btc_reversion](docs/bots/btc_reversion.md) | $95.37 | $-4.63 | 24/52 (46.2%) | 0.141 (n=67) | +0.002 | 52 | 0 | 0 |
| [conv_gru](docs/bots/conv_gru.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.216 (n=1) | -0.032 | 1 | 0 | 0 |
| [cross_asset_momentum](docs/bots/cross_asset_momentum.md) | $105.02 | $+5.02 | 14/32 (43.8%) | 0.142 (n=67) | +0.001 | 32 | 0 | 0 |
| [cross_horizon_carry](docs/bots/cross_horizon_carry.md) | $31.70 | $-68.30 | 4/32 (12.5%) | 0.475 (n=9) | -0.312 | 32 | 0 | 0 |
| [deep_discount](docs/bots/deep_discount.md) | $98.68 | $-1.32 | 0/1 (0.0%) | 0.246 (n=2) | -0.158 | 1 | 0 | 0 |
| [depthwise_tcn](docs/bots/depthwise_tcn.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.244 (n=1) | -0.059 | 1 | 0 | 0 |
| [endgame_converge](docs/bots/endgame_converge.md) | $78.94 | $-21.06 | 12/22 (54.5%) | 0.161 (n=9) | -0.008 | 22 | 0 | 0 |
| [eth_lead_btc](docs/bots/eth_lead_btc.md) | $100.00 | $+0.00 | — | 0.157 (n=9) | -0.003 | 0 | 0 | 0 |
| [flat_tie_bias](docs/bots/flat_tie_bias.md) | $99.51 | $-0.49 | 0/1 (0.0%) | 0.064 (n=2) | -0.026 | 1 | 0 | 0 |
| [lstm](docs/bots/lstm.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.284 (n=1) | -0.099 | 1 | 0 | 0 |
| [market_implied](docs/bots/market_implied.md) | $100.00 | $+0.00 | — | 0.143 (n=67) | +0.000 | 0 | 0 | 0 |
| [research_linear](docs/bots/research_linear.md) | $106.15 | $+6.15 | 25/54 (46.3%) | 0.124 (n=27) | +0.006 | 54 | 0 | 0 |
| [skip_gru_2](docs/bots/skip_gru_2.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.256 (n=1) | -0.071 | 1 | 0 | 0 |
| [sol_lead_btc](docs/bots/sol_lead_btc.md) | $100.00 | $+0.00 | — | 0.159 (n=9) | -0.005 | 0 | 0 | 0 |
| [sp500_context](docs/bots/sp500_context.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [stacked_rnn](docs/bots/stacked_rnn.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.260 (n=1) | -0.076 | 1 | 0 | 0 |
| [strike_snap](docs/bots/strike_snap.md) | $60.21 | $-25.51 | 5/23 (21.7%) | 0.204 (n=9) | -0.050 | 23 | 2 | 0 |
| [vol_regime_fade](docs/bots/vol_regime_fade.md) | $110.00 | $+10.00 | 8/13 (61.5%) | 0.126 (n=7) | +0.012 | 13 | 0 | 0 |
| [vol_regime_trend](docs/bots/vol_regime_trend.md) | $76.92 | $-23.08 | 1/18 (5.6%) | 0.174 (n=7) | -0.036 | 18 | 0 | 0 |
| [xrp_lead_btc](docs/bots/xrp_lead_btc.md) | $100.00 | $+0.00 | — | 0.157 (n=9) | -0.003 | 0 | 0 | 0 |

Market-midpoint benchmark: Brier 0.143 / log loss 0.434 across 67 settled markets.

Win rate is settled simulated fills only. Forecasts estimate Up probability; Brier and log loss use the official outcome.
Forecast losses average snapshots within each market, then average markets. Positive ΔBrier means improvement over the paired market midpoint; lower Brier/log loss is better.
Realized profit is **not** total equity: active positions are not marked to market.
Historical batches use archived display prices, not executable order books. Buy and sell fills are delayed fee-adjusted price proxies; actual liquidity and slippage are unknown.
Legacy live-book limit fills used a later book crossing and displayed size, never proven queue priority. Historic orders retain their original fee assumptions.
Five legacy checkpoint accounts abstain in this fresh-start run; the repository-trained research candidate is evaluated separately.
The remaining seven strategies are explicit deterministic baselines, including a no-trade account.
No authentication, private APIs, real orders, funds or wallets.
