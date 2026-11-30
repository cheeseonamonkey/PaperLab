# Proposed market universe and research boundaries

Status: research and design only, with the series registry wired into feeds/backfill as the validation boundary. The running system supports Polymarket US BTC 15-minute and 1-hour BRTI contracts; no non-BTC collection is enabled (`backfill.ENABLED_ASSETS`). Bounded live probes on 2026-11-29/30 confirmed all 20 target slugs reachable and recorded conservative first-reachable starts in `families.FIRST_VERIFIED`; these are not proof of complete or continuous history. Paper simulation only.

## Proposed series

A series is a recurring asset/horizon product; each window is a separate contract. The current expansion target is **20 series**, based on observed examples or documented listings.
These are not necessarily 20 simultaneously open contracts; session calendars and listing availability vary. The two existing BTC series and all historical account results remain distinct from the proposed wider universe.

| Family | Asset | 5m | 15m | 1h | Reference |
|---|---|---|---|---|---|
| Crypto | BTC | Observed | Observed; supported | Observed; supported | CF Benchmarks BRTI |
| Crypto | ETH | Observed | Observed | Observed | CF Benchmarks ETHUSD_RTI |
| Crypto | SOL | Observed | Observed | Observed | CF Benchmarks SOLUSD_RTI |
| Crypto | XRP | Observed | Observed | Observed | CF Benchmarks XRPUSD_RTI |
| Metals | Gold | Not verified | Observed | Observed | Chainlink XAU/USD spot |
| Metals | Silver | Not verified | Observed | Observed | Chainlink XAG/USD spot |
| Energy | WTI | Not offered per FAQ | Observed | Observed | Chainlink WTI futures mid |
| Energy | Natural gas | Not offered per FAQ | Observed | Observed | Chainlink natural-gas futures mid |

Four-hour crypto is excluded from the current target: the BTC category showed no markets and sampled 4-hour slug probes returned 404. Those checks do not prove no such listing has ever existed. The [oil and gas FAQ](https://docs.polymarket.us/faqs/oil-gas-faqs) explicitly says no 5-minute windows; no 5-minute metals listing was verified. Daily products are outside the target, not substitutes.

Public gateway market slugs use distinct prefixes: BTC `cpc-`, ETH `cpceth-`, SOL `cpcsol-`, XRP `cpcxrp-`, gold `cpausp-`, silver `cpagsp-`, WTI `cpwtif-`, natural gas `cpngf-`. Discover and validate actual typed market terms; an event-page slug is not necessarily a market slug. Sources: [market metadata](https://docs.polymarket.us/api-reference/market/overview), [crypto schema](https://docs.polymarket.us/trader-guide/crypto-schema), [metals FAQ](https://docs.polymarket.us/faqs/metals-faqs), [oil and gas FAQ](https://docs.polymarket.us/faqs/oil-gas-faqs).

Live typed terms (2026-11-29/30) differ from early event-page guesses: metals and energy report `ASSET_CLASS_COMMODITY` with an empty `indexSymbol`, and price decimals vary by asset (sol 4, xrp 5, silver 3, natgas 4, others 2). The registry enforces those values; identity comes from the slug prefix plus `asset.symbol`, never from the empty index symbol.

## Contract identity and portfolio risk

Represent a contract by venue, actual market slug, asset, product family, reference and settlement rule, window start/end, and applicable strike or price to beat. Store authoritative terms and their availability time; do not infer settlement equivalence from similar names or shared underlying alone. Preserve the source and timestamp of every observation and distinguish an unavailable term from a zero value.

Group exposures by asset and overlapping time window, as well as by strategy account. One crypto hour overlaps twelve 5-minute and four 15-minute windows; their outcomes are dependent but not identical. Opposing positions may hedge some scenarios and compound losses in others. Only call a relationship arbitrage after verifying equivalent payout events and all prices, fees, timing and execution assumptions; historical display prices do not establish executable arbitrage. Existing account-level 10% per-order and 30% committed-exposure limits remain unchanged. Asset-level controls and account topology are design decisions, not implemented safeguards.

Crypto, metals and energy have different reference and settlement semantics. A crypto tie settles Up; documented BTC values use 60-second index averages, whereas metals use Chainlink spot observations and energy uses futures mid-price observations. Futures contract rolls, price precision and session-specific rules matter. Final labels must come solely from the official US settlement endpoint returning 0 or 1, never inferred from a reference price.

Metals and energy have breaks, weekend closures and holiday exceptions; do not assume one shared calendar. Official reference candles may carry prices through missing periods, including zero-tick candles; preserve and flag them rather than treating them as fresh observations. A price-to-beat may not be confirmed at the window start; historical metadata must not be backdated as if it were known then.

## Data and evaluation boundaries

Public endpoints expose market metadata, current books, market display-price history, reference OHLC candles and official settlement. These are distinct datasets. Historical display prices are not historical executable books, trades or confirmed fills. Preserve missing windows and empty histories explicitly. Representative probes returned recent minute reference candles for the requested assets and historical market display points, but do not establish complete retention or coverage. Reference history has a documented 3,600-candle per-asset request cap; availability and retention need a family-by-family audit. See [reference history](https://docs.polymarket.us/api-reference/asset-prices/get-a-bucketed-ohlc-price-series-for-one-or-more-assets) and [display price history](https://docs.polymarket.us/api-reference/price-history/get-price-history).

For how these records are organized and linked, see the [data layout plan](STORAGE.md).

Longer external price histories may support self-supervised pretraining, not official Polymarket labels or proven edge. A valid experiment must enforce temporal cutoffs for pretraining, fitting, normalization and validation, preserve point-in-time availability, and compare against a no-pretraining baseline. Historical reference proxies never replace official settlement.

## Before implementation

- Reconcile the project guardrails with the intended expanded scope; preserve paper-only operation and the existing independent account histories and risk controls.
- Verify each series and its earliest available history, settlement response, timestamps, missing data, fees and contract rules using authoritative US metadata. Do not assume all 4-hour products exist.
- Define account topology and correlated-exposure reporting; do not silently turn a new market series into a new bankroll or reset existing portfolios. Preserve fork caps and history.
- Design versioned, backward-compatible state and observation changes, durable storage and idempotent collection before expanding the archive. No synthetic historical order books or extra scheduler.
- Evaluate by asset, horizon and source as well as overall; overlapping windows and repeated validation are not independent evidence of performance.
