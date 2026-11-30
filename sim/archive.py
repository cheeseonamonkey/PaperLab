"""Concrete frozen Snapshot over the checked-in BTC backfill archive.

Read-only adapter: source hour files are never rewritten. `iter_records`
rechecks file hashes before serving anything, so a half-loaded snapshot fails
rather than yielding partial data. Official settlement labels are included
only once conservatively available (`ends + 30s`) and within the cutoff;
third-party candles are limited to inputs known before each decision and
never carry labels.
"""
from __future__ import annotations

import gzip
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import backfill
import families
from sim.snapshot import Manifest, Record, Snapshot

TRANSFORM_VERSION = "v2"  # train_research.features() layout; bump with that contract.
LABEL_LAG = 30            # Same conservative post-close wait as paper.reconcile.
INPUT_LAG = 63            # Same +63s close-to-availability lag as backfill/feeds.


def _sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_hour(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)


class ArchiveSnapshot(Snapshot):
    """Immutable view of data/backfill hours, identified by file hashes."""

    def __init__(self, root=None, cutoff=None, created_at=None,
                 assets=("btc",), horizons=("15m", "1h")):
        self.root = Path(root or Path(__file__).resolve().parent.parent / "data")
        self.assets, self.horizons = tuple(assets), tuple(horizons)
        self._paths = sorted((self.root / "backfill" / "hours").glob("*/*.json.gz"))
        if not self._paths:
            raise ValueError("Archive snapshot has no source hour files")
        start = _read_hour(self._paths[0])["start"]
        end = _read_hour(self._paths[-1])["end"]
        self._cutoff = int(end if cutoff is None else cutoff)
        self._source_files = tuple(
            (str(path.relative_to(self.root)), _sha256(path)) for path in self._paths)
        scope = {"assets": list(self.assets), "horizons": list(self.horizons),
                 "start": int(start), "end": int(end)}
        identity = json.dumps({"source_files": self._source_files, "scope": scope,
                               "cutoff": self._cutoff,
                               "transform_version": TRANSFORM_VERSION},
                              sort_keys=True).encode()
        self._manifest = Manifest(
            snapshot_id=hashlib.sha256(identity).hexdigest(),
            created_at=created_at or datetime.now(timezone.utc).isoformat(),
            source_files=self._source_files, scope=scope,
            coverage=self._coverage(scope), transform_version=TRANSFORM_VERSION,
            cutoff=self._cutoff)

    @property
    def manifest(self):
        return self._manifest

    def verify(self):
        try:
            current = tuple((path, _sha256(self.root / path))
                            for path, _ in self._manifest.source_files)
        except OSError as error:
            raise ValueError("Snapshot source unavailable: %s" % error) from None
        if current != self._manifest.source_files:
            raise ValueError("Snapshot source hash mismatch")

    def iter_records(self):
        self.verify()
        # Hour files are chronological and all rows in an hour precede the
        # next hour's start, so sorting each hour preserves global order.
        for path in self._paths:
            hour = _read_hour(path)
            rows = {}
            for row in backfill.observations(hour, {}):
                rows.setdefault(row["slug"], []).append(row)
            records = []
            for contract in hour["markets"]:
                if contract.get("status") != "collected":
                    continue
                slug = contract["slug"]
                asset, horizon, _ = families.parse_slug(slug)
                if asset not in self.assets or horizon not in self.horizons:
                    continue
                terms = ((contract.get("metadata") or {}).get("market") or {}).get("assetPriceTerms")
                families.validate_market_terms(terms, asset, horizon, slug=slug)
                raw = (contract.get("settlement") or {}).get("settlement")
                settlement = raw if raw in (0, 1) and contract["ends"] + LABEL_LAG <= self._cutoff else None
                candles = hour.get("exogenous_coinbase_1m", {})
                for row in rows.get(slug, []):
                    at = int(row["observed_at"])
                    available = max([at] + [int(v) for v in row.get("feature_available_at", {}).values()])
                    if available > self._cutoff:
                        continue
                    secondary = {"coinbase_1m": {
                        name: [c for c in series if int(c[0]) + INPUT_LAG <= at]
                        for name, series in candles.items()}}
                    primary = {"terms": terms, "display": row["display_history"],
                               "display_up": row["display_up"], "settlement": settlement}
                    records.append(Record(series=asset, horizon=horizon, slug=slug,
                                          observed_at=at, available_at=available,
                                          primary=primary, secondary=secondary))
            records.sort(key=lambda r: (r.available_at, r.series, r.horizon, r.slug))
            yield from records

    def _coverage(self, scope):
        seen = {}
        for path in self._paths:
            for contract in _read_hour(path)["markets"]:
                if contract.get("status") != "collected":
                    continue
                asset, horizon, _ = families.parse_slug(contract["slug"])
                if asset in self.assets and horizon in self.horizons:
                    seen.setdefault(asset + ":" + horizon, set()).add(contract["slug"])
        coverage = {}
        for key, slugs in seen.items():
            horizon = key.split(":")[1]
            expected = sum(1 for _ in range(scope["start"], scope["end"],
                                            families.HORIZON_SECONDS[horizon]))
            coverage[key] = {"expected": expected, "observed": len(slugs),
                             "gaps": max(0, expected - len(slugs))}
        return coverage
