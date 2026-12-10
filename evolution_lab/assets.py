"""Review-only adapter for any registered Polymarket US primary asset.

This is a data-shape contract for evolutionary model search. It does not enable
collection, place orders, promote checkpoints, or change paper accounts.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

import families

from .population import Genome, primary_assets

HORIZONS = families.HORIZON_ORDER
ASSETS = primary_assets()


@dataclass(frozen=True)
class AssetObservation:
    """One causal observation normalized to the registered primary-asset universe."""
    slug: str
    asset: str
    horizon: str
    family_class: str
    observed_at: int
    features: dict[str, float]
    missing: tuple[str, ...]
    label: float | None

    def __post_init__(self) -> None:
        if self.asset not in ASSETS:
            raise ValueError("unregistered primary asset: " + str(self.asset))
        if self.horizon not in families.SERIES[self.asset].horizons:
            raise ValueError("horizon not registered for asset: %s %s"
                             % (self.asset, self.horizon))
        if self.family_class != families.SERIES[self.asset].family_class:
            raise ValueError("family class does not match registry")
        if self.label is not None:
            if isinstance(self.label, bool) or self.label not in (0.0, 1.0):
                raise ValueError("label must be 0, 1, or None")


def _finite(value: object) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        result = float(value)
        return result if result == result and -float("inf") < result < float("inf") else None
    return None


def from_record(record: Mapping[str, object]) -> AssetObservation:
    """Validate and normalize an observation from live feed or archived replay."""
    slug = str(record.get("slug") or "")
    asset, horizon, _ = families.parse_slug(slug)
    stated_asset = record.get("asset")
    if stated_asset is not None and str(stated_asset) != asset:
        raise ValueError("record asset %r does not match slug %r" % (stated_asset, asset))

    raw_features = record.get("features") or {}
    if not isinstance(raw_features, Mapping):
        raise ValueError("features must be a mapping")
    features: dict[str, float] = {}
    missing: list[str] = []
    for name in sorted(raw_features):
        value = _finite(raw_features[name])
        if value is None:
            missing.append(str(name))
        else:
            features[str(name)] = value

    raw_label = record.get("label")
    if raw_label is None:
        settlement = record.get("settlement")
        if isinstance(settlement, Mapping):
            raw_label = settlement.get("settlement")
    if raw_label is None:
        label = None
    else:
        numeric_label = _finite(raw_label)
        if numeric_label not in (0.0, 1.0):
            raise ValueError("label must be 0, 1, or None")
        label = numeric_label

    return AssetObservation(
        slug=slug,
        asset=asset,
        horizon=horizon,
        family_class=families.SERIES[asset].family_class,
        observed_at=int(record.get("observed_at") or 0),
        features=features,
        missing=tuple(sorted(missing)),
        label=label,
    )


def input_width(feature_count: int) -> int:
    """Values + missing flags + asset one-hot + horizon one-hot."""
    if feature_count < 1:
        raise ValueError("feature_count must be positive")
    return 2 * feature_count + len(ASSETS) + len(HORIZONS)


def tabular_input(observation: AssetObservation, feature_names: Sequence[str]) -> tuple[float, ...]:
    """Fixed-width causal tabular vector; unavailable values stay zero with a flag."""
    if not feature_names or len(set(feature_names)) != len(feature_names):
        raise ValueError("feature_names must be unique and non-empty")
    values = [observation.features.get(name, 0.0) for name in feature_names]
    flags = [
        0.0 if name in observation.features and name not in observation.missing else 1.0
        for name in feature_names
    ]
    asset_flags = [1.0 if asset == observation.asset else 0.0 for asset in ASSETS]
    horizon_flags = [1.0 if horizon == observation.horizon else 0.0 for horizon in HORIZONS]
    return tuple(values + flags + asset_flags + horizon_flags)


def supports(genome: Genome, observation: AssetObservation) -> bool:
    """True only when the genome explicitly covers this primary asset."""
    return observation.asset in genome.asset_scope
