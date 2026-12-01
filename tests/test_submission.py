import unittest

import numpy as np
import pandas as pd

from hackathonpucp.submission import COLUMNS, align


class SubmissionAlignment(unittest.TestCase):
    def test_official_selection_preserves_template_order(self):
        times = np.array(["2024070200", "2024070201", "2024070203"])
        predictions = np.arange(24).reshape(3, 1, 2, 4)
        ids = ["2024070203_00_01", "2024070200_00_00",
               "2024070203_00_00", "2024070200_00_01"]
        template = pd.DataFrame({"id": ids} | dict.fromkeys(COLUMNS[1:], "unused"))
        aligned_ids, values = align(template, predictions, times)
        self.assertEqual(aligned_ids.tolist(), ids)
        np.testing.assert_array_equal(values, predictions[[2, 0, 2, 0], 0, [1, 0, 0, 1]])
        for invalid in ("2024070201_00_01", ids[-1], "2024070203_00_02"):
            template.loc[0, "id"] = invalid
            with self.assertRaises(ValueError):
                align(template, predictions, times)
