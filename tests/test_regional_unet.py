import unittest

import numpy as np
import torch

from hackathonpucp.rfpl import RegionalUNet


class RegionalUNetTest(unittest.TestCase):
    def test_full_width_ablations(self):
        grid = dict(wrf_lats=np.linspace(-13, -12, 70), wrf_lons=np.linspace(-76, -75, 35),
                    gfs_lats=np.linspace(-10, -14, 17), gfs_lons=np.linspace(-77, -74, 13))
        batch = dict(x_native=torch.randn(1, 3, 4, 17, 13), terrain=torch.zeros(1, 4, 70, 35),
                     availability=torch.ones(1, 3), age_hours=torch.zeros(1, 3),
                     time_features=torch.zeros(1, 2))
        previous_threads = torch.get_num_threads()
        torch.set_num_threads(2)
        try:
            for variant in ("R10", "R11", "R12", "R13", "R14", "R15", "R14-control"):
                with self.subTest(variant=variant):
                    model = RegionalUNet(grid, 4, variant).eval()
                    pred, effect, attention = model(batch, diagnostic=True)
                    self.assertEqual(tuple(pred.shape), (1, 4, 70, 35))
                    torch.testing.assert_close(pred, model(batch))
                    if model.linear is not None:
                        torch.testing.assert_close(effect, torch.zeros_like(pred))
                    if variant in {"R14", "R15"}:
                        self.assertEqual(tuple(attention.shape), (1, 162, 221))
                        torch.testing.assert_close(attention.sum(-1), torch.ones(1, 162))
                    else:
                        self.assertIsNone(attention)
                    pred.square().mean().backward()
                    self.assertTrue(all(w.grad is not None and w.grad.isfinite().all()
                                        for w in model.parameters()))
        finally:
            torch.set_num_threads(previous_threads)
