"""Causal sequence dataset builder for GPU backtraining.

Builds fixed-length minute-resolution sequences from the archived BTC
display history and Coinbase 1m candles, using the same feature semantics
as the frozen checkpoint layout (predictors.features_for_checkpoint /
archive train_sweep.build):

  x[t, 0:8]  reference features (ret1, ret5, ret15, ret60, vol15, vol60,
             candle range, tick rate)
  x[t, 9]    log-close delta vs market start (x1000)
  x[t, 12:17] display channels (up, down, up-delta, up+down-1, has-quote)
  x[t, 17]   has-reference flag
  x[t, 10, 11, 18] active-window time_left / elapsed / active flag
  x[t, 19]   horizon == 1h
  x[t, 20, 21] sin/cos phase of day
  x[t, 22]   reserved 0 (historical volume absent)
  x[t, 23]   gap flag = 1

Decision samples are at stride-spaced minutes inside the market window, requiring
the full reference lookback (steps-1 bars before the decision) to exist.
No labels are invented: only markets with an official settlement of 0/1
are emitted, and labels are read from the archived contract settlement.

Output: sharded .npz files plus a manifest.json with fold splits.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import json
import math
import os
from collections import Counter
from pathlib import Path

import numpy as np
import families

ROOT = Path(__file__).resolve().parent
HOURS = ROOT / "data" / "backfill" / "hours"
OUT = ROOT / "data" / "sequence"

FEATURES = 24
STEPS_DEFAULT = 60
MERGE_RADIUS = {60: 1, 120: 2}   # adjacent hour files to merge for lookback
LABEL_LAG = 30                   # conservative post-close wait (matches sim.archive)
EMBARGO_SECONDS = 2 * 3600       # gap between train end and validation start


def _read_hour(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)


def _candles_for(paths):
    """Merged minute candles per asset across the given hour files."""
    out = {}
    for path in paths:
        hour = _read_hour(path)
        for asset, rows in (hour.get("exogenous_coinbase_1m") or {}).items():
            out.setdefault(asset, []).extend(rows)
    return out


def _reference_features(candles, start, steps):
    """Reference feature rows for `steps` minute bars ending at `start`.

    A bar stamped t is usable at t+60. Earlier available bars supply
    return and volatility lookback; missing lookback produces zero.
    """
    by_time = {}
    for row in candles:
        if len(row) < 6:
            continue
        at = int(row[0])
        o, h, low, c, tick = (row[1], row[2], row[3], row[4], row[5])
        if not all(isinstance(v, (int, float)) and v > 0 for v in (o, h, low, c)):
            continue
        by_time[at + 60] = (o, h, low, c, tick)
    need = steps  # bars stamped start-(steps-1)*60 .. start
    times = sorted(t for t in by_time if start - (steps - 1) * 60 <= t <= start)
    if len(times) < need:
        return None
    # Require a contiguous minute grid over the full lookback.
    for a, b in zip(times, times[1:]):
        if b - a != 60:
            return None
    if times[0] != start - (steps - 1) * 60:
        return None
    rows = []
    for t in times:
        o, h, low, c, tick = by_time[t]
        log_c = math.log(c)
        def ret_at(lag):
            prior = by_time.get(t - lag * 60)
            return (log_c - math.log(prior[3])) * 1000 if prior else 0.0
        def stdev_at(lag):
            window = [by_time.get(t - k * 60) for k in range(lag + 1)]
            if any(bar is None for bar in window):
                return 0.0
            returns = [(math.log(window[k][3]) - math.log(window[k + 1][3])) * 1000
                       for k in range(lag)]
            mean = sum(returns) / lag
            return math.sqrt(sum((v - mean) ** 2 for v in returns) / (lag - 1))
        rows.append([
            ret_at(1), ret_at(5), ret_at(15), ret_at(60),
            stdev_at(15), stdev_at(60),
            math.log(h / low) * 1000,
            float(tick) / 60.0 if isinstance(tick, (int, float)) and math.isfinite(tick) else 0.0,
            log_c,
        ])
    return rows

def _asset_context(candles_by_asset, t):
    """Causal ETH/SOL/XRP context at decision t.

    Returns [r1, r5, r15, vol15] per asset (same units as reference
    features), read from the last row of a 16-bar causal window ending at
    t. Missing or insufficient candles yield zeros; nothing is invented.
    """
    out = []
    for asset in ("ETH", "SOL", "XRP"):
        rows = _reference_features(candles_by_asset.get(asset) or [], t, 16)
        if rows is None:
            out.extend([0.0, 0.0, 0.0, 0.0])
        else:
            last = rows[-1]
            out.extend([last[0], last[1], last[2], last[4]])
    return out


def _display_map(market):
    out = {}
    for point in ((market.get("display_history") or {}).get("history") or []):
        try:
            at = int(point["timestamp"]) + 60
            up = float(point.get("longPrice"))
        except (KeyError, TypeError, ValueError):
            continue
        if 0 < up < 1:
            out[at] = up
    return out


def _window_features(ref_rows, reference, steps):
    """Assemble reference channels using the market-start close as anchor."""
    seq = np.zeros((steps, FEATURES), dtype=np.float32)
    for j, row in enumerate(ref_rows):
        seq[j, :8] = row[:8]
        seq[j, 9] = (row[8] - reference) * 1000
        seq[j, 17] = 1.0
    return seq


def build(out_dir=None, steps=STEPS_DEFAULT, stride_15m=2, stride_1h=3,
          max_hours=None):
    out_dir = Path(out_dir) if out_dir else OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(HOURS.glob("*/*.json.gz"))
    if max_hours:
        files = files[:max_hours]
    radius = MERGE_RADIUS.get(steps)
    if radius is None:
        raise ValueError("unsupported step count: %r" % steps)

    samples = []   # (x, context, y, h, display, slug, t, date)
    stats = Counter()
    for index, path in enumerate(files):
        hour = _read_hour(path)
        hour_start = int(hour["start"])
        window = files[max(0, index - radius): index + radius + 1]
        candles = _candles_for(window)
        btc = candles.get("BTC") or []
        for market in hour.get("markets", []):
            settlement = (market.get("settlement") or {}).get("settlement")
            if settlement not in (0, 1):
                stats["unsettled"] += 1
                continue
            terms = ((market.get("metadata") or {}).get("market") or {}).get("assetPriceTerms") or {}
            if market.get("start") is None or market.get("ends") is None:
                try:
                    start, end = families.terms_window(terms)
                except (KeyError, TypeError, ValueError):
                    stats["no_window"] += 1
                    continue
            else:
                start, end = int(market["start"]), int(market["ends"])
            horizon = market.get("horizon")
            if horizon not in ("15m", "1h"):
                stats["bad_horizon"] += 1
                continue
            displays = _display_map(market)
            if not displays:
                stats["no_display"] += 1
                continue
            initial = _reference_features(btc, start, 1)
            if initial is None:
                stats["insufficient_reference"] += 1
                continue
            reference = initial[0][8]
            stride = stride_15m if horizon == "15m" else stride_1h
            h_flag = 1.0 if horizon == "1h" else 0.0
            emitted = 0
            for offset in range(0, end - start, 60 * stride):
                t = start + offset
                up = displays.get(t)
                if up is None:
                    continue
                ref_rows = _reference_features(btc, t, steps)
                if ref_rows is None:
                    stats["insufficient_reference"] += 1
                    continue
                x = _window_features(ref_rows, reference, steps)
                previous = None
                first_time = t - (steps - 1) * 60
                # Previous quote is market-relative, even after it leaves the window.
                for quoted_at in sorted(displays):
                    if quoted_at > t:
                        break
                    if quoted_at < start:
                        continue
                    quoted_up = displays[quoted_at]
                    row_index = (quoted_at - first_time) // 60
                    if 0 <= row_index < steps and (quoted_at - first_time) % 60 == 0:
                        row = x[row_index]
                        row[12] = quoted_up
                        row[13] = 1.0 - quoted_up
                        row[14] = 0.0 if previous is None else quoted_up - previous
                        row[16] = 1.0
                    previous = quoted_up
                for j, row in enumerate(x):
                    row_time = first_time + j * 60
                    if start <= row_time < end:
                        row[10] = (end - row_time) / (end - start)
                        row[11] = (row_time - start) / (end - start)
                        row[18] = 1.0
                        row[19] = h_flag
                    phase = 2 * math.pi * (row_time % 86400) / 86400
                    row[20] = math.sin(phase)
                    row[21] = math.cos(phase)
                    row[23] = 1.0
                active_row = x[-1]
                context = np.array([
                    1.0 - h_flag, h_flag,
                    active_row[10], active_row[11], active_row[9],
                    active_row[12], active_row[13], active_row[4], active_row[5],
                    active_row[20], active_row[21], active_row[16],
                ] + _asset_context(candles, t), dtype=np.float32)
                date = dt.datetime.fromtimestamp(start, dt.timezone.utc).date().isoformat()
                samples.append((x.astype(np.float16), context, float(settlement),
                                1.0 if horizon == "1h" else 0.0, up,
                                market["slug"], t, date))
                emitted += 1
            stats["samples"] += emitted
            stats["markets"] += 1
        if index % 200 == 0:
            print("hour %d/%d markets=%d samples=%d" %
                  (index, len(files), stats["markets"], stats["samples"]), flush=True)

    # Shard and write.
    shard_size = 8192
    shard_paths = []
    for shard_index in range(0, len(samples), shard_size):
        chunk = samples[shard_index: shard_index + shard_size]
        xs = np.stack([c[0] for c in chunk])
        cs = np.stack([c[1] for c in chunk])
        ys = np.array([c[2] for c in chunk], dtype=np.float32)
        hs = np.array([c[3] for c in chunk], dtype=np.float32)
        ds = np.array([c[4] for c in chunk], dtype=np.float32)
        slugs = np.array([c[5] for c in chunk], dtype=object)
        ts = np.array([c[6] for c in chunk], dtype=np.int64)
        dates = np.array([c[7] for c in chunk], dtype=object)
        path = out_dir / ("shard_%05d.npz" % (shard_index // shard_size))
        np.savez_compressed(path, x=xs, context=cs, y=ys, h=hs, display=ds,
                            slugs=slugs, times=ts, dates=dates)
        shard_paths.append(path.name)

    # Forward-chaining folds over usable dates (>= 200 samples per day).
    per_day = Counter(c[7] for c in samples)
    days = sorted(d for d, n in per_day.items() if n >= 200)
    folds = []
    usable = len(days)
    for stop_a, stop_b in ((usable - 12, usable - 7), (usable - 7, usable - 2)):
        if stop_a <= 0 or stop_b <= stop_a:
            continue
        train_days = days[:stop_a]
        val_days = days[stop_a:stop_b]
        vstart = int(dt.datetime.fromisoformat(val_days[0]).replace(tzinfo=dt.timezone.utc).timestamp())
        horizon = 900
        train_idx, val_idx = [], []
        for i, sample in enumerate(samples):
            end_offset = 900 if sample[3] == 0.0 else 3600
            if sample[7] in train_days and sample[6] + end_offset < vstart - EMBARGO_SECONDS:
                train_idx.append(i)
            elif sample[7] in val_days:
                val_idx.append(i)
        if len(train_idx) >= 500 and len(val_idx) >= 200:
            folds.append({"train_days": train_days, "validation_days": val_days,
                          "train_rows": len(train_idx), "validation_rows": len(val_idx),
                          "train_indices": train_idx, "validation_indices": val_idx})

    manifest = {
        "steps": steps,
        "features": FEATURES,
        "context_dim": 24,
        "samples": len(samples),
        "markets": stats["markets"],
        "stats": dict(stats),
        "days": len(days),
        "stride": {"15m": stride_15m, "1h": stride_1h},
        "shards": shard_paths,
        "folds": [{k: v for k, v in f.items() if not k.endswith("indices")} for f in folds],
        "fold_indices": [{k: v for k, v in f.items() if k.endswith("indices")} for f in folds],
        "embargo_seconds": EMBARGO_SECONDS,
        "label_lag_seconds": LABEL_LAG,
        "warning": "Historical display prices, NOT executable fills. Labels are official settlements.",
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: manifest[k] for k in ("samples", "markets", "days", "stats", "folds")},
                     indent=2, sort_keys=True))
    return manifest


def main():
    parser = argparse.ArgumentParser(description="Build GPU backtraining sequence dataset.")
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--steps", type=int, default=STEPS_DEFAULT)
    parser.add_argument("--stride-15m", type=int, default=2)
    parser.add_argument("--stride-1h", type=int, default=3)
    parser.add_argument("--max-hours", type=int)
    args = parser.parse_args()
    build(out_dir=args.out, steps=args.steps, stride_15m=args.stride_15m,
          stride_1h=args.stride_1h, max_hours=args.max_hours)


if __name__ == "__main__":
    main()
