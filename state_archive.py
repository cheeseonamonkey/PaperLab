"""Compact settled-market summaries for markets pruned from live state.

Only `parallel.merge` prunes, after shard validation and before saving state.
Replay never mutates account history; pruned markets keep their official 0/1
labels here so training, research and reports still count and learn from them.
"""
from __future__ import annotations

import gzip
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import families

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "data" / "state_archive"
GRACE = 48 * 3600
SCHEMA = 1


def _read(path):
    if not path.exists():
        return {}
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return {row["slug"]: row for row in (json.loads(line) for line in stream)}


def outcomes():
    """Official Up/Down labels from archived markets, keyed by slug."""
    result = {}
    for path in sorted(ARCHIVE.glob("*.jsonl.gz")):
        for slug, row in _read(path).items():
            if row.get("outcome") in ("Up", "Down"):
                result[slug] = row["outcome"]
    return result



def settled_slugs(state):
    """All officially settled slugs, whether still live or archived."""
    live = {slug for slug, market in state.get("markets", {}).items()
            if market.get("outcome") in ("Up", "Down")}
    return set(outcomes()) | live


def count_settled(state):
    return len(settled_slugs(state))


def count_tracked(state):
    return len(set(state.get("markets", {})) | set(outcomes()))


def prune(state, now=None, grace=GRACE):
    """Archive and remove fully settled markets older than `grace` seconds.

    Only merge calls this, after shard validation. `now` is the batch
    manifest's replay clock; without it, nothing is pruned. Idempotent:
    re-archiving a slug replaces its summary. Markets without a recorded
    settlement time are never removed, so old state files load unchanged.
    """
    if now is None:
        return 0  # Never prune against wall time from a test/replay fixture.
    stale = [(slug, market) for slug, market in state["markets"].items()
             if market.get("outcome") in ("Up", "Down")
             and isinstance(market.get("resolved_at"), (int, float))
             and now - market["resolved_at"] >= grace]
    if not stale:
        return 0
    groups = {}
    for slug, market in stale:
        try:
            asset, horizon, start = families.parse_slug(slug)
        except families.UnknownSeries:
            asset, horizon, start = None, None, None
        summary = {"schema": SCHEMA, "slug": slug, "asset": asset,
                   "horizon": horizon, "start": start, "ends": market["ends"],
                   "outcome": market["outcome"], "resolved_at": market["resolved_at"]}
        month = datetime.fromtimestamp(market["resolved_at"], timezone.utc).strftime("%Y-%m")
        groups.setdefault(month, {})[slug] = summary
    for month, records in groups.items():
        path = ARCHIVE / (month + ".jsonl.gz")
        merged = _read(path)
        merged.update(records)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with gzip.open(tmp, "wt", encoding="utf-8") as stream:
            for slug in sorted(merged):
                stream.write(json.dumps(merged[slug], sort_keys=True) + "\n")
        os.replace(tmp, path)
    for slug, _ in stale:
        del state["markets"][slug]
    return len(stale)

