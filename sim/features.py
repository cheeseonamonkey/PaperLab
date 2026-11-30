"""Shared feature-derivation boundary (docs/MODES.md step 3).

Historical replay and forward decisions must use the SAME feature
definitions; only the clock differs. A feature available at decision time T
must be computable from records whose available_at <= T in both modes.
`feature_store.py` owns the canonical registry and derivation; this module
is the interface contract, so new models inherit the same definitions.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class FeatureDeriver(ABC):
    """Shared causal feature contract for both historical and forward modes."""

    #: names of derived features, in stable order (feature-contract identity)
    NAMES: tuple = ()

    @abstractmethod
    def derive(self, record, reference_candles, secondary_candles) -> dict:
        """Return {name: value} plus per-feature availability stamps.

        Contract:
        - Only inputs with available_at <= the decision time may contribute.
        - A missing input yields a missing feature; never impute zeros.
        - Feature values are float or None; availability stamps are epoch
          seconds of earliest usability, matching the existing
          feature_available_at convention in feeds.py/backfill.py.
        - The returned mapping must be JSON-serializable for frozen artifacts.
        """

    @abstractmethod
    def version(self) -> str:
        """Transform version recorded in Snapshot manifests; bump on any
        change to NAMES, inputs, or window semantics."""
