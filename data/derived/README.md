# data/derived/

Generated derived features, not source data. Do not edit these files by hand.

`python feature_store.py build` reads the frozen `sim.archive.ArchiveSnapshot`,
verifies every source hash, and writes `v3/<snapshot_id>.jsonl.gz` plus
`v3/<snapshot_id>.manifest.json`. Output rows contain identity, event/availability
times, `features`, `feature_available_at`, and the official settlement label
when it is known by the snapshot cutoff. Raw terms, display responses, books,
and third-party candles stay in the source snapshot, not in these rows.

The `v3/` directories are ignored by Git: rebuild locally from the same
manifest and source files instead of committing generated artifacts. Feature
definitions and version rules live in [docs/FEATURES.md](../../docs/FEATURES.md).
