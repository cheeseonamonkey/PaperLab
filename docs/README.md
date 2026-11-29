# Documentation

Start with the [paper overview](../README.md) for current results and the shared caveats. Its account comparison and each generated [strategy page](bots/README.md) are views of canonical saved state, not separate records.

| Guide | Use it for |
|---|---|
| [Operations](OPERATIONS.md) | Collection cadence, workflow, persistence, and fees |
| [Execution policy](EXECUTION.md) | Paper order behavior, fill proxy, and modeled limitations |
| [Research plan](RESEARCH.md) | Evaluation, progression, and promotion safeguards |
| [Research and simulation modes](MODES.md) | Historical and forward training, causal replay, collection cadence, and model eligibility |
| [Proposed market universe](MARKET_UNIVERSE.md) | Verified listings, contract identity, correlated exposure, and expansion boundaries |
| [Data layout plan](STORAGE.md) | Canonical identity hierarchy, storage roles, schemas, lifecycle, and owner-gated decisions |
| [Daily check-in](AUDIT.md) | Repeatable review checklist |
| [Latest research](research/latest.md) | Generated experiment results |
| [Strategy pages](bots/README.md) | Generated account views and signal relationships |

[Persistent state](../data/state.json) is canonical for paper accounts; [training status](../data/training/status.json) and [latest research](research/latest.md) are generated research outputs. Do not copy their changing metrics into this guide.
