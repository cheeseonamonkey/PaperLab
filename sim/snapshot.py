"""Frozen historical dataset snapshot boundary (docs/MODES.md step 2).

A Snapshot is an immutable, content-addressed view of all available,
eligible records within a declared scope and cutoff. Corrections create a
new snapshot; nothing mutates an existing one. The manifest records source
files, hashes, scope (assets, horizons, time range), coverage/gaps, and the
transform version, so any experiment can be tied back to exact inputs.

This is the boundary contract only. The existing BTC archive under
data/backfill/ remains the running collector's output and is NOT migrated
here. A future collector/adapters implement `Snapshot.iter_records` /
`Snapshot.manifest`; the load path must reject a half-loaded snapshot
(checksum mismatch) rather than serving partial data.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Manifest:
    """Identity of a frozen snapshot. Content-addressed by file hashes."""

    snapshot_id: str            # stable id; derived from hashes in the concrete loader
    created_at: str             # ISO-8601 UTC freeze time
    source_files: tuple         # ((path, sha256), ...) relative to data root
    scope: dict                 # {"assets": [...], "horizons": [...], "start": ts, "end": ts}
    coverage: dict              # per-series expected/observed counts, gaps
    transform_version: str      # feature-derivation version, must match features.py
    cutoff: int                 # decision data cutoff, epoch seconds; labels after are excluded


@dataclass(frozen=True)
class Record:
    """One causal observation within a snapshot (or a forward collection batch)."""

    series: str                 # registry asset id (families.SERIES key), e.g. "btc"
    horizon: str                # "5m" | "15m" | "1h"
    slug: str                   # contract window identity, primary source
    observed_at: int            # event time, epoch seconds
    available_at: int           # earliest the record was usable, epoch seconds
    primary: dict               # Polymarket US fields (terms, display, settlement 0/1)
    secondary: dict = field(default_factory=dict)   # named third-party inputs; never labels


class Snapshot(ABC):
    """Frozen historical dataset: manifest plus iteration over causal records."""

    @property
    @abstractmethod
    def manifest(self) -> Manifest:
        """Identity, scope, coverage and cutoff of this frozen dataset."""

    @abstractmethod
    def iter_records(self):
        """Yield Records in (available_at, series, horizon, slug) order.

        Event-time order is the replay clock: consumers must not need wall
        time, and anything with available_at > manifest.cutoff is excluded.
        """

    @abstractmethod
    def verify(self) -> None:
        """Re-check manifest hashes against source files; raise on any mismatch."""
