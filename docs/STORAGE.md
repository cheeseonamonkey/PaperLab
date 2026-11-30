# Data layout, identity, and lifecycle plan

Status: ingest gates, merge-time state pruning, and a versioned derived-feature store are live; the raw/source migration is not. The running system supports BTC 15m/1h; `families.py` is now imported by `feeds.py` and `backfill.py` (term validation, slug derivation). Non-BTC series remain gated OFF (`backfill.ENABLED_ASSETS`) until first-hour boundaries are verified. `parallel.merge` archives fully settled markets older than 48 hours into monthly `data/state_archive/*.jsonl.gz`; training, research and report counts rejoin those official labels, and `state.json` keeps its existing schema. `feature_store.py` derives features once into `data/derived/v3/` keyed by an `ArchiveSnapshot` id; raw Polymarket US responses and named secondary sources remain separate from derived outputs. The raw paths and rest of the lifecycle below remain plan-only. Expanded execution must comply with `AGENTS.md`. See [market universe](MARKET_UNIVERSE.md), [research and simulation modes](MODES.md), [features](FEATURES.md), and [operations](OPERATIONS.md).

## 1. Canonical identity hierarchy (the organizing principle)

Every stored record joins into one chain; nothing stores identity informally:

```
venue: polymarket_us
└─ class: crypto | metals | energy          # settlement statistic + schedule type
   └─ asset: btc, eth, sol, xrp, gold, silver, wti, natgas
      └─ series: (asset, horizon)           # recurring product; slug prefix; reference source
         └─ contract window: slug           # window_start, window_end, price_to_beat, settlement 0/1
            └─ observations · forecasts · trades   # timestamped, causal, source-stamped
```

Rules this encodes:

1. **Series registry is the single source of truth.** One table in code (asset → slug prefix, class, reference id, settlement statistic, schedule type, horizons). Collect-time validation must confirm each market's typed `assetPriceTerms` against the registry; an unknown prefix or mismatched terms is a hard ingest failure, never a silent reassignment. The API, not the docs, is authoritative — docs lag live listings.
2. **Settlement identity is explicit.** Capture the official reference, boundary statistic, tie rule, decimals, window, and official outcome from each contract's terms and settlement. Do not infer that two contracts have identical payoffs from an asset or horizon alone. For account risk, retain gross positions and reservations; a netted view must not reduce the existing gross exposure limits without a separately approved and tested policy.
3. **Correlated, not independent.** Same-asset windows with intersecting intervals share an underlying path. Group by asset and calculate interval overlap from actual boundaries. Different horizons are not automatically complements or arbitrage; display-price history cannot establish executable arbitrage.
4. **Provenance stays explicit.** Primary source data is obtained from Polymarket US public endpoints. Secondary source data, including Coinbase candles and S&P context, is clearly identified and never used as an official settlement label. Derived observations combining sources must retain field-level lineage.

## 2. Proposed source organization and formats

The requested raw logical split is `data/primary/` for Polymarket US responses and `data/secondary/` for named third-party sources. That raw split is **not yet implemented**: existing `data/backfill/hours/` files embed Coinbase candles alongside US market data. Derived features are now separated into `data/derived/<version>/` and are generated from frozen snapshots without rewriting raw files. Operational state, trained models and generated views remain derived products, not primary source data.

Keep original source responses and their timestamps intact. Offer plain CSV exports for inspection; use long-form records for canonical observations, rather than a single wide table that conflates different windows, timestamps and missingness. A per-asset wide CSV with 5m, 15m and 1h columns can be generated as a view. Parquet is an optional analytical derivative if measured query volume warrants its dependency; it is not a replacement for source records.

The user prefers uncompressed files for accessibility. The current repository guardrail requires compressed per-day observations; reconcile that policy before changing the writer or migrating existing data. Preserve old data and readers and test backward compatibility. Do not assume a repository-wide format conversion is free: Git retains old blobs, and a 20-series rollout will increase volume.

Window links are derived from venue, asset, boundaries and contract terms, not from a directory name or assumed arithmetic. Containment is a useful relationship, not proof of equivalent payoff or a hedge. A possible parent is the actual listed same-asset window that contains the child; allow none or several. Sessions, missing windows and different reference rules prevent assuming a complete chain.

Current canonical state is `data/state.json`; current source and derived paths include `data/backfill/`, `data/observations/`, `data/bootstrap/` and `data/training/`. CSV ledgers and rendered reports are views. Preserve their histories and identities during any migration.

## 3. Migration and integrity requirements

- Preserve original bytes, source timestamps and unavailable-versus-zero distinctions. Record immutable dataset snapshots with file hashes and explicit coverage; later corrections create a new snapshot rather than silently changing an experiment.
- Version any new format and test readers against real legacy fixtures before changing existing files or paths. `exogenous_coinbase_1m` in old hourly files is secondary data, even though stored alongside primary responses.
- Store event time, receipt or publication time where known, and ingestion time separately. Missing availability timestamps remain unknown, not assumed instantaneous.
- Preserve settlement updates and corrections rather than overwriting history. The official settlement endpoint is the sole outcome source.
- Before pruning resolved markets from operational state, prove idempotent replay, settlement, scoring and recovery with backward-compatible tests. There is no approved grace period or implemented pruning policy yet.
- Do not fabricate missing markets, observations or books. A 404 alone does not prove a series never existed; distinguish missing, unavailable, not listed, and collection failure.

## 4. Decisions before implementation

Settle the source migration and format policy, independently measured storage budget, account topology, and any additional asset-level risk controls. Preserve existing $100 accounts, identical per-account limits, frozen forks and history. Review the checked-in scheduled replay versus the repository guardrail on collection cadence; do not silently introduce a polling service or new scheduler. Follow the required unittest and affected-file compilation checks for implementation.
