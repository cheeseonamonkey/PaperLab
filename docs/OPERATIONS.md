# Operations

- Venue: Polymarket US BTC 15-minute and 1-hour binary Up/Down markets.
- Collection: no scheduled automation during local development. Runs happen through local scripts (`python backfill.py`, `python parallel.py collect`) or manual workflow dispatch only.
- Accounts: twenty-eight isolated $100 simulated bankrolls (owner-approved 2026-11-29). Order size uses one-quarter Kelly, capped at 10% of account equity per order and 30% total committed exposure; see [execution policy](EXECUTION.md#risk-and-lifecycle).
- Execution: delayed historical display-price paper proxy with slippage/taker fees, not executable book quotes; see [execution policy](EXECUTION.md).
- Research: chronological experiments use bootstrap, officially settled observations and labeled backward-archive rows; see [research plan](RESEARCH.md).
- Persistence: GitHub repository state is canonical; CSV files and bot pages are generated views of JSON state.
- Automation: no cron schedule is checked in. Workflow runs are manual dispatch; starts can still be delayed or skipped. The replay records the latest processed hour; it does not by itself guarantee recovery of every missed hour.

The simulator has no authenticated trading path. New historical price-proxy fills cannot establish executable liquidity or real-world execution; old crossing-based trades retain their original assumptions. The five legacy neural checkpoints currently abstain; `market_implied` is a no-trade benchmark. Related signals share inputs (distance pair, momentum variants, lead strategies), so twenty-six accounts do not represent twenty-six independent, active hypotheses.

## Fees

The current documented schedule uses zero standard maker fee and no maker rebate. Straight taker fees use coefficient 0.0695 times contracts × price × (1 − price), where confirmed applicable. These assumptions are specific to the cited US schedule; verify the current official schedule before evaluating results.

- [US exchange notice, Oct. 23, 2026](https://polymarketexchange.com/files/notices/Exchange%20Notice%20-%20Amendment%20to%20Taker%20and%20Maker%20Rebate%20Tiers%20%282026.10.23%29.pdf)
- [CFTC filing](https://www.cftc.gov/filings/orgrules/rules09292630356.pdf)

## Flow

```mermaid
flowchart TD
  Hour["Previous completed UTC hour"] --> Replay["Timestamp-ordered paper replay"]
  Seed["One-time 48-hour bootstrap"] --> Train["Research and calibration"]
  Replay --> Train
  Replay --> Docs["Reports and CSV views"]
```

## Parallel pipeline

When the replay path runs, the collector fetches one historical hour, records a shared sequence and settlement checks, then exits. Six Actions shards replay accounts, and one publish job verifies hashes, merges states, updates reports and commits once. Missing or inconsistent shards block publication. Training can create frozen forks under the [fork policy](RESEARCH.md#strategy-descendants-and-forks).

Decisions are simulated in chronological observation order; no orders are sent to an exchange. Missing historical source data is reported rather than fabricated.

For generated account views and relationships between related strategies, see the [strategy index](bots/README.md). The index does not duplicate live metrics.
