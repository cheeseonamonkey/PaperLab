import builtins
import importlib.util
import unittest
from unittest.mock import patch

import numpy as np


class SequenceScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        real_import = builtins.__import__

        def without_torch(name, *args, **kwargs):
            if name == "torch" or name.startswith("torch."):
                raise ImportError("torch unavailable")
            return real_import(name, *args, **kwargs)

        spec = importlib.util.spec_from_file_location("screen_without_torch", "sequence_screen.py")
        cls.screen = importlib.util.module_from_spec(spec)
        with patch("builtins.__import__", side_effect=without_torch):
            spec.loader.exec_module(cls.screen)

    def test_metrics_weight_markets_equally_and_slice_horizons(self):
        pred = np.array([0.1, 0.2, 0.2, 0.8, 0.6])
        y = np.array([0., 0., 0., 1., 1.])
        display = np.array([0.2, 0.4, 0.4, 0.5, 0.5])
        h = np.array([0, 0, 0, 1, 1])
        slugs = np.array(["a", "b", "b", "c", "c"])
        result = self.screen.evaluate(pred, y, display, h, slugs, np.array([0, 1, 2, 3, 4]))
        self.assertAlmostEqual(result["brier"], (0.01 + 0.04 + 0.10) / 3)
        self.assertAlmostEqual(result["market_brier"], (0.04 + 0.16 + 0.25) / 3)
        self.assertAlmostEqual(result["15m"]["brier"], (0.01 + 0.04) / 2)
        self.assertAlmostEqual(result["1h"]["brier"], 0.10)
        expected_log = (-np.log(0.9) - np.log(0.8) - (np.log(0.8) + np.log(0.6)) / 2) / 3
        self.assertAlmostEqual(result["log_loss"], expected_log)
        self.assertEqual(result["1h"]["rows"], 2)

    def test_standardization_uses_only_training_rows(self):
        x = np.array([[[1., 1.]], [[3., 1.]], [[100., 1.]]], dtype=np.float32)
        c = np.array([[2.], [4.], [100.]], dtype=np.float32)
        scaled_x, scaled_c, stats = self.screen.standardize(x, c, [0, 1])
        self.assertEqual(stats["x_mean"][0], 2.)
        self.assertEqual(stats["c_mean"][0], 3.)
        np.testing.assert_allclose(scaled_x[:2, 0, 0], [-1., 1.])
        np.testing.assert_allclose(scaled_c[:2, 0], [-1., 1.])
        np.testing.assert_allclose(scaled_x[:, :, -1], 1.)


if __name__ == "__main__":
    unittest.main()
