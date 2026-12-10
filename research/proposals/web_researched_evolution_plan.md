# Web-researched evolution plan: pop=100, 3-5 generations

Status: **review-only plan**. No code, account, checkpoint, roster, or risk
control changes. No instance provisioned. Manual runs only; no cron/scheduler.
Venue remains Polymarket US (`gateway.polymarket.us`); settlement only from
`/v1/markets/{slug}/settlement` returning 0/1. Fork policy in
`train_research.evaluate_fork` is untouched by everything below.

Baseline facts (repo-verified, not web):

- Corrected 33% screen: 60 torch kinds x 2 folds; best mean Brier delta vs
  market ≈ -0.000514 (`longshot_bucket`); 0 kinds cleared -0.003 on both folds.
- Full local dataset `data/sequence_full/`: 196,308 samples, 8,554 markets,
  74 days, `[N,60,24]` history, context dim 24. Fold train/validation rows:
  166,082/13,733 and 179,815/13,149 (≈ 590 validation markets/fold at
  ~23 rows/market [INFERENCE from manifest arithmetic]).
- `evolution_lab.population.evolve` has no evaluator; most genes are not
  consumed by `sequence_screen.train_one` / `sequence_architectures.make_steps_model`
  (gene audit in §4).
- `backfill.ENABLED_ASSETS = ("btc",)`. Non-BTC series have registry entries
  (`families.SERIES`, 8 assets) but no labels.
- `train_research.py`: `FORK_MARGIN=0.003`, `FORK_MIN_VALIDATION_MARKETS=5`,
  `FORK_STREAK=3`, `FORK_MAX_ACCOUNTS=68`. (AGENTS.md prose still says 66;
  code and `docs/RESEARCH.md` say 68. Flagging only; not edited here.)

## 1. Executive verdict

**Pop=100 x 3 generations is worth running once, BTC-only, on the full
196k dataset — but only after the evaluator wiring in §4, and only as a
screen, not as an edge claim.** Pop=100 x 5 generations is not justified
up front.

Why not finalists-only rerun instead? A finalists rerun (12 kinds x 2 folds
x 3 seeds = 72 trainings) is ~4x cheaper than 3 generations (~234-300
trainings) and would measure seed variance on the current best set. It
cannot, however, test the hypothesis the owner actually posed: that
width/lr/wd perturbations around the finalists, plus the ~30 next-ranked
kinds, contain a config materially better than -0.0005. The screen's own
result — 42/60 kinds beating market on both folds by tiny margins — says
the kind axis is nearly exhausted at this effect size; remaining variance
is in capacity/optimization and in noise. Evolution over the consumed
genes (§4) is the cheapest way to probe the first while measuring the
second. Finalists-only rerun is retained as Phase 0 inside the protocol
(gen0 slots A/B) rather than as an alternative.

**Effect size that justifies continuing past gen0** (predeclared here,
to be frozen before any run):

1. Gen1 best mean Brier delta improves on gen0 best by ≥ 0.001, AND
2. the nominee clears the both-fold -0.003 pre-filter (§5), AND
3. |mean delta| > 3.72 x SE_paired (Bonferroni, N=500 planning count, §3).

If (1) fails, stop. Do not breed from noise. Estimate [INFERENCE]: with
~590 validation markets/fold, a true 0.0005 edge is not resolvable after
500-trial correction (§3); a true 0.003 edge is. Evolution only pays if it
finds ≥0.001 of *new* improvement; otherwise the honest output is the
gen0 ledger plus a seed-variance estimate.

Recommended shape: **pop=100, gens 0-2 committed (3 scoring rounds),
gens 3-4 conditional** on the three tests above. Expected Vultr spend
≈ $2-5 for 3 gens, ≈ $4-8 for 5 [INFERENCE, §6]; hard stop-loss cap
recommended at $20.

## 2. Evidence from web research

### 2.1 Evolutionary search sizes/rates in published TS work

Published evolutionary NAS for time series uses far smaller populations
than 100, with high mutation/crossover rates and modest elitism:

- EMTSF (PMLR/ACML 2024) evolves spatial+temporal STGNN modules with
  population 20, 20 generations, crossover 0.9, mutation 0.5, elites 4/20
  (20%), binary tournament thereafter, then retrains the winner 10x
  [Evolutionary Neural Architecture Search for Multivariate Time Series Forecasting](https://proceedings.mlr.press/v222/liang24a.html)
  (settings in the linked PDF:
  [EMTSF paper PDF](https://proceedings.mlr.press/v222/liang24a/liang24a.pdf)).
- ONE-NAS (GECCO 2022 companion) keeps 50 elites and generates 100
  offspring/generation with mutation 0.4, crossover 0.6, asynchronous
  work-stealing workers
  [ONE-NAS: Online NeuroEvolution based NAS for Time Series Forecasting](https://www.se.rit.edu/~travis/papers/2022_gecco_onenas.pdf).
- A recent GA-vs-PBIL transformer study used pop=20, 50 generations and
  flags long execution time as the EA limitation as pop/generations grow
  [Hyperparameter optimization for transformer TS forecasting using EAs](https://link.springer.com/article/10.1007/s00521-026-11959-7).

Implication for PaperLab [INFERENCE]: pop=100 is at the large end;
3-5 generations at pop=20-equivalent budget would be 60-100 evaluations,
i.e. roughly our gen0 alone. The justification for pop=100 is not
literature precedent — it is that our per-evaluation cost is minutes, not
GPU-hours, and that seeded diversity (finalists vs explorers) needs slots.
Diminishing returns are expected after gen1-2; the conditional-stop rule
in §1 encodes that.

Our scaffold's rates (elite 1/3, breeders 2/3, mutation 0.12, width
growth 1.125x, 85% additive-biased jitter — `population.next_generation`/
`mate`) differ from EMTSF mainly in elitism (33% vs 20%) and mutation
(0.12 vs 0.5). [INFERENCE] 0.12 per-gene mutation on ~6 consumed genes
(§4) gives ~0.5 mutations/offspring — reasonable; the 20% elite precedent
suggests testing elite_fraction 1/5 vs 1/3 is a second-order knob, not
worth a separate sweep.

### 2.2 Selection bias: how many trials erase a 0.0005 edge

The winner's curse is arithmetic, not pessimism. If K candidates have
equal true quality and each estimate has standard error σ, the winner's
score is inflated by ≈ σ x E[max of K standard normals] ≈ 2.51σ at K=100,
growing like σ·sqrt(2 ln K)
[The Winner's Curse in Model Selection](https://diogoribeiro7.github.io/machine-learning/winners_curse_model_selection);
[Winner's Curse in Model and Configuration Selection](https://insightful-data-lab.com/2025/03/13/winners-curse).

Formal corrections for exactly this setting:

- White's Reality Check bootstraps the max-over-all-trials statistic;
  Hansen's SPA studentizes it and recenters consistently, gaining power
  when many trials are clearly inferior
  [Data Snooping and the Multiple Testing Problem](https://quanttraderjournal.com/articles/data-snooping-multiple-testing);
  [Deflated Sharpe Ratio: step by step](https://multialphas.com/en/learn/deflated-sharpe-ratio-multiple-variants-trials).
- The Deflated Sharpe Ratio compares the winner against SR0, the expected
  maximum under the null for N trials, with SE inflated by skew/kurtosis:
  DSR = Φ((SR-SR0)·sqrt(T-1)/sqrt(1-γ3·SR+((γ4-1)/4)·SR²))
  [Deflated Sharpe Ratio: Bailey-Lopez de Prado worked example](https://aifinhub.io/articles/deflated-sharpe-derivation-worked-example).
  It needs the full trial count N — "every parameter combination in a
  sweep" counts
  [How to count trials honestly](https://multialphas.com/en/learn/deflated-sharpe-ratio-multiple-variants-trials).
- Harvey-Liu haircuts, Holm/BHY adjustments, and CSCV/PBO (rank-flip
  probability under combinatorial splits) are alternatives; in one
  calibration study uncorrected winner-only tests had 54-76% false-positive
  rates under no-alpha while Reality Check/SPA/DSR held ~2-6%
  [backtest-overfitting calibration](https://github.com/yutaor2/backtest-overfitting).

PaperLab instantiation (all [INFERENCE] pending pilot-measured SEs; the
formulae are exact, the σ inputs are assumptions to be replaced in Phase 0):

Expected-max z (Blom approximation) and one-sided Bonferroni z at α=0.05:

| N trials | E[max z] | Bonferroni z |
|---|---|---|
| 60 | 2.31 | 3.14 |
| 100 | 2.50 | 3.29 |
| 300 | 2.87 | 3.59 |
| 500 | 3.02 | 3.72 |

Per-market paired Brier-delta std σ_m is unmeasured; bracket
0.005/0.010/0.020. With ~590 validation markets/fold, SE ≈ σ_m/sqrt(590)
≈ 0.00021/0.00041/0.00082 per fold; pooling 2 folds ≈ /sqrt(2) if folds
were independent (they share days' regimes — treat pooled SE as
optimistic). At N=500 the expected winner's-curse bias is
3.02·SE_pooled ≈ 0.0004/0.0009/0.0018 — i.e. **the observed best
-0.000514 is fully inside the expected selection bias at every bracket**.
Bonferroni-significance at N=500 needs |delta| > 3.72·SE ≈
0.0005/0.0011/0.0022. Sample size to detect delta d (markets n) is
n = (z·σ_m/d)²: for d=0.0005, σ_m=0.01, Bonferroni-500 needs ~5,500
validation markets (~48 days at ~115 markets/day) — more than the whole
74-day archive. For d=0.003 it needs ~150 markets. Conclusion: at current
data volume only effects near the 0.003 fork margin are statistically
reachable; 0.0005-class "edges" are not distinguishable from search noise
at any feasible trial count. This is why §5 requires both the margin and
the Bonferroni test, and why the untouched holdout (§5) matters more than
any in-search correction: no correction fixes a reused holdout
[Only a holdout avoids the unknown-N problem](https://multialphas.com/en/learn/deflated-sharpe-ratio-multiple-variants-trials).

### 2.3 Self-supervised pretraining (TS2Vec / masked AE / TST)

Evidence quality: real but mismatched to our task.

- TS2Vec (AAAI 2022) reports strong unsupervised representations on
  125 UCR + 29 UEA classification sets, and a linear probe on frozen
  representations beating prior SOTA on forecasting benchmarks
  [TS2Vec: Towards Universal Representation of Time Series (AAAI)](https://aaai.org/papers/08980-ts2vec-towards-universal-representation-of-time-series).
- Masked-autoencoder variants (Ti-MAE, TimeMAE, TS-MAE) report gains over
  contrastive methods on forecasting MSE/classification, with masking
  ratio ~75% peaking in Ti-MAE
  [Ti-MAE: Self-Supervised Masked Time Series Autoencoders](https://www.alphaxiv.org/audio/2301.08871v1);
  [TimeMAE: Decoupled Masked Autoencoders](https://arxiv.org/html/2303.00320v4);
  [TS-MAE: masked autoencoder for TS representation learning](https://www.sciencedirect.com/science/article/abs/pii/S0020025524014907).
- Caveats in those papers: contrastive methods "heavily rely on…
  invariance properties" and augmentation heuristics with "drastically
  varying effectiveness," and the assumption that different samples are
  dissimilar "can sometimes fail"
  [TS-MAE abstract/intro](https://www.sciencedirect.com/science/article/abs/pii/S0020025524014907).

None of this is evidence for short-horizon *binary probability vs a
market residual head* on financial data; the benchmarks are
classification/MSE forecasting on largely non-financial series.
Our `ts2vec_contrastive` kind is architecture-only ("the contrastive
pretraining phase itself is a separate future script" —
`sequence_architectures.Ts2vecContrastive`). Cost [INFERENCE]:
pretraining adds 2-5x epochs over unlabeled sequences per genome and a
second loss to tune; at pop=100 that multiplies the §6 budget before any
evidence of benefit. **Recommendation: no pretraining gene in v1.**
Optional single controlled pilot (one finalist kind, pretrain+finetune
vs scratch, same folds/seeds) only after gen1 passes §1 tests.

### 2.4 Multi-task / multi-asset / horizon conditioning

Current PaperLab model already is a shared-backbone multi-horizon model:
`USMarketModel.binary` emits 2 logits (15m, 1h), `MarketResidual`
gathers by horizon h and adds 0.45·logit to logit(display). Context
(24-dim) already carries ETH/SOL/XRP secondary returns for BTC labels.
Per-asset heads/embeddings do not exist.

Literature: shared-private multi-task nets beat single-task on related
stock series
[Multi-task Learning for Financial Forecasting](https://arxiv.org/html/1809.10336v1);
but shared attention can hurt when tasks have different temporal scales
(price vs risk), motivating decoupled task attention with shared encoder
[FIN-MIND: Multi-Task TCN (ACM)](https://dl.acm.org/doi/pdf/10.1145/3789297.3789311);
ticker-conditioned FiLM+adapter heads on a shared backbone are another
published middle ground
[RC-Mamba: regime-conditioned probabilistic TS forecasting](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1903497/full).

PaperLab consequences [INFERENCE]:

1. Keep the joint 15m/1h head. Separate per-horizon models would double
   compute and throw away the shared representation; the `h` gather is
   already horizon conditioning.
2. Correlated risk is real regardless of model choice: 15m and 1h
   contracts on the same underlying path overlap in time and share the
   settlement-driving move. Per-account risk caps (≤10% equity/order,
   ≤30% exposure, 1/4 Kelly — AGENTS.md) are unchanged; evolution must
   not select on pooled Brier in a way that hides one horizon degrading
   (hence the worst-horizon veto, §5).
3. `asset_conditioning` (none/asset_embedding/per_asset_head) is not a
   usable gene until non-BTC labels exist (§7). In Plan A it is frozen.

### 2.5 Library choice at pop=100, 3-5 gens

| Option | Mixed discrete/continuous | Parallel/async | Fit here |
|---|---|---|---|
| Hand-rolled `evolution_lab.population` (status quo) | Genomes are typed dataclasses; operators tested | None built in; wrap evaluator in `multiprocessing.Pool(12)` | **Recommended v1.** Deterministic, already tested (123 tests), zero new deps. 12 workers x 1 torch thread each. |
| pymoo `MixedVariableGA` | Real/Integer/Choice/Binary variables, per-type operators [Mixed Variable Problem — pymoo](https://pymoo.org/customization/mixed.html) | Process-pool evaluation supported in pymoo docs | Already pinned in `requirements-evolution.txt` (pymoo>=0.6.1.5). Use only if Pareto-front reporting is wanted; NSGA-II survival ≠ our elite/mate semantics. |
| DEAP | Generic GA toolbox, cited among evolutionary HPO options [Massively Parallel Genetic Optimization (Springer)](https://link.springer.com/chapter/10.1007/978-3-031-32041-5_6) | Manual multiprocessing | No advantage over status quo; new dependency + rewrite. Skip. |
| Nevergrad | Mixed spaces; many algorithms (CMA-ES, PSO, NGOpt) [Comparing Nevergrad/Optuna](https://onegen.ai/project/optimize-large-scale-global-optimization-with-nevergrad-a-comprehensive-guide) | Parallel via concurrent executors [Springer chapter](https://link.springer.com/chapter/10.1007/978-3-031-32041-5_6) | Built for sequential/low-budget BBO; our operators (additive-biased mutation, elite thirds) don't map cleanly. Skip. |
| Optuna (TPE + HyperbandPruner) | Categorical/int/float params; `HyperbandPruner`/`SuccessiveHalvingPruner` documented [Optuna: Efficient Optimization Algorithms](https://optuna.readthedocs.io/en/stable/tutorial/10_key_features/003_efficient_optimization_algorithms.html); pymoo itself wraps Optuna for single-objective mixed search [pymoo mixed-variable docs](https://pymoo.org/customization/mixed.html) | Parallel trials via shared DB | Wrong algorithm family: TPE≠evolutionary mating; also "avoid parallelism when you need exact repeatability" [Optuna reproducibility guidance](https://casrai.org/guides/optuna). Keep as Hyperband reference implementation only (§2.7). |

Maintenance note [INFERENCE]: the only library already in the repo's
evolution requirements is pymoo; the core mating code is dependency-free
Python. Adding DEAP/Nevergrad/Optuna buys nothing at N=100x5=500 evals
that `Pool(12)` doesn't.

### 2.6 Vultr sizing/pricing verification + CPU throughput

**This session's Vultr MCP server was disconnected** (`plan_list_vhf_plans`:
connect failure), so plan prices below rest on (a) the prior
MCP-verified candidate recorded in
`research/proposals/vultr_backtraining_plan.md` and (b) secondary web
sources, cross-checked. Re-verify with MCP or the pricing page before
spending — listed as a Phase 0 checklist item, not assumed away.

- Candidate `vhf-12c-48gb`: 12 vCPU / 48 GB / 768 GB NVMe, $256/mo.
  Secondary corroboration: identical spec/price in a 37-plan Vultr table
  [Vultr VPS Review & Pricing (Nov 2026)](https://vpsvpshosting.com/providers/vultr)
  and $256/mo / ~$0.381/hr capped-hourly derivation
  [Vultr Pricing 2026 analysis](https://github.com/mgkkdk6/vultr-pricing-analysis).
  Prior MCP snapshot in-repo: $0.351/hr. Planning rate used here:
  **$0.38/hr** (665h/mo equivalent is wrong; $256/672 cap = $0.381 —
  use $0.38, conservative).
- Smaller comparison `vhf-8c-16gb`: 8 vCPU / 16 GB / 512 GB, $96/mo
  (~$0.143/hr)
  [Vultr Pricing Plans 2026 (topaionline)](https://topaionline.com/vultr-pricing-plans-2026-complete-guide-to-vps-gpu-and-cloud-costs);
  [High Frequency $6-$144/mo table](https://checkthat.ai/brands/vultr/pricing).
  Per-core-hour: $96/8/672 ≈ $0.018 vs $256/12/672 ≈ $0.032 — the 8-core
  is cheaper per core [INFERENCE] but 16 GB RAM constrains per-worker
  dataset copies (pilot must measure RSS; see §6).
- Vultr bills hourly, monthly capped at 672h, stopped instances still
  billed until destroyed
  [Vultr High Frequency Compute](https://www.vultr.com/products/high-frequency-compute?ref=8606051-6G).
  Operational rule: destroy, don't stop.
- GPU alternative (honest): Vultr A100/L40S on-demand ≈ $1.95-2.40/hr
  (A100 PCIe) per trackers
  [Vultr Cloud GPU Pricing 2026](https://www.spheron.network/blog/vultr-cloud-gpu-pricing-2026);
  [Vultr GPU Pricing 2026: H100 from $2.30/hr](https://inferencehub.org/gpus/providers/vultr).
  Vultr publishes **no spot tier** ("Vultr has no published spot H100
  tier at all")
  [Spheron/Vultr comparison](https://www.spheron.network/blog/vultr-cloud-gpu-pricing-2026).
  CPU-vs-GPU price-performance on ResNet-50: GPU instance ~11x better
  $/sample despite 3.4x hourly price — but that is a 25M-param vision
  model; our 200k-param [60,24] models are latency/overhead-bound, so the
  GPU advantage shrinks [INFERENCE]
  [Training AI Models on CPU (Medium)](https://medium.com/data-science/training-ai-models-on-cpu-3903adc9f388).
  Owner wants cheap CPU; GPU spot marketplaces exist but are out of
  scope here. GPU verdict: revisit only if pilot shows >30 min/genome.

Throughput rules of thumb for our workload are unavailable from sources
above (different model class), so §6 derives per-genome minutes from
step counts (exact, from manifest) x an explicit steps/sec bracket
[INFERENCE], to be replaced by pilot timings.

### 2.7 Early stopping / successive halving / Hyperband

Successive halving evaluates many configs at low fidelity (few epochs)
and promotes top-1/η repeatedly; Hyperband brackets over starting sizes;
Optuna ships both (`SuccessiveHalvingPruner`, `HyperbandPruner`)
[Optuna efficient optimization](https://optuna.readthedocs.io/en/stable/tutorial/10_key_features/003_efficient_optimization_algorithms.html);
[MFES-HB: Efficient Hyperband with Multi-Fidelity Measurements](https://arxiv.org/html/2012.03011v2).
Known failure mode, stated plainly in the literature: SH "may prematurely
eliminate slow starters due to noisy or delayed learning curves," and
with noisy objectives "weak early signals can make rank-based elimination
unstable"
[Successive Halving in HPO](https://www.emergentmind.com/topics/successive-halving).

Our Brier deltas (~0.0005 signal) vs per-fit seed noise (unmeasured,
likely ≥0.0005 [INFERENCE]) are exactly the regime where epoch-1 ranking
is noise. **Recommendation: no Hyperband in gen0.** Instead, Phase 0
measures Spearman correlation between epoch-1 and epoch-3 fold metrics
across the 12 finalists on full data. Adopt a rung (all 100 at 1 epoch/1
fold → top 33 full) only if ρ ≥ 0.8 predeclared; expected saving is
~35% of gen cost, risk is discarding the eventual winner. Cheaper safe
fidelity cut that does not change ranking semantics: none. Keep 3 epochs.

## 3. (Reserved numbering: selection-bias math is in §2.2.)

## 4. Concrete protocol

### 4.1 Evaluator wiring — gene-by-gene audit

`sequence_screen.train_one(kind, x, c, y, display, h, slug_arr, fold,
epochs, batch_size, lr, weight_decay, residual_penalty, device,
target_params, steps, context_dim)` builds via
`arch.match_budget_any(kind, target_params, ...)` (width derived from a
parameter target, **not** genome.width) and seeds
`torch.manual_seed(42 + SCREEN_KINDS.index(kind))` (same seed for every
genome of a kind; crashes for kinds not in `SCREEN_KINDS`).
`make_steps_model(kind, width, steps, context_dim)` branches over legacy
`KINDS` (20), `EXTRA`, and `NEW_KINDS` (22→21 torch + `gbdt_flat`
excluded); depth/nonlinearity/dropout are hard-coded per kind
(e.g. `TSMixer` 3 blocks, `feedforward` GELU, transformer dropout=0.0).

| Genome gene | Consumed today? | v1 evaluator treatment | Code change needed |
|---|---|---|---|
| `kind` | Yes — `make_steps_model` | Must ∈ 61 torch `SCREEN_KINDS`; reject others (incl. `gbdt_flat`) at construction | None |
| `width` | Yes — `make_steps_model(kind,width,...)`, but `train_one` ignores it, using `target_params` instead | Evaluator calls builder with `genome.width` directly | **E1**: add width-override path to `train_one` (param `width=None`; when set, skip `match_budget_any`) |
| `depth` | No — fixed per kind | Frozen at kind-intrinsic depth; gene recorded, not varied | None for v1. (Later: parametrize block counts for mixer/TCN kinds only.) |
| `nonlinearity` | No — GELU hard-coded (`feedforward`, context/head; ReLU in `_SE`) | Frozen `GELU` | None for v1. Do **not** edit `legacy_us.models` defaults — frozen checkpoint compatibility. Future: opt-in activation arg defaulting GELU. |
| `hidden_multiplier` | Only in legacy `feedforward(width, multiplier=2)` defaults; most encoders ignore | Frozen 2.0 | None for v1 |
| `dropout` | No — `TransformerEncoderLayer(dropout=0.0)` hard-coded; no dropout elsewhere | Frozen (0.0 / kind default) | None for v1. Future: wrapper-level dropout after encoder in evaluator only. |
| `learning_rate` | Yes — `train_one(lr=...)` AdamW | `lr=genome.learning_rate`, clamp [1e-5, 2e-3] (already in `mate`) | None — evaluator passes it |
| `regularization` | Yes, ambiguously — maps to `weight_decay` **and** there is separate `residual_penalty` (0.03) | `weight_decay=genome.regularization`; `residual_penalty` frozen 0.03 predeclared (avoid confounding) | None — evaluator passes it. Note scale: screen used wd=0.02; genome range 0-0.20. |
| `asset_conditioning` | No — context vector (dim 24, BTC labels + ETH/SOL/XRP secondary returns) always fed; no embedding/head code | Frozen `"none"` for Plan A; non-"none" genomes **rejected**, not silently ignored | Plan B only: new head code + multi-asset data (§7) |
| `extra_source` | No — no such channels in `sequence_data` | Frozen `"none"`; non-"none" rejected in Plan A | Future collector work, out of scope |
| `arbitrage_family` | No | Frozen `"none"`; non-"none" rejected in Plan A | None — label only, never a fitness input |
| `asset_scope` | Enforced = all 8 by `Genome.__post_init__` | Registry contract only; Plan A fitness reports `asset_brier_deltas={"btc": ...}` and is labeled BTC-only | None |
| seed (not a gene) | `train_one` seeds by kind index | Evaluator must override: seed = hash(genome_id, generation, replicate) | **E2**: `seed` param in `train_one`, defaulting to current behavior |

Additional evaluator requirements:

- **E3**: per-market prediction dump (or per-market Brier-delta series)
  per genome per fold, so SEs, White RC/SPA, and PBO can be computed
  from the ledger without retraining. `evaluate()` returns aggregates
  only today.
- **E4**: wall-time + RSS + params recorded per training (for §6 pilot).
- Keep `MarketResidual` exactly as-is: `logit(display) clamp 1e-4 +
  0.45·logits`. The 0.45 is not a gene in v1.
- Fixed protocol constants (not genes): steps=60, epochs=3, batch=192,
  device=cpu, threads=1 per worker, folds = manifest folds 0,1,
  standardize per fold as `run()` does.

New module (to be written after owner approval, not by this plan):
`evolution_lab/evaluator.py` exposing
`make_evaluator(dataset, *, generations_seed) -> Callable[[Genome], Fitness]`
with a `Pool(12)` runner in the driver script. `population.evolve` is
sequential — the driver evaluates genomes in parallel and calls
`next_generation` itself; do not bend `evolve` into async shape.

### 4.2 Generation 0 seeding (100 genomes)

Do **not** use `population.seed_population` as-is: it randomly assigns
`extra_source`/`arbitrage_family`/`asset_conditioning` values the Plan A
evaluator must reject. Construct explicitly:

| Slot | n | Construction |
|---|---|---|
| A — finalists canonical | 12 | `FINALIST_KINDS`, width = `match_budget_any(kind, 200_000)` audit width, lr=2.5e-4, wd=0.02, all other genes frozen per §4.1 |
| B — finalist perturbations | 36 | 12 finalist kinds x {width x0.75, width x1.25, lr x2 (width canonical)} |
| C — next-ranked screened | 30 | Next 30 kinds from corrected-screen `screen_report` ranked list (beats-market set beyond finalists; fill from non-RETIRED `SCREEN_KINDS` if short), canonical width/lr/wd |
| D — explorers | 22 | Remaining torch kinds (NEW_KINDS/EXTRA/legacy mix) not in A-C and not in `RETIRED_KINDS`, canonical config |

Total 100. `gbdt_flat` excluded everywhere (non-torch). All genomes:
`nonlinearity=GELU, asset_conditioning=none, extra_source=none,
arbitrage_family=none, dropout=kind-default, hidden_multiplier=2.0`,
`generation=0`, ids `g00_seedNNN`, parents=().

### 4.3 Generations 1-4

Use `population.next_generation` unchanged (elite 1/3 carried as genomes;
breeders 2/3; bottom 1/3 retired; mutation_rate 0.12; size_growth 1.125)
**with two amendments in the driver, not the library**:

1. **Elite re-evaluation**: elites are retrained each generation under a
   fresh seed (E2). Fitness carried across generations without retrain
   would freeze seed luck into the gene pool. Cost counted in §6.
2. **Rejected-gene guard**: offspring with non-frozen
   `asset_conditioning`/`extra_source`/`arbitrage_family` (produced by
   `mate` mutations) are resampled/clamped to frozen values with the
   event logged — never silently trained as-if-frozen.

Offspring per generation: 67 new + 33 elite re-evals = 100 trainings.

## 5. Fitness and gates

`Fitness` (existing dataclass) filled **only** from manifest folds 0,1
out-of-sample rows:

- `brier_delta` = mean over folds of (model - market) Brier,
  market-equal-weighted exactly as `sequence_screen.evaluate`.
- `log_loss_delta`, `calibration_error` (10-bin ECE on validation rows),
  `worst_horizon_brier_delta` = max over {15m,1h} of per-horizon delta
  (pooled folds), `worst_asset_brier_delta` = per-asset max (Plan A:
  BTC only), `fold_wins`, `validation_markets` (distinct slugs),
  `stability` = -std of the two fold deltas, `complexity_penalty` =
  1e-6 · params/1000 (tie-breaker scale only), `source_cost_penalty`=0
  (no external sources in Plan A), `diversity_bonus`=0 in v1.
- `quality()` ranking unchanged.

Hard gates (applied after scoring; failing = ineligible regardless of
`quality()`):

1. **Both-fold margin pre-filter**: delta_fold0 ≤ -0.003 AND
   delta_fold1 ≤ -0.003. (This is an evolution nomination threshold,
   stricter than the screen's "beats market"; it does not replace
   `evaluate_fork`.)
2. **Worst-horizon veto**: worst_horizon_brier_delta > +0.001 → veto.
3. **Worst-asset veto (Plan B)**: any asset delta > +0.001 → veto;
   missing asset labels → ineligible, never zero-filled.
4. **Coverage**: validation_markets ≥ 100 per fold (manifest gives ~590;
   this guards silent fold corruption). The fork policy's ≥5 floor is
   untouched and still governs actual forks.
5. **Bonferroni**: |mean delta| > 3.72 · SE_paired, SE from per-market
   paired deltas (E3 dump), N=500 planning count (234-500 actual
   trainings across 3-5 gens; recount actual distinct genome trainings
   and recompute z before any nomination).

Untouched final holdout: manifest folds end at day usable-2; the last
2 days (~230 markets, ~5,300 rows [INFERENCE]) are in neither fold.
Predeclare: holdout is evaluated **once**, after the final generation,
on at most the top 3 nominated genomes (retrained on folds 0+1 train
indices only), and reported win-or-lose. Never used for selection,
breeding, or early stopping.

Promotion path (unchanged): a nominated genome becomes a paper fork
only through `train_research.evaluate_fork` — margin 0.003 vs market,
beats linear baseline, ≥5 validation markets, 3 consecutive trained
runs, caps 40 forks/68 accounts. Evolution output is a candidate
*recipe* for that pipeline, nothing more. Also report White Reality
Check / Hansen SPA p-values over the full per-market delta matrix
(E3) as secondary evidence [methods per §2.2].

## 6. Compute budget

Exact step counts (manifest): fold0 train 166,082 rows = 866 steps/epoch
at batch 192; fold1 179,815 = 937 steps/epoch. One genome (2 folds x
3 epochs) = **5,409 optimizer steps** + eval overhead.

Per-genome minutes [INFERENCE — replace with pilot timings]: assume
3-8 steps/s/worker on 1 vCPU thread for ~200k-param [60,24] models
(bracket is wide because recurrent kinds are slower than mixer kinds;
pilot measures per-kind). → 11-30 min/genome, mid ~18 min.

Parallelism: 12 workers x 1 thread on `vhf-12c-48gb` (oversubscription
would thrash; `train_one`'s `torch.set_num_threads` is caller-side in
`run()`, so driver sets 1).

| Scope | Trainings | Wall (mid / range) | Cost @ $0.38/hr (mid / range) |
|---|---|---|---|
| Pilot (10 genomes) | 10 | 15 min / 9-25 min | $0.10 |
| Gen0 | 100 | 2.5 h / 1.4-4.2 h | $0.95 / $0.53-1.60 |
| Each later gen (67 new + 33 elite re-eval) | 100 | same as gen0 | same |
| **3 gens total (0-2)** | **300** | **7.5 h / 4.2-12.6 h** | **$2.85 / $1.60-4.80** |
| **5 gens total (0-4)** | **500** | **12.5 h / 7-21 h** | **$4.75 / $2.66-8.00** |
| Finalists-only rerun (alt.) | 72 | 1.8 h / 1.0-3.0 h | $0.68 |

Smaller plan `vhf-8c-16gb` ($0.143/hr, 8 workers): same CPU-work, wall
x1.5, cost x0.56 mid ($1.60 for 3 gens) [INFERENCE] — cheaper *if*
per-worker RSS ≤ ~1.5 GB fits 16 GB with the shared dataset. Pilot
measures RSS (E4); choose plan on that evidence. Default recommendation
remains `vhf-12c-48gb` for RAM headroom (float32 dataset alone is
196,308x60x24x4B ≈ 1.13 GB before copies).

**Stop-loss: $20 hard cap** (≈ 52 instance-hours). Driver checks elapsed
instance-hours before each generation and aborts to ledger-save state.
Destroy instance after copying ledger+manifests out; stopped ≠ free
[Vultr billing](https://www.vultr.com/products/high-frequency-compute?ref=8606051-6G).
No snapshot/backup add-ons (backups +20% fee per same source).

## 7. Multi-asset honesty

What "all primary assets" can claim today: the *registry* contract —
every `Genome` covers all 8 `families.SERIES` assets by construction
(`asset_scope` enforced), and `evolution_lab.assets` validates any
registered observation. What it cannot claim: any trained or validated
result for ETH/SOL/XRP/gold/silver/WTI/natgas. `backfill.ENABLED_ASSETS
= ("btc",)`; non-BTC series have zero labeled markets in the archive;
ETH/SOL/XRP appear only as secondary candle context (context_dim 24)
for BTC labels.

- **Plan A (recommended now): BTC-only full-data run.** Every artifact
  labeled `BTC-ONLY (15m/1h, Polymarket US)`. `asset_brier_deltas` =
  {btc}. No sentence in any report may claim multi-asset validation.
- **Plan B (later, separate owner decision): collect first.** Enable
  non-BTC in `backfill` only after per-series lifecycle work (first-hour
  boundaries, session calendars for metals/energy, settlement-delay
  semantics per `STATISTICS`), build a multi-asset sequence dataset
  with per-asset labels, then unfreeze `asset_conditioning` and the
  worst-asset veto. Plan B is weeks of collection latency, not a config
  flag; it must not block Plan A.

## 8. Phased execution checklist

- [ ] **P-1 Local wiring**: implement E1-E4 in a review-only branch;
  unit tests: width override changes param count, seed override changes
  init, rejected genes raise, evaluator never writes accounts/state.
  `python -m unittest discover -s tests -v` + `py_compile` clean.
- [ ] **P-2 Local smoke**: 2 genomes (1 finalist, 1 explorer), 1 fold,
  1 epoch, tiny subset fixture; verify `Fitness` shape, per-market dump,
  no state mutation. (Local torch absent today — 3 skipped tests;
  smoke runs on Vultr or a torch-equipped env, noted honestly.)
- [ ] **P-3 Pilot (Vultr, ≤$1)**: 10 genomes (gen0 slots A1-A3, B, C, D
  mix) full protocol on 12 vCPU. Measure: min/genome by kind, RSS/worker,
  epoch1-vs-epoch3 rank correlation (Hyperband gate, ρ≥0.8), per-market
  delta σ_m (replaces §2.2 brackets), seed variance on 3 repeated
  fit of one genome. Re-verify plan price via MCP/pricing page; choose
  12c vs 8c plan. **Go/no-go gate for owner.**
- [ ] **P-4 Gen0**: 100 genomes. Ledger + per-market dumps persisted
  outside instance. Report via `evolution_lab.screen_report` pattern.
- [ ] **GATE-1**: §1 tests (gen1 must improve best by ≥0.001 etc.
  applies gen-over-gen; after gen0: any genome ≤-0.003 both folds?
  If none and best > -0.0015, owner decision to continue or stop.)
- [ ] **P-5 Gens 1-2**: breed per §4.3 with elite re-evaluation.
- [ ] **GATE-2**: §1 three tests. Fail → stop, write up, destroy instance.
- [ ] **P-6 Gens 3-4 (conditional only)**: same protocol; Bonferroni N
  recount before any nomination.
- [ ] **P-7 Holdout**: single evaluation of ≤3 nominees on untouched
  last-2-days holdout (§5). Report regardless of outcome.
- [ ] **P-8 Owner review**: nominated recipes (if any) enter normal
  `train_research` fork-policy runs. No auto-promotion, no roster
  writes from evolution code. Destroy Vultr instance; confirm $20 cap
  never approached (expected ≤$8).

Manual dispatch only throughout. No workflow schedule, no polling loop.

## 9. Risks & failure modes

- **Winner's curse** (§2.2): at N=500, expected bias ≈0.0004-0.0018
  [INFERENCE σ brackets] vs best-ever observed 0.000514. Mitigations:
  Bonferroni gate, elite re-evaluation, untouched holdout, full-trial
  ledger. Residual risk: correlated genomes (shared kinds) make
  effective N < nominal N — Bonferroni stays conservative-valid.
- **Regime shift over 74 days**: folds are chronological within one
  ~11-week regime; nothing here tests a different volatility regime.
  Rolling 45-day window in `train_research` is the production answer;
  evolution results must be reported with fold dates attached.
- **Delayed-price proxy ≠ executable**: display prices are historical
  quotes, not fills; taker fees/slippage model untouched here. A Brier
  win may still be untradeable after costs (repo guardrail).
- **Seed variance**: epoch-3 fits of 200k-param nets on 166k rows vary;
  unmeasured until pilot. If seed std ≥ signal (≥0.0005), all gen
  rankings are lotteries — pilot gate must surface this before gen0.
- **CPU noise/thermal variance**: shared vCPUs → wall-time variance
  across workers/generations; rankings unaffected (same protocol), but
  budget ranges in §6 are correspondingly wide. Fixed seeds (E2) keep
  scores reproducible per genome regardless of machine timing.
- **Silent gene leakage**: `mate()` can produce non-frozen genes;
  driver guard (§4.3) plus ledger logging required, else genomes
  differ on paper only and fitness comparisons become meaningless.
- **Ledger loss**: instance destroyed before exfiltration = total loss.
  Persist ledger after every genome (as `sequence_screen.run` does).
- **Mean-imputed macro context**: standing repo caveat (52 macro
  features mean-imputed) applies to any fork recipe downstream; not
  introduced or hidden by this plan.

## 10. Open decisions for owner

1. **Spend authorization**: approve Vultr spend up to a hard cap —
   recommended **$20** (expected $3-8). Authorize pilot-only (~$1)
   first, or full 3-gen envelope?
2. **Plan choice after pilot**: `vhf-12c-48gb` ($256/mo, ~$0.38/hr)
   vs `vhf-8c-16gb` ($96/mo, ~$0.14/hr) based on measured per-worker RSS.
3. **BTC-only Plan A now vs multi-asset Plan B first**: recommendation
   is A now, B as separate later decision (§7). Approving B first
   implies weeks of collection before any evolution run.
4. **Continuation rule**: confirm the §1 stop tests (gen-over-gen
   improvement ≥0.001, both-fold -0.003, Bonferroni) as predeclared
   before gen0 runs — changing them after seeing results voids the
   statistics in §2.2.
5. **Hyperband**: confirm "no" for gen0, adopt only if pilot ρ≥0.8 (§2.7).

---

*Sources: web claims cited inline. Repo claims from files named in text.
Numbers labeled [INFERENCE] are estimates with stated assumptions,
superseded by pilot measurements in P-3. Vultr prices: prior MCP
verification (in-repo proposals) cross-checked against secondary web
tables this session; official-page extraction did not isolate the VHF
SKU and Vultr MCP was disconnected — re-verify before spending.*
