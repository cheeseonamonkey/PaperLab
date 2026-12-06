import importlib.util
import unittest
from unittest.mock import patch


@unittest.skipUnless(importlib.util.find_spec("torch"), "torch not installed")
class SequenceArchitectureTests(unittest.TestCase):
    def test_forward_and_backward_for_logged_shape_failures(self):
        import torch
        from sequence_architectures import make_steps_model

        for kind in ("asset_gnn", "family_moe", "rocket_ridge", "rwkv_linear", "lag_gated_mlp"):
            with self.subTest(kind=kind):
                model = make_steps_model(kind, width=16, steps=60)
                x = torch.randn(2, 60, 24, requires_grad=True)
                output = model(x, torch.randn(2, 12))["binary_logits"]
                self.assertEqual(tuple(output.shape), (2, 2))
                output.sum().backward()
                self.assertTrue(torch.isfinite(x.grad).all())

    def test_rwkv_attention_matches_explicit_outer_products(self):
        import torch
        from torch.nn import functional as F
        from sequence_architectures import RWKVLinear

        model = RWKVLinear(8, 5)
        x = torch.randn(3, 5, 24)
        k, v = F.softplus(model.key(x)), model.value(x)
        matrix = (k.unsqueeze(-1) * v.unsqueeze(-2)).sum(1)
        matrix = matrix / k.sum(1).clamp(min=1e-6).unsqueeze(-1)
        r = torch.sigmoid(model.receptance(x[:, -1]))
        expected = model.norm(model.out(torch.bmm(r.unsqueeze(1), matrix).squeeze(1) + v[:, -1]))
        torch.testing.assert_close(model(x), expected)

    def test_budget_selects_closest_width(self):
        import sequence_architectures as arch

        with patch.object(arch, "make_steps_model", side_effect=lambda kind, width, *args: width), \
             patch.object(arch, "parameters", side_effect=lambda width: width * 1000):
            _, audit = arch.match_budget_any("gru", target=130000)
        self.assertEqual(audit["width"], 128)
        self.assertEqual(audit["params"], 128000)
