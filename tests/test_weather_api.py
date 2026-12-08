from hashlib import file_digest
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


@unittest.skipUnless(os.environ.get("PASTOREO_REPLAY"), "replay privado no configurado")
class RealReplayTest(unittest.TestCase):
    def test_exact_grid_and_point_against_npz(self):
        path = Path(os.environ["PASTOREO_REPLAY"])
        replay = Replay(path)
        self.assertEqual(replay.metadata["model"], "M03@1")
        with np.load(path, allow_pickle=False) as source:
            fields = source["fields"]
            for index in (0, 1, 100, 263):
                hour = replay.hours[index]
                grid = replay.grid(hour, [-180, -90, 180, 90], ["RH", "T", "U", "V"])
                np.testing.assert_array_equal(np.stack(list(grid["values"].values()), axis=-1), fields[index])
                np.testing.assert_array_equal(grid["lat"], source["lats"])
                np.testing.assert_array_equal(grid["lon"], source["lons"])
                peak = np.unravel_index(np.argmax(fields[index, ..., 1]), (70, 35))
                for row, col in [(0, 0), (69, 34), (35, 17), peak]:
                    result = replay.point([hour], source["lons"][col], source["lats"][row])
                    data = result["series"][0]["values"]
                    np.testing.assert_array_equal(list(data.values()), fields[index, row, col])
                    u, v = fields[index, row, col, 2:]
                    self.assertEqual(np.hypot(data["U"], data["V"]), np.hypot(u, v))
                    self.assertEqual(np.arctan2(-data["U"], -data["V"]), np.arctan2(-u, -v))
