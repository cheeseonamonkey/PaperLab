"""Tests for review-only all-primary-asset input normalization."""
import math
import unittest

import families

from evolution_lab.assets import (
    ASSETS, HORIZONS, from_record, input_width, supports, tabular_input,
)
from evolution_lab.population import Genome


def _slug(asset: str, horizon: str = "15m") -> str:
    return families.slug_for_window(asset, horizon, 1796256000)


class TestAssetAdapter(unittest.TestCase):
    def test_all_registered_primary_assets_normalize(self):
        for asset in ASSETS:
            with self.subTest(asset=asset):
                observation = from_record({
                    "slug": _slug(asset),
                    "asset": asset,
                    "observed_at": 1796256100,
                    "features": {"a": 1.0, "b": None, "c": math.nan},
                    "label": 1,
                })
                self.assertEqual(observation.asset, asset)
                self.assertEqual(observation.horizon, "15m")
                self.assertEqual(observation.family_class,
                                 families.SERIES[asset].family_class)
                self.assertEqual(observation.features, {"a": 1.0})
                self.assertEqual(observation.missing, ("b", "c"))
                self.assertEqual(observation.label, 1.0)

    def test_mismatched_asset_is_hard_failure(self):
        with self.assertRaises(ValueError):
            from_record({"slug": _slug("gold"), "asset": "btc", "observed_at": 1})

    def test_invalid_raw_label_is_hard_failure(self):
        for invalid in (0.5, 2, -1, "1", "x", math.nan, math.inf, True, False):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    from_record({
                        "slug": _slug("btc"),
                        "observed_at": 1,
                        "label": invalid,
                    })

    def test_unsupported_asset_horizon_is_hard_failure(self):
        slug = _slug("gold").replace("-15m-", "-5m-")
        with self.assertRaises(ValueError):
            from_record({"slug": slug, "observed_at": 1})

    def test_tabular_input_has_value_missing_and_one_hot_blocks(self):
        observation = from_record({
            "slug": _slug("xrp"),
            "observed_at": 1,
            "features": {"a": 1.0, "b": None, "c": math.nan},
            "settlement": {"settlement": 0},
        })
        names = ("a", "b", "c")
        row = tabular_input(observation, names)
        self.assertEqual(len(row), input_width(len(names)))
        self.assertEqual(row[:3], (1.0, 0.0, 0.0))
        self.assertEqual(row[3:6], (0.0, 1.0, 1.0))
        offset = 6 + len(ASSETS)
        self.assertEqual(row[6:offset],
                         tuple(1.0 if asset == "xrp" else 0.0 for asset in ASSETS))
        self.assertEqual(row[offset:],
                         tuple(1.0 if h == "15m" else 0.0 for h in HORIZONS))
        self.assertEqual(observation.label, 0.0)

    def test_every_genome_supports_every_asset(self):
        genome = Genome("g", "gru", 64, 2, "GELU")
        for asset in ASSETS:
            observation = from_record({"slug": _slug(asset), "observed_at": 1})
            self.assertTrue(supports(genome, observation))


if __name__ == "__main__":
    unittest.main()
