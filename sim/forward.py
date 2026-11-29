"""Forward collector boundary (docs/MODES.md steps 1 and 5).

Forward collection captures primary Polymarket US responses and clearly
identified secondary inputs as they arrive, stamps each with source event
time and actual receipt time, and never backdates. Cadences are independent:
collection cadence, decision cadence, and model-update cadence must remain
separate parameters of any concrete collector.

This is the interface contract only. backfill.py and parallel.py remain the
running collectors; nothing dispatches this yet. The repository guardrail
prohibits a live polling loop or extra scheduler, so no concrete forward
collector may be added to any workflow without a guardrail change.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Batch:
    """One completed collection batch: primary/secondary records plus outcome."""

    collected_at: int                       # actual receipt time, epoch seconds
    primary: list = field(default_factory=list)      # Polymarket US records
    secondary: list = field(default_factory=list)    # named third-party inputs
    missing: list = field(default_factory=list)      # expected-but-unavailable, never fabricated
    error: Optional[str] = None             # None iff the batch completed


class ForwardCollector(ABC):
    """Interface for forward-mode ingestion. Implementations must be paper-only:
    read-only public endpoints, no auth, no order submission, no live funds."""

    @abstractmethod
    def collect(self, now: int) -> Batch:
        """Capture one batch of currently-available observations.

        `now` is epoch seconds. Implementations must record event time vs
        receipt time for every record, must not synthesize missing books or
        candles, and must validate typed assetPriceTerms against the series
        registry (families.validate_market_terms) before ingesting any
        market. Settlement outcomes come only from
        /v1/markets/{slug}/settlement returning 0 or 1.
        """

    @abstractmethod
    def status(self) -> dict:
        """Coverage/failure record for the batches collected so far."""
