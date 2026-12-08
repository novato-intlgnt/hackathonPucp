"""Synthetic geometry, protocol and private replay checks for P03."""

from contextlib import closing
from copy import deepcopy
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

import numpy as np
from shapely.geometry import box, mapping

from app.herd_api import server
from app.herds import HerdConflict, HerdStore
from app.planning import EvaluationTimeout, cell_support, characterize, evaluate
from app.planning_store import PlanStore
from app.weather_api import ARTIFACT, Replay

FIRST = "2024-07-30T18:00:00Z"
LAST = "2024-07-30T21:00:00Z"


def uid():
    return str(uuid4())


def forecast():
    values = np.full((2, 2, 3, 4), [50, 273.15, 3, 4], dtype=float)
    values[1, ..., 1] += 10
    values[:, :, 1, 1] += 2
    return SimpleNamespace(id=ARTIFACT, hours=(FIRST, LAST), frames={FIRST: 0, LAST: 1},
                           fields=values, lat_edges=np.arange(3), lon_edges=np.arange(4),
                           metadata={"forecast_id": ARTIFACT, "mode": "historical"})


def spatial(replay, geom, times):
    return characterize(replay, cell_support(replay, geom), times)


def refs(store, geometry):
    _, herd = store.register(dict(id=uid(), name="Sintético"))
    _, zone = store.terrain("zones", dict(id=uid(), name="Sintética", geometry=geometry))
    return {name: {key: item[key] for key in ("id", "version")}
            for name, item in (("herd", herd), ("zone", zone))}


def payload(references):
    return dict(id=uid(), snapshot_id=ARTIFACT,
                alternatives=[{"id": uid(), "from": FIRST, "to": FIRST, **references}])


class MathTests(unittest.TestCase):
    def test_polygon_route_boundary_and_missing(self):
        replay = forecast()
        polygon = mapping(box(-0.1, 0.1, 1.9, 0.9))
        result = spatial(replay, polygon, [FIRST, LAST])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["cells"], [[0, 0], [0, 1]])
        self.assertEqual(result["metrics"]["temperature_c"]["mean"], 6)
        self.assertAlmostEqual(result["metrics"]["temperature_c"]["std"], np.sqrt(26), places=12)
        self.assertEqual(result["metrics"]["wind_speed_m_s"]["mean"], 5)
        self.assertAlmostEqual(result["mean_wind_vector"]["direction_from_deg"], 216.8698976458)
        opposite = forecast()
        opposite.fields[1, ..., 2:] *= -1
        calm = spatial(opposite, polygon, [FIRST, LAST])
        self.assertEqual(calm["metrics"]["wind_speed_m_s"]["mean"], 5)
        self.assertIsNone(calm["mean_wind_vector"]["direction_from_deg"])
        self.assertEqual(result["metrics"]["relative_humidity_pct"]["mean"], 50)
        hole = dict(type="Polygon", coordinates=[box(0, 0, 3, 2).exterior.coords[:],
                                                 box(1, 0.1, 2, 1.9).exterior.coords[:]])
        self.assertEqual(spatial(replay, hole, [FIRST])["cell_count"], 6)
        replay.lon_edges = np.arange(4)
        replay.lat_edges = np.arange(4)
        replay.fields = np.pad(replay.fields, ((0, 0), (0, 1), (0, 0), (0, 0)))
        hole = dict(type="Polygon", coordinates=[box(0, 0, 3, 3).exterior.coords[:],
                                                 box(1, 1, 2, 2).exterior.coords[:]])
        self.assertNotIn([1, 1], spatial(replay, hole, [FIRST])["cells"])
        line = dict(type="LineString", coordinates=[[0.1, 1], [2.9, 1]])
        self.assertEqual(spatial(replay, line, [FIRST])["cell_count"], 6)
        self.assertEqual(spatial(replay, mapping(box(3, 0, 4, 1)), [FIRST])["status"], "no_coverage")
        replay.fields[0, 0, 0, 2] = np.nan
        result = spatial(replay, polygon, [FIRST, "2024-07-31T00:00:00Z"])
        self.assertEqual(result["valid_pairs"], 1)
        self.assertEqual(result["valid_pair_fraction"], 0.25)


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "test.sqlite3"
        self.domain = HerdStore(self.path)
        self.replay = forecast()
        self.references = refs(self.domain, json.loads(json.dumps(mapping(box(0.1, 0.1, 0.9, 0.9)))))
        self.payload = payload(self.references)
        self.plans = PlanStore(self.domain, self.replay)

    def test_preference_threshold_and_determinism(self):
        other = deepcopy(self.payload["alternatives"][0])
        other.update(id=uid(), **{"from": LAST, "to": LAST})
        self.payload["alternatives"].append(other)
        metric = dict(scope="zone", metric="temperature_c", statistic="mean")
        self.payload["preferences"] = [dict(metric, direction="maximize")]
        result = self.plans.execute(self.payload)
        self.assertEqual(result, self.plans.execute(self.payload))
        self.assertEqual(result["comparison"]["selected"], other["id"])
        other["constraints"] = [dict(metric, operator="at_most", limit=9)]
        result = self.plans.execute(self.payload)
        self.assertEqual(result["results"][1]["status"], "constraint_unmet")
        self.assertIsNone(result["comparison"]["selected"])
        other["constraints"] = [dict(metric, scope="route", operator="at_most", limit=9)]
        self.assertEqual(self.plans.execute(self.payload)["results"][1]["rules"][-1]["outcome"], "not_evaluable")
        other["to"] = "2024-07-31T00:00:00Z"
        self.assertEqual(self.plans.execute(self.payload)["results"][1]["status"], "partial")

    def test_route_link_conflict_limits_and_timeout(self):
        _, route = self.domain.terrain("routes", dict(id=uid(), name="Recorrido",
                                                      geometry=dict(type="LineString", coordinates=[[0.1, 0.2], [2.8, 0.2]])))
        option = self.payload["alternatives"][0]
        option["route"] = {"id": route["id"], "version": route["version"]}
        result = self.plans.execute(self.payload)
        self.assertEqual(result["results"][0]["territories"]["route"]["cell_count"], 3)
        with closing(self.domain.connect()) as db:
            inputs = self.plans.resolve(db, [option])
        with self.assertRaises(EvaluationTimeout):
            evaluate(self.replay, [option], inputs, [], deadline=0)
        _, other = self.domain.register(dict(id=uid(), name="Otro"))
        self.domain.edit("routes", route["id"], dict(operation_id=uid(), base_version="1",
                                                     changes={"herd_id": other["id"]}))
        option["route"]["version"] = "2"
        with self.assertRaises(HerdConflict) as context:
            self.plans.execute(self.payload)
        self.assertEqual(context.exception.code, "territory_link_conflict")
        self.payload["alternatives"] *= 9
        with self.assertRaises(ValueError):
            self.plans.execute(self.payload)

    def test_save_after_archive_and_snapshot_loss(self):
        created, saved = self.plans.execute(self.payload, save=True)
        self.assertTrue(created)
        zone = self.references["zone"]
        self.domain.edit("zones", zone["id"], dict(operation_id=uid(), base_version="1", changes={"archived": True}))
        offline = PlanStore(self.domain, None)
        self.assertEqual(offline.get(saved["id"])["evaluation"], saved["evaluation"])
        self.assertFalse(offline.get(saved["id"])["snapshot_available"])
        self.assertFalse(offline.execute(self.payload, save=True)[0])
        with self.assertRaises(HerdConflict) as context:
            self.plans.execute(self.payload)
        self.assertEqual(context.exception.code, "archived_record")
        with closing(self.domain.connect()) as db:
            projection = json.loads(db.execute("SELECT inputs FROM plans").fetchone()[0])
        self.assertEqual(projection[0]["zone"]["geometry"]["type"], "Polygon")

    def test_v2_rollback_and_upgrade(self):
        with self.domain.write() as db:
            db.execute("DROP TABLE plans")  # Convert the disposable fixture to v2.
            for table in ("observed_positions", "observed_segments", "observed_sessions", "observed_receipts"):
                db.execute(f"DROP TABLE {table}")
            db.execute("PRAGMA user_version = 2")

        def fail(db):
            db.execute("CREATE TABLE plans (id TEXT)")
            raise sqlite3.OperationalError("fixture")

        with patch("app.herds.migrate_v3", side_effect=fail), self.assertRaises(sqlite3.OperationalError):
            HerdStore(self.path)
        with closing(self.domain.connect()) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 2)
            self.assertIsNone(db.execute("SELECT name FROM sqlite_schema WHERE name='plans'").fetchone())
        upgraded = HerdStore(self.path)
        self.assertEqual(upgraded.get(self.references["herd"]["id"])["version"], 1)

    def test_v3_migration_preserves_saved_history(self):
        _, saved = self.plans.execute(self.payload, save=True)
        parent = self.references["herd"]["id"]
        with self.domain.write() as db:
            db.execute("DROP INDEX plans_herd_date")
            for table in ("observed_positions", "observed_segments", "observed_sessions", "observed_receipts"):
                db.execute(f"DROP TABLE {table}")
            db.execute("PRAGMA user_version = 3")

        def fail(db):
            db.execute("CREATE INDEX plans_herd_date ON plans(herd_id)")
            raise sqlite3.OperationalError("fixture")

        with patch("app.herds.migrate_v4", side_effect=fail), self.assertRaises(sqlite3.OperationalError):
            HerdStore(self.path)
        with closing(self.domain.connect()) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 3)
            self.assertIsNone(db.execute("SELECT name FROM sqlite_schema WHERE name='plans_herd_date'").fetchone())

        self.domain.edit("herds", parent, dict(operation_id=uid(), base_version=1, changes={"archived": True}))
        upgraded = HerdStore(self.path)
        offline = PlanStore(upgraded, None)
        self.assertEqual(offline.get(saved["id"])["evaluation"], saved["evaluation"])
        summary = offline.list(parent, "", 20)["plans"][0]
        self.assertFalse(summary["snapshot_available"])
        self.assertEqual(summary["forecast_id"], self.payload["snapshot_id"])
        self.assertEqual(summary["zone_id"], self.references["zone"]["id"])
        with closing(upgraded.connect()) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 5)
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_http(self):
        with server(self.domain, 0, self.replay) as http:
            worker = Thread(target=http.serve_forever, daemon=True)
            worker.start()
            base = f"http://127.0.0.1:{http.server_port}/api/v1/plans"

            def call(path="", data=None, **headers):
                data = None if data is None else json.dumps(data).encode()
                req = Request(base + path, data=data, headers={"Content-Type": "application/json", **headers})
                try:
                    response = urlopen(req, timeout=5)
                except HTTPError as error:
                    response = error
                with response:
                    self.assertEqual(response.headers["Cache-Control"], "no-store")
                    return response.status, json.load(response)

            try:
                self.assertEqual(call("/compare", self.payload)[0], 200)
                self.assertEqual(call("/compare", self.payload, Origin="http://example.invalid")[0], 403)
                self.assertEqual(call("/compare", self.payload, Host="example.invalid")[0], 400)
                parent = self.references["herd"]["id"]
                listing = "?herd_id=" + parent
                for bad in ("", "?herd_id=no", listing + "&limit=0", listing + "&limit=101",
                            listing + "&after=no", listing + "&after=" + uid(), listing + "&limit=1&limit=2"):
                    self.assertEqual(call(bad)[0], 422)
                self.assertEqual(call("?herd_id=" + uid())[0], 404)
                self.assertEqual(call(listing), (200, {"plans": [], "next_cursor": None}))
                with patch("app.planning_store.utc_now", return_value="2026-12-08T00:00:00Z"):
                    self.assertEqual(call("", self.payload)[0], 201)
                    second = dict(self.payload, id=uid())
                    self.assertEqual(call("", second)[0], 201)
                first, last = sorted([second["id"], self.payload["id"]], reverse=True)
                page = call(listing + "&limit=1")[1]
                self.assertEqual(page["next_cursor"], first)
                self.assertEqual(page["plans"][0]["id"], first)
                self.assertEqual(set(page["plans"][0]), {"id", "herd_id", "zone_id", "evaluated_at", "from",
                                                        "to", "forecast_id", "status", "snapshot_available"})
                page = call(listing + "&limit=1&after=" + first)[1]
                self.assertEqual(page["plans"][0]["id"], last)
                self.assertIsNone(page["next_cursor"])
                _, unrelated = self.domain.register(dict(id=uid(), name="Otro"))
                self.assertEqual(call("?herd_id=" + unrelated["id"])[1]["plans"], [])
                self.assertEqual(call("?herd_id=" + unrelated["id"] + "&after=" + first)[0], 422)
                self.assertEqual(call("", self.payload)[0], 200)
                self.assertEqual(call("/" + self.payload["id"])[0], 200)
                changed = deepcopy(self.payload)
                changed["alternatives"][0]["herd"]["version"] = 2
                self.assertEqual(call("", changed)[1]["code"], "id_conflict")
                self.assertEqual(call("/compare", changed)[1]["code"], "revision_conflict")
                changed["alternatives"][0]["herd"]["version"] = 1
                changed["snapshot_id"] = "0" * 64
                self.assertEqual(call("/compare", changed)[1]["code"], "snapshot_unavailable")
                changed["alternatives"][0]["to"] = "2024-08-03T00:00:00Z"
                self.assertEqual(call("/compare", changed)[0], 422)
            finally:
                http.shutdown()
                worker.join()


@unittest.skipUnless(os.environ.get("PASTOREO_REPLAY"), "replay privado no configurado")
class PrivateReplayTests(unittest.TestCase):
    def test_m03_snapshot_gaps_and_independent_npz_reference(self):
        path = Path(os.environ["PASTOREO_REPLAY"])
        replay = Replay(path)
        self.assertEqual(replay.id, ARTIFACT)
        self.assertEqual(replay.metadata["model"], "M03@1")
        self.assertEqual(len(replay.hours), 264)
        self.assertTrue(all(replay.metadata[key] is None for key in ("issued_at", "acquired_at", "generated_at")))
        x, y = replay.lon_edges, replay.lat_edges
        inside = mapping(box(replay.lon[0], y[0], replay.lon[2], y[1]))
        partial = mapping(box(x[0] - 0.01, y[0], replay.lon[2], y[1]))
        outside = mapping(box(x[0] - 0.02, y[0], x[0] - 0.01, y[1]))
        line = dict(type="LineString", coordinates=[[replay.lon[0], replay.lat[0]],
                                                     [replay.lon[2], replay.lat[0]]])
        hours = [FIRST, LAST]
        result = spatial(replay, inside, hours)
        with np.load(path, allow_pickle=False) as archive:
            fields = archive["fields"]
            pairs = [fields[replay.frames[hour], 0, column].astype(float) for hour in hours for column in range(3)]
        self.assertEqual(result["cells"], [[0, 0], [0, 1], [0, 2]])
        self.assertEqual(result["status"], "complete")
        temperature = sum(item[1] - 273.15 for item in pairs) / len(pairs)
        wind = sum((item[2] ** 2 + item[3] ** 2) ** 0.5 for item in pairs) / len(pairs)
        self.assertAlmostEqual(result["metrics"]["temperature_c"]["mean"], temperature, places=10)
        self.assertAlmostEqual(result["metrics"]["wind_speed_m_s"]["mean"], wind, places=10)
        self.assertEqual(spatial(replay, partial, hours)["status"], "partial")
        self.assertEqual(spatial(replay, outside, hours)["status"], "no_coverage")
        self.assertEqual(spatial(replay, line, hours)["cell_count"], 3)
        gap = (datetime.fromisoformat(LAST) + timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.assertEqual(spatial(replay, inside, [LAST, gap])["missing_hours"], [gap])
        with TemporaryDirectory() as directory:
            store = HerdStore(Path(directory) / "fixture.sqlite3")
            query = payload(refs(store, json.loads(json.dumps(inside))))
            query["alternatives"].append(dict(query["alternatives"][0], id=uid(), **{"from": LAST, "to": LAST}))
            query["preferences"] = [dict(scope="zone", metric="temperature_c", statistic="mean", direction="maximize")]
            result = PlanStore(store, replay).execute(query)
            self.assertEqual(result["comparison"]["status"], "pareto")
            self.assertEqual(len(result["comparison"]["frontier"]), 1)


if __name__ == "__main__":
    unittest.main()
