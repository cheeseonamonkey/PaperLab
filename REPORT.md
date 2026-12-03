# Paper Lab — Polymarket US

Venue: **Polymarket US**, BTC 15m and 1h BRTI Up/Down. All orders **simulated**.
Accounts: **28 independent $100 bankrolls**, not a shared pool. Latest successful observation: **2026-12-03T19:56:00+00:00**.

Research sample: **64 markets tracked / 64 officially settled / 673 settled strategy positions**.

Previous live polling: **1989 attempts / 845 recorded / 1144 skipped**. Last error: ValueError: US book timestamp stale/in future.

Last hourly replay: **2026-12-03T19:00:00+00:00–2026-12-03T20:00:00+00:00 UTC**, 106 historical price observations from 5 markets (0 unavailable).

| Strategy | Paper cash | Realized P&L | Win rate | Brier (markets) | ΔBrier vs market | Settled | Open | Pending limits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [all_asset_consensus](docs/bots/all_asset_consensus.md) | $51.56 | $-48.44 | 0/31 (0.0%) | 0.401 (n=5) | -0.201 | 31 | 0 | 0 |
| [alt_divergence](docs/bots/alt_divergence.md) | $100.00 | $+0.00 | — | 0.490 (n=3) | -0.284 | 0 | 0 | 0 |
| [book_imbalance](docs/bots/book_imbalance.md) | $84.06 | $-15.94 | 19/57 (33.3%) | 0.122 (n=33) | +0.003 | 57 | 0 | 0 |
| [brti_distance](docs/bots/brti_distance.md) | $32.39 | $-67.61 | 62/171 (36.3%) | 0.180 (n=63) | -0.034 | 171 | 0 | 0 |
| [brti_distance_limit](docs/bots/brti_distance_limit.md) | $32.39 | $-67.61 | 62/171 (36.3%) | 0.180 (n=63) | -0.034 | 171 | 0 | 0 |
| [btc_momentum](docs/bots/btc_momentum.md) | $90.27 | $-9.73 | 13/38 (34.2%) | 0.144 (n=63) | +0.002 | 38 | 0 | 0 |
| [btc_r15_momentum](docs/bots/btc_r15_momentum.md) | $100.00 | $+0.00 | — | 0.195 (n=5) | -0.001 | 0 | 0 | 0 |
| [btc_r1_momentum](docs/bots/btc_r1_momentum.md) | $100.74 | $+0.74 | 4/9 (44.4%) | 0.203 (n=5) | -0.009 | 9 | 0 | 0 |
| [btc_reversion](docs/bots/btc_reversion.md) | $91.03 | $-8.97 | 19/44 (43.2%) | 0.144 (n=63) | +0.002 | 44 | 0 | 0 |
| [conv_gru](docs/bots/conv_gru.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.216 (n=1) | -0.032 | 1 | 0 | 0 |
| [cross_asset_momentum](docs/bots/cross_asset_momentum.md) | $114.64 | $+14.64 | 14/25 (56.0%) | 0.143 (n=63) | +0.003 | 25 | 0 | 0 |
| [cross_horizon_carry](docs/bots/cross_horizon_carry.md) | $63.37 | $-36.63 | 4/18 (22.2%) | 0.435 (n=5) | -0.222 | 18 | 0 | 0 |
| [deep_discount](docs/bots/deep_discount.md) | $98.68 | $-1.32 | 0/1 (0.0%) | 0.246 (n=2) | -0.158 | 1 | 0 | 0 |
| [depthwise_tcn](docs/bots/depthwise_tcn.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.244 (n=1) | -0.059 | 1 | 0 | 0 |
| [endgame_converge](docs/bots/endgame_converge.md) | $77.05 | $-22.95 | 10/18 (55.6%) | 0.209 (n=5) | -0.014 | 18 | 0 | 0 |
| [eth_lead_btc](docs/bots/eth_lead_btc.md) | $100.00 | $+0.00 | — | 0.196 (n=5) | -0.002 | 0 | 0 | 0 |
| [flat_tie_bias](docs/bots/flat_tie_bias.md) | $100.00 | $+0.00 | — | 0.084 (n=1) | -0.031 | 0 | 0 | 0 |
| [lstm](docs/bots/lstm.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.284 (n=1) | -0.099 | 1 | 0 | 0 |
| [market_implied](docs/bots/market_implied.md) | $100.00 | $+0.00 | — | 0.146 (n=63) | +0.000 | 0 | 0 | 0 |
| [research_linear](docs/bots/research_linear.md) | $106.15 | $+6.15 | 25/54 (46.3%) | 0.124 (n=27) | +0.006 | 54 | 0 | 0 |
| [skip_gru_2](docs/bots/skip_gru_2.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.256 (n=1) | -0.071 | 1 | 0 | 0 |
| [sol_lead_btc](docs/bots/sol_lead_btc.md) | $100.00 | $+0.00 | — | 0.200 (n=5) | -0.006 | 0 | 0 | 0 |
| [sp500_context](docs/bots/sp500_context.md) | $100.00 | $+0.00 | — | — (n=0) | — | 0 | 0 | 0 |
| [stacked_rnn](docs/bots/stacked_rnn.md) | $95.00 | $-5.00 | 0/1 (0.0%) | 0.260 (n=1) | -0.076 | 1 | 0 | 0 |
| [strike_snap](docs/bots/strike_snap.md) | $78.56 | $-21.44 | 4/15 (26.7%) | 0.262 (n=5) | -0.067 | 15 | 0 | 0 |
| [vol_regime_fade](docs/bots/vol_regime_fade.md) | $104.06 | $+4.06 | 3/6 (50.0%) | 0.214 (n=3) | +0.030 | 6 | 0 | 0 |
| [vol_regime_trend](docs/bots/vol_regime_trend.md) | $87.06 | $-12.94 | 0/10 (0.0%) | 0.289 (n=3) | -0.044 | 10 | 0 | 0 |
| [xrp_lead_btc](docs/bots/xrp_lead_btc.md) | $100.00 | $+0.00 | — | 0.197 (n=5) | -0.003 | 0 | 0 | 0 |

Market-midpoint benchmark: Brier 0.146 / log loss 0.440 across 63 settled markets.

Win rate is settled simulated fills only. Forecasts estimate Up probability; Brier and log loss use the official outcome.
Forecast losses average snapshots within each market, then average markets. Positive ΔBrier means improvement over the paired market midpoint; lower Brier/log loss is better.
Realized profit is **not** total equity: active positions are not marked to market.
Historical batches use archived display prices, not executable order books. Buy and sell fills are delayed fee-adjusted price proxies; actual liquidity and slippage are unknown.
Legacy live-book limit fills used a later book crossing and displayed size, never proven queue priority. Historic orders retain their original fee assumptions.
Five legacy checkpoint accounts abstain in this fresh-start run; the repository-trained research candidate is evaluated separately.
The remaining seven strategies are explicit deterministic baselines, including a no-trade account.
No authentication, private APIs, real orders, funds or wallets.
