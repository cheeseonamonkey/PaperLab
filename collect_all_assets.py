"""All-primary-assets backfill: newest first, resumable, merge-preserving.

Collects every registered Polymarket US series hour (families.SERIES,
FIRST_VERIFIED floors) into data/backfill/hours. Collected markets are
never replaced by not_found on re-collection; hours with >=80 collected
markets are skipped. --hours bounds a run to the N newest due hours
(0 = all due hours). Used by the manual-dispatch collect-all-assets
GitHub workflow in bounded chunks; runnable locally the same way.
"""
import argparse
import collections
import concurrent.futures
import gzip
import json
import os
import time

import backfill
import families


def load_hour(path):
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def collected_count(hour):
    return sum(1 for m in hour.get("markets", []) if m.get("status") == "collected")


def already_all_assets(path):
    hour = load_hour(path)
    return hour is not None and collected_count(hour) >= 80


def collect(start):
    path = backfill.hour_path(start)
    existing = load_hour(path)
    if existing is not None and collected_count(existing) >= 80:
        return start, "skip", 0
    t0 = time.time()
    backfill.collect_hour(start, start + backfill.HOUR, require_settlement=True)
    new = load_hour(path)
    if existing is not None and new is not None:
        merged = {m.get("slug"): m for m in existing.get("markets", [])}
        for m in new.get("markets", []):
            prev = merged.get(m.get("slug"))
            if prev is not None and prev.get("status") == "collected" and m.get("status") != "collected":
                continue
            merged[m.get("slug")] = m
        exogenous = dict(existing.get("exogenous_coinbase_1m", {}))
        for k, v in new.get("exogenous_coinbase_1m", {}).items():
            if len(v) >= len(exogenous.get(k, [])):
                exogenous[k] = v
        item = {"venue": new.get("venue", "polymarket_us"), "start": start,
                "end": start + backfill.HOUR,
                "kind": new.get("kind", "historical_display_not_order_book"),
                "markets": list(merged.values()), "exogenous_coinbase_1m": exogenous}
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as raw:
            with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
                out.write((json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode())
        os.replace(tmp, path)
        new = item
    missing = sum(1 for m in new.get("markets", []) if m.get("status") != "collected")
    return start, f"total={len(new.get('markets', []))} missing={missing} {time.time()-t0:.0f}s", len(new.get("markets", []))


def main():
    parser = argparse.ArgumentParser(description="Collect all registered primary-asset hours, newest first.")
    parser.add_argument("--hours", type=int, default=0,
                        help="bound to N newest due hours; 0 = all due hours to the registry floor")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.hours < 0 or args.workers < 1:
        parser.error("--hours must be >= 0 and --workers >= 1")
    floor = min(families.first_verified(a, h) for a, s in families.SERIES.items() for h in s.horizons)
    _, ceil = backfill.latest_closed_hour()
    ceil -= backfill.HOUR
    starts = list(range(ceil - backfill.HOUR, floor - 1, -backfill.HOUR))
    due = [s for s in starts if not already_all_assets(backfill.hour_path(s))]
    if args.hours:
        due = due[:args.hours]
    print(f"due_hours={len(due)} of {len(starts)} floor={floor} ceil={ceil} workers={args.workers}", flush=True)
    done = collections.Counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for start, msg, total in pool.map(collect, due):
            done[msg.split("=")[0]] += 1
            print(start, msg, flush=True)
    print("DONE", dict(done), flush=True)


if __name__ == "__main__":
    main()
