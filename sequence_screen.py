"""Wide architecture screen on the archived BTC sequence dataset.

Trains every architecture in legacy_us.models.KINDS +
legacy_us.models_experimental.EXTRA (40 total) plus the 22 new ideas from
sequence_architectures.py on identical causal 60-step sequences, scored
with market-equal-weighted Brier / log loss against the paired market
display price. Nothing is promoted: results land in a JSON ledger that
train_research / docs/RESEARCH.md treat as review-only evidence.

Usage:
    python sequence_screen.py --steps 60 --folds 2 --epochs 3
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

import sequence_data
from sequence_data import FEATURES, OUT as DATA_OUT

try:
    import torch
    from torch import nn
    from torch.nn import functional as F
    from legacy_us.models import KINDS, USMarketModel, parameters
    from legacy_us.models_experimental import EXTRA, make_model, match_budget_40
    import sequence_architectures as arch
    TORCH = True
except ImportError as error:
    TORCH = False
    _IMPORT_ERROR = error

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "data" / "sequence" / "results"

# 62-architecture surface: 40 from the existing zoo + 22 new designs.
SCREEN_KINDS = (
    # existing 40
    "gru", "stacked_gru", "lstm", "attention_gru",
    "tcn", "depthwise_tcn", "wavenet", "conv_gru",
    "transformer", "patch_transformer", "itransformer",
    "tsmixer", "multiscale_mixer", "tide",
    "fourier_mixer", "diagonal_ssm", "cfc",
    "kan_mixer", "regime_moe", "dlinear_residual",
    "simple_rnn", "bidirectional_gru", "bidirectional_lstm",
    "skip_gru_2", "skip_gru_4", "skip_gru_8", "attentive_gru",
    "projected_gru", "conv_lstm", "tcn_gru", "multiscale_gru",
    "lowrank_mlp", "random_fourier", "wavelet_mlp", "lag_gated_mlp",
    "crossnet", "random_reservoir", "multidecay_ssm", "spectral_gate",
    # 22 new
    "path_gru", "microstructure_mlp", "jump_cusum", "path_platt",
    "longshot_bucket", "brier_decomp", "isotonic_stack", "quantile_head",
    "patchtst_ci", "timesnet_period", "nhits_basis", "selective_ssm",
    "rwkv_linear", "ode_rnn", "cbam_conv", "se_tcn", "asset_gnn",
    "cross_attn_leadlag", "family_moe", "ts2vec_contrastive",
    "rocket_ridge", "gbdt_flat",
)
TARGET_PARAMS = 200_000


def load_dataset(steps, data_dir=None):
    root = Path(data_dir) if data_dir else DATA_OUT
    manifest = json.loads((root / "manifest.json").read_text())
    xs, cs, ys, hs, ds = [], [], [], [], []
    slugs, times, dates = [], [], []
    for name in manifest["shards"]:
        with np.load(root / name, allow_pickle=True) as npz:
            xs.append(npz["x"].astype(np.float32))
            cs.append(npz["context"].astype(np.float32))
            ys.append(npz["y"])
            hs.append(npz["h"])
            ds.append(npz["display"])
            slugs.extend(npz["slugs"].tolist())
            times.extend(npz["times"].tolist())
            dates.extend(npz["dates"].tolist())
    x = np.concatenate(xs)
    c = np.concatenate(cs)
    y = np.concatenate(ys)
    h = np.concatenate(hs)
    display = np.concatenate(ds)
    return x, c, y, h, display, np.array(slugs), np.array(times), np.array(dates), manifest


def standardize(x, c, train_idx):
    xm = x[train_idx].mean(axis=(0, 1))
    xstd = x[train_idx].std(axis=(0, 1))
    cm = c[train_idx].mean(axis=0)
    cstd = c[train_idx].std(axis=0)
    xstd = np.maximum(xstd, 1e-3)
    cstd = np.maximum(cstd, 1e-3)
    x = np.clip((x - xm) / xstd, -8, 8).astype(np.float32)
    c = np.clip((c - cm) / cstd, -8, 8).astype(np.float32)
    x[:, :, -1] = 1.0  # preserve gap flag
    return x, c, {"x_mean": xm.tolist(), "x_std": xstd.tolist(),
                  "c_mean": cm.tolist(), "c_std": cstd.tolist()}


def market_weights(slugs, idx):
    unique, inverse, counts = np.unique(slugs[idx], return_inverse=True, return_counts=True)
    weights = 1.0 / counts[inverse]
    return weights / weights.mean()


def evaluate(pred, y, display, h, slug_arr, idx):
    p = np.clip(pred[idx], 1e-6, 1 - 1e-6)
    m = np.clip(display[idx], 1e-6, 1 - 1e-6)
    target = y[idx]
    def brier(a):
        return float(np.mean((a - target) ** 2))
    def logloss(a):
        return float(np.mean(-(target * np.log(a) + (1 - target) * np.log(1 - a))))
    result = {"rows": int(len(idx)), "brier": brier(p), "market_brier": brier(m),
              "log_loss": logloss(p), "market_log_loss": logloss(m)}
    for label, mask in (("15m", h[idx] == 0), ("1h", h[idx] == 1)):
        if mask.any():
            result[label] = {
                "rows": int(mask.sum()), "brier": brier(p[mask]),
                "market_brier": brier(m[mask]),
                "log_loss": logloss(p[mask]), "market_log_loss": logloss(m[mask]),
            }
    return result


def train_one(kind, x, c, y, display, h, slug_arr, fold, epochs, batch_size,
              lr, weight_decay, residual_penalty, device, target_params, steps):
    torch.manual_seed(42 + SCREEN_KINDS.index(kind))
    if kind == "gbdt_flat":
        raise ValueError("gbdt_flat is trained by the non-torch pilot, not here")
    # All 61 torch kinds route through the step-aware builder so position
    # and mixer parameters match the actual sequence length (60, not 120).
    model, audit = arch.match_budget_any(kind, target_params, steps=steps)
    model = MarketResidual(model, residual_penalty).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    train_idx = fold["train_indices"]
    val_idx = fold["validation_indices"]
    weights = market_weights(slug_arr, train_idx)
    tensors = {
        "x": torch.from_numpy(x).to(device),
        "c": torch.from_numpy(c).to(device),
        "y": torch.from_numpy(y).to(device),
        "display": torch.from_numpy(display).to(device),
        "h": torch.from_numpy(h.astype(np.int64)).to(device),
    }
    full_weights = np.zeros(len(y), dtype=np.float32)
    full_weights[train_idx] = weights
    w_t = torch.from_numpy(full_weights).to(device)
    train_tensor = torch.tensor(train_idx, dtype=torch.long, device=device)
    history = []
    best = (float("inf"), None)
    for epoch in range(epochs):
        model.train()
        perm = train_tensor[torch.randperm(len(train_tensor), device=device)]
        total = 0.0
        for start in range(0, len(perm), batch_size):
            batch = perm[start:start + batch_size]
            optimizer.zero_grad(set_to_none=True)
            xb = tensors["x"][batch]
            cb = tensors["c"][batch]
            pb = tensors["display"][batch]
            hb = tensors["h"][batch]
            yb = tensors["y"][batch]
            logits, delta = model(xb, cb, pb, hb)
            loss = (F.binary_cross_entropy_with_logits(logits, yb, reduction="none")
                    + residual_penalty * delta.square())
            loss = (loss * w_t[batch]).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total += loss.item() * len(batch)
        history.append({"epoch": epoch + 1, "train_loss": total / len(perm)})
    model.eval()
    with torch.inference_mode():
        preds = []
        for start in range(0, len(val_idx), 2048):
            chunk = torch.tensor(val_idx[start:start + 2048], dtype=torch.long, device=device)
            logits, _ = model(tensors["x"][chunk], tensors["c"][chunk], tensors["display"][chunk], tensors["h"][chunk])
            preds.append(torch.sigmoid(logits).cpu().numpy())
        val_pred = np.concatenate(preds)
    full = np.zeros(len(y), dtype=np.float64)
    full[val_idx] = val_pred
    metrics = evaluate(full, y, display, h, slug_arr, val_idx)
    metrics["params"] = audit["params"]
    metrics["width"] = audit.get("width")
    return metrics, history


class MarketResidual(nn.Module):
    def __init__(self, core, penalty):
        super().__init__()
        self.core = core
        self.penalty = penalty

    def forward(self, x, c, display, h):
        logits_all = self.core(x, c)["binary_logits"]
        logits = logits_all.gather(1, h.long()[:, None]).squeeze(1)
        base = torch.logit(display.clamp(1e-4, 1 - 1e-4))
        return base + 0.45 * logits, logits


def run(args):
    if not TORCH:
        raise SystemExit("torch is required: %r" % _IMPORT_ERROR)
    device = torch.device(args.device)
    torch.set_num_threads(args.threads)
    x, c, y, h, display, slugs, times, dates, manifest = load_dataset(args.steps, args.data)
    results_path = RESULTS / ("screen_steps%d.json" % args.steps)
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results = json.loads(results_path.read_text()) if results_path.exists() else {}
    for fold in manifest["fold_indices"]:
        fold_id = manifest["fold_indices"].index(fold)
        label = "fold%d" % fold_id
        for kind in SCREEN_KINDS:
            key = "%s:%s" % (label, kind)
            if key in results:
                continue
            started = time.time()
            try:
                metrics, history = train_one(kind, x, c, y, display, h, slugs,
                                             fold, args.epochs, args.batch_size,
                                             args.lr, args.weight_decay,
                                             args.residual_penalty, device,
                                             args.params, args.steps)
            except Exception as error:
                results[key] = {"error": repr(error)[:300], "fold": label, "kind": kind}
                print("FAIL", key, repr(error)[:120], flush=True)
                continue
            metrics.update({"fold": label, "kind": kind,
                            "seconds": round(time.time() - started, 1)})
            results[key] = metrics
            print("%-22s %s brier=%.5f market=%.5f rows=%d (%.1fs)" %
                  (kind, label, metrics["brier"], metrics["market_brier"],
                   metrics["rows"], metrics["seconds"]), flush=True)
            results_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print("done ->", results_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=60)
    parser.add_argument("--folds", type=int, default=2)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=192)
    parser.add_argument("--lr", type=float, default=2.5e-4)
    parser.add_argument("--weight-decay", type=float, default=0.02)
    parser.add_argument("--residual-penalty", type=float, default=0.03)
    parser.add_argument("--params", type=int, default=TARGET_PARAMS)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--data", type=Path, default=None)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
