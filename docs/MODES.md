# Research and simulation modes

Status: typed boundaries plus a concrete historical Snapshot adapter and shared feature registry/derived store. `sim.archive` reads frozen BTC backfill records; `feature_store.py` defines features once and writes `data/derived/v3/`. Forward collection and the other modes remain contracts only. Paper-only Polymarket US; no order submission, credentials, wallets, leverage or live funds. Existing execution remains limited to BTC 15m/1h.

## Two independent axes

| | Historical dataset | Forward-collected observations |
|---|---|---|
| **Train / learn** | Fit and compare candidates from an explicitly frozen historical dataset snapshot. | Update candidates as newly available observations and official settlements arrive; record each model version and its training cutoff. |
| **Simulate / trade** | Replay the past in event-time order, making only decisions and fills that would have been possible with the recorded data and declared execution assumptions. | Apply an eligible model to observations as they are actually collected, with paper orders and independent paper accounts only. |

Collection, learning and simulation are separate operations. A script or library implements each operation; a workflow is only an invoker. A model produced historically may be used forward after training completes. A historical replay may use that model only for decisions after its training-data cutoff **and** its actual or explicitly simulated availability time. Otherwise it leaks future information.

Forward training and simulation can both advance over time, but are separate operations: simulations use a particular immutable model version; training cannot retroactively alter prior decisions. Labels are available only after official settlement has become available. Account history, risk controls and capital remain isolated across strategies.

## Intended execution flow

1. **Collect:** capture original US market responses, official reference data and their observed availability; keep optional third-party signals separately identified. A completed collection batch has a coverage and failure record.
2. **Freeze:** identify the complete eligible history by a manifest of source files, hashes, scope and cutoff. A corrected dataset becomes a new snapshot, not an in-place change to an experiment.
3. **Derive:** build causal features from records available at each decision time. Historical replay and forward decisions share the same feature definitions; source cadence and decision cadence remain independent.
4. **Train and evaluate:** fit on eligible pre-cutoff data, score on later non-overlapping markets, and record the model, snapshot, code, cutoff and results. Full-history final fitting is separate from evaluation.
5. **Simulate:** process observations and official settlements in availability order with the same paper engine and per-account risk limits. Historical and forward modes differ in clock and input source, not portfolio rules.
6. **Publish views:** reports and CSVs are derived from durable experiment artifacts and canonical account state. Reruns must be identifiable and must not duplicate orders or rewrite earlier decisions.

Historical frozen snapshots and the shared derived-feature store are implemented (`sim.archive`, `feature_store.py`); the forward collector and any expansion beyond BTC remain contract/proposal only.

## Historical data and evaluation

- Define the comprehensive dataset as **all available, eligible records within a specified scope and cutoff**, not every record that might exist or become known later. Save a manifest of source versions, UTC time range, assets, horizons, coverage and gaps, file hashes and transform version. Freeze it for reproducible experiments; corrections or newly acquired history create a new snapshot.
- Using all history as input does not mean fitting on evaluation outcomes. Chronological holdouts and model selection need separate training, validation and final evaluation periods. For walk-forward replay, fit only on data and labels available before each decision; the final full-history model is a different artifact from evaluation models.
- Historical simulation is an event-driven reconstruction, not time travel: use only observations, reference values, model versions and settlement results available at the simulated decision time. Record any unknown publication time rather than backdating later metadata. Replays may run faster than wall time, but faster execution does not relax causality.
- Historical display prices are not executable order books. Current fills are delayed, fee/slippage-adjusted paper proxies, not confirmed fills. No synthetic book depth or fabricated missing data. Only `/v1/markets/{slug}/settlement` 0/1 supplies an outcome.
- Independent historical experiments can run in parallel over frozen inputs and isolated outputs. Never allow parallel runs to overwrite canonical paper accounts, promote models implicitly, or share capital. Track candidate selection and dependence when interpreting results.

The manual `sequence_screen.py` experiment standardizes each fold using training rows only and reports market-equal Brier and log loss, including horizon-specific scores. Corrected results use `data/sequence/results/screen_steps<N>_market_weighted.json`; older screen ledgers are not comparable. The non-torch `gbdt_flat` candidate is not run by this screen.

## Forward collection and cadence

Collection cadence, model-update cadence and simulated decision cadence are independent parameters. Finer collection can support later aggregation and alternate decision intervals; it cannot recover observations that were never captured. Record source event time, actual receipt time, and ingestion time when available, including gaps, staleness and clock uncertainty.

A 10-second collection / 30-second decision interval is an example, not a claim that the US historical API supplies 10-second market data. Verify endpoint resolution, retention, rate limits and operational cost before specifying a cadence. The current historical collector uses price-history data, not a continuously captured live book.

The current repository guardrails prohibit a live polling loop and extra scheduler. They also require scheduled historical archive collection and manual previous-hour replay; the checked-in workflow currently differs, as documented in [Operations](OPERATIONS.md). A continuously running forward collector therefore remains a proposal requiring the applicable guardrails to be revised; no workflow or runtime behavior is changed by this document.

## Data boundaries

Primary source records come from Polymarket US: contract terms, displayed market prices, official reference series, and settlements. Secondary records, such as Coinbase candles or S&P context, are feature inputs with separate provenance; they never determine settlement. Current hourly archive files mix US market data and Coinbase inputs, and derived observations can mix them too. The proposed split and migration requirements are in [Storage](STORAGE.md).

Keep contract identity and source terms explicit. Multiple horizons of the same underlying are overlapping exposures, not independent instruments for risk reporting and not automatically arbitrage. Compare portfolios by asset and actual window overlap, while preserving existing gross per-account sizing and exposure limits.

## Present system versus direction

Today `backfill.py` archives historical BTC windows, `parallel.py` collects and replays a previous closed hour into isolated paper accounts, `sim.archive` exposes a frozen snapshot, `feature_store.py` derives shared features into `data/derived/v3/`, and `train_research.py` evaluates candidates using a rolling 45-day window with a predeclared fork policy. This is not a live observation service. The five preserved neural models mean-impute 52 macro inputs; their live feature distribution is not equivalent to training, and no edge is established.

The remaining design work is the forward collector and model versions that consume shared derived features, plus any expansion beyond BTC after its guardrails are satisfied. New state or source formats still require versioned readers and backward-compatibility tests.
