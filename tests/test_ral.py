import unittest

import numpy as np
import torch

from hackathonpucp import pipeline as p
from hackathonpucp.ral import RALNet


class RALTest(unittest.TestCase):
    def test_interpolation_initialization_and_gradients(self):
        rng = np.random.default_rng(42)
        grid = dict(wrf_lats=np.linspace(-13, -12, 70), wrf_lons=np.linspace(-76, -75, 35),
                    gfs_lats=np.linspace(0, 1, 17) ** 2 * -4 - 10,
                    gfs_lons=np.linspace(-77, -74, 13))
        anomaly = rng.normal(size=(3, 17, 13, 4)).astype(np.float32) * 10
        x_std = np.array([4, 2, 6, 8], dtype=np.float32)
        scaling = p.Scaling(np.array([1, -.5, 2, 3], dtype=np.float32),
                            np.array([9, 3, 5, 7], dtype=np.float32))
        expected = p.interpolate(anomaly[2:], grid)
        batch = dict(x_native=torch.from_numpy(np.moveaxis(anomaly / x_std, -1, 1)[None]),
                     terrain=torch.zeros(1, 4, 70, 35), availability=torch.ones(1, 3),
                     age_hours=torch.zeros(1, 3), time_features=torch.zeros(1, 2))
        settings = dict(lags=[-2, -1, 0], horizons=[-1, 0, 1], width=32, embedding=8,
                        regional=True, specialized=True, formulation="B", linear="interpolation",
                        dropout=.05)
        threads = torch.get_num_threads()
        torch.set_num_threads(2)
        try:
            for film, attention_mode in ((True, "none"), (False, "cross"), (False, "mlp")):
                with self.subTest(attention=attention_mode):
                    config = settings | dict(film=film, attention=attention_mode)
                    model = RALNet(grid, 4, config, x_std, scaling).eval()
                    pred, effect, attention = model(batch, diagnostic=True)
                    self.assertEqual(tuple(pred.shape), (1, 3, 4, 70, 35))
                    torch.testing.assert_close(pred, effect)
                    physical = scaling.restore(pred.detach().numpy()[0].transpose(0, 2, 3, 1))
                    np.testing.assert_allclose(physical[1:2], expected, rtol=0, atol=5e-5)
                    np.testing.assert_allclose(physical[0:1], p.interpolate(anomaly[1:2], grid),
                                               rtol=0, atol=5e-5)
                    np.testing.assert_allclose(physical[2], 0, atol=1e-6)
                    if attention_mode == "cross":
                        self.assertEqual(tuple(attention.shape), (1, 162, 221))
                        torch.testing.assert_close(attention.sum(-1), torch.ones(1, 162))
                    pred.square().mean().backward()
                    self.assertTrue(all(w.grad is not None and w.grad.isfinite().all()
                                        for w in model.parameters()))
                    self.assertGreater(float(model.linear.grad.abs().sum()), 0)
                    if attention_mode == "cross":
                        anchored = RALNet(grid, 4, config | {"linear": "anchored"}, x_std, scaling).eval()
                        self.assertEqual(torch.count_nonzero(anchored.linear).item(), 0)
                        self.assertEqual(torch.count_nonzero(anchored.intercept).item(), 0)
                        reconstructed = anchored(batch)
                        torch.testing.assert_close(reconstructed, pred, rtol=0, atol=0)
                        reconstructed.square().mean().backward()
                        torch.testing.assert_close(anchored.linear.grad, model.linear.grad)
                        torch.testing.assert_close(anchored.intercept.grad, model.intercept.grad)
            model = RALNet(grid, 4, settings | dict(film=False, attention="none", linear="zero"),
                           x_std, scaling)
            pred = model(batch).detach().numpy()[0].transpose(0, 2, 3, 1)
            np.testing.assert_allclose(scaling.restore(pred), 0, atol=1e-6)
        finally:
            torch.set_num_threads(threads)

    def test_sparse_window_preserves_clock_and_rejects_future(self):
        times = np.array(["2024040100", "2024040105", "2024040107", "2024040200"])
        window = p.windows(times, lags=[-24, -12, -5, -4, -3, -2, -1, 0])
        np.testing.assert_array_equal(window.source[-1], [0, -1, -1, -1, -1, -1, -1, 3])
        self.assertEqual(window.source[2, -2], 1)
        self.assertEqual(window.age_hours[2, -2], 1)
        self.assertFalse(window.availability[2, -2])
        with self.assertRaises(ValueError):
            p.windows(times, lags=[-1, 0, 1])
