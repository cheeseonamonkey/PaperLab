# Shared feature definitions

`feature_store.py` is the single definition point for derived features. Models
do not compute their own copies: live and historical paths call the same
`momentum()` and `vector()` builders, and frozen experiments read features
from `data/derived/<version>/` keyed by a `sim.archive.ArchiveSnapshot` id.

## Versions

- `VECTOR_VERSION = v2`: frozen 20-slot model vector. Existing checkpoints
  depend on this layout; do not change it without an explicit transform bump.
- `DERIVED_VERSION = v3`: canonical derived-feature set. Bump when a feature
  name, source, availability rule, or value semantics changes.


## Definitions

Each registry entry is `name -> (source, causal rule)`:

| Source | Features |
|---|---|
| `primary.display` | `market_probability`, `market_logit` |
| `primary.assetPriceTerms` | `price_to_beat` (no backdated availability) |
| `primary.window` | `time_left` |
| `primary.reference` | `brti_close`, `strike_distance`, `brti_vol15` (zero-tick candles excluded) |
| `primary.book` | `yes_spread`, `yes_bid_depth`, `yes_ask_depth`, `yes_book_imbalance` |
| `secondary.coinbase_1m` | per-asset `r1`, `r5`, `r15`, `vol15`, `volume15` (+63s) |
| `secondary.fred` | `sp500_r1` (only with an availability stamp) |
| `derived.presence` | per-asset `_missing` flags and `sp500_missing` |

In v3, `btc_vol15` is Coinbase-derived (matching live); BRTI volatility is the
separate `brti_vol15` feature. The frozen v2 vector/builders stay intact.

Missing inputs stay missing; presence flags describe them explicitly. Labels
never enter `secondary`.

Archive coverage reports `unusable_terms`: collected windows whose
`priceToBeat` was never confirmed. Those windows are skipped, never backdated.

## Build

Manual local build, no scheduler:

```bash
python feature_store.py build
```

It reads only the frozen archive, verifies source hashes before serving
records, and writes `data/derived/v3/<snapshot_id>.jsonl.gz` plus a manifest
with the source snapshot, registry, row count, and output hash. Raw archive
files are never rewritten. `data/derived/README.md` describes the generated
layout.

`train_research.examples_from_derived(snapshot_id)` and
`python train_research.py --derived <snapshot-id>` consume this store without
recomputing features. Derived v3 rows are for new experiments; do not feed
them to preserved checkpoints as if equivalent.

To add a feature: add one `REGISTRY` entry, derive it in `feature_store.derive`,
add a focused test, and bump `DERIVED_VERSION`. Changing the 20-slot vector
instead requires a new `VECTOR_VERSION` and new checkpoints.
