import unittest

import numpy as np

from hackathonpucp.eda import interpolate, target_masks, temporal


class EDATest(unittest.TestCase):
    def test_missing_lags_and_independent_target_masks(self):
        times = np.array(["2024031000", "2024031001", "2024031003", "2024031100"])
        info = temporal(times)
        self.assertEqual(info["gap_duration_histogram"], {1: 1, 20: 1})
        self.assertEqual(info["windows"][3]["starter_current_repeats"], 6)
        self.assertEqual(info["windows"][3]["asof_without_history"], 3)
        self.assertEqual(info["windows"][3]["complete"], 0)
        masks = target_masks(times)
        self.assertEqual({k: int(v.sum()) for k, v in masks.items()},
                         {"gfs_valid": 4, "D0": 4, "D1": 3, "D2": 1, "D3": 0})

    def test_orientation_and_linear_field(self):
        grid = {"gfs_lats": np.array([2., 0.]), "gfs_lons": np.array([0., 4.]),
                "wrf_lats": np.array([0.5, 1.5]), "wrf_lons": np.array([1., 4.])}
        x = (3*grid["gfs_lats"][:, None] + grid["gfs_lons"])[None, ..., None]
        expected = (3*grid["wrf_lats"][:, None] + grid["wrf_lons"])[None, ..., None]
        np.testing.assert_allclose(interpolate(x, grid), expected)
        grid["wrf_lats"] = np.array([3.])
        with self.assertRaises(ValueError):
            interpolate(x, grid)
