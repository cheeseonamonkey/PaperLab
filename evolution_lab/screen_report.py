"""Summarize a corrected sequence-screen ledger without promoting anything."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path


def _metric(row, key):
    return float(row[key]) - float(row["market_" + key])


def summarize(ledger_path: Path, min_margin: float = 0.003) -> dict:
    ledger = json.loads(Path(ledger_path).read_text())
    by_kind = defaultdict(list)
    for value in ledger.values():
        if "brier" in value and "fold" in value:
            by_kind[value["kind"]].append(value)

    rows = []
    passed_brier = []
    for kind, folds in by_kind.items():
        ordered = sorted(folds, key=lambda row: row["fold"])
        brier = [_metric(row, "brier") for row in ordered]
        log_loss = [_metric(row, "log_loss") for row in ordered]
        horizons = {}
        for horizon in ("15m", "1h"):
            horizons[horizon] = [
                float(row[horizon]["brier"]) - float(row[horizon]["market_brier"])
                for row in ordered if horizon in row
            ]
        summary = {
            "kind": kind,
            "folds": len(ordered),
            "brier_deltas": brier,
            "log_loss_deltas": log_loss,
            "mean_brier_delta": sum(brier) / len(brier),
            "mean_log_loss_delta": sum(log_loss) / len(log_loss),
            "horizon_brier_deltas": horizons,
            "beats_market_brier_both_folds": len(brier) == 2 and all(x < 0 for x in brier),
            "beats_market_log_loss_both_folds": len(log_loss) == 2 and all(x < 0 for x in log_loss),
            "beats_both_metrics_both_folds": (
                len(brier) == 2 and len(log_loss) == 2
                and all(x < 0 for x in brier) and all(x < 0 for x in log_loss)
            ),
            "clears_margin_both_folds": len(brier) == 2 and all(x <= -min_margin for x in brier),
            "beats_both_horizons_both_folds": (
                all(len(values) == 2 and all(x < 0 for x in values)
                    for values in horizons.values())
            ),
        }
        rows.append(summary)
        if summary["beats_market_brier_both_folds"]:
            passed_brier.append(kind)

    ranked = sorted(
        (row for row in rows if row["beats_market_brier_both_folds"]),
        key=lambda row: row["mean_brier_delta"],
    )
    return {
        "entries": len(ledger),
        "kinds": len(rows),
        "counts": {
            "beats_market_brier_both_folds": len(passed_brier),
            "beats_market_log_loss_both_folds": sum(
                row["beats_market_log_loss_both_folds"] for row in rows
            ),
            "beats_both_metrics_both_folds": sum(
                row["beats_both_metrics_both_folds"] for row in rows
            ),
            "clears_margin_both_folds": sum(row["clears_margin_both_folds"] for row in rows),
            "beats_both_horizons_both_folds": sum(
                row["beats_both_horizons_both_folds"] for row in rows
            ),
        },
        "passed_brier_kinds": sorted(passed_brier),
        "ranked": ranked,
        "warning": "Review-only; selection across many candidates is not independent evidence.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--margin", type=float, default=0.003)
    args = parser.parse_args()
    report = summarize(args.ledger, args.margin)
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
