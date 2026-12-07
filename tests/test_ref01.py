import json
from pathlib import Path
import unittest

import numpy as np
import torch

from hackathonpucp.ref01 import ReferenceUNet


class ReferenceTest(unittest.TestCase):
    def test_width64_three_horizons_with_a_missing_lag(self):
        config = json.loads((Path(__file__).resolve().parents[1]
                             / "experiments/configs/phase08c_ref01.json").read_text())
        settings = config["model"] | {"width": config["width"]}
        grid = dict(wrf_lats=np.linspace(-13, -12, 70), wrf_lons=np.linspace(-76, -75, 35),
                    gfs_lats=np.linspace(-10, -14, 17), gfs_lons=np.linspace(-77, -74, 13))
        batch = dict(x_native=torch.randn(1, 8, 4, 17, 13), terrain=torch.zeros(1, 3, 70, 35),
                     baseline=torch.zeros(1, 4, 70, 35), availability=torch.ones(1, 8),
                     age_hours=torch.zeros(1, 8), time_features=torch.zeros(1, 2))
        batch["x_native"][:, 0] = 0
        batch["availability"][:, 0] = 0
        batch["age_hours"][:, 0] = torch.nan
        previous_threads = torch.get_num_threads()
        torch.set_num_threads(2)
        try:
            model = ReferenceUNet(grid, 3, settings)
            pred = model(batch)
            self.assertEqual(tuple(pred.shape), (1, 3, 4, 70, 35))
            self.assertTrue(pred.isfinite().all())
            self.assertTrue((model.coefficients == 0).all())
            pred.square().mean().backward()
            self.assertTrue(all(param.grad is not None and param.grad.isfinite().all()
                                for param in model.parameters()))
            self.assertGreater(model.coefficients.grad.abs().sum().item(), 0)
        finally:
            torch.set_num_threads(previous_threads)
