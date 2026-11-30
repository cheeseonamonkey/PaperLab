"""Merge-time market pruning and archived-label tests."""
import gzip
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import families
import state_archive
import train_research


def _slug(asset, horizon, start):
    return families.slug_for_window(asset, horizon, start)


class StateArchiveTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        override = patch.object(state_archive, "ARCHIVE", self.root / "archive")
        override.start()
        self.addCleanup(override.stop)

    def test_prune_archives_old_settled_only_and_is_idempotent(self):
        now = 1_800_000_000
        old = _slug("btc", "15m", now - 10 * 86400)
        recent = _slug("eth", "1h", now - 3600)
        unresolved = _slug("sol", "1h", now - 10 * 86400)
        legacy = "cpc-btc-updown-15m-2026-11-14-1000z"
        state = {"markets": {
            old: {"ends": now - 10 * 86400 + 900, "outcome": "Up",
                  "resolved_at": now - 10 * 86400 + 900, "forecasts": []},
            recent: {"ends": now, "outcome": "Down", "resolved_at": now - 100, "forecasts": []},
            unresolved: {"ends": now - 10 * 86400 + 900, "outcome": None, "checked_at": 0},
            legacy: {"ends": now, "outcome": "Up", "forecasts": []},
        }}
        self.assertEqual(state_archive.prune(state, now=now), 1)
        self.assertNotIn(old, state["markets"])
        self.assertEqual(set(state["markets"]), {recent, unresolved, legacy})
        self.assertEqual(state_archive.outcomes(), {old: "Up"})
        self.assertEqual(state_archive.count_settled(state), 3)
        self.assertEqual(state_archive.count_tracked(state), 4)
        path = next((self.root / "archive").glob("*.jsonl.gz"))
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            row = json.loads(stream.readline())
        self.assertEqual((row["schema"], row["asset"], row["horizon"], row["outcome"]),
                         (1, "btc", "15m", "Up"))
        self.assertEqual(state_archive.prune(state, now=now), 0)
        self.assertEqual(state_archive.outcomes(), {old: "Up"})

    def test_no_replay_clock_never_prunes(self):
        now = 1_800_000_000
        slug = _slug("btc", "15m", now - 10 * 86400)
        state = {"markets": {slug: {"ends": now, "outcome": "Up",
                                    "resolved_at": now - 10 * 86400}}}
        self.assertEqual(state_archive.prune(state), 0)
        self.assertIn(slug, state["markets"])
        self.assertFalse(list((self.root / "archive").glob("*.jsonl.gz")))

    def test_archived_labels_feed_training_examples(self):
        now = 1_800_000_000
        slug = _slug("btc", "15m", now)
        state = {"markets": {slug: {"ends": now + 900, "outcome": "Up",
                                    "resolved_at": now + 930}}}
        self.assertEqual(state_archive.prune(state, now=now + 2 * 86400 + 1000), 1)
        observations = self.root / "data" / "observations"
        observations.mkdir(parents=True)
        row = {"source": "historical_price_proxy", "slug": slug,
               "observed_at": now + 120, "display_up": .6, "features": {}}
        with gzip.open(observations / "one.jsonl.gz", "wt", encoding="utf-8") as stream:
            stream.write(json.dumps(row) + "\n")
        with patch.object(train_research, "ROOT", self.root):
            examples = train_research.examples()
        self.assertEqual(len(examples), 1)
        self.assertEqual(examples[0][3:], (1, "historical_price_proxy"))


if __name__ == "__main__":
    unittest.main()
