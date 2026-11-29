# Strategy pages

These pages are generated views of the paper state. For account balances, fills, and forecast scores, use the linked page or [REPORT.md](../../REPORT.md) as the current record; this index intentionally stores no metric snapshots.

## Active signal families

| Strategy | What it tests | Relationship |
|---|---|---|
| [book_imbalance](book_imbalance.md) | YES-side order-book depth imbalance | Distinct feature family; abstains during historical price-only replay |
| [brti_distance](brti_distance.md) | BRTI distance from strike with volatility | Shares its probability signal with `brti_distance_limit` |
| [brti_distance_limit](brti_distance_limit.md) | Same BRTI distance probability | Execution variant of `brti_distance`; not an independent forecast |
| [btc_momentum](btc_momentum.md) | Short BTC momentum against implied odds | Sign-reversed counterpart to `btc_reversion` |
| [btc_reversion](btc_reversion.md) | Counter-trend BTC signal against implied odds | Sign-reversed counterpart to `btc_momentum` |
| [cross_asset_momentum](cross_asset_momentum.md) | BTC, ETH, SOL, and XRP momentum | Related to `btc_momentum` through shared BTC input |
| [research_linear](research_linear.md) | Causal logistic adjustment to market odds using completed returns | Shared research candidate; dedicated paper account |
| [eth_lead_btc](eth_lead_btc.md) | ETH 1-minute lead vs implied odds | Related to `cross_asset_momentum` via shared alt input |
| [sol_lead_btc](sol_lead_btc.md) | SOL 1-minute lead vs implied odds | Related to `cross_asset_momentum` via shared alt input |
| [xrp_lead_btc](xrp_lead_btc.md) | XRP 1-minute lead vs implied odds | Related to `cross_asset_momentum` via shared alt input |
| [btc_r1_momentum](btc_r1_momentum.md) | BTC 1-minute momentum vs implied odds | Momentum variant of `btc_momentum` (different lookback) |
| [btc_r15_momentum](btc_r15_momentum.md) | BTC 15-minute momentum vs implied odds | Momentum variant of `btc_momentum` (different lookback) |
| [vol_regime_trend](vol_regime_trend.md) | BTC momentum in high-volatility windows only | Regime-filtered `btc_momentum`; abstains outside trigger |
| [vol_regime_fade](vol_regime_fade.md) | BTC fade in high-volatility windows only | Sign-reversed counterpart to `vol_regime_trend` |
| [strike_snap](strike_snap.md) | Raw strike distance without volatility scaling | Simplified cousin of `brti_distance` |
| [endgame_converge](endgame_converge.md) | Convergence tilt as window expiry approaches | Uses strike-distance sign and time left |
| [flat_tie_bias](flat_tie_bias.md) | Up tilt on flat windows | Exploits the documented crypto tie-settles-Up rule; mostly abstains |
| [deep_discount](deep_discount.md) | Value tilt on cheap prices with favorable distance | Conditional; mostly abstains |
| [alt_divergence](alt_divergence.md) | Alt-move catch-up tilt when BTC is flat | Conditional; mostly abstains |
| [sp500_context](sp500_context.md) | S&P 500 context tilt | Independent exogenous context family |

## Benchmarks and inactive legacy models

| Strategy | Role |
|---|---|
| [market_implied](market_implied.md) | Hold-only market benchmark; never trades |
| [conv_gru](conv_gru.md) | Inactive legacy checkpoint; abstains |
| [depthwise_tcn](depthwise_tcn.md) | Inactive legacy checkpoint; abstains |
| [lstm](lstm.md) | Inactive legacy checkpoint; abstains |
| [skip_gru_2](skip_gru_2.md) | Inactive legacy checkpoint; abstains |
| [stacked_rnn](stacked_rnn.md) | Inactive legacy checkpoint; abstains |

## How to read these pages

- [Research plan](../RESEARCH.md) defines forecast evaluation and promotion criteria.
- [Execution policy](../EXECUTION.md) distinguishes delayed historical display-price proxies from legacy book-crossing fills.
- [Operations](../OPERATIONS.md) covers collection, persistence, fees, and workflow behavior.
- [Daily audit](../AUDIT.md) is the review checklist.
- The [paper overview](../../README.md) links the complete account comparison and its caveats.

Each strategy retains an isolated simulated bankroll. Related variants are not independent evidence. Historical fills use display-price proxies; older book-crossing fills do not establish queue priority or real execution.
