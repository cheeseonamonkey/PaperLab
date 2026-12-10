# Ingestion core-loop audit (review-only)

Scope read: `paper.py`, `train_research.py`, `families.py`, `backfill.py`,
`feature_store.py`, `feeds.py`, `parallel.py`, `state_archive.py`,
`sim/archive.py` (+ `sim/` listing), `strategies/roster.json`, `docs/RESEARCH.md`,
`AGENTS.md`, `.github/workflows/{paper,ci}.yml`, and tests
`test_paper.py`, `test_research.py`, `test_families.py`, `test_feature_store.py`,
`test_sim_archive.py`, `test_state_archive.py`, `test_collect.py`,
`test_pipeline.py`, `test_parallel.py`, `test_feeds.py` (via targeted greps/reads;
not every line of every test was read — claims below cite only lines actually read).
`collect.py` is **absent** (`ls collect.py` → No such file); collection lives in
`backfill.py`/`parallel.py` and is exercised by `tests/test_collect.py:115,127,139`.

No code, state, roster, checkpoints, or risk controls were modified.

## (a) Bugs / findings table

Severity: blocker = breaks a stated invariant now; major = wrong data/policy
decision likely; minor = stale docs/names, latent drift, edge cases.

| ID | Sev | Location | Evidence | Repro sketch |
|----|-----|----------|----------|--------------|
| ING-01 | **major** | `backfill.py:171-191` vs `feature_store.py:29-30,110,177-179,200` | Historical path: Coinbase momentum loop writes `features["btc_vol15"]` (`backfill.py:174-177`), then `features.update(..., btc_vol15=statistics.pstdev(returns) ...)` at `:188-191` **overwrites it with the reference/BRTI-series volatility** (docstring `:141-142` admits legacy naming follows the row's series). Live/`derive()` path deliberately separates them: `BTC_VOL15` is Coinbase-derived, `brti_vol15` is BRTI (`feature_store.py:29-30`), `derive()` writes Coinbase `btc_vol15` (`:177-179`) and separate `brti_vol15` (`:200`); `causal_values` maps `BTC_VOL15 <- btc_vol15` (`:110`). Result: replay/`observations()` `btc_vol15` ≠ live `btc_vol15` semantics — train/serve skew feeding `paper.fair_probability`/model features. | Build an hour via `backfill.observations()` with ≥16 reference candles whose pstdev differs from Coinbase candles' vol15; assert row `features["btc_vol15"]` equals reference pstdev, not Coinbase momentum `vol15`. Compare against `feature_store.derive()` on equivalent snapshot. |
| ING-02 | **major** (docs/policy) | `AGENTS.md:13` vs `train_research.py:227-229,265` | AGENTS.md states caps "40 forks / **66** total accounts". Code: `FORK_BASE_ACCOUNTS=28`, `FORK_MAX_FORKS=40`, `FORK_MAX_ACCOUNTS=68` (`train_research.py:227-229`), guard `fork_count >= FORK_MAX_FORKS or FORK_BASE_ACCOUNTS + fork_count >= FORK_MAX_ACCOUNTS` (`:265`). 28+40=68, internally consistent; **66 is the stale number** (26+40 under the pre-expansion roster). Web-plan claim verified: AGENTS prose (66) disagrees with code (68). Risk: anyone implementing/reconciling from AGENTS.md alone breaks the cap by 2. | `grep -n "66 total" AGENTS.md` vs `grep -n FORK_MAX_ACCOUNTS train_research.py`. |
| ING-03 | **major** (data completeness) | `backfill.py:220-235` | Hour reuse: existing file is accepted if only `start`/`end` match (`:224-227`); `missing` (non-`collected` markets, `:226`) is counted but **never refetched** — `reused=True` short-circuits `collect_hour` (`:233-235`). A transient `history_unavailable`/`not_found` at first collect (with `require_settlement=False`, `:235`) is baked in permanently; `state["missing_markets"]` accrues (`:243`) but gaps persist. `sim/archive.py:140-144` reports gaps, so corruption is visible, not silent — but unrecoverable without manual file deletion. | Pre-seed `hour_path(start)` with valid boundaries + one `status!="collected"` market; run `main()` step; observe no fetch for that hour. |
| ING-04 | minor | `paper.py:1`; `tests/test_paper.py:43-45` | Docstring: "Twenty-six isolated $100 … paper accounts" (`paper.py:1`). Test named `test_26_independent_paper_accounts` **asserts 28** (`tests/test_paper.py:43-45`: `assertEqual(len(s["accounts"]),28)`), and `set(accounts)==set(POLICIES)` (`:47`). Name/docstring stale; assertion correct. `docs/RESEARCH.md:41` explains the history accurately (13→26→28). | Grep `26` in `paper.py` docstring vs test body. |
| ING-05 | major (latent) | `train_research.py:227` vs `paper.py:38-63,78` | `FORK_BASE_ACCOUNTS=28` is a hardcoded duplicate of `len(BASE_POLICIES)` (12 legacy `paper.py:38-42` + `research_linear` `:45` + 15 expansion `:48-62` = 28). No assertion linking them was found in read ranges: `test_paper.py:45` pins accounts==28 but not `FORK_BASE_ACCOUNTS==len(BASE_POLICIES)`. If roster grows without rebasing the constant, `evaluate_fork` (`train_research.py:265`) silently allows ≠40 forks / ≠68 total. Currently consistent; drift-prone. | Add one `BASE_POLICIES` entry, run `evaluate_fork` at 40 forks with roster length 40: second clause uses stale 28. |
| ING-06 | minor | `families.py:140-155` | `parse_slug` validates horizon only against global `HORIZON_SECONDS` (`:153-154`), **not** `series.horizons`. A well-shaped `cpausp-gold-updown-5m-…z` slug (5m metals: explicitly unverified, `families.py:21`) parses successfully. `slug_for_window` guards creation (`:307-308`) and `backfill.collect_hour` guards ingest (`backfill.py:119-120`), so exposure is downstream consumers trusting `parse_slug` alone (`state_archive.py:75`, `sim/archive.py:91-93` — the latter also checks its own `self.horizons`). Roundtrip otherwise sound: stamp = last 16 chars (`families.py:143-145`), `mid.split("-")` must be `[asset,"updown",horizon]` (`:148-152`); 4h rejected (not in `HORIZON_SECONDS`, `:37`). | `families.parse_slug("cpausp-gold-updown-5m-2026-11-28-2000z")` returns `("gold","5m",…)` instead of raising `UnknownSeries`. |
| ING-07 | minor | `.github/workflows/paper.yml:2-6,24,35-47` vs `AGENTS.md:9` | AGENTS.md: "the checked-in workflow runs only on manual dispatch (no cron)". No cron exists (grep `cron|schedule` over workflows/docs: no hits), **but** `paper.yml:3-5` has a `push` trigger on the workflow file itself and the archive job runs on `push` (`:24`), runs tests (`:35`), runs `backfill.py` (`:37`), then commits+pushes `data/backfill` (`:43-47`, `[skip ci]`). So "manual only" is imprecise: editing `paper.yml` auto-runs state-writing archive collection. `ci.yml:2-4,19-21` is push/PR, compileall+unittest only — clean. Second push in `paper.yml` at `:197` (grep; collect/replay section not fully read). | Push a commit touching only `.github/workflows/paper.yml`; archive job fires without dispatch. |
| ING-08 | minor | `parallel.py:90-102,121-130`; `backfill.py:70-83` | Live outcomes require `ends+30 <= time.time()` (`parallel.py:92`), but embedded hour settlements are copied with **no time recheck** (`:98-102`) and override live results for the same slug. Origin is still the official endpoint (`backfill.py:70`, slug+0/1 validated `:75`, invalid→`None` when `require_settlement=False` `:76-78`), and `collect_hour` is only called for closed hours (`parallel.py:56-60`), so risk is provenance/trust in the hour file, mitigated if snapshot hashes verified upstream. Replay monkeypatches `paper.settlement` from events (`parallel.py:125-130`) — correct-by-construction given `reconcile` uses only that callable (`paper.py:504`). | Craft hour file with `settlement:1` for a slug whose live endpoint returns `0`; embedded value wins in `outcomes`. |
| ING-09 | minor | `sim/archive.py:99-100,73-83,53-63` | Settlement gate `raw in (0,1)` (`:100`) lacks the type check `feeds.settlement` has (`feeds.py:98`: `type(result) not in (int,float)`); JSON `true` → Python `True` passes `in (0,1)`. Hash verify (`:73-80`) rechecks only paths captured at init (`:55`, `_paths` from init scan `:44-53`); files added later are neither in `_paths` nor verified. Cutoff/label logic itself is correct (see §d). | Hour JSON with `"settlement": true` yields label `True`≡1. |
| ING-10 | minor | `feature_store.py:91-101,104-114,164-168` | `known_value` returns the value when `available_at` has no timestamp (`:96-97`, unless `require_timestamp=True`, used only for SP500 `:113`). `derive()` sets no stamp for `price_to_beat` ("never backdated", `:167`) or `time_left` (`:168`), so `causal_values` passes them through untimestamped. Defensible (strike/time_left are boundary-known) but the API cannot distinguish "known" from "unstamped" — future features added through this path inherit the hole silently. | `causal_values({"time_left":0.5},{},at)` returns `0.5` with empty `available_at`. |
| ING-11 | minor | `backfill.py:31,113`; `families.py:14-15` | `ENABLED_ASSETS=("btc",)` (`backfill.py:31`) gates only via the **default argument** `assets=ENABLED_ASSETS` (`:113`). Any caller may pass other assets (tests do: `test_collect.py:115,139`); `parallel.py:60` uses the default. Matches documented intent ("pending P3", `families.py:14-15`) but is a convention, not an enforcement gate — no assertion rejects non-btc in `collect_hour`/`market`. Exogenous fetch is also hard-coded crypto-only (`backfill.py:89`: BTC/ETH/SOL/XRP), and `feature_store.ASSETS` is crypto-only (`feature_store.py:26`), so non-BTC enablement needs more than flipping `:31`. | `backfill.collect_hour(..., assets=("gold",))` proceeds (subject to registry horizons `:119`). |
| ING-12 | minor | `paper.py:97-121` (load/migration) | v2→v3 migration (`:104-106`) only when account set **exactly** equals `V2_LEGACY_ACCOUNTS` (12, `:38-42`; test `test_paper.py:74-88` pins len 12, preserves `lstm` cash/orders/signals). Then the generic loop (`:112-113`) silently fresh-initializes **any** missing roster account at $100 — including the 15 expansion accounts and forks — on any v3 load (test `:103-110` expects this for `btc_momentum`). Intentional, but a truncated/corrupted `state.json` account set is healed silently rather than rejected; the `version!=3 or accounts ⊄ POLICIES` guard (`:107`) catches foreign names only. | Delete an account key from a v3 state fixture; `load()` resurrects it fresh, no error. |
| ING-13 | minor | `feature_store.py:53-56,117-132`; `predictors.py:4-6,96` (grep) | 52-macro mean-imputation caveat is documented in `predictors.py:4-6,96`, but `feature_store.vector()` zero-fills missing context (`:122,128,130`) with presence flags (`:123,131`); there is no plumbing flag in the derived store marking a row "macro-imputed" vs observed. Consistent with AGENTS.md instruction to expose the deviation, but consumers of `data/derived/v3` rows cannot tell imputed from real without reading predictor code. | Inspect a derived row: missing `sp500_r1` appears only as absent key + `sp500_missing` flag in vector, not in stored features. |

## (b) Task list (dependency order)

1. **ING-01** — Fix `backfill.observations()` `btc_vol15` overwrite: emit Coinbase
   `btc_vol15` from momentum and reference volatility under `brti_vol15` (matching
   `feature_store.derive()` semantics, `feature_store.py:200`). Add a regression
   test (reference pstdev ≠ Coinbase vol15 fixture). Dependency: none; blocks any
   retrain/replay conclusions drawn from historical `observations()`.
2. **ING-02 + ING-04 + ING-05** — Roster/cap reconciliation (docs + guard):
   correct `AGENTS.md:13` 66→68; rename `test_26_independent_paper_accounts`
   (`test_paper.py:43`) and fix `paper.py:1` docstring; add assertion
   `FORK_BASE_ACCOUNTS == len(paper.BASE_POLICIES)` (and
   `FORK_BASE_ACCOUNTS + FORK_MAX_FORKS == FORK_MAX_ACCOUNTS`) in the paper/research
   test suite. Dependency: none; do before any fork is spawned.
3. **ING-03** — Hour-reuse refetch policy in `backfill.main()`: treat hours with
   `missing>0` as refillable (bounded retries) or record them explicitly as
   permanently-gapped in state; keep boundary/corruption refetch (`:228-230`).
   Dependency: ING-01 (refetched hours must not re-ingest skewed features —
   actually independent; order by risk).
4. **ING-06** — Tighten `families.parse_slug` to reject horizons not in
   `series.horizons`; add roundtrip tests incl. gold-5m rejection, 4h rejection,
   all 20 series `slug_for_window → parse_slug` identity. Dependency: none.
5. **ING-08 + ING-09** — Settlement provenance hardening: type-check (`int`, not
   `bool`) in `sim/archive.py:100`; recheck `ends+LABEL_LAG` for embedded
   settlements in `parallel.py:98-102` or document closed-hour guarantee at the
   call site; consider hash-verifying hour files in the parallel path as
   `sim/archive` does (`sim/archive.py:73-80`). Dependency: none.
6. **ING-07** — Align `AGENTS.md:9` wording with `paper.yml:3-5` push trigger, or
   remove the push trigger if manual-only is the intent. Confirm the `:197` push
   belongs to a test-gated job (read remainder of `paper.yml` first).
7. **ING-10 + ING-13** — Feature-store honesty: require timestamps in
   `causal_values` for all but an explicit allowlist (`price_to_beat`,
   `time_left`); stamp macro-imputed vector entries in derived manifests.
   Dependency: ING-01 (same feature-semantics surface).
8. **ING-11 + ING-12** — Before enabling non-BTC assets (P3): make `ENABLED_ASSETS`
   an enforced gate or document caller-override as intentional; decide silent
   fresh-init vs reject for missing accounts in `paper.load()` (`:112-113`).
   Dependency: tasks 1, 4 (feature + slug correctness for new series).

## (c) Open questions for owner

1. ING-02: is 68 (28+40) the intended cap, confirming AGENTS.md's "66" is stale?
2. ING-03: should transiently-missing markets in a reused hour be refetched
   automatically, or is permanent-gap + coverage reporting the accepted policy?
3. ING-01: were any historical results/forks already produced from
   `backfill.observations()` `btc_vol15`? If so, which runs are affected?
4. `families.py:72-74`: metals/energy tie-settles-Up rests on event-page wording
   from 2026-11-29 probes, explicitly "reconfirm on each series' first live
   collect" — still pending since `ENABLED_ASSETS=("btc",)`. Who owns reconfirmation?
5. ING-11: is caller-override of `ENABLED_ASSETS` intentional (tests/future P3),
   or should non-BTC collection hard-fail until P3?
6. ING-12: silent fresh-init of missing roster accounts on load — desired
   self-healing, or should account-set shrinkage fail closed?
7. ING-07: is the `paper.yml` push trigger (fires on workflow edits) intended, or
   should dispatch be the only path per AGENTS.md?
8. Exogenous sufficiency (verified sufficient, see §d): 130-min lookback
   (`backfill.py:100,125`) vs 16-candle need (`feature_store.py:77-85`) — ample
   for BTC today; when enabling metals/energy, Coinbase candles don't exist for
   those underlyings (`backfill.py:89` hard-codes crypto) — what's the context
   source plan?

## (d) Verified-correct invariants (short)

- **Roster count = 28.** `strategies/roster.json:1` = `{"forks":[]}` (0 forks);
  `len(BASE_POLICIES)` = 12 legacy + `research_linear` + 15 expansion = 28
  (`paper.py:38-63`); `POLICIES={**BASE,**forks}` (`paper.py:78`);
  `test_paper.py:45,47` asserts 28 and set-equality with `POLICIES`.
  Fork caps in code consistent: 28+40=68 (`train_research.py:227-229,265`).
- **Risk caps enforced at order placement, no bypass found.**
  Constants `KELLY_SCALE=.25`, `MAX_ORDER=.10`, `MAX_EXPOSURE=.30`
  (`paper.py:28-30`); `allocation=min(available, equity*.10, equity*kelly,
  exposure_room)` (`:298-301`) with `kelly=.25*edge/(1-unit_cost)` (`:298`),
  `exposure_room=.30*equity−committed` (`:299`), `committed=positions+reservations`
  (`:262-265`), `equity=cash+open cost basis` (`:258-260`) — consistent, no
  double-count. Post-sizing recheck `cost<=available` (`:308`); historical fills
  cancel if `cost>reserved` (`:392`). Urgent exits (`:336-363`) only reduce
  exposure. Calibration is bounded (`|logit_offset|<=.15`, `paper.py:37,432-437`,
  applied `:455` before sizing `:461-462`) and cannot exceed caps since
  `maybe_order` re-mins. Per-account isolation: each account sized against its
  own equity (`:297`); forks are separate `POLICIES` entries with fresh $100
  (`paper.py:66-76,95`), no shared budget path found. Multi-market: orders for
  other slugs count via `committed_exposure` across all slugs (`:263-264`).
- **Settlement only from official endpoint 0/1 (live path).**
  `feeds.settlement` (`feeds.py:92-100`) requires slug match + numeric 0/1;
  `paper.reconcile` (`paper.py:499-522`) waits `now>=ends+30` (`:501`) and pays
  `shares iff side==outcome` (`:518`). Backfill validates identically
  (`backfill.py:75-80`); `require_settlement=True` raises on missing/invalid.
  `bootstrap.py:26,33-34` uses default-required settlements. Embedded-label
  caveats are ING-08/09 only.
- **Prune timing correct.** `state_archive.prune` requires outcome ∈ {Up,Down},
  `now−(ends+30)>=48h` (`state_archive.py:19-20,66-69`), stamps
  `available_at=ends+LABEL_LAG` (`:78`); refuses wall-clock pruning when
  `now is None` (`:64-65`). Archive-then-delete ordering (`:85-96`) is
  re-runnable/idempotent via `merged.update` (`:88`).
- **sim/archive cutoff + hashes.** `cutoff=end+30` default (`sim/archive.py:53`);
  settlement labeled only if `end+LABEL_LAG<=cutoff` (`:100`); points filtered
  to `[start,end)` and `at<=cutoff` (`:108`); snapshot id = sha256 of
  path+hash list (`:55-63`); `verify()` recomputes and raises on mismatch
  (`:73-80`).
- **families registry = 8 assets / 20 series.** Crypto BTC/ETH/SOL/XRP ×
  {5m,15m,1h} = 12, metals gold/silver × {15m,1h} = 4, energy WTI/natgas ×
  {15m,1h} = 4 (`families.py:108-121`); prefix uniqueness enforced
  (`:127-137`); longest-prefix resolution (`:163-168`); `slug_for_window`
  rejects unlisted horizons (`:307-308`). No 5m metals/energy, no 4h
  (`:18-22,37`). Tie rules declared per class (`:67-80`), honestly caveated.
- **Feature versions + causality (derive path).** `VECTOR_VERSION="v2"` frozen,
  `DERIVED_VERSION="v3"` (`feature_store.py:22-23`); `btc_vol15` (Coinbase)
  vs `brti_vol15` (reference) separated in `derive()` (`:177-179,194-201`);
  availability stamps capped at decision time (`:136-141,176,188`);
  `known_value` enforces stamp ≤ `observed_at` (`:91-101`). v2→v3 migration
  preserves legacy history (`paper.py:104-106`; `test_paper.py:74-88`).
- **Exogenous lookback sufficient.** 130 min (`backfill.py:100,125`) ≫
  16-candle momentum/vol15 need (`feature_store.py:77-88`); parallel reference
  fetch uses 140 min (`parallel.py:69`). `INPUT_LAG=63` (`feature_store.py:27`)
  consistent across `sim/archive.py:24,111`.
- **CI hygiene.** `ci.yml:19-21` compileall + full unittest on push/PR;
  `paper.yml` archive job tests before collecting (`paper.yml:35-37`); no cron
  anywhere. (Push-trigger nuance = ING-07.)
- No `TODO`/`FIXME`/`XXX` hits in scoped modules/tests (grep returned none).
  No "26 strategies" prose in `docs/RESEARCH.md` (it correctly narrates 13→26→28,
  `:41`); stale "26" survives only at `paper.py:1` and the test name (ING-04).
