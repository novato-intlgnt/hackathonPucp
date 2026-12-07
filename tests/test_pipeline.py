import ast
import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

from hackathonpucp.data_audit import CUTS, VARS
from hackathonpucp.eda import interpolate
from hackathonpucp.pipeline import (
    BASELINES, FittedFold, REF, check_grid, fold_masks, metrics, terrain_features, windows,
)


def grid_fixture():
    return {"gfs_lats": np.array([2, 0, -3]), "gfs_lons": np.array([10, 11, 15]),
            "wrf_lats": np.array([-3, -1, 1, 2]), "wrf_lons": np.array([10, 13, 15]),
            "dem": np.arange(12, dtype=np.float32).reshape(4, 3), "vars": VARS}


class SpatialTests(unittest.TestCase):
    def test_orientation_corners_and_independent_interpolator(self):
        grid = grid_fixture()
        check_grid(grid)
        rng = np.random.default_rng(42)
        x = rng.normal(size=(2, 3, 3, 4)).astype(np.float32)
        expected = np.empty((2, 4, 3, 4))
        for t in range(len(x)):
            for c in range(4):
                along_lon = [np.interp(grid["wrf_lons"], grid["gfs_lons"], row)
                             for row in x[t, ::-1, :, c]]
                expected[t, :, :, c] = np.column_stack([
                    np.interp(grid["wrf_lats"], grid["gfs_lats"][::-1], column)
                    for column in np.asarray(along_lon).T
                ])
        actual = interpolate(x, grid)
        np.testing.assert_allclose(actual, expected, atol=3e-7)
        np.testing.assert_array_equal(actual[:, 0, 0], x[:, -1, 0])
        np.testing.assert_array_equal(actual[:, -1, -1], x[:, 0, -1])
        np.testing.assert_array_equal(interpolate(np.full_like(x, -4), grid), -4)
        terrain = terrain_features(grid, slopes=True)
        np.testing.assert_array_equal(terrain[0], grid["dem"])
        self.assertTrue((terrain[1:3] > 0).all())
        with self.assertRaises(ValueError):
            check_grid(grid | {"wrf_lats": grid["wrf_lats"][::-1]})
        with self.assertRaises(ValueError):
            interpolate(x, grid | {"wrf_lons": np.array([10, 16])})


class WindowsTests(unittest.TestCase):
    def test_causal_short_and_long_gaps_and_utc_transition(self):
        times = np.array(["2024022923", "2024030100", "2024030102", "2024030400"])
        w = windows(times)
        np.testing.assert_array_equal(w.source, [[-1, -1, 0], [-1, 0, 1], [1, 1, 2], [-1, -1, 3]])
        np.testing.assert_array_equal(w.availability[2], [True, False, True])
        np.testing.assert_array_equal(w.age_hours[2], [0, 1, 0])
        self.assertTrue(np.isnan(w.age_hours[-1, :2]).all())
        np.testing.assert_array_equal(windows(times, policy="exact").source,
                                      windows(times, max_age=0).source)
        with self.assertRaises(ValueError):
            windows(times[::-1])
        with self.assertRaises(ValueError):
            windows(["2024023000"])

    def test_starter_control_matches_original_notebook(self):
        path = Path(__file__).resolve().parents[1] / "train/starter_notebook.ipynb"
        code = next("".join(cell["source"]) for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]
                    if "def windows(X, t)" in "".join(cell["source"]))
        function = next(node for node in ast.parse(code).body if isinstance(node, ast.FunctionDef))
        env = {"np": np, "pd": pd}
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), env)
        times = np.array(["2024031023", "2024031100", "2024031102", "2024031500"])
        x = np.arange(len(times), dtype=np.float32).reshape(-1, 1, 1, 1)
        w = windows(times, policy="starter")
        np.testing.assert_array_equal(w.values(x), env["windows"](x, times))
        np.testing.assert_array_equal(w.age_hours[2], [0, -1, 0])


class FoldTests(unittest.TestCase):
    def setUp(self):
        self.grid = grid_fixture()
        self.times = np.array([f"{day}{h:02}" for day in
                               ("20240309", "20240310", "20240311", "20240331",
                                "20240401", "20240501", "20240601", "20240616", "20240702")
                               for h in range(24)])
        shape = (len(self.times),)
        self.x = np.broadcast_to(np.repeat([0, 20, 40, 0, 60, 70, 80, 90, 100], 24)
                                 .astype(np.float32).reshape(shape + (1, 1, 1)), shape + (3, 3, 4)).copy()
        self.y = np.broadcast_to(np.repeat([10, 100, 300, 10, 20, 30, 40, 50, 60], 24)
                                 .astype(np.float32).reshape(shape + (1, 1, 1)), shape + (4, 3, 4)).copy()

    def test_variants_control_targets_but_keep_context_and_input_statistics(self):
        for variant, expected in zip(("D0", "D1", "D2", "D3"), (105, 40, 320 / 3, 10)):
            fit = FittedFold.fit(self.x, self.y, self.times, self.grid, "F1", variant, "interpolation")
            np.testing.assert_allclose(fit.wrf_climate, expected)
            np.testing.assert_array_equal(fit.gfs_climate, 15)
            np.testing.assert_array_equal(fit.x_scaling.mean, 15)
            fit_rows, _ = fold_masks(self.times, "F1")
            accepted = np.array([not ((variant in ("D1", "D3") and t.startswith("20240311"))
                                       or (variant in ("D2", "D3") and t.startswith("20240310")))
                                 for t in self.times])
            residue = self.y[fit_rows & accepted, 0, 0, 0] - self.x[fit_rows & accepted, 0, 0, 0]
            np.testing.assert_allclose(fit.residual_scaling.mean, residue.mean())
            np.testing.assert_allclose(fit.residual_scaling.std, residue.std() or 1)
            self.assertEqual(len(fit.dataset(self.x, self.times, self.y)), len(self.times))
        dataset = fit.dataset(self.x, self.times, self.y)
        row = dataset[48]
        self.assertFalse(row["supervision"].any())
        self.assertTrue(row["availability"].all())
        self.assertEqual(row["x_native"].shape, (3, 4, 3, 3))
        self.assertEqual(row["x_interp"].shape, (3, 4, 4, 3))
        self.assertIs(row["terrain"], dataset[49]["terrain"])
        self.assertEqual(len(fit.dataset(self.x[-24:], self.times[-24:])[0]["availability"]), 3)
        self.assertNotIn("target", fit.dataset(self.x[-24:], self.times[-24:])[0])

    def test_fit_is_invariant_to_every_future_value_and_context_uses_only_gfs(self):
        for fold in CUTS:
            train, val = fold_masks(self.times, fold)
            self.assertFalse((train & val).any())
            self.assertLess(self.times[train][-1], self.times[val][0])
            x_changed, y_changed = self.x.copy(), self.y.copy()
            x_changed[~train] = np.nan
            y_changed[~train] = np.nan
            a = FittedFold.fit(self.x, self.y, self.times, self.grid, fold, "D3")
            b = FittedFold.fit(x_changed, y_changed, self.times, self.grid, fold, "D3")
            for attr in ("gfs_climate", "wrf_climate"):
                np.testing.assert_array_equal(getattr(a, attr), getattr(b, attr))
            for attr in ("x_scaling", "residual_scaling"):
                for field in ("mean", "std"):
                    np.testing.assert_array_equal(getattr(getattr(a, attr), field),
                                                  getattr(getattr(b, attr), field))
        a = FittedFold.fit(self.x, self.y, self.times, self.grid, "F1")
        dataset = a.dataset(self.x, self.times, self.y)
        np.testing.assert_array_equal(dataset.window.source[96], [94, 95, 96])
        np.testing.assert_array_equal(a.baseline(self.x[:1], self.times[:1], "anomaly"),
                                      a.wrf_climate[:1] + interpolate(self.x[:1] - a.gfs_climate[:1], self.grid))
        self.assertEqual(len(BASELINES), 3)

    def test_missing_wrf_is_masked_and_never_filled(self):
        self.y[0, 0, 0, 0] = np.nan
        fit = FittedFold.fit(self.x, self.y, self.times, self.grid, "F1", "D3")
        self.assertAlmostEqual(float(fit.wrf_climate[0, 0, 0, 0]), 10)
        row = fit.dataset(self.x, self.times, self.y)[0]
        self.assertTrue(np.isnan(row["target"][0, 0, 0]))
        self.assertFalse(row["supervision"][0, 0, 0])
        self.assertEqual(row["residual_normalized"][0, 0, 0], 0)
        np.testing.assert_allclose(fit.x_scaling.restore(fit.x_scaling.normalize(self.x)), self.x, atol=1e-5)

    def test_prefiltered_fit_matches_chronological_fold(self):
        train, _ = fold_masks(self.times, "Final")
        historical = FittedFold.fit(self.x, self.y, self.times, self.grid, "Final",
                                    baseline="anomaly_calibrated")
        prefiltered = FittedFold.fit(self.x[train], self.y[train], self.times[train], self.grid,
                                     None, baseline="anomaly_calibrated")
        for key in ("wrf_climate", "gfs_climate", "anomaly_weights"):
            np.testing.assert_array_equal(getattr(historical, key), getattr(prefiltered, key))
        np.testing.assert_array_equal(historical.residual_scaling.std, prefiltered.residual_scaling.std)


class MetricsTests(unittest.TestCase):
    def test_global_rmse_reference_mask_and_bias(self):
        times = ["2024040100", "2024040101", "2024040103"]
        y = np.zeros((3, 2, 1, 4))
        pred = np.broadcast_to(np.array([0, 100, 2])[:, None, None, None], y.shape) * REF
        got = metrics(pred, y, times, local_reference=REF)
        np.testing.assert_allclose(got["rmse"], np.sqrt(2) * REF)
        np.testing.assert_allclose(got["mae"], REF)
        np.testing.assert_allclose(got["bias"], REF)
        self.assertAlmostEqual(got["skill"], 1 - np.sqrt(2))
        self.assertAlmostEqual(got["skill"], got["local_skill"])
        self.assertNotEqual(got["skill"], metrics(pred, y, times, official_hours=False)["skill"])
        y[0, 0, 0, 0] = np.nan
        with self.assertRaises(ValueError):
            metrics(pred, y, times)
        self.assertEqual(metrics(pred, y, times, valid=np.isfinite(y))["count"], [3, 4, 4, 4])
