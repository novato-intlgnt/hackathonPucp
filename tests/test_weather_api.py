from hashlib import file_digest
from gzip import decompress
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.request import Request, urlopen

import numpy as np

from app.weather_api import Replay, ROUTE, server


class WeatherApiTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.file = Path(directory.name) / "fixture.npz"
        self.hours = ["2024-07-02T00:00:00Z", "2024-07-02T06:00:00Z"]
        fields = np.broadcast_to([70., 275., 3., -4.], (2, 70, 35, 4)).copy()
        fields[0, 0, 0, 0] = np.nan
        fields[1, 69, 34, 1] = 280
        metadata = dict(times=self.hours, model="test", version="1", operational_status="private_replay",
                        manifest_sha256="manifest", input_sha256="input", warnings=[], source=json.dumps({
                            "mode": "historical", "issued_at": None, "acquired_at": None,
                            "provenance": {"snapshot": "snapshot"}, "variables": ["RH", "T", "U", "V"],
                            "units": ["%", "K", "m/s", "m/s"],
                        }))
        np.savez(self.file, fields=fields, lats=np.linspace(-10, -8, 70, dtype=np.float32),
                 lons=np.linspace(-78, -77, 35, dtype=np.float32),
                 metadata=json.dumps(metadata))
        with self.file.open("rb") as stream:
            self.replay = Replay(self.file, file_digest(stream, "sha256").hexdigest())
        self.prefix = ROUTE + "/" + self.replay.id

    def test_catalog_provenance_and_fail_closed(self):
        status, result = self.replay.response(ROUTE + "?domain=cordillera-blanca&mode=historical")
        self.assertEqual(status, 200)
        block, = result["forecasts"]
        self.assertEqual(block["hours"], self.hours)
        self.assertEqual(block["freshness"], "historical")
        self.assertEqual(block["artifact_sha256"], self.replay.id)
        self.assertEqual(block["units"], dict(RH="%", T="K", U="m/s", V="m/s"))
        self.assertEqual(self.replay.response(ROUTE + "?domain=cordillera-blanca&mode=live")[0], 503)
        self.assertRaises(ValueError, Replay, self.file)

    def test_grid_axes_mask_single_center_and_validation(self):
        query = self.prefix + "/grid?variables=RH,T,U,V&valid_at="
        status, grid = self.replay.response(query + self.hours[0] + "&bbox=-180,-90,180,90")
        self.assertEqual(status, 200)
        self.assertEqual(grid["shape"], [70, 35])
        self.assertFalse(grid["mask"][0][0])
        self.assertIsNone(grid["values"]["RH"][0][0])
        self.assertEqual(grid["values"]["V"][-1][-1], -4.)
        _, crop = self.replay.response(query + self.hours[1] + "&bbox=-77,-8,-77,-8")
        self.assertEqual(crop["shape"], [1, 1])
        self.assertEqual(crop["lat_edges"], grid["lat_edges"][-2:])
        self.assertEqual(crop["values"]["T"], [[280.]])
        self.assertEqual(self.replay.response(query + self.hours[0] + "&bbox=1,0,0,1")[0], 422)
        self.assertEqual(self.replay.response(query + "2024-07-02T03:00:00Z&bbox=0,0,1,1")[0], 404)

    def test_point_uses_cell_footprint_and_reports_gaps(self):
        lon = self.replay.lon_edges[-1]
        path = self.prefix + f"/point?lon={lon}&lat=-8&valid_at="
        _, result = self.replay.response(path + self.hours[1])
        self.assertEqual(result["cell"], [-77, -8])
        self.assertEqual(result["series"][0]["values"], dict(RH=70., T=280., U=3., V=-4.))
        _, gap = self.replay.response(path + "2024-07-02T03:00:00Z")
        self.assertEqual(gap["series"][0]["availability"], "insufficient_context")
        _, outside = self.replay.response(path.replace(str(lon), "-76") + self.hours[1])
        self.assertEqual(outside["series"][0]["availability"], "no_coverage")

    def test_http_cors(self):
        origin = "http://127.0.0.1:5173"
        with server(self.replay, 0, [origin]) as http:
            thread = Thread(target=http.serve_forever)
            thread.start()
            try:
                path = f"http://127.0.0.1:{http.server_port}{ROUTE}?domain=cordillera-blanca&mode=historical"
                for candidate, expected in ((origin, origin), ("https://example.invalid", None)):
                    with urlopen(Request(path, headers={"Origin": candidate}), timeout=5) as reply:
                        self.assertEqual(reply.headers.get("Access-Control-Allow-Origin"), expected)
                        self.assertEqual(json.load(reply)["forecasts"][0]["hours"], self.hours)
            finally:
                http.shutdown()
                thread.join()


    def test_http_grid_compression_preserves_representation(self):
        with server(self.replay, 0, []) as http:
            thread = Thread(target=http.serve_forever)
            thread.start()
            try:
                url = f"http://127.0.0.1:{http.server_port}{self.prefix}/grid"
                url += f"?valid_at={self.hours[0]}&bbox=-180,-90,180,90&variables=RH,T,U,V"
                with urlopen(Request(url, headers={"Accept-Encoding": "gzip;q=0"}), timeout=5) as reply:
                    self.assertIsNone(reply.headers.get("Content-Encoding"))
                    plain = reply.read()
                with urlopen(Request(url, headers={"Accept-Encoding": "br, gzip;q=0.8"}), timeout=5) as reply:
                    self.assertEqual(reply.headers.get("Content-Encoding"), "gzip")
                    self.assertEqual(reply.headers.get("Vary"), "Origin, Accept-Encoding")
                    encoded = reply.read()
                    self.assertEqual(decompress(encoded), plain)
                    self.assertLess(len(encoded), len(plain))
            finally:
                http.shutdown()
                thread.join()


@unittest.skipUnless(os.environ.get("PASTOREO_REPLAY"), "replay privado no configurado")
class RealReplayTest(unittest.TestCase):
    def test_exact_grid_and_point_against_npz(self):
        path = Path(os.environ["PASTOREO_REPLAY"])
        replay = Replay(path)
        self.assertEqual(replay.metadata["model"], "M03@1")
        self.assertEqual(len(replay.hours), 264)
        times = list(map(datetime.fromisoformat, replay.hours))
        gaps = [(a, b) for a, b in zip(times, times[1:]) if b - a != timedelta(hours=3)]
        self.assertIn((datetime.fromisoformat("2024-07-30T21:00:00Z"),
                       datetime.fromisoformat("2024-08-01T00:00:00Z")), gaps)
        self.assertTrue(all(time.hour % 3 == 0 for time in times))
        self.assertEqual(replay.metadata["grid"]["resolution_km"], 3)
        self.assertTrue(all(replay.metadata[field] is None for field in ("issued_at", "acquired_at", "generated_at")))
        with np.load(path, allow_pickle=False) as source:
            fields = source["fields"]
            gap = replay.hours.index("2024-07-30T21:00:00Z")
            midnight = next(i for i, time in enumerate(times) if time.hour == 0)
            for index in sorted({0, 1, 100, 263, gap, gap + 1, midnight}):
                hour = replay.hours[index]
                grid = replay.grid(hour, [-180, -90, 180, 90], ["RH", "T", "U", "V"])
                np.testing.assert_array_equal(np.stack(list(grid["values"].values()), axis=-1), fields[index])
                np.testing.assert_array_equal(grid["lat"], source["lats"])
                np.testing.assert_array_equal(grid["lon"], source["lons"])
                cold = np.unravel_index(np.argmin(fields[index, ..., 1]), (70, 35))
                hot = np.unravel_index(np.argmax(fields[index, ..., 1]), (70, 35))
                windiest = np.unravel_index(np.argmax(np.hypot(*np.moveaxis(fields[index, ..., 2:], -1, 0))), (70, 35))
                for row, col in [(0, 0), (0, 34), (69, 0), (69, 34), (35, 17), cold, hot, windiest]:
                    result = replay.point([hour], source["lons"][col], source["lats"][row])
                    data = result["series"][0]["values"]
                    np.testing.assert_array_equal(list(data.values()), fields[index, row, col])
                    u, v = fields[index, row, col, 2:]
                    self.assertEqual(np.hypot(data["U"], data["V"]), np.hypot(u, v))
                    self.assertEqual(np.arctan2(-data["U"], -data["V"]), np.arctan2(-u, -v))
