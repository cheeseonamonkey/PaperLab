"""Canonical derived-feature registry and versioned derived-feature store.

Raw Polymarket US responses stay in `data/backfill`; named third-party inputs
remain secondary. This module owns the shared derivation rules and writes only
derived values to `data/derived/<version>/`, keyed by the source snapshot id.
Live and historical paths call the same `momentum()` and `vector()` builders,
so models never re-implement or re-derive features independently.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import statistics
from pathlib import Path

import families

VECTOR_VERSION = "v2"     # Frozen model vector; checkpoints depend on this.
DERIVED_VERSION = "v3"    # Shared derived-feature set; bump on registry changes.
ROOT = Path(__file__).resolve().parent
DERIVED = ROOT / "data" / "derived"
ASSETS = tuple(a for a in sorted(families.SERIES)
               if families.SERIES[a].api_asset_id.startswith("crypto:"))
INPUT_LAG = 63  # close timestamp + 63s, shared by feeds.py and backfill.py.

# v3 semantics: BTC_VOL15 is Coinbase-derived (matching live); BRTI volatility
# is a separate brti_vol15 feature. The frozen v2 vector/builders stay intact.
REGISTRY = {
    "market_probability": ("primary.display", "Up display price in (0, 1)"),
    "market_logit": ("primary.display", "logit(Up display price)"),
    "one_hour": ("registry.slug", "float(horizon == '1h')"),
    "price_to_beat": ("primary.assetPriceTerms", "strike; never backdated"),
    "time_left": ("primary.window", "(end - observed_at) / (end - start)"),
    "brti_close": ("primary.reference", "last close known 60s before decision"),
    "strike_distance": ("primary.reference + terms", "close / strike - 1"),
    "brti_vol15": ("primary.reference", "stdev of 15 one-minute log returns"),
    "sp500_r1": ("secondary.fred", "daily close return after next-day 05:00 UTC"),
    "yes_spread": ("primary.book", "Up ask - Up bid"),
    "yes_bid_depth": ("primary.book", "sum of Up bid sizes"),
    "yes_ask_depth": ("primary.book", "sum of Up ask sizes"),
    "yes_book_imbalance": ("primary.book", "(bid_depth - ask_depth) / total depth"),
}
for _asset in ASSETS:
    for _key in ("r1", "r5", "r15", "vol15", "volume15"):
        REGISTRY[_asset + "_" + _key] = (
            "secondary.coinbase_1m", "%s over closed 1-minute candles (+%ds)" % (_key, INPUT_LAG))
    REGISTRY[_asset + "_missing"] = ("derived.presence", "1 when the asset r1 feature is missing")
REGISTRY["sp500_missing"] = ("derived.presence", "1 when the SP500 feature is missing")

VECTOR_NAMES = ["market_logit", "one_hour", "btc_r1", "eth_r1", "sol_r1", "xrp_r1",
                "btc_missing", "eth_missing", "sol_missing", "xrp_missing",
                "btc_r5", "eth_r5", "sol_r5", "xrp_r5", "btc_r15", "btc_vol15",
                "time_left", "strike_distance", "sp500_r1", "sp500_missing"]


def value(x):
    if isinstance(x, dict):
        x = x.get("value")
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _clip(x, bound):
    return 0.0 if x is None else max(-bound, min(bound, x))


def momentum(rows, now):
    """Shared causal 1-minute momentum builder (moved from feeds._momentum)."""
    recent = {int(x[0]): x for x in rows if int(x[0]) + INPUT_LAG <= now}
    candles = [recent[k] for k in sorted(recent)]
    if len(candles) < 16:
        return None
    close = [float(x[4]) for x in candles]
    if not all(x > 0 and math.isfinite(x) for x in close):
        return None
    returns = [math.log(close[i] / close[i - 1]) for i in range(1, len(close))]
    mean = sum(returns[-15:]) / 15
    return {"r1": returns[-1], "r5": math.log(close[-1] / close[-6]),
            "r15": math.log(close[-1] / close[-16]),
            "vol15": math.sqrt(sum((r - mean) ** 2 for r in returns[-15:]) / 15),
            "volume15": sum(float(x[5]) for x in candles[-15:]),
            "available_at": candles[-1][0] + INPUT_LAG}


def known_value(context, available_at, name, observed_at, require_timestamp=False):
    result = value(context.get(name))
    if result is None:
        return None
    timestamp = available_at.get(name)
    if timestamp is None:
        return None if require_timestamp else result
    try:
        return result if int(timestamp) <= observed_at else None
    except (TypeError, ValueError):
        return None


def causal_values(context, available_at, at):
    """Canonical causal model inputs from a derived feature map."""
    values = {a: known_value(context, available_at, a + "_r1", at) for a in ASSETS}
    for a in ASSETS:
        values[a.upper() + "_R5"] = known_value(context, available_at, a + "_r5", at)
    values["BTC_R15"] = known_value(context, available_at, "btc_r15", at)
    values["BTC_VOL15"] = known_value(context, available_at, "btc_vol15", at)
    values["TIME_LEFT"] = known_value(context, available_at, "time_left", at)
    values["STRIKE_DISTANCE"] = known_value(context, available_at, "strike_distance", at)
    values["SP500"] = known_value(context, available_at, "sp500_r1", at, True)
    return values


def vector(probability, horizon, returns):
    """Shared v2 model vector; train_research delegates here."""
    p = min(.999, max(.001, probability))
    vals = [returns.get(a) for a in ASSETS]
    return [math.log(p / (1 - p)), float(horizon == "1h")] + [
        0.0 if v is None else max(-.1, min(.1, v)) for v in vals
    ] + [float(v is None) for v in vals] + [
        _clip(returns.get(a.upper() + "_R5"), .2) for a in ASSETS
    ] + [
        _clip(returns.get("BTC_R15"), .2),
        _clip(returns.get("BTC_VOL15"), .05),
        0.0 if returns.get("TIME_LEFT") is None else max(0.0, min(1.0, returns["TIME_LEFT"])),
        _clip(returns.get("STRIKE_DISTANCE"), .01),
        0.0 if returns.get("SP500") is None else max(-.1, min(.1, returns["SP500"])),
        float(returns.get("SP500") is None),
    ]


def derive(record, references=None, secondary=None):
    """Derive canonical features from one raw `sim.snapshot.Record`.

    Returns `(features, feature_available_at)`. Missing source data stays
    missing; never zero-filled. Every availability stamp is capped at the
    record's decision time.
    """
    asset, horizon, start = families.parse_slug(record.slug)
    end = start + families.HORIZON_SECONDS[horizon]
    at = int(record.observed_at)
    primary = record.primary or {}
    extra = secondary if secondary is not None else (record.secondary or {})
    features, available = {}, {}

    display_up = primary.get("display_up")
    if display_up is None:
        display = primary.get("display") or []
        if isinstance(display, dict):
            display = display.get("history") or []
        if display:
            last = display[-1]
            display_up = last.get("up") if isinstance(last, dict) else None
    display_up = value(display_up)
    if display_up is not None and 0 < display_up < 1:
        features["market_probability"] = display_up
        features["market_logit"] = math.log(display_up / (1 - display_up))
        available["market_probability"] = available["market_logit"] = at
    features["one_hour"] = float(horizon == "1h")

    terms = primary.get("terms") or {}
    strike = value(terms.get("priceToBeat"))
    if strike is not None and strike > 0:
        features["price_to_beat"] = strike  # availability unknown; never backdated
    features["time_left"] = max(0.0, min(1.0, (end - at) / (end - start)))

    candles = extra.get("coinbase_1m") or extra.get("exogenous_coinbase_1m") or {}
    for name in ASSETS:
        rows = candles.get(name.upper()) or candles.get(name) or []
        found = momentum(rows, at)
        if not found:
            continue
        stamp = min(int(found["available_at"]), at)
        for key in ("r1", "r5", "r15", "vol15", "volume15"):
            features[name + "_" + key] = found[key]
            available[name + "_" + key] = stamp

    ref = (references or {}).get(asset) or (references or {}).get(record.series) or []
    known = sorted((c for c in ref if value(c.get("close")) is not None),
                   key=lambda c: int(c["timestamp"]))
    known = [c for c in known if int(c["timestamp"]) + 60 <= at]
    known = [c for c in known if c.get("tickCount") not in (0, "0")]
    if known:
        close = value(known[-1]["close"])
        stamp = min(int(known[-1]["timestamp"]) + 60, at)
        features["brti_close"] = close
        available["brti_close"] = stamp
        if strike is not None and strike > 0:
            features["strike_distance"] = close / strike - 1
            available["strike_distance"] = stamp
        recent = known[-16:]
        continuous = len(recent) == 16 and all(
            int(b["timestamp"]) - int(a["timestamp"]) == 60 for a, b in zip(recent, recent[1:]))
        if continuous:
            returns = [math.log(value(b["close"]) / value(a["close"]))
                       for a, b in zip(recent, recent[1:])]
            features["brti_vol15"] = statistics.pstdev(returns)
            available["brti_vol15"] = stamp

    sp = extra.get("sp500") or extra.get("sp500_r1")
    if isinstance(sp, dict):
        value_sp, stamp = value(sp.get("r1")), sp.get("available_at")
    else:
        value_sp, stamp = value(sp), None
    if value_sp is not None and stamp is not None and int(stamp) <= at:
        features["sp500_r1"] = value_sp
        available["sp500_r1"] = min(int(stamp), at)
    for asset in ASSETS:
        name = asset + "_missing"
        features[name] = float(asset + "_r1" not in features)
        available[name] = at
    features["sp500_missing"] = float("sp500_r1" not in features)
    available["sp500_missing"] = at
    up = (primary.get("quotes") or {}).get("Up") or {}
    bid, ask = value(up.get("bid")), value(up.get("ask"))
    bid_depth, ask_depth = value(up.get("bid_depth")), value(up.get("ask_depth"))
    if bid is not None and ask is not None:
        features["yes_spread"] = ask - bid
        available["yes_spread"] = at
    if bid_depth is not None:
        features["yes_bid_depth"] = bid_depth
        available["yes_bid_depth"] = at
    if ask_depth is not None:
        features["yes_ask_depth"] = ask_depth
        available["yes_ask_depth"] = at
    if bid_depth is not None and ask_depth is not None and bid_depth + ask_depth > 0:
        features["yes_book_imbalance"] = (bid_depth - ask_depth) / (bid_depth + ask_depth)
        available["yes_book_imbalance"] = at
    return features, available


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(snapshot, out_root=None):
    """Write derived features for a frozen snapshot; never touch raw files."""
    version_dir = Path(out_root or DERIVED) / DERIVED_VERSION
    version_dir.mkdir(parents=True, exist_ok=True)
    snapshot_id = snapshot.manifest.snapshot_id
    path = version_dir / (snapshot_id + ".jsonl.gz")
    tmp = path.with_suffix(".tmp")
    rows = 0
    with tmp.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
            for record in snapshot.iter_records():
                features, available = derive(record)
                row = {"schema": 1, "snapshot_id": snapshot_id, "transform_version": DERIVED_VERSION,
                       "series": record.series, "horizon": record.horizon, "slug": record.slug,
                       "observed_at": record.observed_at, "available_at": record.available_at,
                       "features": features, "feature_available_at": available}
                label = (record.primary or {}).get("settlement")
                if label in (0, 1):
                    row["label"] = label
                out.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())
                rows += 1
    os.replace(tmp, path)
    manifest = {"schema": 1, "snapshot_id": snapshot_id, "source_snapshot": snapshot.manifest.__dict__,
                "transform_version": DERIVED_VERSION, "registry": REGISTRY, "rows": rows,
                "file": path.name, "sha256": sha256_file(path)}
    (version_dir / (snapshot_id + ".manifest.json")).write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return manifest


def load(snapshot_id, root=None):
    path = Path(root or DERIVED) / DERIVED_VERSION / (snapshot_id + ".jsonl.gz")
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def main():
    """Manual local build: `python feature_store.py build`."""
    parser = argparse.ArgumentParser(description="Build shared derived features from the frozen archive")
    parser.add_argument("command", choices=("build",))
    parser.add_argument("--root", default=str(ROOT / "data"))
    parser.add_argument("--out", default=str(DERIVED))
    args = parser.parse_args()
    from sim.archive import ArchiveSnapshot

    manifest = build(ArchiveSnapshot(root=args.root), out_root=args.out)
    print("Derived", manifest["rows"], "rows:", manifest["file"], flush=True)


if __name__ == "__main__":
    main()
