# Paper Lab — Polymarket US

**28 simultaneous paper strategies, $100 independently simulated cash each**, using **Polymarket US** BTC 15-minute and 1-hour Up/Down (BRTI) markets today. The 20-series registry is wired as the validation boundary; non-BTC collection remains gated off. No accounts, wallet, exchange keys, real order placement or leverage.

- [Current results](REPORT.md) · [Persistent state](data/state.json) · [Raw, compressed observations](data/observations/) · [Workflows](../../actions) · [Documentation index](docs/README.md) · [Strategy pages](docs/bots/README.md)
- **Archive checkpoint complete:** `data/backfill/state.json` reached its configured September 22 start for the fixed target interval ending November 18 UTC. This does not prove complete source coverage or include later hours automatically.
- Historical batches simulate **delayed price-based entries and exits**, including modeled taker fees and slippage. These are paper proxies, not executable quotes. Settles using the **official US 0/1 settlement endpoint**.
- Strategies share historical US price displays, the market's price-to-beat, timestamp-available BRTI candles, and BTC/ETH/SOL/XRP context. Historical book depth is unavailable; book-dependent strategies abstain. Coinbase context never substitutes for official settlement.

<!-- PAPER_STATUS_START -->
## Current research status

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

Win rate uses settled simulated fills. Forecast Brier averages snapshots within each market, then averages markets; n is the number of settled markets. Positive ΔBrier means better than the paired market-midpoint forecast; lower Brier is better.

Full caveats and the audit trail are in [REPORT.md](REPORT.md).
<!-- PAPER_STATUS_END -->

## Strategies

| Account | Signal | Paper execution |
|---|---|---|
| stacked_rnn | Inactive legacy 250K recurrent model | Limit |
| skip_gru_2 | Inactive legacy 250K skip-GRU | Limit |
| depthwise_tcn | Inactive legacy 250K causal CNN | Limit |
| lstm | Inactive legacy 250K LSTM | Limit |
| conv_gru | Inactive legacy 250K conv-GRU | Limit |
| market_implied | Explicit never-trade benchmark | Hold |
| brti_distance | BRTI distance vs strike and volatility | Limit |
| brti_distance_limit | Same estimated probability | Limit |
| btc_momentum | BTC 5-minute signal vs implied odds | Limit |
| btc_reversion | Counter-trend vs implied odds | Limit |
| cross_asset_momentum | BTC/ETH/SOL/XRP momentum | Limit |
| book_imbalance | US YES depth imbalance vs implied odds | Limit |
| research_linear | Causal market-relative logistic candidate | Limit |
| eth_lead_btc | ETH 1-minute lead vs implied odds | Limit |
| sol_lead_btc | SOL 1-minute lead vs implied odds | Limit |
| xrp_lead_btc | XRP 1-minute lead vs implied odds | Limit |
| btc_r1_momentum | BTC 1-minute momentum vs implied odds | Limit |
| btc_r15_momentum | BTC 15-minute momentum vs implied odds | Limit |
| vol_regime_trend | BTC momentum in high-volatility windows only | Limit |
| vol_regime_fade | BTC fade in high-volatility windows only | Limit |
| strike_snap | Raw strike distance without volatility scaling | Limit |
| endgame_converge | Convergence tilt as window expiry approaches | Limit |
| flat_tie_bias | Up tilt on flat windows (crypto ties settle Up) | Limit |
| deep_discount | Value tilt on cheap prices with favorable distance | Limit |
| alt_divergence | Alt-move catch-up tilt when BTC is flat | Limit |
| sp500_context | S&P 500 context tilt | Limit |

Five legacy neural accounts currently abstain; `market_implied` is a hold-only benchmark. The distance pair shares one signal; momentum, reversion, and the r1/r15 momentum variants share inputs; the volatility-regime pair is sign-reversed; the three lead strategies are related to `cross_asset_momentum`. Twenty-six accounts are not twenty-six independent active hypotheses. See [execution limits](docs/EXECUTION.md) and [research plan](docs/RESEARCH.md).

Each account starts at **$100**. Order size uses one-quarter Kelly, capped at **10% of current account equity per order** and **30% committed exposure** across open positions and pending entries. Fractional simulated shares are allowed. Each strategy can act once per market per **minute** of historical observations; simultaneous positions share the account's exposure budget. Entry intents reserve cash until a later observed price permits a fee-adjusted paper fill or the order is cancelled.

**Historical execution:** an entry is only eligible on the next observation, using the later displayed price plus modeled slippage and taker fee. It cancels if the reserved budget is insufficient. Exits use the observed price minus slippage and taker fee. There are no historical depth or queue-priority guarantees.

Legacy live-book trades retain their original zero-maker-fee crossing assumptions and historical accounting. Results from either mode are speculative paper P&L, not live-executable returns.

## Training and evaluation

The research candidate trains on a fixed two-day historical bootstrap, settled **historical-hour and earlier live observations**, and eligible backward archive rows. BTC, ETH, SOL, XRP, and timestamped SP500 context are included where available. Validation uses a chronological split and compares forecast error against the market-implied price. The `research_linear` account uses the candidate when causally eligible; qualifying non-baseline candidates can spawn isolated frozen forks under the policy below.

The bootstrap is fetched once and placed in the normal observation directory, with separate settlement labels. The backward historical archive is stored separately and **is** read by the trainer as its own labeled source (owner-approved 2026-11-28): embedded settlements label strided display-price rows; inputs the archive never stored stay missing-valued. Historical display prices do not represent executable order books.

Five legacy checkpoint accounts currently abstain. Their checkpoints and supporting artifacts are retained under `models/` for provenance.

## Persistence and cost

- [data/state.json](data/state.json): independent cash, open orders, filled trades, official settled outcomes, and audit timestamps.
- [data/observations](data/observations/): **compressed daily JSONL**, one timestamped source observation shared across strategies. Git commit history remains auditable.
- [models/checkpoints](models/checkpoints/): inactive legacy checkpoints, retained for provenance.
- [data/backfill](data/backfill/): resumable historical 15-minute and 1-hour market display history, official settlements, and Coinbase BTC/ETH/SOL/XRP minute candles. The checkpoint covers its configured fixed target interval; missing markets are recorded. Historical display prices are not order books.
- [data/training](data/training/): candidate model, chronological validation, and research run history.
- [data/ledgers](data/ledgers/): per-bot orders and trades in CSV.
- [docs](docs/): research notes and generated per-bot pages. Eligible non-baseline candidates may spawn isolated frozen paper forks under the documented policy.
- [REPORT.md](REPORT.md): auto-generated account comparison; the **Current research status** block above updates from the same saved state after paper runs.
- [research/proposals](research/proposals/): **review-only** Pi experiment suggestions, never deployed.

Each successful replay publication commits its batch and state once. Failed publications retain short-lived artifacts; uncommitted results are not canonical.

## GitHub Actions

The checked-in `paper.yml` runs collect, shard replay, merge, training and evaluation **only on manual dispatch** (no cron during local development). Manual dispatch selects archive-only collection or the replay pipeline. Run the same operations locally through the scripts: `python backfill.py`, `python parallel.py collect|shard|merge`, `python train_research.py`. No new workflows or real-time polling.

Research trains on the fixed bootstrap, timestamp-valid settled observations, and the backfill archive (labeled source, 45-day rolling window). Candidates — a systematic sweep over feature architectures × regularization × fit length, with a deeper manual pass — are evaluated chronologically on an identical split. Forks that age past 21 days with ≥20 settled trades and realized P&L ≤ −$15 are retired to hold-only: history preserved, roster slot freed. The baseline is never automatically promoted, but a non-baseline candidate that clears the predeclared fork policy in `train_research.py` — beat the market Brier by ≥0.003, beat the linear baseline, ≥5 validation markets, 3 consecutive winning runs — spawns a **frozen fork**: its own isolated $100 paper account (see `strategies/roster.json`), identical risk controls, parent and validation recorded in `data/training/forks/`. Caps: at most 40 fork accounts and 66 accounts total (26 base, owner-approved 2026-11-29); fork history is never deleted.

The **optional daily** Pi/OpenRouter proposal step in the existing workflow needs only the Actions secret `OPENROUTER_API_KEY`:

1. Get an OpenRouter key with zero/low allowed spend.
2. Add [OPENROUTER_API_KEY](https://github.com/cheeseonamonkey/PaperLab/settings/secrets/actions) under repository Actions secrets.
3. After 40 officially settled US markets, Pi can read **aggregate paper performance** and submit one bounded experiment hypothesis daily. It cannot modify any strategy, model or paper account. OpenRouter's free router may enforce availability or request limits; there is no paid-model fallback configured.

## Local

Requires Python 3.12+; CPU models need PyTorch.

```sh
python -m pip install 'torch==2.14.1' --index-url https://download.pytorch.org/whl/cpu
python -m unittest discover -s tests -v
python paper.py check
python paper.py run                 # Single US public-data observation
python paper.py report
python research.py ready          # Needs 40 settled official US markets
```

Read-only public API endpoints: `gateway.polymarket.us/v1/market/slug/...`, `/v1/markets/{slug}/book`, `/v1/markets/{slug}/settlement`, `/v1/price-history` and `/v1/asset-prices/history`. No Polymarket international Gamma/CLOB host is used.

**Paper research only; no proven statistical or trading edge.**
