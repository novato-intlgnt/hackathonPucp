"""Local SQLite repository for herds, territories and management records."""

from contextlib import closing, contextmanager
from datetime import datetime, UTC
import json
from pathlib import Path
import sqlite3
from uuid import UUID

from app.domain_geometry import geometry
from app.domain_records import record_input
from app.domain_schema import migrate_v2, migrate_v3, migrate_v4, migrate_v5

TERRITORIES = {"zones": "Polygon", "routes": "LineString"}
COLLECTIONS = {"herds", "records", *TERRITORIES}


def herd_id(value: str) -> str:
    if not isinstance(value, str) or len(value) != 36:
        raise ValueError("Se requiere un UUID v4 canónico.")
    parsed = UUID(value)
    if parsed.version != 4 or str(parsed) != value:
        raise ValueError("Se requiere un UUID v4 canónico.")
    return value


def name_input(name):
    if (not isinstance(name, str) or not 1 <= len(name.strip()) <= 120
            or any(not char.isprintable() for char in name)):
        raise ValueError("El nombre debe contener entre 1 y 120 caracteres imprimibles.")
    return name.strip()


def registration(payload):
    if not isinstance(payload, dict) or not {"id", "name"} <= payload.keys() <= {"id", "name", "head_count"}:
        raise ValueError("Se requieren id y name. head_count es opcional.")
    count = payload.get("head_count")
    if count is not None and (type(count) is not int or not 0 <= count <= 2_147_483_647):
        raise ValueError("La cantidad debe ser un entero entre 0 y 2147483647 o null.")
    return herd_id(payload["id"]), name_input(payload["name"]), count


def utc_now():
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


class HerdConflict(Exception):
    def __init__(self, code="id_conflict"):
        self.code = code


class MissingRecord(Exception):
    pass


class HerdStore:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.write() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                db.execute("""
                    CREATE TABLE herds (
                        id TEXT PRIMARY KEY NOT NULL,
                        name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 120),
                        head_count INTEGER CHECK(head_count BETWEEN 0 AND 2147483647),
                        version INTEGER NOT NULL DEFAULT 1 CHECK(version > 0),
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        archived_at TEXT
                    ) STRICT
                """)
            if version in (0, 1):
                migrate_v2(db)
                for record in db.execute("SELECT * FROM herds"):
                    original = dict(record)
                    request = {field: original[field] for field in ("id", "name", "head_count")}
                    self.save(db, "create:herds", original["id"], request, original)
            if version in (0, 1, 2):
                migrate_v3(db)
            if version in (0, 1, 2, 3):
                migrate_v4(db)
            if version in (0, 1, 2, 3, 4):
                migrate_v5(db)
            elif version != 5:
                raise ValueError("Versión SQLite de rebaños incompatible.")

    def connect(self):
        db = sqlite3.connect(self.path, timeout=2)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    @contextmanager
    def write(self):
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            yield db

    @staticmethod
    def row(db, collection, key):
        if collection not in COLLECTIONS:
            raise ValueError("Colección inválida.")
        row = db.execute(f"SELECT * FROM {collection} WHERE id = ?", (key,)).fetchone()
        if row is None:
            raise MissingRecord
        return HerdStore.project(row)

    @staticmethod
    def project(row):
        result = dict(row)
        if "geometry" in result:
            result["geometry"] = json.loads(result["geometry"])
            result["version"] = str(result["version"])
        if "kind" in result:
            del result["text" if result["kind"] == "count" else "head_count"]
        return result

    @staticmethod
    def replay(db, scope, key, request):
        row = db.execute("SELECT request, response FROM receipts WHERE scope = ? AND id = ?", (scope, key)).fetchone()
        if row is None:
            return None
        if row["request"] != canonical(request):
            raise HerdConflict()
        return json.loads(row["response"])

    @staticmethod
    def save(db, scope, key, request, response):
        db.execute("INSERT INTO receipts VALUES (?, ?, ?, ?)",
                   (scope, key, canonical(request), canonical(response)))

    def register(self, payload):
        key, name, count = registration(payload)
        return self.create("herds", dict(id=key, name=name, head_count=count))

    def terrain(self, collection, payload):
        required = {"id", "name", "geometry"}
        allowed = required | ({"zone_id", "herd_id"} if collection == "routes" else set())
        if not isinstance(payload, dict) or not required <= payload.keys() <= allowed:
            raise ValueError("Campos territoriales inválidos.")
        values = dict(id=herd_id(payload["id"]), name=name_input(payload["name"]),
                      geometry=geometry(payload["geometry"], TERRITORIES[collection]), source="manual")
        if collection == "routes":
            values.update({field: herd_id(payload[field]) if payload.get(field) is not None else None
                           for field in ("zone_id", "herd_id")})
        return self.create(collection, values)

    def create(self, collection, values):
        scope = f"create:{collection}"
        key = values["id"]
        with self.write() as db:
            previous = self.replay(db, scope, key, values)
            if previous is not None:
                return False, previous
            self.check_links(db, values)
            now = utc_now()
            row = self.insert(db, collection, values | dict(version=1, created_at=now, updated_at=now))
            self.save(db, scope, key, values, row)
            return True, row

    @staticmethod
    def insert(db, collection, values):
        # Identifiers come from fixed repository field sets, never directly from JSON.
        fields = ", ".join(values)
        placeholders = ", ".join("?" for _ in values)
        return HerdStore.project(db.execute(
            f"INSERT INTO {collection} ({fields}) VALUES ({placeholders}) RETURNING *",
            tuple(canonical(value) if field == "geometry" else value for field, value in values.items()),
        ).fetchone())

    @staticmethod
    def check_links(db, changes, current=None):
        for field, collection in (("herd_id", "herds"), ("zone_id", "zones")):
            key = changes.get(field)
            if key is not None and (current is None or current.get(field) != key):
                if HerdStore.row(db, collection, key)["archived_at"] is not None:
                    raise HerdConflict("archived_record")

    def get(self, key, collection="herds"):
        with closing(self.connect()) as db:
            try:
                return self.row(db, collection, herd_id(key))
            except MissingRecord:
                return None

    def list(self, after, limit, collection="herds", parent=None):
        if collection not in COLLECTIONS:
            raise ValueError("Colección inválida.")
        condition = "archived_at IS NULL"
        arguments = ()
        if collection == "records":
            condition = "herd_id = ?"
            arguments = (herd_id(parent),)
        elif collection == "routes" and parent is not None:
            condition += " AND zone_id = ?"
            arguments = (herd_id(parent),)
        with closing(self.connect()) as db:
            if collection == "records":
                self.row(db, "herds", parent)
            rows = db.execute(
                f"SELECT * FROM {collection} WHERE {condition} AND id > ? ORDER BY id LIMIT ?",
                (*arguments, after, limit + 1),
            ).fetchall()
        return {
            collection: [self.project(row) for row in rows[:limit]],
            "next_cursor": rows[limit - 1]["id"] if len(rows) > limit else None,
        }

    def edit(self, collection, key, payload):
        key = herd_id(key)
        if collection not in {"herds", *TERRITORIES}:
            raise ValueError("Colección inválida.")
        if not isinstance(payload, dict) or payload.keys() != {"operation_id", "base_version", "changes"}:
            raise ValueError("Se requieren operation_id, base_version y changes.")
        op = herd_id(payload["operation_id"])
        base, changes = payload["base_version"], payload["changes"]
        if collection == "herds":
            valid_base = type(base) is int and base > 0
        else:
            valid_base = (isinstance(base, str) and 1 <= len(base) <= 19
                          and base.isascii() and base.isdecimal() and base[0] != "0")
        if not valid_base or not isinstance(changes, dict) or not changes:
            raise ValueError("Revisión o cambios inválidos.")
        now = utc_now()
        if changes.keys() == {"archived"} and changes["archived"] is True:
            updates = {"archived_at": now}
        else:
            allowed = {"name"}
            if collection in TERRITORIES:
                allowed.add("geometry")
            if collection == "routes":
                allowed.update(("zone_id", "herd_id"))
            if changes.keys() - allowed:
                raise ValueError("Campos editables inválidos.")
            updates = dict(changes)
            if "name" in changes:
                updates["name"] = name_input(changes["name"])
            if "geometry" in changes:
                updates["geometry"] = geometry(changes["geometry"], TERRITORIES[collection])
            for field in ("zone_id", "herd_id"):
                if changes.get(field) is not None and field in updates:
                    updates[field] = herd_id(changes[field])
        request = dict(collection=collection, id=key, base_version=base,
                       changes=changes if "archived_at" in updates else updates)
        with self.write() as db:
            previous = self.replay(db, "edit", op, request)
            if previous is not None:
                return previous
            current = self.row(db, collection, key)
            self.require_active(current, base)
            self.check_links(db, updates, current)
            row = self.update(db, collection, key, updates, now)
            self.save(db, "edit", op, request, row)
            return row

    @staticmethod
    def require_active(row, base):
        if row["archived_at"] is not None:
            raise HerdConflict("archived_record")
        if base is not None and row["version"] != base:
            raise HerdConflict("revision_conflict")

    @staticmethod
    def update(db, collection, key, changes, now):
        assignments = ", ".join(f"{field} = ?" for field in changes)
        values = tuple(canonical(value) if field == "geometry" else value for field, value in changes.items())
        return HerdStore.project(db.execute(
            f"UPDATE {collection} SET {assignments}, updated_at = ?, version = version + 1 WHERE id = ? RETURNING *",
            (*values, now, key),
        ).fetchone())

    def record(self, key, payload):
        key = herd_id(key)
        values, base = record_input(payload)
        values["id"] = herd_id(values["id"])
        request = values | dict(herd_id=key, base_version=base)
        with self.write() as db:
            previous = self.replay(db, "record", values["id"], request)
            if previous is not None:
                return False, previous
            herd = self.row(db, "herds", key)
            self.require_active(herd, base)
            now = utc_now()
            if values["kind"] == "count":
                latest = db.execute(
                    "SELECT max(observed_at) FROM records WHERE herd_id = ? AND kind = 'count'", (key,),
                ).fetchone()[0]
                if latest is not None and values["observed_at"] < latest:
                    raise HerdConflict("observation_out_of_order")
                herd = self.update(db, "herds", key, {"head_count": values["head_count"]}, now)
            event = self.insert(db, "records", values | dict(herd_id=key, source="manual", created_at=now))
            response = dict(record=event, herd=herd)
            self.save(db, "record", values["id"], request, response)
            return True, response
