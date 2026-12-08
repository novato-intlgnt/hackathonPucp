"""Aggregate herd registration and local SQLite storage."""

from contextlib import closing
from datetime import datetime, UTC
from pathlib import Path
import sqlite3
from uuid import UUID


def herd_id(value: str) -> str:
    if not isinstance(value, str) or len(value) != 36:
        raise ValueError("Se requiere un UUID v4 canónico.")
    parsed = UUID(value)
    if parsed.version != 4 or str(parsed) != value:
        raise ValueError("Se requiere un UUID v4 canónico.")
    return value


def registration(payload: object) -> tuple[str, str, int | None]:
    if not isinstance(payload, dict) or not {"id", "name"} <= payload.keys() <= {"id", "name", "head_count"}:
        raise ValueError("Se requieren id y name. head_count es opcional.")
    name = payload["name"]
    if (not isinstance(name, str) or not 1 <= len(name.strip()) <= 120
            or any(not char.isprintable() for char in name)):
        raise ValueError("El nombre debe contener entre 1 y 120 caracteres imprimibles.")
    count = payload.get("head_count")
    if count is not None and (type(count) is not int or not 0 <= count <= 2_147_483_647):
        raise ValueError("La cantidad debe ser un entero entre 0 y 2147483647 o null.")
    return herd_id(payload["id"]), name.strip(), count


class HerdConflict(Exception):
    pass


class HerdStore:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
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
                db.execute("PRAGMA user_version = 1")
            elif version != 1:
                raise ValueError("Versión SQLite de rebaños incompatible.")

    def connect(self):
        db = sqlite3.connect(self.path, timeout=2)
        db.row_factory = sqlite3.Row
        return db

    def register(self, payload):
        key, name, count = registration(payload)
        now = datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM herds WHERE id = ?", (key,)).fetchone()
            if row is not None:
                if (row["name"], row["head_count"]) != (name, count):
                    raise HerdConflict
                return False, dict(row)
            row = db.execute("""
                INSERT INTO herds (id, name, head_count, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?) RETURNING *
            """, (key, name, count, now, now)).fetchone()
            return True, dict(row)

    def get(self, key):
        with closing(self.connect()) as db:
            row = db.execute("SELECT * FROM herds WHERE id = ?", (herd_id(key),)).fetchone()
            return dict(row) if row is not None else None

    def list(self, after, limit):
        with closing(self.connect()) as db:
            rows = db.execute("""
                SELECT * FROM herds WHERE archived_at IS NULL AND id > ? ORDER BY id LIMIT ?
            """, (after, limit + 1)).fetchall()
            return {
                "herds": [dict(row) for row in rows[:limit]],
                "next_cursor": rows[limit - 1]["id"] if len(rows) > limit else None,
            }
