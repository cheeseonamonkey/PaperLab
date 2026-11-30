"""Four-mode simulation boundaries and the historical snapshot adapter.

Establishes the historical/forward x train/simulate taxonomy from
docs/MODES.md as typed boundaries. `sim.archive` implements a frozen Snapshot
over the existing BTC backfill archive; no collection, training, trading, or
forward collector is implemented here. The running modules (backfill.py,
parallel.py, train_research.py, paper.py) remain untouched.

Modes
-----
HISTORICAL_TRAIN: fit candidates on a frozen Snapshot.
HISTORICAL_SIMULATE: replay a Snapshot in event time; decisions may use only
    observations and model versions available at the simulated decision time.
FORWARD_TRAIN: update candidates as new observations and official
    settlements arrive; each model version records its training cutoff.
FORWARD_SIMULATE: apply an eligible immutable model version to observations
    as they are actually collected; paper accounts only.

Both simulate modes share one paper engine and per-account risk limits; they
differ in clock and input source, never in portfolio rules.
"""
from enum import Enum


class Mode(Enum):
    HISTORICAL_TRAIN = "historical_train"
    HISTORICAL_SIMULATE = "historical_simulate"
    FORWARD_TRAIN = "forward_train"
    FORWARD_SIMULATE = "forward_simulate"


__all__ = ["Mode"]
