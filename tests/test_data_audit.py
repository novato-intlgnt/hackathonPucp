"""Synthetic checks for audit counters. No competition inputs."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from hackathonpucp.data_audit import numeric, repeated_frames, sample_quality, time_quality


class AuditTests(unittest.TestCase):
    def test_time_gaps_and_duplicates(self):
        result = time_quality(["2024022903", "2024022900", "2024022900"])
        self.assertEqual(result["duplicate_excess"], 1)
        self.assertEqual(result["descending_pairs"], 1)
        self.assertEqual(result["missing_hours"], 2)
        self.assertEqual(result["starter_fallbacks"], {1: 3, 2: 3})

    def test_numeric_and_repeated_frames(self):
        field = np.array([0.0, np.nan, np.inf, -np.inf])
        self.assertEqual(numeric(field), {"nan": 1, "posinf": 1, "neginf": 1, "min": 0, "max": 0})
        self.assertEqual(repeated_frames(np.stack([field, field]), ["t0", "t1"]), [["t0", "t1"]])

    def test_csv_missing_duplicate_and_malformed_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample_submission.csv"
            sample.write_text(
                "id,RH,T,U,V\n2024022900_00_00,,290,inf,x\n"
                "2024022900_00_00,0,290,1,2\ninvalid\n",
                encoding="utf-8",
            )
            result = sample_quality(sample, ["2024022900"], (1, 2))
        self.assertEqual(result["missing_expected_ids"], 1)
        self.assertEqual(result["counts"]["duplicate_ids"], 1)
        self.assertEqual(result["counts"]["wrong_width"], 1)
        self.assertEqual(result["counts"]["order_mismatches"], 1)
        self.assertEqual(result["missing_numeric_fields"]["RH"], 1)
        self.assertEqual(result["invalid_numeric_fields"]["V"], 1)
        self.assertEqual(result["channels"]["U"]["posinf"], 1)
