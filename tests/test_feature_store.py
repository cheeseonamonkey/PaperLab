"""Shared registry, causal derivation and derived-store tests."""
import gzip
import json
import tempfile
import unittest
from pathlib import Path

import families
import feature_store
import feeds
import train_research
from sim.archive import ArchiveSnapshot
from sim.snapshot import Record
from test_families import btc_terms
from test_sim_archive import _hour


class SharedFeatureTests(unittest.TestCase):
    def test_registry_covers_model_vector_with_explicit_sources(self):
        names = feature_store.VECTOR_NAMES
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(set(names) <= set(feature_store.REGISTRY))
        self.assertEqual(feature_store.VECTOR_VERSION, "v2")
        self.assertEqual(feature_store.DERIVED_VERSION, "v3")
        self.assertEqual(feature_store.REGISTRY["btc_vol15"][0], "secondary.coinbase_1m")
        self.assertEqual(feature_store.REGISTRY["brti_vol15"][0], "primary.reference")
        self.assertEqual(train_research.FEATURE_NAMES, feature_store.VECTOR_NAMES)

    def test_momentum_and_vector_are_shared(self):
        now = 1_800_000_000
        rows = [[now - 1200 + i * 60, 0, 0, 0, 100 + i, 1] for i in range(20)]
        self.assertEqual(feature_store.momentum(rows, now), feeds._momentum(rows, now))
        values = {"BTC": .001, "BTC_R5": .002, "TIME_LEFT": .5, "STRIKE_DISTANCE": .0004}
        self.assertEqual(train_research.features(.6, "15m", values),
                         feature_store.vector(.6, "15m", values))

    def test_derive_is_causal_and_missing_stays_missing(self):
        start = int(families.parse_iso("2026-11-28T20:00:00Z").timestamp())
        at = start + 120
        slug = families.slug_for_window("btc", "15m", start)
        terms = btc_terms("15m", "2026-11-28T20:00:00Z")
        record = Record(
            series="btc", horizon="15m", slug=slug, observed_at=at, available_at=at,
            primary={"terms": terms, "display": [{"timestamp": at, "up": .55, "down": .45}],
                     "display_up": .55,
                     "quotes": {"Up": {"bid": .47, "ask": .49,
                                       "bid_depth": 100.0, "ask_depth": 200.0}},
                     "settlement": 1},
            secondary={"coinbase_1m": {"BTC": [
                [start - 900 + i * 60, 0, 0, 0, 60000 + i, 1] for i in range(17)]},
                "sp500": {"r1": .001, "available_at": start + 60}})
        references = {"btc": [{"timestamp": start - 840 + i * 60,
                               "close": 59000 + i, "tickCount": 1} for i in range(16)]
                      + [{"timestamp": start + 60, "close": 99999, "tickCount": 0}]}
        features, available = feature_store.derive(record, references=references)
        self.assertAlmostEqual(features["market_probability"], .55)
        self.assertAlmostEqual(features["brti_close"], 59015)
        self.assertNotIn("eth_r1", features)
        self.assertEqual(features["eth_missing"], 1.0)
        self.assertEqual(features["sp500_missing"], 0.0)
        self.assertNotIn("label", features)
        self.assertNotIn("terms", features)
        for name, stamp in available.items():
            self.assertLessEqual(stamp, at)

    def test_build_writes_versioned_derived_store_from_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            start = int(families.parse_iso("2026-11-28T20:00:00Z").timestamp())
            hour_dir = root / "data" / "backfill" / "hours" / "2026-11-28"
            hour_dir.mkdir(parents=True)
            terms = btc_terms("15m", "2026-11-28T20:00:00Z")
            with gzip.open(hour_dir / "20.json.gz", "wt", encoding="utf-8") as stream:
                json.dump(_hour(start, terms), stream)
            snapshot = ArchiveSnapshot(root=root / "data", cutoff=start + 1200,
                                       created_at="2026-11-28T21:00:00Z")

            manifest = feature_store.build(snapshot, out_root=root / "derived")
            self.assertEqual(manifest["rows"], 2)
            self.assertEqual(manifest["transform_version"], "v3")
            self.assertEqual(manifest["snapshot_id"], snapshot.manifest.snapshot_id)
            rows = list(feature_store.load(manifest["snapshot_id"], root=root / "derived"))
            self.assertEqual(len(rows), 2)
            for row in rows:
                for key in ("terms", "display", "coinbase_1m", "quotes"):
                    self.assertNotIn(key, row)
                self.assertIn("features", row)
                self.assertIn("feature_available_at", row)
                self.assertIn(row["label"], (0, 1))
            path = root / "derived" / "v3" / manifest["file"]
            first = path.read_bytes()
            feature_store.build(snapshot, out_root=root / "derived")
            self.assertEqual(first, path.read_bytes())

    def test_research_reads_derived_store_without_recomputing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            start = int(families.parse_iso("2026-11-28T20:00:00Z").timestamp())
            hour_dir = root / "data" / "backfill" / "hours" / "2026-11-28"
            hour_dir.mkdir(parents=True)
            with gzip.open(hour_dir / "20.json.gz", "wt", encoding="utf-8") as stream:
                json.dump(_hour(start, btc_terms("15m", "2026-11-28T20:00:00Z")), stream)
            snapshot = ArchiveSnapshot(root=root / "data", cutoff=start + 1200)
            manifest = feature_store.build(snapshot, out_root=root / "derived")
            rows = train_research.examples_from_derived(manifest["snapshot_id"], root=root / "derived")
            self.assertEqual(len(rows), 2)
            self.assertTrue(all(row[4] == "derived" for row in rows))
            self.assertEqual(len(rows[0][2]), len(feature_store.VECTOR_NAMES))
            self.assertTrue(all(row[3] in (0, 1) for row in rows))
            groups = train_research.grouped_scores(
                rows, train_research.fit(rows, epochs=0, kind="market_only"))
            self.assertIn("15m:derived", groups)


if __name__ == "__main__":
    unittest.main()
