from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from importlib.util import find_spec
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from uuid import uuid4

from app.domain_geometry import geometry
from app.herds import HerdConflict, HerdStore


def uid():
    return str(uuid4())


def edit(base, **changes):
    return dict(operation_id=uid(), base_version=base, changes=changes)


def count(base, observed="2026-12-08T05:00:00-05:00"):
    return dict(id=uid(), kind="count", base_version=base, head_count=0, observed_at=observed)


class DomainStoreTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "synthetic.sqlite3"
        self.store = HerdStore(self.path)
        self.herd = dict(id=uid(), name="Prueba")

    def test_edit_and_count_retries_restore_original_response(self):
        _, original = self.store.register(self.herd)
        key = original["id"]
        rename = edit(1, name="Editado")
        updated = self.store.edit("herds", key, rename)
        event = count(2)
        created, result = self.store.record(key, event)
        self.assertTrue(created)
        self.assertEqual(result["herd"]["version"], 3)
        self.assertEqual(result["herd"]["head_count"], 0)
        self.assertEqual(result["record"]["observed_at"], "2026-12-08T10:00:00.000000Z")
        store = HerdStore(self.path)
        self.assertEqual(store.register(self.herd), (False, original))
        self.assertEqual(store.edit("herds", key, rename), updated)
        self.assertEqual(store.record(key, event), (False, result))
        for request, code in ((event | {"head_count": 9}, "id_conflict"),
                              (count(2), "revision_conflict"),
                              (count(3, "2026-12-08T09:59:59Z"), "observation_out_of_order")):
            with self.assertRaises(HerdConflict) as conflict:
                store.record(key, request)
            self.assertEqual(conflict.exception.code, code)
        with self.assertRaises(HerdConflict) as conflict:
            store.edit("herds", key, rename | {"changes": {"name": "Otro"}})
        self.assertEqual(conflict.exception.code, "id_conflict")
        observation = dict(id=uid(), kind="observation", observed_at="2026-12-07T00:00:00Z", text="Observación")
        self.assertEqual(store.record(key, observation)[1]["herd"], result["herd"])
        first = store.list("", 1, "records", key)
        second = store.list(first["next_cursor"], 1, "records", key)
        self.assertEqual(len(second["records"]), 1)
        self.assertIsNone(second["next_cursor"])
        archived = store.edit("herds", key, edit(3, archived=True))
        self.assertEqual(store.get(key), archived)
        self.assertEqual(store.list("", 50)["herds"], [])
        self.assertEqual(store.record(key, event), (False, result))

    def test_count_rollback_and_concurrent_revision(self):
        self.store.register(self.herd)
        key = self.herd["id"]
        with closing(self.store.connect()) as db, db:
            db.execute("CREATE TRIGGER fail_record BEFORE INSERT ON records BEGIN SELECT RAISE(ABORT, 'synthetic'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.record(key, count(1))
        self.assertEqual(self.store.get(key)["version"], 1)
        self.assertEqual(self.store.list("", 50, "records", key)["records"], [])
        with closing(self.store.connect()) as db, db:
            db.execute("DROP TRIGGER fail_record")

        def change(value):
            try:
                self.store.record(key, count(1) | {"head_count": value})
            except HerdConflict as conflict:
                return conflict.code
            return "created"

        with ThreadPoolExecutor(2) as workers:
            self.assertCountEqual(workers.map(change, [2, 3]), ["created", "revision_conflict"])
        self.assertEqual(self.store.get(key)["version"], 2)
        self.assertEqual(len(self.store.list("", 50, "records", key)["records"]), 1)

    def test_migration_preserves_v1_and_rolls_back_failure(self):
        old = self.path.with_name("v1.sqlite3")
        key = self.herd["id"]
        with closing(sqlite3.connect(old)) as db, db:
            db.execute("""CREATE TABLE herds (
                id TEXT PRIMARY KEY NOT NULL, name TEXT NOT NULL, head_count INTEGER,
                version INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL, archived_at TEXT
            ) STRICT""")
            db.execute("INSERT INTO herds VALUES (?, 'Prueba', NULL, 1, 'date', 'date', NULL)", (key,))
            db.execute("PRAGMA user_version = 1")
        from app.domain_schema import migrate_v2

        def failure(db):
            migrate_v2(db)
            raise sqlite3.OperationalError("synthetic")
        with patch("app.herds.migrate_v2", side_effect=failure), self.assertRaises(sqlite3.OperationalError):
            HerdStore(old)
        with closing(sqlite3.connect(old)) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertIsNone(db.execute("SELECT name FROM sqlite_master WHERE name='zones'").fetchone())
        migrated = HerdStore(old)
        original = migrated.get(key)
        self.assertIsNone(original["head_count"])
        self.assertEqual(migrated.edit("herds", key, edit(1, name="Nuevo"))["version"], 2)
        self.assertEqual(HerdStore(old).register(self.herd), (False, original))

    def test_route_links_versions_and_pagination(self):
        _, herd = self.store.register(self.herd)
        payload = dict(id=uid(), name="Ida y vuelta", herd_id=herd["id"],
                       geometry=dict(type="LineString", coordinates=[[1, 2], [3, 4], [1, 2]]))
        _, route = self.store.terrain("routes", payload)
        self.assertEqual(route["version"], "1")
        self.assertEqual(route["source"], "manual")
        updated = self.store.edit("routes", route["id"], edit("1", herd_id=None))
        self.assertIsNone(updated["herd_id"])
        self.assertEqual(updated["version"], "2")
        self.store.edit("herds", herd["id"], edit(1, archived=True))
        self.assertEqual(self.store.terrain("routes", payload), (False, route))
        with self.assertRaises(HerdConflict) as conflict:
            self.store.terrain("routes", payload | {"id": uid()})
        self.assertEqual(conflict.exception.code, "archived_record")
        self.assertEqual(self.store.list("", 1, "routes")["routes"], [updated])

    def test_invalid_lines(self):
        for pairs in ([], [[1, 2]], [[1, 2], [1, 2]], [[0, 0], [0, 91]],
                      [[0, 0], [True, 1]], [[0, 0], [1e300, 1]], [[0, 0], [float("nan"), 1]],
                      [[179, 0], [-179, 0]], [[0, 0], [1, 1]] * 1001):
            with self.subTest(size=len(pairs)), self.assertRaises(ValueError):
                geometry(dict(type="LineString", coordinates=pairs), "LineString")

    @unittest.skipUnless(find_spec("shapely"), "optional topology profile")
    def test_polygon_topology_and_persistence(self):
        shell = [[0, 0], [0, 8], [8, 8], [8, 0], [0, 0]]
        hole = [[1, 1], [2, 1], [2, 2], [1, 2], [1, 1]]
        payload = dict(id=uid(), name="Pastura", geometry=dict(type="Polygon", coordinates=[shell, hole]))
        _, zone = self.store.terrain("zones", payload)
        self.assertEqual(zone["geometry"]["coordinates"], [shell[::-1], hole[::-1]])
        self.assertEqual(HerdStore(self.path).get(zone["id"], "zones"), zone)
        for rings in ([], [shell[:-1]], [shell, [[x+20, y] for x, y in hole]], [shell, hole, hole],
                      [shell] * 17, [[[0, 0], [3, 3], [0, 3], [3, 0], [0, 0]]]):
            with self.assertRaises(ValueError):
                self.store.terrain("zones", payload | {"geometry": dict(type="Polygon", coordinates=rings)})
        route = dict(id=uid(), name="Vínculo", zone_id=zone["id"],
                     geometry=dict(type="LineString", coordinates=[[1, 2], [3, 4]]))
        _, stored = self.store.terrain("routes", route)
        self.assertEqual(self.store.list("", 1, "routes", zone["id"])["routes"], [stored])
