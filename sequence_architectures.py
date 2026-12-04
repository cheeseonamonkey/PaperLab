"""22 new sequence encoders for the wide GPU backtraining screen.

Each encoder maps a causal [B, T, 24] sequence to [B, width] and plugs into
the same USMarketModel head/context wrapper the 40 existing zoo kinds use,
via the same encoder-swap trick as legacy_us.models_experimental. All ops
use only information at or before the decision time (no future leakage).

Channel layout (sequence_data.FEATURES layout):
    0-8   reference features (ret1/5/15/60, vol15/60, range, tick, logclose)
    9     log-close delta vs window start
    10/11 time_left / elapsed inside the active window
    12-16 display quote channels (up, down, up-delta, up+down-1, has-quote)
    17    has-reference flag
    18    active-window flag
    19    horizon == 1h
    20/21 sin/cos phase of day
    22    reserved (0)
    23    gap flag (1)

These are screening architectures, not evidence of a trading edge. Where a
design is a simplified homage (TimesNet, RWKV, N-HiTS, TS2Vec, ROCKET) the
docstring says so; none claim parity with the reference implementations.
"""
from __future__ import annotations

import math

import torch
from torch import nn
from torch.nn import functional as F

from legacy_us.models import KINDS, USMarketModel, parameters
from legacy_us.models_experimental import EXTRA

NEW_KINDS = (
    "path_gru", "microstructure_mlp", "jump_cusum", "path_platt",
    "longshot_bucket", "brier_decomp", "isotonic_stack", "quantile_head",
    "patchtst_ci", "timesnet_period", "nhits_basis", "selective_ssm",
    "rwkv_linear", "ode_rnn", "cbam_conv", "se_tcn", "asset_gnn",
    "cross_attn_leadlag", "family_moe", "ts2vec_contrastive",
    "rocket_ridge",
    # gbdt_flat is a non-torch special case handled in sequence_screen.
)


def _display_path(x):
    """(up, has_quote) with missing quotes zeroed; callers mask explicitly."""
    return x[:, :, 12], x[:, :, 16]


def _path_stats(x):
    """Causal hand-built microstructure statistics (12 dims)."""
    up, has = _display_path(x)
    delta = x[:, :, 14] * has
    batch, steps = up.shape
    t_idx = torch.arange(steps, device=up.device, dtype=up.dtype)[None].expand(batch, steps)
    last_pos = (t_idx * has).argmax(dim=1, keepdim=True)
    last_up = up.gather(1, last_pos).squeeze(1) * has.gather(1, last_pos).squeeze(1)
    last_delta = delta.gather(1, last_pos).squeeze(1)
    quote_vol = (up * has).std(dim=1).where(has.sum(1) > 0, torch.zeros_like(last_up))
    return torch.stack([
        last_up, last_delta,
        (up * has).sum(1) / has.sum(1).clamp(min=1.0),
        quote_vol,
        (up * has).min(1).values, (up * has).max(1).values,
        delta.sum(1),
        (delta > 0).float().sum(1), (delta < 0).float().sum(1),
        has.sum(1),
        x[:, -1, 10],
        (x[:, :, 12:17] * x[:, :, 16:17]).std(dim=1).mean(dim=1),
    ], dim=-1)


class PathGRU(nn.Module):
    """GRU over the market's own display path (quote channels + time_left)."""

    def __init__(self, width, steps):
        super().__init__()
        self.input = nn.Linear(6, width)
        self.rnn = nn.GRU(width, width, batch_first=True)
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        feats = torch.cat([x[:, :, 12:17], x[:, :, 10:11]], dim=-1)
        y, _ = self.rnn(self.input(feats))
        return self.norm(y[:, -1])


class MicrostructureMLP(nn.Module):
    """Hand-built path statistics through an MLP (idea 2)."""

    def __init__(self, width, steps):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(12, width), nn.GELU(),
                                 nn.Linear(width, width))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        return self.norm(self.net(_path_stats(x)))


class JumpCUSUM(nn.Module):
    """Causal CUSUM level-shift detector over display deltas (idea 3)."""

    def __init__(self, width, steps):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(6, width), nn.GELU(),
                                 nn.Linear(width, width))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        delta = x[:, :, 14] * x[:, :, 16]
        pos = delta.clamp(min=0).cumsum(1)
        neg = (-delta).clamp(min=0).cumsum(1)
        cusum = pos - neg
        drift = cusum[:, -1] - cusum[:, :max(2, cusum.shape[1] // 4)].mean(1)
        feats = torch.stack([
            cusum[:, -1], cusum.max(1).values, cusum.min(1).values, drift,
            x[:, -1, 0], x[:, -1, 10],
        ], dim=-1)
        return self.norm(self.net(feats))


class PathPlatt(nn.Module):
    """Learned EWMA-logit calibration on the display path (idea 4)."""

    def __init__(self, width, steps):
        super().__init__()
        self.log_decay = nn.Parameter(torch.tensor(-2.0))
        self.net = nn.Sequential(nn.Linear(3, width), nn.GELU(),
                                 nn.Linear(width, width))
        self.norm = nn.LayerNorm(width)
        self.steps = steps

    def forward(self, x):
        up, has = _display_path(x)
        logit = torch.log(up.clamp(1e-4, 1 - 1e-4) / (1 - up.clamp(1e-4, 1 - 1e-4)))
        t = torch.arange(self.steps, device=x.device, dtype=x.dtype)
        weights = torch.exp(self.log_decay * (self.steps - 1 - t))[None]
        denom = (weights * has).sum(1, keepdim=True).clamp(min=1e-6)
        ewma = (weights * logit * has).sum(1, keepdim=True) / denom
        feats = torch.cat([ewma, logit[:, -1:], x[:, -1:, 10]], dim=-1)
        return self.norm(self.net(feats))


class LongshotBucket(nn.Module):
    """Per-price-bucket residual head (idea 5; favorite-longshot bias)."""

    def __init__(self, width, steps):
        super().__init__()
        self.embed = nn.Embedding(5, width)
        self.net = nn.Sequential(nn.Linear(2, width), nn.GELU(),
                                 nn.Linear(width, width))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        up, has = _display_path(x)
        t_idx = torch.arange(up.shape[1], device=up.device, dtype=up.dtype)[None]
        last_pos = (t_idx * has).argmax(dim=1, keepdim=True)
        last_up = (up * has).gather(1, last_pos)
        bucket = (last_up.squeeze(1) * 5).clamp(0, 4).long()
        logit = torch.log(last_up.clamp(1e-4, 1 - 1e-4) / (1 - last_up.clamp(1e-4, 1 - 1e-4)))
        return self.norm(self.embed(bucket) + self.net(torch.cat([last_up, logit], dim=-1)))


class BrierDecomp(nn.Module):
    """Bin-conditional calibration MLP (idea 6; reliability decomposition)."""

    def __init__(self, width, steps):
        super().__init__()
        self.bins = 5
        self.bin_net = nn.ModuleList([nn.Linear(2, width) for _ in range(self.bins)])
        self.mix = nn.Sequential(nn.Linear(width + 4, width), nn.GELU(),
                                 nn.Linear(width, width))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        up, has = _display_path(x)
        t_idx = torch.arange(up.shape[1], device=up.device, dtype=up.dtype)[None]
        last_pos = (t_idx * has).argmax(dim=1, keepdim=True)
        last_up = (up * has).gather(1, last_pos)
        logit = torch.log(last_up.clamp(1e-4, 1 - 1e-4) / (1 - last_up.clamp(1e-4, 1 - 1e-4)))
        bucket = (last_up.squeeze(1) * 5).clamp(0, 4).long()
        pair = torch.cat([last_up, logit], dim=-1)
        binned = torch.stack([net(pair) for net in self.bin_net], dim=1)
        selected = binned[torch.arange(bucket.shape[0], device=bucket.device), bucket]
        aux = torch.stack([pair.mean(1),
                           (x[:, :, 14] * x[:, :, 16]).sum(1),
                           x[:, -1, 4], x[:, -1, 10]], dim=-1)
        return self.norm(self.mix(torch.cat([selected, aux], dim=-1)))


class IsotonicStack(nn.Module):
    """Positive-weight (monotone) stack over display logit + path (idea 7)."""

    def __init__(self, width, steps):
        super().__init__()
        self.raw_weight = nn.Parameter(torch.randn(6, width) * 0.05)
        self.bias = nn.Parameter(torch.zeros(width))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        stats = _path_stats(x)[:, :6]
        weights = F.softplus(self.raw_weight)
        return self.norm(stats @ weights + self.bias)


class QuantileHead(nn.Module):
    """Residual quantile heads; the mean head feeds the wrapper (idea 8)."""

    def __init__(self, width, steps):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(12 + 4, width), nn.GELU(),
                                 nn.Linear(width, width))
        self.low = nn.Linear(width, width)
        self.mean = nn.Linear(width, width)
        self.high = nn.Linear(width, width)
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        z = self.net(torch.cat([_path_stats(x), x[:, -1, :4]], dim=-1))
        return self.norm(self.mean(z) + 0.1 * (self.high(z) - self.low(z)))


class PatchTSTCI(nn.Module):
    """Channel-independent patch transformer (idea 9; PatchTST-style)."""

    def __init__(self, width, steps, patch=10):
        super().__init__()
        self.patch = patch
        self.tokens = (steps // patch) * 24
        self.embed = nn.Linear(patch, width)
        layer = nn.TransformerEncoderLayer(width, nhead=4, dim_feedforward=width * 2,
                                           dropout=0.0, activation="gelu",
                                           batch_first=True, norm_first=True)
        self.encoder = nn.TransformerEncoder(layer, num_layers=2,
                                             enable_nested_tensor=False)
        self.position = nn.Parameter(torch.zeros(1, self.tokens, width))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        batch, steps, channels = x.shape
        count = steps // self.patch
        patches = x[:, :count * self.patch, :].reshape(batch, count, self.patch, channels)
        patches = patches.permute(0, 3, 1, 2).reshape(batch, channels * count, self.patch)
        z = self.embed(patches) + self.position[:, :channels * count]
        return self.norm(self.encoder(z).mean(dim=1))


class TimesNetPeriod(nn.Module):
    """FFT-informed period folding + 2D conv (idea 10; simplified TimesNet)."""

    def __init__(self, width, steps):
        super().__init__()
        self.stem = nn.Linear(24, width)
        self.periods = (5, 10)
        self.convs = nn.ModuleList([nn.Conv2d(width, width, 3, padding=1)
                                    for _ in self.periods])
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        batch, steps, channels = x.shape
        z = self.stem(x)
        outs = []
        for period, conv in zip(self.periods, self.convs):
            p = min(period, steps)
            n = max(1, steps // p)
            folded = z[:, :n * p, :].reshape(batch, n, p, -1).permute(0, 3, 1, 2)
            outs.append(conv(folded).mean(dim=(2, 3)))
        return self.norm(sum(outs) + z[:, -1])


class NHiTSBasis(nn.Module):
    """Multi-rate pooling + backcast residual (idea 11; simplified N-HiTS)."""

    def __init__(self, width, steps):
        super().__init__()
        self.rates = (1, 4, 16)
        self.stems = nn.ModuleList([nn.Linear(24, width) for _ in self.rates])
        self.mlps = nn.ModuleList([nn.Sequential(nn.Linear(width, width), nn.GELU(),
                                                 nn.Linear(width, width))
                                   for _ in self.rates])
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        reps = []
        for rate, stem, mlp in zip(self.rates, self.stems, self.mlps):
            if rate == 1:
                pooled = x
            else:
                pooled = F.avg_pool1d(x.transpose(1, 2), rate, ceil_mode=True).transpose(1, 2)
            reps.append(mlp(stem(pooled)).mean(dim=1))
        return self.norm(sum(reps))


class SelectiveSSM(nn.Module):
    """Input-gated selective decay recurrence (idea 12; Mamba-lite)."""

    def __init__(self, width, steps):
        super().__init__()
        self.input = nn.Linear(24, width)
        self.gate = nn.Linear(width, width)
        self.project = nn.Linear(width, width)
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        z = self.input(x)
        h = z.new_zeros(z.shape[0], z.shape[2])
        for t in range(z.shape[1]):
            decay = torch.exp(-F.softplus(self.gate(z[:, t]))).clamp(max=0.999)
            h = decay * h + (1 - decay) * torch.tanh(self.project(z[:, t]))
        return self.norm(h + z[:, -1])


class RWKVLinear(nn.Module):
    """Linear-attention channel mix (idea 13; simplified RWKV)."""

    def __init__(self, width, steps):
        super().__init__()
        self.key = nn.Linear(24, width)
        self.value = nn.Linear(24, width)
        self.receptance = nn.Linear(24, width)
        self.out = nn.Sequential(nn.Linear(width, width), nn.GELU(),
                                 nn.Linear(width, width))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        k = F.softplus(self.key(x))
        v = self.value(x)
        num = k.unsqueeze(-1) * v.unsqueeze(-2)          # [B, T, width, width]
        den = k.unsqueeze(-1)                            # [B, T, width, 1]
        cum_num = num.cumsum(dim=1)
        cum_den = den.cumsum(dim=1).clamp(min=1e-6)
        attn = (cum_num / cum_den)[:, -1]                # [B, width, width]
        r = torch.sigmoid(self.receptance(x[:, -1]))
        return self.norm(self.out(r * (attn @ x[:, -1].unsqueeze(-1)).squeeze(-1) + x[:, -1]))


class OdeRNN(nn.Module):
    """GRU driven by the gap channel as integration step (idea 14)."""

    def __init__(self, width, steps):
        super().__init__()
        self.input = nn.Linear(24, width)
        self.cell = nn.GRUCell(width, width)
        self.rate = nn.Parameter(torch.tensor(1.0))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        z = self.input(x)
        h = z.new_zeros(z.shape[0], z.shape[2])
        for t in range(z.shape[1]):
            dt = x[:, t, 23:24].clamp(min=0.0) * F.softplus(self.rate)
            gated = torch.sigmoid(dt)                    # integration gate
            update = self.cell(z[:, t], h)
            h = h + gated * (update - h)
        return self.norm(h)


class _SE(nn.Module):
    def __init__(self, width, reduction=4):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(width, width // reduction), nn.ReLU(),
                                 nn.Linear(width // reduction, width), nn.Sigmoid())

    def forward(self, z):
        return z * self.net(z.mean(dim=1)).unsqueeze(1)


class CbamConv(nn.Module):
    """Causal conv + channel & temporal attention (idea 15; CBAM-style)."""

    def __init__(self, width, steps):
        super().__init__()
        self.stem = nn.Linear(24, width)
        self.conv = nn.Conv1d(width, width, 5, padding=4)
        self.channel = _SE(width)
        self.temporal = nn.Conv1d(width, 1, 3, padding=2)
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        z = self.stem(x).transpose(1, 2)                 # [B, width, T]
        z = F.gelu(self.conv(z)[:, :, :z.shape[2]])      # left padding only
        z = self.channel(z.transpose(1, 2)).transpose(1, 2)
        weights = torch.softmax(self.temporal(z)[:, :, :z.shape[2]], dim=-1)
        pooled = (z * weights).sum(dim=2)
        return self.norm(pooled + z[:, :, -1])


class SeTcn(nn.Module):
    """Dilated causal TCN with squeeze-excitation per block (idea 16)."""

    def __init__(self, width, steps):
        super().__init__()
        self.stem = nn.Linear(24, width)
        self.blocks = nn.ModuleList()
        for dilation in (1, 2, 4, 8):
            self.blocks.append(nn.ModuleDict({
                "conv": nn.Conv1d(width, width, 3, dilation=dilation,
                                  padding=dilation * 2, groups=width),
                "point": nn.Conv1d(width, width, 1),
                "se": _SE(width),
            }))
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        z = self.stem(x).transpose(1, 2)
        for block in self.blocks:
            residual = z
            z = F.gelu(block["conv"](z)[:, :, :z.shape[2]])
            z = block["point"](z)
            z = block["se"](z.transpose(1, 2)).transpose(1, 2)
            z = z + residual
        return self.norm(z[:, :, -1] + z.mean(dim=2))


_GROUP_SLICES = ((0, 10), (12, 17), (10, 12), (17, 24))


def _group_tokens(x, width):
    """One token per channel group: ref / display / time / flags."""
    tokens = []
    for lo, hi in _GROUP_SLICES:
        feats = x[:, :, lo:hi]
        summary = torch.cat([feats[:, -1], feats.mean(dim=1)], dim=-1)
        tokens.append(nn.functional.linear(summary, next(iter([1]))))  # placeholder
    return tokens


class AssetGNN(nn.Module):
    """Message passing over channel groups (idea 17; ST-GNN-inspired)."""

    def __init__(self, width, steps):
        super().__init__()
        self.embeds = nn.ModuleList([
            nn.Sequential(nn.Linear(hi - lo, width), nn.GELU())
            for lo, hi in _GROUP_SLICES])
        self.scores = nn.Parameter(torch.randn(4, 4) * 0.1)
        self.update = nn.ModuleList([nn.GRUCell(width, width) for _ in range(4)])
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        nodes = []
        for embed, (lo, hi) in zip(self.embeds, _GROUP_SLICES):
            feats = x[:, :, lo:hi]
            summary = torch.cat([feats[:, -1], feats.mean(dim=1)], dim=-1)
            nodes.append(embed(summary))
        adj = torch.softmax(self.scores, dim=-1)
        for _ in range(2):
            messages = torch.stack(nodes, dim=1)             # [B, 4, width]
            new_nodes = []
            for i, cell in enumerate(self.update):
                aggregated = (messages * adj[i][None, :, None]).sum(dim=1)
                new_nodes.append(cell(aggregated, nodes[i]))
            nodes = new_nodes
        return self.norm(torch.stack(nodes, dim=1).mean(dim=1))


class CrossAttnLeadLag(nn.Module):
    """All-pairs cross-attention between channel groups (idea 18)."""

    def __init__(self, width, steps):
        super().__init__()
        self.embeds = nn.ModuleList([
            nn.Sequential(nn.Linear(2 * (hi - lo), width), nn.GELU())
            for lo, hi in _GROUP_SLICES])
        layer = nn.TransformerEncoderLayer(width, nhead=4, dim_feedforward=width * 2,
                                           dropout=0.0, activation="gelu",
                                           batch_first=True, norm_first=True)
        self.encoder = nn.TransformerEncoder(layer, num_layers=2,
                                             enable_nested_tensor=False)
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        tokens = []
        for embed, (lo, hi) in zip(self.embeds, _GROUP_SLICES):
            feats = x[:, :, lo:hi]
            summary = torch.cat([feats[:, -1], feats.mean(dim=1)], dim=-1)
            tokens.append(embed(summary))
        z = torch.stack(tokens, dim=1)
        return self.norm(self.encoder(z).mean(dim=1))


class FamilyMoE(nn.Module):
    """MoE routed by volatility regime, not context (idea 19)."""

    def __init__(self, width, steps):
        super().__init__()
        self.input = nn.Linear(24, width)
        self.conv = nn.Conv1d(width, width, 5, padding=4)
        self.gate = nn.Linear(width * 2 + 3, 4)
        self.experts = nn.ModuleList([nn.Sequential(nn.Linear(width, width), nn.GELU(),
                                                    nn.Linear(width, width))
                                      for _ in range(4)])
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        z = self.input(x).transpose(1, 2)
        z = F.gelu(self.conv(z)[:, :, :z.shape[2]]).transpose(1, 2)
        state = z[:, -1] + z.mean(dim=1)
        regime = torch.stack([x[:, :, 4].mean(1), x[:, :, 5].mean(1),
                              (x[:, :, 14] * x[:, :, 16]).abs().mean(1)], dim=-1)
        weights = torch.softmax(self.gate(torch.cat([state, x[:, -1], regime], dim=-1)), -1)
        mixed = sum(weights[:, i, None] * expert(state) for i, expert in enumerate(self.experts))
        return self.norm(mixed + state)


class Ts2vecContrastive(nn.Module):
    """Dilated TCN encoder (idea 20; TS2Vec-style architecture; the
    contrastive pretraining phase itself is a separate future script)."""

    def __init__(self, width, steps):
        super().__init__()
        self.stem = nn.Linear(24, width)
        self.blocks = nn.ModuleList([
            nn.Conv1d(width, width, 3, dilation=d, padding=d * 2, groups=width)
            for d in (1, 2, 4)])
        self.point = nn.ModuleList([nn.Conv1d(width, width, 1) for _ in range(3)])
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        z = self.stem(x).transpose(1, 2)
        for conv, point in zip(self.blocks, self.point):
            residual = z
            z = F.gelu(conv(z)[:, :, :z.shape[2]])
            z = point(z) + residual
        return self.norm(z[:, :, -1] + z.mean(dim=2))


class RocketRidge(nn.Module):
    """Frozen random convolutional kernels + learned readout (idea 21;
    ROCKET-inspired; kernels stay fixed so only the readout trains)."""

    def __init__(self, width, steps, kernels=64, channels=14):
        super().__init__()
        gen = torch.Generator().manual_seed(20261204)
        self.kernels = kernels
        weights, biases, lengths = [], [], []
        for _ in range(kernels):
            length = int(torch.randint(5, 12, (1,), generator=gen))
            weights.append(torch.randn(channels, length, generator=gen) / math.sqrt(length))
            biases.append(torch.randn((), generator=gen))
            lengths.append(length)
        max_len = max(lengths)
        padded = [F.pad(w, (0, max_len - w.shape[1])) for w in weights]
        self.register_buffer("kernel", torch.stack(padded))
        self.register_buffer("bias", torch.stack(biases))
        self.readout = nn.Linear(kernels * 2 * 2, width)   # 14 groups x (max, ppv)
        self.norm = nn.LayerNorm(width)

    def forward(self, x):
        ref = torch.cat([x[:, :, :10], x[:, :, 12:17], x[:, :, 17:20],
                         x[:, :, 23:24]], dim=2)             # [B, T, 14]
        z = F.conv1d(ref.transpose(1, 2), self.kernel, bias=self.bias,
                     padding=self.kernel.shape[-1] // 2)
        z = z[:, :, :ref.shape[1]]
        features = torch.cat([z.max(dim=2).values,
                              (z > 0).float().mean(dim=2)], dim=-1)
        return self.norm(self.readout(features))


ENCODERS = {
    "path_gru": PathGRU,
    "microstructure_mlp": MicrostructureMLP,
    "jump_cusum": JumpCUSUM,
    "path_platt": PathPlatt,
    "longshot_bucket": LongshotBucket,
    "brier_decomp": BrierDecomp,
    "isotonic_stack": IsotonicStack,
    "quantile_head": QuantileHead,
    "patchtst_ci": PatchTSTCI,
    "timesnet_period": TimesNetPeriod,
    "nhits_basis": NHiTSBasis,
    "selective_ssm": SelectiveSSM,
    "rwkv_linear": RWKVLinear,
    "ode_rnn": OdeRNN,
    "cbam_conv": CbamConv,
    "se_tcn": SeTcn,
    "asset_gnn": AssetGNN,
    "cross_attn_leadlag": CrossAttnLeadLag,
    "family_moe": FamilyMoE,
    "ts2vec_contrastive": Ts2vecContrastive,
    "rocket_ridge": RocketRidge,
}


def make_encoder(kind: str, width: int, steps: int = 60) -> nn.Module:
    if kind in ENCODERS:
        return ENCODERS[kind](width, steps)
    raise ValueError("unknown new architecture %r" % kind)


def _wrap(encoder: nn.Module, width: int, context_dim: int = 12) -> USMarketModel:
    model = USMarketModel("gru", width, context=context_dim)
    model.encoder = encoder
    model.kind = getattr(encoder, "kind", encoder.__class__.__name__.lower())
    return model


def make_steps_model(kind: str, width: int, steps: int = 60,
                     context_dim: int = 12) -> USMarketModel:
    """USMarketModel for any of the 62 screen kinds at an arbitrary step count.

    The existing zoo hard-codes HISTORY=120 position/step parameters, so the
    mixer and attention kinds must be rebuilt with the actual sequence length
    instead of relying on the legacy default.
    """
    if kind in KINDS:
        return USMarketModel(kind, width, features=24, steps=steps, context=context_dim)
    if kind in EXTRA:
        model = USMarketModel("gru", width, features=24, steps=steps, context=context_dim)
        from legacy_us.models_experimental import ExperimentalEncoder
        model.encoder = ExperimentalEncoder(kind, width)
        model.kind = kind
        return model
    if kind in NEW_KINDS:
        return _wrap(make_encoder(kind, width, steps), width, context_dim)
    raise ValueError("unknown architecture %r" % kind)


def match_budget_any(kind: str, target: int = 200_000, steps: int = 60,
                     context_dim: int = 12):
    """Width search to the parameter target, mirroring match_budget_40."""
    lo, hi, best = 1, 128, None
    while lo <= hi:
        mid = (lo + hi) // 2
        width = mid * 4
        size = parameters(make_steps_model(kind, width, steps, context_dim))
        if best is None or abs(size - target) < abs(best[1]):
            best = width, size
        if size < target:
            lo = mid + 1
        else:
            hi = mid - 1
    assert best is not None
    for width in (max(4, best[0] - 4), best[0] + 4):
        size = parameters(make_steps_model(kind, width, steps, context_dim))
        if abs(size - target) < abs(best[1]):
            best = width, size
    width, size = best
    model = make_steps_model(kind, width, steps, context_dim)
    return model, {"kind": kind, "width": width, "params": size, "target": target,
                   "deviation_pct": round(100 * (size / target - 1), 3)}
