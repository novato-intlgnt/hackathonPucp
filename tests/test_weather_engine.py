import sys
import unittest
import json
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(ROOT / "app"), str(ROOT / "experiments"), *sys.path]):
    from weather_engine import CHECKS, FieldStore, FrozenPredictor, WeatherPrediction, digest, registration, verify
    from weather_sources import HOURLY, OpenMeteoProvider


def sample(_url, params):
    hours = ["2026-12-07T00:00", "2026-12-07T02:00"]
    return [
        dict(latitude=float(lat), longitude=float(lon), utc_offset_seconds=0,
             hourly_units=HOURLY.copy(), hourly=dict(time=hours,
                 relative_humidity_2m=[50.0, 51.0], temperature_2m=[0.0, 1.0],
                 wind_speed_10m=[5.0, 5.0], wind_direction_10m=[270.0, 180.0]))
        for lat, lon in zip(params["latitude"].split(","), params["longitude"].split(","))
    ]


class WeatherEngineTest(unittest.TestCase):
    def test_registry_separates_candidates_and_scopes(self):
        self.assertEqual(registration()[0], "M03@1")
        self.assertEqual(registration("M02")[0], "M02@1")
        self.assertEqual(registration("M00@1", candidate=True)[0], "M00@1")
        for model, mode in (("M00", "historical"), ("M03", "live"), ("M03", "demo")):
            with self.assertRaisesRegex(ValueError, "sin aprobación"):
                registration(model, mode)

    def test_registration_checks_evidence_for_selected_version(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = root / "evidence"
            artifact.write_text("reviewed", encoding="utf-8")
            report = root / "report.json"
            report.write_text(json.dumps(dict(model="new@2", mode="historical", manifest_sha256="manifest",
                checks=dict.fromkeys(CHECKS, "pass"),
                evidence=dict.fromkeys(CHECKS, {str(artifact): digest(artifact)}))), encoding="utf-8")
            entry = dict(contract="weather-v1", manifest_sha256="manifest",
                         approvals={"historical": dict(report=str(report), sha256=digest(report))})
            config = root / "registry.json"
            config.write_text(json.dumps(dict(active={"historical": "new@2"}, aliases={},
                                              models={"new@2": entry})), encoding="utf-8")
            self.assertEqual(registration(registry=config)[0], "new@2")
            artifact.write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                registration(registry=config)

    def test_acquisition_keeps_physical_units_and_unknown_cycle(self):
        block = OpenMeteoProvider(request=sample).acquire()
        self.assertEqual(block.fields.shape, (2, 17, 13, 4))
        np.testing.assert_allclose(block.fields[:, 0, 0], [[50, 273.15, 5, 0], [51, 274.15, 0, 5]],
                                   atol=2e-5)
        self.assertEqual(block.missing_times, ("2026-12-07T01:00:00Z",))
        self.assertIsNone(block.cycle)
        self.assertIsNone(block.issued_at)
        self.assertIsNone(block.horizon_hours)
        with self.assertRaises(ValueError):
            block.fields.setflags(write=True)
        with self.assertRaisesRegex(ValueError, "Coordenadas"):
            replace(block, lats=block.lats[::-1])
        with self.assertRaisesRegex(ValueError, "crecientes"):
            replace(block, times=block.times[::-1])

    def test_acquisition_rejects_mismatched_cells(self):
        def incorrect(url, params):
            cells = sample(url, params)
            cells[-1] = dict(cells[-1], longitude=0)
            return cells
        with self.assertRaisesRegex(ValueError, "Celda GFS"):
            OpenMeteoProvider(request=incorrect).acquire()

    def test_acquisition_rejects_time_mismatch(self):
        def incorrect(url, params):
            cells = sample(url, params)
            cells[-1]["hourly"]["time"] = ["2026-12-07T00:00", "2026-12-07T03:00"]
            return cells
        with self.assertRaisesRegex(ValueError, "horas GFS difieren"):
            OpenMeteoProvider(request=incorrect).acquire()

    def test_wrong_snapshot_and_bad_or_missing_file_fail(self):
        block = OpenMeteoProvider(request=sample).acquire()
        adapter = FrozenPredictor.__new__(FrozenPredictor)
        adapter.official = replace(block, mode="historical")
        with self.assertRaisesRegex(ValueError, "snapshot oficial"):
            adapter.predict(block, block.times)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(FileNotFoundError, "Falta dependencia"):
                verify(root, {"weights.pt": "invalid"})
            (root / "weights.pt").write_bytes(b"test")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify(root, {"weights.pt": "invalid"})

    def test_field_store_roundtrip(self):
        block = OpenMeteoProvider(request=sample).acquire()
        result = WeatherPrediction(np.zeros((1, 70, 35, 4)), block.times[:1],
                                   np.linspace(-10.26, -8.40, 70), np.linspace(-78.03, -77.10, 35),
                                   "M03", "1", "manifest", block.fingerprint, block.provenance,
                                   1.0, (), None)
        with TemporaryDirectory() as directory:
            store = FieldStore(Path(directory))
            path = store.save(result)
            self.assertEqual(path, store.save(result))
            with np.load(path, allow_pickle=False) as stored:
                np.testing.assert_array_equal(stored["fields"], result.fields)
                self.assertIn(block.fingerprint, stored["metadata"].item())
