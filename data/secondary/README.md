# data/secondary/

Named third-party inputs, clearly identified by source (per docs/STORAGE.md
section 2). These are feature inputs only; they NEVER determine settlement:

- `coinbase/` — Coinbase Exchange 1-minute USD candles
  (`api.exchange.coinbase.com/products/{ASSET}-USD/candles`), currently
  embedded as `exogenous_coinbase_1m` inside `data/backfill/hours/` files
- `sp500/` — S&P 500 daily closes from FRED (SP500 series), used with a
  conservative next-day 05:00 UTC availability cutoff
- `fred/` — other FRED macro series, if added later

Rules:

- Long-form records with field-level lineage (source, event time, receipt
  time); never mix a secondary series into a primary response file.
- Never used as an official settlement label; historical reference proxies
  do not replace the official US settlement endpoint.
- Missing feeds stay missing — never fabricated, interpolated, or zero-filled.
- Current scaffolding: empty. Existing Coinbase candles remain embedded in
  `data/backfill/hours/` until a migration is approved and tested.
