"""Concrete frozen Snapshot adapter over the backfill archive."""
import gzip
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import families
from sim.archive import ArchiveSnapshot
from sim.snapshot import Snapshot
from test_families import btc_terms


def _hour(start, terms, settlement=1):
    return {
        "venue": "polymarket_us", "start": start, "end": start + 3600,
        "kind": "historical_display_not_order_book",
        "markets": [{
            "slug": families.slug_for_window("btc", "15m", start),
            "horizon": "15m", "asset": "btc", "start": start, "ends": start + 900,
            "status": "collected",
            "metadata": {"market": {"assetPriceTerms": terms}},
            "display_history": {"history": [
                {"timestamp": start + 120, "longPrice": .55},
                {"timestamp": start + 180, "longPrice": .56}]},
            "settlement": {"settlement": settlement},
        }],
        "exogenous_coinbase_1m": {"BTC": [
            [start - 1800 + i * 60, 0, 0, 0, 60000 + i, 1] for i in range(30)]},
    }


class ArchiveSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.start = int(families.parse_iso("2026-11-28T20:00:00Z").timestamp())
        hour_dir = self.root / "data" / "backfill" / "hours" / "2026-11-28"
        hour_dir.mkdir(parents=True)
        self.path = hour_dir / "20.json.gz"
        self.terms = btc_terms("15m", "2026-11-28T20:00:00Z")
        self._write(_hour(self.start, self.terms))

    def _write(self, hour):
        with gzip.open(self.path, "wt", encoding="utf-8") as stream:
            json.dump(hour, stream)

    def test_manifest_is_content_addressed_and_coverage_counts_windows(self):
        snapshot = ArchiveSnapshot(root=self.root / "data", cutoff=self.start + 1200)
        self.assertIsInstance(snapshot, Snapshot)
        digest = hashlib.sha256(self.path.read_bytes()).hexdigest()
        self.assertEqual(snapshot.manifest.source_files,
                         (("backfill/hours/2026-11-28/20.json.gz", digest),))
        self.assertEqual(snapshot.manifest.scope["assets"], ["btc", "eth", "gold", "natgas", "silver", "sol", "wti", "xrp"])
        self.assertEqual(snapshot.manifest.scope["horizons"], ["5m", "15m", "1h"])
        self.assertEqual(snapshot.manifest.coverage["btc:15m"],
                         {"expected": 4, "observed": 1, "gaps": 3, "unusable_terms": 0})
        self.assertEqual(snapshot.manifest.transform_version, "v3")
        self.assertEqual(snapshot.manifest.cutoff, self.start + 1200)
        snapshot.verify()

    def test_records_are_causal_ordered_and_label_cutoff_is_respected(self):
        snapshot = ArchiveSnapshot(root=self.root / "data", cutoff=self.start + 1200)
        records = list(snapshot.iter_records())
        self.assertEqual([record.observed_at - self.start for record in records], [120, 180])
        self.assertEqual([(r.available_at, r.series, r.horizon, r.slug)
                          for r in records], sorted((r.available_at, r.series, r.horizon, r.slug)
                                                    for r in records))
        for record in records:
            self.assertLessEqual(record.available_at, snapshot.manifest.cutoff)
            self.assertEqual(record.primary["settlement"], 1)
            self.assertNotIn("settlement", record.secondary)
            for candle in record.secondary["coinbase_1m"]["BTC"]:
                self.assertLessEqual(int(candle[0]) + 63, record.observed_at)

        late = ArchiveSnapshot(root=self.root / "data", cutoff=self.start + 900)
        self.assertTrue(all(r.primary["settlement"] is None for r in late.iter_records()))

    def test_legacy_window_and_unconfirmed_strike(self):
        hour = _hour(self.start, self.terms)
        for contract in hour["markets"]:
            contract.pop("start", None)
            contract.pop("ends", None)
        self._write(hour)
        snapshot = ArchiveSnapshot(root=self.root / "data", cutoff=self.start + 1200)
        self.assertEqual(len(list(snapshot.iter_records())), 2)

        terms = dict(self.terms)
        terms["priceToBeat"] = None
        self._write(_hour(self.start, terms))
        snapshot = ArchiveSnapshot(root=self.root / "data", cutoff=self.start + 1200)
        self.assertEqual(list(snapshot.iter_records()), [])
        self.assertEqual(snapshot.manifest.coverage["btc:15m"]["unusable_terms"], 1)

    def test_hash_mismatch_rejects_partial_snapshot(self):
        snapshot = ArchiveSnapshot(root=self.root / "data", cutoff=self.start + 1200)
        self._write(_hour(self.start, self.terms, settlement=0))
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            list(snapshot.iter_records())
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            snapshot.verify()


if __name__ == "__main__":
    unittest.main()
