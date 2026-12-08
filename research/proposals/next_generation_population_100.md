# Next-generation population-100 evolutionary screen

Status: **review-only hypothesis**. No execution, paper account, model checkpoint,
risk-control, or production strategy changes are authorized by this document.

## Evidence used

- Current flat research trainer: 22 candidates, 20,883 rows, only 9 validation
  markets; no candidate earned a fork. `market_only` briefly beat market Brier by
  0.000645, far below the 0.003 policy margin.
- Corrected 33% sequence screen: 60 kinds x 2 forward folds, 23,890 samples,
  60-step causal history, 12 context channels. Results:
  - 42 kinds beat market Brier on both folds.
  - 49 beat market log loss on both folds.
  - 42 beat both metrics on both folds.
  - 0 cleared Brier >= 0.003 on both folds.
  - 20 beat both horizons' Brier on both folds.
- Best mean Brier deltas versus paired market:
  `longshot_bucket` -0.000514, `multiscale_gru` -0.000500, `lstm` -0.000499,
  `tsmixer` -0.000449, `patch_transformer` -0.000443.
- Full local sequence set is larger (196,308 samples, 8,554 markets, 74 days,
  24 context channels with ETH/SOL/XRP secondary returns) but **has not been
  screen-tested**. The corrected screen used the older 12-channel dataset, so
  cross-dataset numeric comparison is invalid.
- Data floor: `families.FIRST_VERIFIED` gives earliest reachable starts by
  series. There is no verified one-year BTC history. A year back produced 404s.

## Primary-asset requirement

Primary means the eight verified assets in `families.SERIES`: BTC, ETH, SOL,
XRP, gold, silver, WTI, natural gas. Every genome in this scaffold has
`asset_scope` covering all eight; `asset_conditioning` can be none, an asset
embedding, or a per-asset head. This is a research contract, not a trading
implementation. Actual multi-asset validation is impossible until those series
are collected; `backfill.ENABLED_ASSETS` remains `("btc",)`. No account may
trade a new series until its collection, typed terms, settlement, timestamps,
and per-series validation are implemented and tested.

The review-only adapter `evolution_lab.assets` now normalizes any registered
asset observation, rejects mismatched slug/asset fields, emits value and
missingness flags plus asset/horizon one-hots, and checks that every genome
supports all eight assets. It does not enable collection or trading on
non-BTC series.

## Literature constraints

- Co-evolution of neural architectures and features for stock market
  forecasting ([arXiv](https://arxiv.org/html/2311.14053)): architecture and
  feature co-evolution beats sequential selection plus architecture search in
  its NASDAQ study; multi-objective NSGA-II produced non-dominated models.
- EMTSF ([PMLR](https://proceedings.mlr.press/v222/liang24a.html)): evolving
  spatial and temporal modules separately helps multivariate time-series
  forecasting; relevant to multi-asset context and cross-asset graph ideas.
- Forecast accuracy is not trading profit
  ([arXiv](https://arxiv.org/html/2610.07825v1)): pooled panels helped ranking
  more than pointwise error, and low forecast error did not guarantee profit.
  Therefore rank Brier/log loss, decision value, cost, and stability separately.
- NAS survey ([JMLR](https://jmlr.org/papers/volume20/18-598/18-598.pdf)) and
  the finance RL/EC survey
  ([ACM](https://dl.acm.org/doi/10.1145/3728634)) support population-based
  search but do not establish a trading edge.

## Population design

1. Generation 0: 42 kinds that beat market Brier on both corrected-screen folds
   plus 58 seeded variants (new nonlinearities, conditioning modes, capacities,
   secondary-source flags). Treat the 42 as seeds, not proven winners.
2. Population size stays 100 across generations.
3. Each generation preserves the elite third, breeds from the best two thirds,
   and retires the bottom third. This is deterministic and auditable in
   `evolution_lab.population`.
4. Crossover inherits mostly from the fitter parent; numeric genes blend.
5. Mutation is additive-biased: 85% of jitters are positive. Width grows by
   1.125x; depth may add one block. This follows the owner's requested
   "slightly bigger offspring" design without asserting fitness gains.
6. Run 3-5 generations only after an evaluator supplies out-of-sample metrics.
   The scaffold never invents metrics or promotes accounts.

## Fitness and gates

Review objective: Brier, log loss, calibration error, worst asset delta,
worst horizon delta, fold wins, validation-market count, stability, complexity
penalty, external-source cost, and diversity bonus. Pareto front is recorded;
no scalar score is a promotion decision.

Paper fork remains governed solely by `train_research.evaluate_fork`: Brier
improvement >= 0.003 versus market, beats linear baseline, >= 5 validation
markets, and 3 successive runs. No evolutionary offspring bypasses it.

## Additional secondary signal

Candidate new source: Coinbase public order-book and trade-flow snapshots.
Proposed causal features: signed trade imbalance, spread, top-of-book depth
imbalance, short-horizon volume burst, and microprice displacement. This is a
different signal from the existing Coinbase 1m candles. Source licensing,
availability, timezone, staleness, and missing-value semantics must be verified
before any collector change. No source has been added by this document.

## Arbitrage-type hypotheses

Research only:
- same-window cross-horizon carry where payoff equivalence is proven;
- cross-market basis checks only with executable two-sided prices;
- calibration-reversion when official settlement and market forecast disagree.

Do not call any of these arbitrage without verified payout equivalence, fees,
slippage, latency, capacity, overlapping-window exposure, and official
settlement alignment. Historical display prices are not executable books.

## Compute

Vultr plan verified through the MCP: `vhf-12c-48gb`, 12 vCPU, 48 GB RAM,
768 GB disk, $0.351/hour or $256/month. It is a candidate only; no instance was
created. Use manual local scripts, never cron or a scheduler.

## Dependencies

Use a local virtualenv only:

```bash
uv venv
uv pip install -r requirements-evolution.txt
```

`pymoo` is for Pareto/NSGA-II experiments. The repository tests do not require
it; the core mating code is plain Python and deterministic under a seed.
