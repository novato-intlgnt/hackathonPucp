import unittest

import numpy as np
import torch

from hackathonpucp import pipeline as p, starter_eval as runner


class NeuralChecks(unittest.TestCase):
    def test_weighted_loss_matches_physical_errors(self):
        scale = torch.tensor([4., 2., 1., 3.])
        pred = torch.ones((2, 4), requires_grad=True)
        target = torch.zeros_like(pred)
        valid = torch.tensor([[True, False, True, True], [False, True, True, True]])
        loss = runner.masked_loss(pred, target, valid, "weighted_mse", scale)
        torch.testing.assert_close(loss, ((pred * scale)[valid] ** 2).mean())
        loss.backward()
        self.assertTrue((pred.grad[~valid] == 0).all())

    def test_calibration_uses_train_and_recovers_weights(self):
        timestamps = np.array([f"202403{day:02d}{h:02d}" for day in (27, 28)
                               for h in range(24)] + ["2024040100"])
        grid = dict(vars=np.array(["RH", "T", "U", "V"]), gfs_lats=np.array([1., 0.]),
                    gfs_lons=np.array([0., 1.]), wrf_lats=np.array([0., 1.]),
                    wrf_lons=np.array([0., 1.]), dem=np.ones((2, 2)))
        x = np.broadcast_to(np.repeat([1., -1., 5.], [24, 24, 1])[:, None, None, None],
                            (49, 2, 2, 4)).astype(np.float32)
        coefficients = np.array([2, 3, -1, 0], dtype=np.float32)
        y = x * coefficients + 10
        y[-1] = 1e6
        fit = p.FittedFold.fit(x, y, timestamps, grid, "F1", baseline="anomaly_calibrated")
        np.testing.assert_array_equal(fit.anomaly_weights, coefficients)
        np.testing.assert_array_equal(fit.baseline(x[:-1], timestamps[:-1]), y[:-1])

    def test_models_reconstruct_odd_grid_and_temporal_gaps(self):
        arrays = dict(gfs_lats=np.linspace(1, 0, 17), gfs_lons=np.linspace(0, 1, 13),
                      wrf_lats=np.linspace(0, 1, 70), wrf_lons=np.linspace(0, 1, 35),
                      dem=np.arange(2450).reshape(70, 35), x_mean=np.zeros(4, np.float32),
                      x_std=np.ones(4, np.float32))
        x = np.ones((2, 17, 13, 4), np.float32)
        dates = np.array(["2024040100", "2024040102"])
        for architecture in ("dilated", "unet", "temporal_cnn", "convlstm"):
            with self.subTest(architecture=architecture), torch.no_grad():
                w = runner.prepare(x, dates, arrays, dict(architecture=architecture, window="exact"))
                if w.shape[-1] == 5:
                    np.testing.assert_array_equal(w[:, :, 0, 0, -1], [[0, 0, 1], [1, 0, 1]])
                    self.assertTrue((w[:, 1] == 0).all())
                model = runner.network(arrays, "cpu", architecture=architecture)
                pred = model(torch.from_numpy(w), torch.tensor([0., 2.]))
                self.assertEqual(pred.shape, (2, 70, 35, 4))
                self.assertTrue(torch.isfinite(pred).all())
