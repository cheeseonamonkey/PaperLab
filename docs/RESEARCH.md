# Research plan

## Current loop

Each training run evaluates deterministic feature-architecture and regularization variants (the candidate zoo in `train_research.CANDIDATES`) against a market-implied baseline. It records chronological validation results; the baseline is not automatically promoted, and a non-baseline candidate may only spawn a separate frozen fork account under the fork policy below — it never replaces an existing account. Inputs include completed-minute BTC, ETH, SOL, and XRP returns where available. The one-time two-day bootstrap shares the observation path; officially settled historical-hour and earlier live observations are added over time. The downloaded backfill archive also trains, as its own labeled source (`archive`): settlements embedded in each archived contract are the labels, rows are strided per market, and inputs the archive never stored (BRTI strike/volatility) are missing-valued rather than invented. Training uses a rolling 45-day window so stale regimes age out.

The `research_linear` account uses the fitted research model for paper predictions when the model is available and causally eligible. The optional OpenRouter/Pi process can propose bounded experiments for review; it does not edit or deploy strategy code. Free-model availability is not guaranteed.

A frozen historical snapshot and shared derived-feature store are available (`sim.archive`, `feature_store.py`). The default trainer still uses the rolling 45-day window and archive stride; `python train_research.py --derived <snapshot-id>` is opt-in, and no checkpoint is auto-promoted. See [research and simulation modes](MODES.md).

## Safe progression

1. Improve data quality and record source timestamps, quotes, depth, and (if available) trade prints. Preserve immutable raw observations for replay.
2. Compare features and simple transforms on identical chronological splits. Keep 15m and 1h outcomes separate; report Brier/log loss versus the paired market forecast and net paper P&L after execution costs.
3. Add execution experiments only when the simulator models their costs and failure cases. A limit fill requires more than a touch: queue ahead and trade flow matter.
4. Record each candidate and parent, and apply the predeclared fork policy below. The Pi proposal path remains review-only; execution and risk rules remain fixed.
5. Reserve a final forward period that researchers cannot inspect or tune against. Repeatedly selecting the best of many candidates creates winner’s curse; a holdout used repeatedly stops being a holdout.

## Metrics and promotion

Show forecast quality separately from execution: market-level Brier and log loss; filled/unfilled/cancelled orders; fill proxy; gross and net P&L; fees and spread cost; drawdown; exposure; and results by horizon and market regime. Always show sample counts and uncertainty. Do not promote on a raw win rate or one lucky run. With small samples, report a confidence interval for mean net return per settled trade and wait for a predeclared minimum sample; choose that threshold before inspecting results.

## Formulas

Binary Brier score for forecast (p_i) and settlement (y_i\in\{0,1\}):

`Brier = (1/n) Σ (pᵢ − yᵢ)²`; lower is better. Compare on the same markets against market midpoint forecasts.

Fee schedules are venue- and date-specific. The current repo uses the documented standard maker fee assumption of zero without rebates; its straight-taker coefficient is documented in [Operations](OPERATIONS.md). Recheck the official schedule before interpreting simulated net returns.

## Strategy descendants and forks

Creating a strategy fork is **enabled** under the predeclared policy in `train_research.evaluate_fork` (owner-approved 2026-11-28). A non-baseline candidate earns a fork only when, on the chronological validation split, it beats the market Brier by at least 0.003, beats the linear baseline, covers at least 5 validation markets, and does so on 3 consecutive trained runs. The fork is a frozen refit of that candidate with a documented parent (`research_linear`), a distinct name (`fork_<candidate>_<nn>` in `strategies/roster.json`), an isolated $100 bankroll, and identical risk controls. Caps are a hard stop, not a rotation: at most 40 fork accounts and 68 accounts total (28 base accounts, owner-approved 2026-11-29), and fork history is never deleted. Retired forks keep their accounts, and the cap counts every roster entry. The baseline itself is never auto-promoted, and the Pi proposal path remains review-only. Related variants remain labeled as dependent evidence; changing a name does not create an independent experiment.

Three successive runs are not necessarily three independent validation samples: the current split can overlap or repeat. The five-market threshold and selection from a candidate grid are weak evidence, not proof of an edge. Preserve the existing policy unless deliberately revised; record validation cutoffs and dataset coverage when interpreting its outcomes.

For context, [White's Reality Check](https://doi.org/10.1111/1468-0262.00152) addresses selection from many trials, and [Gneiting and Raftery](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf) discuss proper probability scoring. Neither makes a repeatedly reused holdout independent.

## Expanded roster direction

The base roster was doubled from 13 to 26 strategies (owner-approved 2026-11-29), then expanded to 28 with `all_asset_consensus` and `cross_horizon_carry`. Fifteen new deterministic rule strategies cover per-asset lead-lag (ETH/SOL/XRP 1-minute), momentum variants at 1-minute and 15-minute horizons, a sign-reversed volatility-regime pair, strike-distance and endgame tilts, a flat-window tie bias (crypto ties settle Up), deep-discount value, alt-divergence, S&P 500 context, all-asset consensus, and cross-horizon carry. Each is an isolated fresh $100 account under identical engine risk controls; they are research hypotheses, not independent edges. Existing accounts and histories were preserved untouched.

Classify hypotheses as shared, asset-family-specific, or cross-market, and report results separately by asset and horizon. A cross-market relationship is not arbitrage without verified payoff equivalence and executable prices. New strategies for future series follow the same rule: fresh, isolated accounts, identical controls, never inheriting another strategy's history.

See the [strategy index](bots/README.md) for current signal relationships and the [execution policy](EXECUTION.md) for account-level constraints.

## Per-bot online calibration

Each active account tracks its own forecast error after official settlement. Each resolved market gets one update, regardless of snapshot count. An offset is accumulated with learning rate 0.05 and bounded to ±0.15 logit; it is only applied after 20 resolved markets. It learns from forecasts even when no order fills, so signal evaluation and trading execution stay separate. This is a small experimental calibration, not an optimized strategy or a guarantee of better forecasts.

The default minimum edge is 0.045 (formerly 0.05). `MIN_EDGE`, `STRATEGY_MIN_EDGE`, `CALIBRATION_WARMUP`, `CALIBRATION_RATE`, and `CALIBRATION_MAX_LOGIT` in paper.py are explicit manual knobs. Risk limits remain separate; automatic forks follow the policy above.

