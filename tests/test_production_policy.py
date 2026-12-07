import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

class ProductionPolicyTest(unittest.TestCase):
    def test_frozen_mixtures_and_midnight_replacement(self):
        runners = Path(__file__).resolve().parents[1] / "experiments"
        with patch.object(sys, "path", [str(runners), *sys.path]):
            from phase08c_production import blend

        rng = np.random.default_rng(42)
        sk02 = rng.normal(size=(3, 2, 2, 4))
        c02, c03 = rng.normal(size=(2, *sk02.shape)).astype("float32")
        midnight = np.array([False, True, False])
        z06 = rng.normal(size=(1, 2, 2, 4))
        m03 = 0.75 * sk02 + 0.125 * c02.astype("float64") + 0.125 * c03.astype("float64")
        m02 = 0.75 * sk02 + 0.25 * c03.astype("float64")
        m03[midnight] = m02[midnight] = z06

        np.testing.assert_array_equal(blend("B", sk02, {"C02": c02, "C03": c03}, midnight, z06), m03)
        np.testing.assert_array_equal(blend("C", sk02, {"C03": c03}, midnight, z06), m02)
