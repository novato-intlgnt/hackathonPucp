import unittest

import numpy as np
import torch

from hackathonpucp.starter_eval import diagnostics, masked_loss, prepare


class StarterChecks(unittest.TestCase):
    def test_mask_excludes_invalid_labels_and_gradients(self):
        for loss, value, gradient in (("mse", 4, 4), ("mae", 2, 1)):
            pred = torch.tensor([3., 8., 9.], requires_grad=True)
            label = torch.tensor([1., float("nan"), 1000.])
            valid = torch.tensor([True, False, False])
            result = masked_loss(pred, label, valid, loss)
            self.assertEqual(result.item(), value)
            result.backward()
            torch.testing.assert_close(pred.grad, torch.tensor([gradient, 0., 0.]))

    def test_missing_lags_are_finite_neutral_inputs(self):
        x = np.full((2, 1, 1, 4), 5, dtype=np.float32)
        times = np.array(["2024030100", "2024030103"])
        w = prepare(x, times, dict(x_mean=np.ones(4), x_std=np.ones(4)),
                    dict(window="exact"))
        np.testing.assert_array_equal(w[:, :2], 0)
        np.testing.assert_array_equal(w[:, 2], 4)
        self.assertTrue(np.isfinite(w).all())

    def test_elevation_and_extreme_metrics(self):
        y = np.zeros((2, 1, 2, 4), np.float32)
        times = np.array(["2024030100", "2024030101"])
        result = diagnostics(y + 1, y, times, np.array([[1500, 2500]]), y, True)
        self.assertEqual(result["elevation_m"]["[0,2000)"]["count"], [1] * 4)
        self.assertEqual(result["target_extremes"]["RH_low"]["count"], 2)
        self.assertEqual(result["target_extremes"]["RH_low"]["bias"], 1)
