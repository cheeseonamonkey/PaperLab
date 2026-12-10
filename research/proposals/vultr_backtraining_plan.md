# Vultr backtraining readiness and execution plan

Status: **review-only planning document**. No Vultr instance has been created,
no payment was made, and no paper account or risk control changed.

## Verdict

Not ready for the full "train every single model" run.

Ready:
- deterministic population/mating/mutation/retirement operators;
- additive-biased mutation (85% positive), slightly larger offspring;
- asset-aware input adapter for all eight registered assets;
- corrected result analyzer;
- `pymoo 0.6.2` installed in local `.venv`;
- 123 tests run; all non-skipped checks pass (3 skipped).

Not ready:
1. `evolution_lab.evolve` has **no evaluator**. It only accepts a callable that
   returns out-of-sample `Fitness`; nothing currently trains a genome.
2. Most genome genes are not consumed by the model builder:
   - `nonlinearity`, `asset_conditioning`, `extra_source`, `depth`, `dropout`,
     `learning_rate`, and `regularization` are recorded but not wired into
     `sequence_architectures.make_steps_model` / `sequence_screen.train_one`.
   - Training a genome today would still vary mainly `kind` and `width`.
3. The archive is BTC-only (`backfill.ENABLED_ASSETS = ("btc",)`). ETH/SOL/XRP
   exist only as secondary candle context; gold/silver/WTI/natgas have no
   market labels. "Trade any primary asset" is not implementable from current
   data.
4. The full 196k-sample sequence set is local/untracked and has not been
   screen-tested. The corrected 33% screen used older 12-channel data.
5. No model cleared the 0.003 Brier margin on both folds. Best mean delta is
   -0.000514, far below the fork gate.
6. A 100-model × 3-generation CPU sweep is large: each generation creates 67
   offspring, each needing training/evaluation. On 12 vCPU this is not a
   casual run.

## Vultr candidate

MCP-verified candidate: `vhf-12c-48gb`, 12 vCPU, 48 GB RAM, 768 GB disk,
$0.351/hour or $256/month. Do not provision until the evaluator exists.
No instance was created.

## Practical generation policy

Run **3 generations first**. Do not start with 5.

- Generation 0: 42 passing kinds + 58 seeded variants = 100.
- Generation 1-3: preserve the elite third, breed the best two thirds, retire
  the bottom third.
- Extend to generations 4-5 only if all hold:
  - best mean Brier improves each generation;
  - no regression in worst asset or worst horizon;
  - at least 5 validation markets per asset/horizon with usable data;
  - an untouched final forward holdout remains unused.
- If generation 1 does not beat generation 0, stop. Do not burn CPU on
  inherited noise.

This is the anti-winner's-curse version of "3-5 generations".

## Required evaluator contract

Before renting:

```text
Genome -> train on fixed chronological folds -> Fitness
```

`Fitness` must come from out-of-sample rows only:
- Brier and log loss versus paired market forecast;
- per-asset and per-horizon deltas;
- calibration error;
- validation market counts;
- fold wins and stability;
- complexity and source cost.

The evaluator must not use the final holdout. It must not auto-promote or write
paper accounts.

## Work order

1. Wire only genes that actually change the model: `kind`, `width`, `depth`,
   `nonlinearity`, `asset_conditioning`, `extra_source`, then `dropout`,
   `learning_rate`, `regularization`.
2. Add a first evaluator using a small architecture subset and one fold as a
   smoke test.
3. Verify one generation produces valid metrics and does not mutate state.
4. Only then rent `vhf-12c-48gb` and run generation 0 + 1.
5. Add generations 2-3 only if the predeclared improvement checks pass.
6. Collect and validate non-BTC series separately before claiming any
   all-primary-asset training result.

## Cost guardrails

- Manual runs only. No cron, workflow schedule, or polling loop.
- Stop the instance immediately after copying the ledger.
- Persist the result ledger and manifests outside the instance.
- No new Vultr spend until the evaluator smoke test is green.

## Bug fixed before this plan

`quality()` previously awarded up to 2.0 for validation-market count while model
Brier differences are ~0.0005, effectively selecting by sample count. Coverage
is now a gate, not a reward; regression test added.
