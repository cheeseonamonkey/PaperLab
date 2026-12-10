# Ingestion audit: evolution / sequence stack

Status: **review-only.** No code, account, checkpoint, roster, or risk control
was modified. No instance provisioned. All line cites from direct reads;
quantities from read-only probes (`python3` snippets, torch absent locally so
`legacy_us` builders were parsed/inspected, not instantiated). Venue and
settlement guardrails (`AGENTS.md`) unchanged by everything below.

Scope read: `evolution_lab/population.py`, `evolution_lab/assets.py`,
`evolution_lab/screen_report.py`, `evolution_lab/__init__.py` (1 line, no
exports), `sequence_screen.py`, `sequence_architectures.py`, `sequence_data.py`,
`tests/test_evolution_population.py`, `tests/test_evolution_assets.py`,
`tests/test_sequence_screen.py`, `tests/test_sequence_data.py`,
`tests/test_sequence_architectures.py`, §4 of
`research/proposals/web_researched_evolution_plan.md`, and
`research/proposals/vultr_backtraining_plan.md`.

## 1. Headline verdicts on the claims under test

| Claim (web plan §4 / task) | Verdict |
|---|---|
| `train_one` ignores `genome.width` | **CONFIRMED, stronger:** `train_one` has no genome parameter at all (`sequence_screen.py:150-152`); width comes from `arch.match_budget_any(kind, target_params, ...)` (`:158`), a binary search over widths that are multiples of 4 (`sequence_architectures.py:609-631`). |
| Seeded by kind index; same-kind share init; non-`SCREEN_KINDS` crash | **CONFIRMED** `torch.manual_seed(42 + SCREEN_KINDS.index(kind))` (`sequence_screen.py:153`). `tuple.index` raises `ValueError` for any kind not in `SCREEN_KINDS` — including `stacked_rnn`, which the builder *can* build (`sequence_architectures.py:598-603`). |
| `evaluate()` returns aggregates only | **CONFIRMED** (`sequence_screen.py:129-147`): overall + per-horizon rows/brier/log_loss means. Per-row predictions exist transiently (`:200-210`) and are discarded after aggregation. |
| No wall-time / RSS recording | **PARTLY REFUTED:** `run()` *does* record wall seconds per kind/fold (`sequence_screen.py:250-261`) and prints them. `train_one` itself records neither time nor RSS, and no code anywhere records RSS. History (`train_loss` per epoch, `:175-198`) is returned by `train_one` but dropped by `run()` (`:262` stores metrics only). |
| Manifest folds + embargo + untouched last-2-days holdout exist | **CONFIRMED with a hole:** embargo is real (`sequence_data.py:48,294`), folds are hard-coded windows (`:284`), holdout days are arithmetically excluded — but the manifest never names holdout dates/indices (see B14). |
| `gbdt_flat` in `SCREEN_KINDS`, not torch | **CONFIRMED:** `sequence_screen.py:61`; excluded from `NEW_KINDS` (`sequence_architectures.py:42` comment); `train_one` raises *after* seeding (`sequence_screen.py:154-155`); `run()` silently `continue`s (`:245-246`). |
| `FINALIST_KINDS`/`RETIRED_KINDS` ⊂ `SCREEN_KINDS` | **CONFIRMED** (AST count): 12 and 8 members, both subsets, disjoint, `gbdt_flat` in neither. Note SCREEN has **61** entries (60 torch + `gbdt_flat`), so the "61 torch kinds" comment (`sequence_screen.py:156`) is off by one, and the builder union (KINDS 20 + EXTRA 20 + NEW 21 = 61) differs from SCREEN−{gbdt} by exactly one kind: `stacked_rnn` is buildable but not screened. |
| Vultr plan: most genes unwired, `evolve` has no evaluator | **CONFIRMED.** The gene table in §2 below is the evidence. |

## 2. Gene consumption audit (claim 1)

`sequence_screen.train_one` signature (`sequence_screen.py:150-152`) takes
`kind, x, c, y, display, h, slug_arr, fold, epochs, batch_size, lr,
weight_decay, residual_penalty, device, target_params, steps,
context_dim=12`. There is no `Genome` anywhere in `sequence_screen.py`,
`sequence_architectures.py`, or `sequence_data.py` (grep: zero hits for
`genome|Genome`). `make_steps_model(kind, width, steps, context_dim)`
(`sequence_architectures.py:588-606`) branches legacy `KINDS` → `EXTRA` →
`NEW_KINDS`, else `ValueError`.

| Genome field (`population.py:34-47`) | Consumed today? | Evidence |
|---|---|---|
| `kind` | **Yes** — sole structural input | `make_steps_model` dispatch (`sequence_architectures.py:596-606`); `match_budget_any` (`:609-629`). |
| `width` | Yes by builder, **ignored by `train_one`** | Builder takes `width` (`:588`); `train_one` passes `target_params` to the search (`sequence_screen.py:158`) and reports the *searched* width in metrics (`:211`). An evaluator must bypass the search to honor the gene. |
| `depth` | **No** | Fixed per kind: e.g. `PatchTSTCI` 2 layers (`sequence_architectures.py:236`), `CrossAttnLeadLag` 2 (`:458`), legacy TSMixer 3 blocks (`legacy_us/models.py:206`, grep-verified). Never a parameter. |
| `nonlinearity` | **No** | GELU hard-coded: `legacy_us/models.py:44,383,385`, `F.gelu` throughout `sequence_architectures.py` (e.g. `:381,408,487`); `_SE` uses ReLU (`sequence_architectures.py:361`). |
| `hidden_multiplier` | **No (coincidence only)** | Exists solely as `feedforward(width, multiplier=2)` default (`legacy_us/models.py:43-45`); every call site uses the default (`feedforward(width)`, e.g. `:162,206,239`). Genome value never reaches it. |
| `dropout` | **No** | Hard-coded `dropout=0.0` in both transformer sites (`sequence_architectures.py:233-234,455-456`; `legacy_us/models.py:137`). Most encoders have no dropout at all. |
| `learning_rate` | Yes as CLI arg, not as gene | `AdamW(..., lr=lr)` (`sequence_screen.py:160`); `run()` passes `args.lr` default 2.5e-4 (`:254,276`). Evaluator *can* pass `genome.learning_rate` — no code change needed, but none exists. |
| `regularization` | Ambiguous | Maps naturally to `weight_decay` (`:160,277` default 0.02), but `train_one` *also* has separate `residual_penalty` on the residual delta (`:192`, default 0.03 `:278`). Which one the gene means is an owner decision (Q3); silently wiring both halves the gene. |
| `asset_conditioning` | **No** | No embedding/head code exists in builders. Context vector always fed (`USMarketModel` context arg). Default genome value is `"asset_embedding"` (`population.py:42`) — i.e. a default-constructed genome is non-"none" out of the box. |
| `extra_source` | **No** | No such channels in `sequence_data.py` (fixed 24-channel layout, `:8-17`, `FEATURES=24` `:44`). |
| `arbitrage_family` | **No** | Label only; zero consumers. |
| `asset_scope` | Registry contract only | Enforced = all 8 assets (`population.py:47,62-65`); consumed only by `assets.supports()` (`assets.py:119-121`). Training data is BTC-only by construction (`sequence_data.py:174,190`). |

Additional threading facts an evaluator must know:

- **`context_dim` default is stale.** `train_one(..., context_dim=12)`
  (`sequence_screen.py:152`) and `make_steps_model(..., context_dim=12)`
  (`sequence_architectures.py:588-589,609-610`) default to 12, but the full
  dataset is 24 (`sequence_data.py:244-249,306`; local manifest
  `context_dim: 24`). `run()` rescues this by reading the manifest and
  validating (`sequence_screen.py:234-236`). A naive evaluator calling
  `train_one` without `context_dim` on full data builds a 12-wide context
  head against 24-wide inputs. This is a silent-trap default (B10).
- **Seed scope:** only `torch.manual_seed` is set (`:153`). NumPy/Python RNGs
  are untouched; batch order uses `torch.randperm` on-device (`:180`), so
  same-seed reproducibility is device-coupled. Tests never exercise
  `train_one` (torch absent; `tests/test_sequence_screen.py` covers only
  `evaluate`/`standardize` under a torch-blocking import).

## 3. Bugs table

Severity: **blocker** = must fix before a Plan-A evolution run produces
trustworthy fitness; **major** = silently wrong/expensive/misleading under
plausible evaluator wiring; **minor** = footgun, waste, or doc drift.

| ID | Sev | Location | Evidence | Repro sketch |
|---|---|---|---|---|
| B1 | blocker | `sequence_screen.py:150-158`; `sequence_architectures.py:609-631` | `train_one` ignores any genome width; `match_budget_any` binary-searches width (multiples of 4, hi=512) to hit `target_params`. Two genomes differing only in `width` train **identically** (modulo B2 seed). Evolution over width is a no-op until a width-override path exists (web plan E1). | Mock `match_budget_any`/`make_steps_model`; call `train_one` twice with different intended widths → same audit width/params. |
| B2 | blocker | `sequence_screen.py:153` | Seed = `42 + SCREEN_KINDS.index(kind)`. All same-kind genomes (the common case) share init *and* batch order; seed variance is perfectly confounded with kind. Non-SCREEN kinds raise `ValueError` from `tuple.index` before any training (including builder-valid `stacked_rnn`). | `SCREEN_KINDS.index("stacked_rnn")` → `ValueError`; two `gru` genomes → identical seed. |
| B3 | blocker | `population.py:157-158,177-182,262-264`; `population.py:42` | Plan-A-frozen genes are emitted at scale: `seed_population` assigns all three randomly (probe, n=10000, seed 42: asset_conditioning 67.2% non-none, extra_source 74.8%, arbitrage 74.4%, **97.7% of genomes have ≥1 rejected gene**). `mate` from *fully frozen* parents still emits non-none in **20.3%** of children (n=2000: ac 3.9%, es 12.4%, arb 5.1%), and non-none `extra_source`/`arbitrage_family` from the stronger parent are inherited **200/200** (mutation only fires when current value is `"none"`, `:178,181`). Even the dataclass default `asset_conditioning="asset_embedding"` (`:42`) is rejected under freeze. | `mate(Scored(frozen_a), Scored(frozen_b), seed=s)` ×2000 → count non-none (probe result above). |
| B4 | blocker | `sequence_screen.py:129-147,200-212` | `evaluate()` aggregates only; per-market paired deltas needed for SE/Bonferroni/holdout gates (web plan §5) cannot be recovered from the ledger. `train_one` computes `val_pred` then discards everything but aggregates. RSS never recorded anywhere; wall-time recorded only in `run()` (see §1). | Inspect ledger value keys: `rows,brier,market_brier,log_loss,market_log_loss,15m,1h,params,width,fold,kind,seconds` — no per-market series, no RSS. |
| B5 | blocker | `population.py:85-91` (`Fitness.__post_init__`), `:49-65` (`Genome.__post_init__`) | `Fitness` accepts NaN/±inf in every float field, `worst_asset_brier_delta=5.0` alongside `asset_brier_deltas={"btc":0.001}`, empty `asset_brier_deltas` with arbitrary worst values, negative penalties (quality inflation). Probe: NaN `brier_delta` accepted, `quality()` → NaN (poisons `rank` sort silently). `Genome` accepts `dropout=-0.5/2.0/NaN`, `hidden_multiplier=0/-1`, `learning_rate=-1/1.0/inf`, `regularization=-0.1/10`, `width=64.5` (float), `kind="not_a_kind"` — only width≥8/depth≥1/enums/scope are checked. `mate` clamps dropout/lr/reg (`:169-171`, but `hidden_multiplier` only lower-bounded `:164`) — direct construction bypasses all of it. | Construct the values above; all accepted (probe-verified). |
| B6 | major | `population.py:270-291` (`evolve`) | Double evaluation: loop evaluates population, calls `next_generation`, then **after the loop re-evaluates the final population** (`:290`) whose fitness never feeds any selection. Probe (pop 6, 3 gens): 24 evaluator calls vs 18 in-loop. Elites *are* re-evaluated each in-loop generation (they persist in `population`), but the final generation's offspring are scored exactly once, wastefully, and returned unscored-by-selection. At pop=100×3 gens this is +100 trainings (~33% overhead) for a ledger column. | Counting evaluator: `generations*pop + pop` calls. |
| B7 | major | `population.py:219-223` (`next_generation`) | `elite_count` derives from `target_size` (`:219`) but `breeder_count` from `len(ordered)` (`:220`); `retired = ordered[breeder_count:]`. When `len(scored) > target_size` (probe 200→100): survivors 33, offspring 67, retired 67 — **ranks 34–133 (100 genomes) are in neither survivors nor retired**; they bred but vanish from bookkeeping. When `len < target` (60→100, existing test) behavior is fine. | `next_generation(200 scored, target_size=100)`; check `survivors ∪ retired ≠ all ids`. |
| B8 | major | `population.py:112-127` (`quality`) | Scale mismatch vs the ~0.0005 Brier-delta signal (web plan §1, `vultr_backtraining_plan.md:32-33`): ECE weight 0.5 (`:119`) ⇒ +0.001 ECE = −0.0005 quality = the *entire* best-ever Brier edge; ECE 0.01→0.02 = −0.005 (10× signal). `fold_wins` +1 = +0.0005 (`:121`) — one fold flip equals the whole edge. `stability` weight 0.001 (`:120`) is negligible *if* stability = −std(fold deltas) ≈ 0.0005 scale (contribution ~5e-7), but dominant (≤0.001) if an evaluator supplies a 0..1 stability — the field has no defined scale/range anywhere. `worst_asset`+`worst_horizon` terms (`:116-117`) double-count correlated slice of the same Brier delta. The sample-count fix (`:122-123`, regression test `tests/test_evolution_population.py:98-111`) is correct; ECE/fold_wins were not similarly audited. | `quality()` differences on synthetic Fitness (probe values in audit notes): ECE+0.001 ≡ Brier worsening 0.0005. |
| B9 | major | `assets.py:44-50,66-71,81-84` | Asymmetry: non-finite/str/bool features silently become `missing` (flagged — by design), but the same values as labels hard-fail (by design) — *except* `_finite` also rejects **NumPy scalars**: `np.float32`/`np.int64` are not `int`/`float` subclass instances in the `isinstance` check the way `np.float64` is (probe: `np.float32(1.5)`, `np.int64(2)` → both missing; `np.float64` passes). An ingestion path feeding `.npz` arrays through `from_record` would silently flag *every* feature missing. `Decimal` likewise → missing. | `from_record({features:{"a": np.float32(1.5)}})` → `features={}`, `missing=("a",)`. |
| B10 | major | `assets.py:91`; `sequence_screen.py:152` | `observed_at=int(record.get("observed_at") or 0)`: missing/`None`/`""`/`False`/`0` → silent `0` (epoch) — a causality-destroying sentinel with no downstream check (`AssetObservation.__post_init__` `:31-41` never validates `observed_at`). Correction to the task's hypothesis: `"garbage"`/`NaN`/`[1]` *raise* (int conversion), floats truncate (`12.9→12`), `True→1`, numeric strings parse. So garbage is loud, *absence* is silent. `context_dim=12` defaults: same class of trap (§2). | `from_record` without `observed_at` → `0`, no error. |
| B11 | major | `assets.py:27,64-71,31-41`; `assets.py:105-116` | `features: dict` inside `@dataclass(frozen=True)`: mutation succeeds post-construction (probe), breaks equality, makes the observation unhashable (`hash()` → `TypeError`). Direct construction bypasses `from_record` normalization entirely: NaN feature values, `features ∩ missing ≠ ∅`, negative `observed_at`, and a `slug` inconsistent with asset/horizon are all accepted (`__post_init__` checks only asset/horizon-registry/family/label). In `tabular_input`, overlap resolves present-wins (`:111`: flag 0.0 despite being in `missing`) — silent masking. Via `from_record` the overlap cannot occur (`:66-71` partitions), so this is a direct-construction-only hole — but `AssetObservation` is public API. | `AssetObservation(..., features={"a":3.0}, missing=("a",))` → `tabular_input` flag 0.0. |
| B12 | major | `screen_report.py:10-11,17-19,24,28,41-51,57-60` | Correctness holes, probe-verified: (a) predicates hard-code `len(brier)==2` — a kind with **3 winning folds can never pass**, while a kind with **two entries for fold0 only passes** `beats_market_brier_both_folds` (duplicate-fold probe: kind `d` ranked #1 with zero fold1 data); (b) folds sorted lexicographically by string (`fold10 < fold2`, `:24`); (c) entries lacking `market_brier`/`log_loss` crash the whole report with `KeyError` (`_metric` `:10-11`, horizon `:30`) despite the `:18` filter checking only `brier`+`fold`; (d) horizons hard-coded `("15m","1h")` (`:28`) — a future 5m series is invisible; (e) `ranked` includes only brier-passers sorted by mean delta (`:57-60`), margin-clearers are counted (`:72`) but not ranked; (f) **no fold-win counting exists** — `Fitness.fold_wins` must be invented by the evaluator, and which predicate (brier? both metrics?) is undefined (Q5). | Synthetic ledger probes (audit notes): 3-fold winner excluded; duplicate-fold0 kind passes. |
| B13 | minor | `assets.py:15,98-116` | `HORIZONS = families.HORIZON_ORDER` = `("5m","15m","1h")` (`families.py:38`) globally; per-asset registry: crypto {5m,15m,1h}, gold/silver/wti/natgas {15m,1h} (probe-verified). `input_width`/`tabular_input` therefore always allocate a 5m column that 4 of 8 assets can never activate (24 asset×horizon combos representable, 20 valid). Not incorrect for valid rows (per-asset check `assets.py:34-36` blocks invalid observations), but the width contract overstates support and wastes a column per row. | `input_width(1)=13` for every asset, incl. gold. |
| B14 | major | `sequence_data.py:279-319`; local `data/sequence_full/manifest.json` | Holdout hole: folds use `(usable-12, usable-7)` and `(usable-7, usable-2)` (`:284`) over 74 usable days → last 2 days (2026-12-03/04 by arithmetic) are in neither fold. **But the manifest stores no day list** (keys: counts, folds' train/validation days, indices) — holdout dates/indices are *not reconstructable from the manifest alone*; an evaluator must re-derive from shard `dates` arrays or rebuild. Also: `folds` silently empty if `usable` small (`:285-286` `continue`), and `LABEL_LAG=30` (`:47`) is recorded in the manifest (`:316`) but never used in fold construction (only `EMBARGO_SECONDS` at `:294` is). Embargo itself is correct: train requires `sample_time + end_offset < val_start − 7200` (`:293-294`). | Read manifest: 74 days, fold1 validation ends day 69; days 70-74 unnamed. |
| B15 | minor | `sequence_screen.py:244-249,257-266`; `sequence_architectures.py:156,361,609-631` | `run()` skips kinds already in the results file (`:248-249`) — stale entries poison reruns under changed protocol; per-kind exceptions are caught and `continue`d (`:257-259`) so rejected/failed genomes vanish from the ledger (must not be inherited by an evolution evaluator); `match_budget_any` assumes params monotonic in width (`:613-627`) and probes `best±4` (`:624`); `_SE` uses `width//4` (`:361`) safe only because searched widths are multiples of 4 ≥4 — a future width-override with width<4 or non-multiple breaks it. | Code inspection; search monotonicity is encoder-dependent. |
| B16 | minor | `population.py:49-65` (`asset_scope`), `:160-165` (`mate` width/hm) | `asset_scope` duplicates are rejected and set-equality enforced (good), but stored order is preserved: reversed-scope genome ≠ canonical genome under dataclass equality (probe), splitting identity/diversity accounting for direct constructions (`supports()` membership is order-agnostic, so function is unaffected). `mate` width grows ×1.125 unboundedly across generations (`:148,160`) with no cap vs builder search hi (512) or memory. | `Genome(asset_scope=reversed(primary_assets()))` accepted, `!=` default-scope twin. |
| B17 | minor | `sequence_screen.py:41,156`; web plan §4 | Doc drift: "62 kinds / 61 torch" claims vs actual SCREEN=61 entries (60 torch + gbdt) and builder union=61 incl. unscreened `stacked_rnn`. `FINALIST_KINDS` comment (`:64-67`) correctly states none met the 0.003 gate. | AST count (see §1). |
| B18 | minor | `assets.py:61-66,76-79` | `from_record` edge hygiene: missing `features` key → silently empty observation accepted (no minimum-feature check; `input_width` guards ≥1 but `from_record` doesn't); non-mapping `settlement` (e.g. `1`) → label silently `None` (`:76-77`); mixed-type feature keys crash `sorted()` with `TypeError` (`:66`, probe with `{1:.., None:..}`); stated-asset comparison is case-sensitive (`"GOLD"` hard-fails — acceptable, but undocumented). | Probes in audit notes. |

Verified-correct items are listed in §6; B13/B16/B18 are the "handled, but…"
residue of the task's asset_scope/tabular questions.

## 4. Task list (dependency order)

Evaluator wiring first (E1–E4), then hardening. Each task names its
acceptance test. No task touches accounts, checkpoints, roster, or risk
controls; all changes land in the review-only modules/screen/data builder.

**E1 — Width-override path in `train_one` (unblocks B1).**
Add `width=None` param: when set, build via `make_steps_model(kind, width,
steps, context_dim)` directly and record `audit={"width": width,
"params": parameters(model)}`; when `None`, keep today's `match_budget_any`
path byte-for-byte (ledger reproducibility). Also fix the `context_dim`
default trap in the same touch: default `None` → required, or 24 with the
manifest cross-check `run()` already does (`sequence_screen.py:234-236`).
*Acceptance:* test (mocked builder or tiny torch fixture) — two calls with
widths 32 vs 96 produce different `params` and different state-dict shapes;
default path unchanged (same audit width as `match_budget_any`).

**E2 — Seed override in `train_one` (unblocks B2).**
Add `seed=None` param: when set, `torch.manual_seed(seed)` (and seed
`numpy`/`random` for hygiene); default preserves `42+index` behavior.
Evaluator derives seed from `(genome.id, generation, replicate)` via a
documented stable hash (not Python `hash()`). Guard order: validate
`kind in SCREEN_KINDS`/`gbdt_flat` *before* seeding so rejection is a clean
`ValueError` naming the kind. *Acceptance:* same kind + different seeds →
different initial weights (state-dict comparison); same seed twice →
identical init; unknown kind → `ValueError` before any RNG use.

**E3 — Pre-training rejection gate (unblocks B3 at the evaluator boundary).**
Evaluator entry point rejects (raises, never trains-as-if-frozen) any genome
with `kind` ∉ 60 torch SCREEN kinds or non-frozen
`asset_conditioning`/`extra_source`/`arbitrage_family` under Plan A, and
range-violations per E5 bounds. `gbdt_flat` rejected by name. *Acceptance:*
fixture genomes — one per rejected gene, `gbdt_flat`, unknown kind,
out-of-range lr — each raise before builder invocation (assert builder mock
uncalled); a fully frozen genome passes.

**E4 — Per-market dump + resource recording (unblocks B4).**
`train_one` optionally returns per-row validation predictions (or per-market
paired Brier/log-loss deltas keyed by slug) alongside aggregates; record
wall seconds inside `train_one` (not only `run()`) plus RSS (`resource`
module) per training. Default dump off to keep the legacy ledger shape
identical. *Acceptance:* dump rows == `validation_indices` length; per-market
means reproduce `evaluate()` aggregates to tolerance; ledger gains
`seconds`/`rss_kb` keys; legacy call (dump off) returns today's dict exactly.

**E5 — `Genome`/`Fitness` construction validation (unblocks B5).**
`Genome`: finite + range checks matching `mate`'s clamps
(dropout∈[0,0.40], lr∈[1e-5,2e-3], regularization∈[0,0.20], hidden_multiplier≥1
with an owner-set cap, width integral ≥8), `kind` non-empty (SCREEN
membership stays E3's job — registry vs evaluator separation). `Fitness`:
all floats finite; if `asset_brier_deltas` non-empty,
`worst_asset_brier_delta == max(values)` (exact or ≤1e-12 tolerance —
owner pick, Q6); counts integral, bools rejected. *Acceptance:* every B5
probe value raises `ValueError`; existing suite (`tests/test_evolution_population.py`)
green; `mate` outputs still construct (clamps already inside ranges).

**E6 — Freeze enforcement in `mate`/`seed_population` (unblocks B3 at source).**
Choose one (Q2): (a) add `frozen_genes` policy param to `mate`/
`seed_population` clamping the three genes to `"none"` with the clamp event
returned/logged, or (b) leave library untouched and enforce only in driver
(resample + log, web plan §4.3). Recommendation: (b) for the library, (a)-style
loud rejection in the evaluator (E3) — silent clamping inside `mate` would
make ledgers lie about what was bred. Either way fix `Genome` default
`asset_conditioning` → `"none"`? That breaks `test_evolution_assets.py:74-78`
expectations only insofar as defaults change; flag for owner (Q2).
*Acceptance:* 2000-seed probe (B3 sketch) → 0 non-frozen offspring under the
chosen policy, or 100% rejected-with-log at E3.

**E7 — `evolve` double-eval + `next_generation` bookkeeping (B6, B7).**
Drop the post-loop re-evaluation (`population.py:290`): return the last
in-loop scored population, or restructure so the final population is scored
exactly once *as* the loop's last iteration. Fix `next_generation`:
derive both elite and breeder counts from one basis and guarantee
`survivors ∪ retired ∪ (bred-but-retired)` accounts for every input id —
retired must be `ordered[elite_count:]` minus breeders-that-are-also… simplest
correct rule: retired = genomes neither elite nor in breeder pool, with the
breeder-pool-but-not-elite set explicitly recorded in `Generation`.
*Acceptance:* counting-evaluator test asserts calls == `generations*pop`;
200→100 test asserts id partition covers all 200; existing
`test_rank_and_next_generation_cut_the_rest` expectations updated only where
the partition definition legitimately changes.

**E8 — `quality()` scale repair (B8).**
Owner decision first (Q4): either reweight ECE to Brier scale (e.g. ECE term
capped or weight ≤0.01) or demote ECE to a gate (veto above threshold, not a
ranking term); define `stability` scale in the `Fitness` docstring and
validate it in E5 (recommend: `stability = -std(fold deltas)`, unbounded
below 0, weight then harmless); consider dropping `fold_wins` term or
scaling to ≤ Brier noise floor. Keep the no-sample-count-reward invariant
(`tests/test_evolution_population.py:98-111`). *Acceptance:* synthetic
Fitness pair differing only by ECE 0.01→0.02 must not outrank a pair
differing by 0.0005 Brier (or ECE becomes gate-only and test asserts veto);
quality monotonic in each delta.

**E9 — `assets.py` hardening (B9–B11, B13, B18).**
`_finite`: accept `numbers.Real` (covers `np.float32/64`, `np.int64`,
`Fraction`) while still rejecting bool/str/NaN/inf — or explicitly document
Python-scalar-only input and raise on NumPy types instead of silent-missing
(owner pick, Q7; silent-missing is the dangerous option). `observed_at`:
required, must be integral ≥0 (reject bool), no `or 0` fallback.
`features`: store `MappingProxyType`/copy and reject overlap with `missing`
in `__post_init__`; validate `slug` parses to the stated asset/horizon in
`__post_init__` (or document `from_record`-only construction and make the
dataclass `init=False`-style private — pick one). `from_record`: require
`features` mapping if present (empty allowed), stringify keys before
`sorted()`. Decide HORIZONS: keep global 3-col one-hot (document dead
columns) or per-asset width (breaks fixed-width contract — recommend keep +
document). *Acceptance:* B9/B10/B11/B18 probes each raise or flag as
specified; existing `tests/test_evolution_assets.py` green (its
`np`-free fixtures unaffected); tabular width test unchanged.

**E10 — `screen_report.py` fold integrity (B12).**
Validate per kind: distinct fold labels, required keys
(`market_brier`, `market_log_loss`) present or the kind is reported as
malformed (not crash); sort folds numerically (`fold<N>` parse); predicates
generalize to "all folds present in the ledger's fold set" instead of
hard-coded 2 (or explicitly require exactly the fold set {fold0,fold1} and
say so); add `5m` to horizon iteration only if ledger ever emits it (guard
by presence). Define `fold_wins` derivation (Q5) and expose it. *Acceptance:*
B12 probes — 3-fold winner counted, duplicate-fold0 kind flagged malformed,
missing-`market_brier` kind isolated without crashing the report; existing
behavior on a well-formed 2-fold ledger byte-identical.

**E11 — Manifest holdout explicitness (B14).**
In `sequence_data.build`: emit `holdout_days` + `holdout_indices` (the
usable-days tail excluded from folds) and `days_list` (all usable dates) in
the manifest; assert holdout ∩ folds = ∅ and embargo gap at construction.
Existing manifest requires a rebuild to gain the fields — note that
`data/sequence_full/` is untracked local data; rebuild cost is a build run,
not a code risk. Also either use `LABEL_LAG` in fold construction or drop it
from the manifest (currently decorative). *Acceptance:* rebuilt-manifest
test on the `tests/test_sequence_data.py` fixture asserts holdout indices
disjoint from both folds and last-2-days dates correct.

**E12 — Kind-set reconciliation (B15, B17).**
Decide `stacked_rnn`: add to `SCREEN_KINDS` (→61 torch) or document as
builder-only. Fix "61 torch kinds" comment and web-plan counts. *Acceptance:*
AST-count test asserting `set(SCREEN_KINDS) - {"gbdt_flat"} ==
set(KINDS)|set(EXTRA)|set(NEW_KINDS)` (or the true intended relation) so
drift fails CI.

## 5. Open questions for owner

- **Q1 (E3/E4 scope):** Approve E1–E4 as the pre-run wiring package, with
  E5/E7 as same-PR blockers? (B5/B6/B7 corrupt fitness silently even with a
  perfect evaluator.)
- **Q2 (B3 policy):** Freeze enforcement — driver resample+log (library
  untouched, recommended) vs `mate`/`seed_population` clamp? And may the
  `Genome` default `asset_conditioning` flip `"asset_embedding"`→`"none"`
  (breaks the semantic default; touches `tests/test_evolution_assets.py:75`
  fixture construction only)?
- **Q3 (regularization semantics):** `weight_decay` only (residual_penalty
  frozen 0.03), or does the gene own both? Wiring both halves the gene's
  meaning and confounds attribution.
- **Q4 (B8):** ECE in `quality()`: reweight to Brier scale, cap, or convert
  to a hard gate? And confirm `stability = −std(fold deltas)` as the field's
  definition (currently undefined anywhere).
- **Q5 (B12):** `Fitness.fold_wins` counts wins on which metric — Brier
  only, or both metrics? `screen_report` currently has no fold-win concept.
- **Q6 (E5):** `worst_asset_brier_delta` consistency: exact equality with
  `max(asset_brier_deltas.values())`, or tolerance? And when the dict is
  empty (BTC-only Plan A reports `{"btc": …}` per web plan §7 — confirm that
  convention so the check has teeth).
- **Q7 (B9):** `_finite` on NumPy scalars: broaden to `numbers.Real`
  (recommended) or hard-raise? Broader is safer for `.npz`-fed ingestion;
  hard-raise catches pipeline type bugs earlier.
- **Q8 (B14/E11):** Is rebuilding `data/sequence_full` to gain explicit
  holdout indices acceptable, or must the evaluator reconstruct holdout from
  shard `dates` arrays against a frozen day-list copied into the ledger?
- **Q9 (B17/E12):** `stacked_rnn` — screened or builder-only by intent?
- **Q10 (caps, flagged only):** web plan notes `AGENTS.md` prose says 66
  total accounts while code/docs say 68 (`train_research` caps). Out of this
  audit's scope; owner to reconcile prose at next docs pass.

## 6. Verified correct (short)

- Embargo is real and correctly applied: train rows filtered by
  `sample_time + horizon_offset < val_start − 7200` (`sequence_data.py:48,293-294`);
  forward-chaining chronological folds (`:279-301`); manifest records
  embargo/label-lag/steps/context_dim (`:303-318`). Holdout exclusion
  arithmetic checks out against the local manifest (74 days; folds cover
  days 1–69; last 2 days in neither fold).
- `standardize` uses training rows only, clips, floors std, preserves the
  gap-flag channel (`sequence_screen.py:109-120`; test-verified).
- `evaluate` market-equal weighting and per-horizon slicing are correct
  (`sequence_screen.py:123-147`; `tests/test_sequence_screen.py:24-37`).
- `quality()` no longer rewards validation-market count (regression test
  present and meaningful, `tests/test_evolution_population.py:98-111`).
- `mate` clamps dropout/lr/regularization (`population.py:169-171`);
  offspring ids/determinism in `next_generation` are seed-stable (`:227-237`);
  `Genome.asset_scope` set-equality + duplicate rejection works (`:62-65`).
- `assets.from_record`: label path hard-fails on every invalid label type
  incl. bool/str/NaN/inf (test-covered, `tests/test_evolution_assets.py:40-48`);
  asset↔slug mismatch and unregistered asset/horizon hard-fail (`assets.py:32-38,57-59`);
  features/missing partition is mutually exclusive via `from_record` (`:66-71`);
  tabular width = values+flags+one-hots matches `input_width` (test-verified).
- `FINALIST_KINDS` (12) and `RETIRED_KINDS` (8) are disjoint subsets of
  `SCREEN_KINDS`; the 60 torch SCREEN kinds are exactly builder-reachable.
- `next_generation` elite/breeder/retire counts under `len(scored) ≤
  target_size` match the existing test (`tests/test_evolution_population.py:68-85`).
- Causal sequence construction (completed-minute availability, contiguous
  grid requirement, settlement-only labels) as tested in
  `tests/test_sequence_data.py` — no leakage found in the audited paths.

---
*Audit method: direct reads of every scoped file; quantitative claims from
read-only probes (counts over 10000-seed populations, 2000-seed matings,
counting-evaluator `evolve` trace, synthetic-ledger `screen_report` probes,
`assets` edge probes). Torch-dependent builders were not executed (torch
absent locally); legacy-builder claims cite grep-verified lines in
`legacy_us/models.py` / `models_experimental.py`. No files modified.*
