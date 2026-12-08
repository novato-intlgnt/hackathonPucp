"""Observed device sessions, independent of manual routes and weather."""

from contextlib import closing
from datetime import datetime, timedelta
from hashlib import sha256
import json
from math import isfinite
import re

from app.herds import HerdConflict, MissingRecord, canonical, herd_id, utc_now

MAX_JSON = 3 * 1024 * 1024
MAX_GZIP = 768 * 1024
CLOCK_SKEW = timedelta(seconds=5)
OPTIONAL = {"altitude": (None, None), "altitude_accuracy": (0, None),
            "speed": (0, None), "heading": (0, 360)}


def fields(value, required, optional=()):
    if not isinstance(value, dict) or not required <= value.keys() <= required.union(optional):
        raise ValueError("Campos de recorrido inválidos.")


def timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", value
    ):
        raise ValueError("Se requiere fecha UTC con sufijo Z.")
    return datetime.fromisoformat(value)


def number(value, low=None, high=None):
    if (type(value) not in (int, float) or not (-1e308 <= value <= 1e308)
            or not isfinite(value) or (low is not None and value < low)
            or (high is not None and value > high)):
        raise ValueError("Medición fuera de rango.")


def validate(payload):
    fields(payload, {"id", "schema_version", "source", "quality_version", "started_at",
                     "ended_at", "segments", "consent"}, {"herd", "zone"})
    herd_id(payload["id"])
    if (type(payload["schema_version"]) is not int or payload["schema_version"] != 1
            or payload["source"] != "device_geolocation"
            or type(payload["quality_version"]) is not int or payload["quality_version"] != 1
            or payload["consent"] is not True):
        raise ValueError("Versión, fuente o consentimiento inválidos.")
    start, end = map(timestamp, (payload["started_at"], payload["ended_at"]))
    segments = payload["segments"]
    if start > end or not isinstance(segments, list) or not 1 <= len(segments) <= 6000:
        raise ValueError("Ventana o tramos inválidos.")
    for key in ("herd", "zone"):
        if key in payload:
            reference = payload[key]
            fields(reference, {"id", "version"})
            herd_id(reference["id"])
            if not isinstance(reference["version"], str) or not re.fullmatch(r"[1-9][0-9]{0,18}", reference["version"]):
                raise ValueError("Revisión inválida.")
    segment_ids, point_ids = set(), set()
    previous = None
    previous_receipt = start
    for segment_index, segment in enumerate(segments):
        fields(segment, {"id", "positions"})
        segment_id = herd_id(segment["id"])
        positions = segment["positions"]
        if segment_id in segment_ids or not isinstance(positions, list) or not positions:
            raise ValueError("Tramo repetido o vacío.")
        segment_ids.add(segment_id)
        for point in positions:
            fields(point, {"id", "coordinates", "acquired_at", "received_at", "accuracy"}, OPTIONAL)
            point_id = herd_id(point["id"])
            acquired, received = map(timestamp, (point["acquired_at"], point["received_at"]))
            if (point_id in point_ids or len(point_ids) >= 6000 or acquired - received > CLOCK_SKEW or start - acquired > CLOCK_SKEW
                    or not previous_receipt <= received <= end or (previous is not None and acquired <= previous)):
                raise ValueError("Orden, identidad o cantidad de posiciones inválidos.")
            point_ids.add(point_id)
            previous, previous_receipt = acquired, received
            coordinates = point["coordinates"]
            if not isinstance(coordinates, list) or len(coordinates) != 2:
                raise ValueError("Se requiere longitud y latitud.")
            number(coordinates[0], -180, 180)
            number(coordinates[1], -90, 90)
            number(point["accuracy"], 0)
            for key, bounds in OPTIONAL.items():
                if point.get(key) is not None:
                    number(point[key], *bounds)
                    if key == "heading" and point[key] == 360:
                        raise ValueError("El rumbo debe ser menor que 360.")
            yield segment_index, point


class ObservedRoutes:
    def __init__(self, store):
        self.store = store

    def create(self, payload, raw):
        # The same uncompressed UTF-8 body can be retried using either encoding.
        digest = sha256(raw).hexdigest()
        if not isinstance(payload, dict):
            raise ValueError("Se requiere un objeto JSON.")
        key = herd_id(payload.get("id"))
        with self.store.write() as db:
            existing = db.execute("SELECT * FROM observed_receipts WHERE id = ?", (key,)).fetchone()
            if existing:
                if existing["deleted_at"]:
                    raise HerdConflict("observed_deleted")
                if existing["sha256"] != digest:
                    raise HerdConflict()
                return False, self.receipt(existing)
            positions = list(validate(payload))
            for field, collection in (("herd", "herds"), ("zone", "zones")):
                if field not in payload:
                    continue
                reference = payload[field]
                row = self.store.row(db, collection, reference["id"])
                if row is None:
                    raise MissingRecord
                if row["archived_at"]:
                    raise HerdConflict("archived_record")
                if str(row["version"]) != reference["version"]:
                    raise HerdConflict("revision_conflict")
            confirmed = utc_now()
            metadata = {name: value for name, value in payload.items() if name != "segments"}
            db.execute("INSERT INTO observed_receipts VALUES (?, ?, ?, NULL)", (key, digest, confirmed))
            db.execute("INSERT INTO observed_sessions VALUES (?, ?, ?, ?)",
                       (key, canonical(metadata), len(payload["segments"]), len(positions)))
            db.executemany("INSERT INTO observed_segments VALUES (?, ?, ?)",
                           ((key, index, segment["id"]) for index, segment in enumerate(payload["segments"])))
            db.executemany("INSERT INTO observed_positions VALUES (?, ?, ?, ?)",
                           ((key, index, segment, canonical(point))
                            for index, (segment, point) in enumerate(positions)))
            return True, self.receipt(dict(id=key, sha256=digest, confirmed_at=confirmed))

    @staticmethod
    def receipt(row):
        return dict(id=row["id"], version="1", sha256=row["sha256"], confirmed_at=row["confirmed_at"])

    @staticmethod
    def summary(row):
        return dict(**json.loads(row["metadata"]), segment_count=row["segment_count"],
                    position_count=row["position_count"], version="1")

    def list(self, after, limit):
        with closing(self.store.connect()) as db:
            rows = db.execute("SELECT * FROM observed_sessions WHERE id > ? ORDER BY id LIMIT ?",
                              (after, limit + 1)).fetchall()
        return dict(sessions=[self.summary(row) for row in rows[:limit]],
                    next_cursor=rows[limit - 1]["id"] if len(rows) > limit else None)

    def detail(self, key, offset, limit):
        with closing(self.store.connect()) as db, db:
            db.execute("BEGIN")
            row = db.execute("SELECT * FROM observed_sessions WHERE id = ?", (key,)).fetchone()
            if row is None:
                raise MissingRecord
            positions = db.execute("""
                SELECT p.payload, s.segment_id FROM observed_positions p
                JOIN observed_segments s ON s.session_id = p.session_id AND s.ordinal = p.segment
                WHERE p.session_id = ? AND p.ordinal >= ? ORDER BY p.ordinal LIMIT ?
            """, (key, offset, limit + 1)).fetchall()
        return dict(session=self.summary(row),
                    positions=[dict(segment_id=p["segment_id"], **json.loads(p["payload"])) for p in positions[:limit]],
                    next_offset=offset + limit if len(positions) > limit else None)

    def delete(self, key):
        with self.store.write() as db:
            row = db.execute("SELECT deleted_at FROM observed_receipts WHERE id = ?", (key,)).fetchone()
            if row is None:
                raise MissingRecord
            deleted = row["deleted_at"] or utc_now()
            db.execute("PRAGMA secure_delete = ON")
            db.execute("DELETE FROM observed_sessions WHERE id = ?", (key,))
            db.execute("UPDATE observed_receipts SET deleted_at = ?, sha256 = NULL, confirmed_at = NULL WHERE id = ?", (deleted, key))
        return dict(id=key, deleted_at=deleted)
