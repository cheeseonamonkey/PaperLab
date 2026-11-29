# data/primary/

Polymarket US responses only (per docs/STORAGE.md section 2):

- market metadata and typed `assetPriceTerms` from
  `GET /v1/market/slug/{slug}` on `gateway.polymarket.us`
- display-price history from `GET /v1/price-history`
- official settlement results from `GET /v1/markets/{slug}/settlement`
  (the sole 0/1 outcome source)
- reference OHLC candles from `GET /v1/asset-prices/history`

Rules:

- Keep original source bytes and source timestamps intact; preserve
  unavailable-vs-zero distinctions; never backdate availability metadata.
- Every market must validate against the series registry
  (`families.validate_market_terms`) before ingest; unknown slug prefix or
  mismatched terms is a hard failure.
- Settlement updates are preserved, not overwritten. Corrections create a
  new snapshot, never an in-place change.
- Current scaffolding: empty. Existing data stays in `data/backfill/`
  until a migration is approved and backward compatibility is tested.
