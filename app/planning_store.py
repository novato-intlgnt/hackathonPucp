"""Planning request validation, revision resolution and local plan storage."""

from contextlib import closing
from datetime import datetime, timedelta
import json
import math
import re

from app.herds import HerdConflict, MissingRecord, canonical, herd_id, utc_now
from app.planning import MAX_OPTIONS, MAX_TICKS, METRICS, STEP, evaluate


class SnapshotUnavailable(Exception):
    pass


def fields(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= value.keys() <= set(required) | set(optional):
        raise ValueError("Campos de planificación inválidos.")


def reference(value, herd=False):
    fields(value, ("id", "version"))
    herd_id(value["id"])
    version = value["version"]
    if herd:
        valid = type(version) is int and 0 < version <= 2**63 - 1
    else:
        valid = isinstance(version, str) and re.fullmatch(r"[1-9][0-9]{0,18}", version) and int(version) <= 2**63 - 1
    if not valid:
        raise ValueError("Revisión de planificación inválida.")


def criterion(value, constraint=False):
    common = ("scope", "metric", "statistic")
    fields(value, (*common, "operator", "limit") if constraint else (*common, "direction"))
    if (value["scope"] not in ("zone", "route") or value["metric"] not in METRICS
            or value["statistic"] not in ("min", "max", "mean")):
        raise ValueError("Indicador de planificación inválido.")
    if constraint:
        limit = value["limit"]
        if (value["operator"] not in ("at_most", "at_least") or type(limit) not in (float, int)
                or not -1e6 <= limit <= 1e6 or not math.isfinite(limit)):
            raise ValueError("Límite declarado inválido.")
    elif value["direction"] not in ("minimize", "maximize"):
        raise ValueError("Dirección de preferencia inválida.")


def request(payload, save):
    fields(payload, ("id", "snapshot_id", "alternatives"), ("preferences",))
    herd_id(payload["id"])
    identity = payload["snapshot_id"]
    if not isinstance(identity, str) or not re.fullmatch(r"[0-9a-f]{64}", identity):
        raise ValueError("Se requiere el SHA-256 del snapshot.")
    options = payload["alternatives"]
    if not isinstance(options, list) or not 1 <= len(options) <= (1 if save else MAX_OPTIONS):
        raise ValueError("Cantidad de alternativas fuera del límite.")
    ids = set()
    for option in options:
        fields(option, ("id", "herd", "zone", "from", "to"), ("route", "constraints"))
        key = herd_id(option["id"])
        if key in ids:
            raise ValueError("ID de alternativa repetido.")
        ids.add(key)
        reference(option["herd"], herd=True)
        reference(option["zone"])
        if "route" in option:
            reference(option["route"])
        times = []
        for name in ("from", "to"):
            stamp = option[name]
            if not isinstance(stamp, str) or not re.fullmatch(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00Z", stamp):
                raise ValueError("Se requiere una ventana UTC entre 2000 y 2099.")
            time = datetime.fromisoformat(stamp)
            if time.hour % 3:
                raise ValueError("La ventana debe alinearse a los ticks de tres horas UTC.")
            times.append(time)
        if not timedelta(0) <= times[1] - times[0] < STEP * MAX_TICKS:
            raise ValueError("La ventana admite hasta 24 ticks inclusivos.")
        constraints = option.get("constraints", [])
        if not isinstance(constraints, list) or len(constraints) > 6:
            raise ValueError("Se admiten hasta seis restricciones.")
        for item in constraints:
            criterion(item, constraint=True)
    preferences = payload.get("preferences", [])
    if not isinstance(preferences, list) or len(preferences) > 6:
        raise ValueError("Se admiten hasta seis preferencias.")
    for item in preferences:
        criterion(item)
    keys = [(item["scope"], item["metric"], item["statistic"]) for item in preferences]
    if len(set(keys)) != len(keys):
        raise ValueError("Indicador de preferencia repetido.")
    return options, preferences


class PlanStore:
    def __init__(self, domain, replay):
        self.domain = domain
        self.replay = replay

    def execute(self, payload, save=False):
        options, preferences = request(payload, save)
        if save:
            with self.domain.write() as db:
                row = db.execute("SELECT * FROM plans WHERE id = ?", (payload["id"],)).fetchone()
                if row:
                    if row["request"] != canonical(payload):
                        raise HerdConflict()
                    return False, self.project(row)
                inputs = self.resolve(db, options)
                result = self.result(payload, options, preferences, inputs)
                row = db.execute(
                    "INSERT INTO plans VALUES (?, ?, ?, ?, ?, ?) RETURNING *",
                    (payload["id"], options[0]["herd"]["id"], utc_now(), canonical(payload),
                     canonical(inputs), canonical(result)),
                ).fetchone()
                return True, self.project(row)
        with closing(self.domain.connect()) as db:
            db.execute("BEGIN")
            inputs = self.resolve(db, options)
        return self.result(payload, options, preferences, inputs)

    def result(self, payload, options, preferences, inputs):
        if self.replay is None or self.replay.id != payload["snapshot_id"]:
            raise SnapshotUnavailable
        from app.weather_api import DOMAIN

        result = evaluate(self.replay, options, inputs, preferences)
        result["request"] = payload
        result["snapshot"] = dict(result["snapshot"], domain=DOMAIN, valid_times=list(self.replay.hours))
        return result

    def resolve(self, db, options):
        resolved = []
        records = {}
        for option in options:
            for role, collection in (("herd", "herds"), ("zone", "zones"), ("route", "routes")):
                if role not in option:
                    continue
                ref = option[role]
                key = role, ref["id"]
                if key not in records:
                    records[key] = self.domain.row(db, collection, ref["id"])
                self.domain.require_active(records[key], ref["version"])
            territories = {"zone": records["zone", option["zone"]["id"]]}
            if "route" in option:
                route = records["route", option["route"]["id"]]
                if (route["herd_id"] not in (None, option["herd"]["id"])
                        or route["zone_id"] not in (None, option["zone"]["id"])):
                    raise HerdConflict("territory_link_conflict")
                territories["route"] = route
            resolved.append({role: {field: item[field] for field in ("id", "version", "geometry", "source")}
                             for role, item in territories.items()})
        return resolved

    def list(self, parent, after, limit):
        with closing(self.domain.connect()) as db:
            db.execute("BEGIN")
            self.domain.row(db, "herds", parent)
            boundary = ()
            condition = ""
            if after:
                cursor = db.execute(
                    "SELECT evaluated_at FROM plans WHERE id = ? AND herd_id = ?", (after, parent)
                ).fetchone()
                if cursor is None:
                    raise ValueError("Cursor fuera del listado.")
                condition = "AND (evaluated_at, id) < (?, ?)"
                boundary = (cursor["evaluated_at"], after)
            rows = db.execute(f"""
                SELECT id, herd_id, evaluated_at,
                    json_extract(request, '$.alternatives[0].zone.id') AS zone_id,
                    json_extract(request, '$.alternatives[0].from') AS "from",
                    json_extract(request, '$.alternatives[0].to') AS "to",
                    json_extract(request, '$.snapshot_id') AS forecast_id,
                    json_extract(result, '$.results[0].status') AS status
                FROM plans WHERE herd_id = ? {condition}
                ORDER BY evaluated_at DESC, id DESC LIMIT ?
                """, (parent, *boundary, limit + 1)).fetchall()
        loaded = self.replay.id if self.replay is not None else None
        return {
            "plans": [dict(row, snapshot_available=loaded == row["forecast_id"]) for row in rows[:limit]],
            "next_cursor": rows[limit - 1]["id"] if len(rows) > limit else None,
        }

    def get(self, key):
        with closing(self.domain.connect()) as db:
            row = db.execute("SELECT * FROM plans WHERE id = ?", (herd_id(key),)).fetchone()
        if row is None:
            raise MissingRecord
        return self.project(row)

    def project(self, row):
        result = json.loads(row["result"])
        return dict(id=row["id"], evaluated_at=row["evaluated_at"], evaluation=result,
                    snapshot_available=self.replay is not None and self.replay.id == result["snapshot"]["forecast_id"])
