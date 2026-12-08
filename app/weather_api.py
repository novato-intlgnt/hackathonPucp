"""Read-only local HTTP access to the verified P01 historical replay."""
import argparse
from datetime import datetime
from gzip import compress
from hashlib import file_digest
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
from urllib.parse import parse_qsl, urlsplit

import numpy as np

ARTIFACT = "dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f"
UNITS = {"RH": "%", "T": "K", "U": "m/s", "V": "m/s"}
DOMAIN = "cordillera-blanca"
ROUTE = "/api/v1/forecasts"


def utc(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value):
        raise ValueError("Se requiere una fecha ISO 8601 UTC con segundos y sufijo Z.")
    datetime.fromisoformat(value)
    return value


def edges(axis):
    return np.r_[axis[0] - (axis[1] - axis[0]) / 2,
                 (axis[:-1] + axis[1:]) / 2, axis[-1] + (axis[-1] - axis[-2]) / 2]


class Replay:
    def __init__(self, artifact: Path, expected_sha256=ARTIFACT):
        with artifact.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != expected_sha256:
                raise ValueError("Huella del replay incompatible.")
            stream.seek(0)
            with np.load(stream, allow_pickle=False) as archive:
                self.fields = archive["fields"]
                self.lat = archive["lats"].astype(np.float64)
                self.lon = archive["lons"].astype(np.float64)
                meta = json.loads(archive["metadata"].item())
        self.hours = tuple(map(utc, meta["times"]))
        if (not self.hours or tuple(sorted(set(self.hours))) != self.hours
                or self.fields.shape != (len(self.hours), 70, 35, 4)
                or self.lat.shape != (70,) or self.lon.shape != (35,)
                or not all(np.isfinite(axis).all() and np.all(np.diff(axis) > 0)
                           and np.all(np.abs(axis) <= limit)
                           for axis, limit in ((self.lat, 90), (self.lon, 180)))
                or not np.issubdtype(self.fields.dtype, np.floating)
                or np.isinf(self.fields).any()
                or np.any((self.fields[..., 0] < 0) | (self.fields[..., 0] > 100))
                or np.any(self.fields[..., 1] <= 0)):
            raise ValueError("Arrays físicos incompatibles.")
        source = json.loads(meta["source"])
        if (source["mode"] != "historical" or meta["operational_status"] != "private_replay"
                or source["variables"] != list(UNITS) or source["units"] != list(UNITS.values())):
            raise ValueError("Modo o unidades incompatibles.")
        self.frames = {hour: i for i, hour in enumerate(self.hours)}
        self.lat_edges, self.lon_edges = edges(self.lat), edges(self.lon)
        self.id = expected_sha256
        self.metadata = dict(
            forecast_id=self.id, mode="historical", field_source="ai", model=f"{meta['model']}@{meta['version']}",
            source="Predicción experimental de replay · GFS oficial 2024 (Kaggle)",
            snapshot_id=source["provenance"]["snapshot"], input_hash=meta["input_sha256"],
            artifact_sha256=self.id, manifest_sha256=meta["manifest_sha256"],
            issued_at=source["issued_at"], acquired_at=source["acquired_at"], generated_at=None,
            valid_from=self.hours[0], valid_to=self.hours[-1], freshness="historical",
            coverage="available", unavailable_reason=None, warnings=meta["warnings"], units=UNITS, version="1",
            grid=dict(id="wrf-cordillera-blanca@1", resolution_km=3, crs="EPSG:4326",
                      shape=[70, 35], orientation="south_to_north,west_to_east", topology="rectilinear",
                      bbox=[self.lon[0], self.lat[0], self.lon[-1], self.lat[-1]],
                      cell_bbox=[self.lon_edges[0], self.lat_edges[0], self.lon_edges[-1], self.lat_edges[-1]]),
        )

    def grid(self, hour, bbox, variables):
        west, south, east, north = bbox
        rows = np.flatnonzero((self.lat >= south) & (self.lat <= north))
        cols = np.flatnonzero((self.lon >= west) & (self.lon <= east))
        data = self.fields[self.frames[hour]][np.ix_(rows, cols)]
        return dict(forecast_id=self.id, valid_at=hour,
                    lat=self.lat[rows].tolist(), lon=self.lon[cols].tolist(),
                    lat_edges=self.lat_edges[rows[0]:rows[-1]+2].tolist() if rows.size else [],
                    lon_edges=self.lon_edges[cols[0]:cols[-1]+2].tolist() if cols.size else [],
                    shape=[rows.size, cols.size], mask=np.isfinite(data).all(axis=-1).tolist(),
                    values={name: np.where(np.isnan(data[..., i]), None, data[..., i]).tolist()
                            for i, name in enumerate(UNITS) if name in variables},
                    reason=None if data.size else "El recorte no contiene centros.")

    def point(self, hours, lon, lat):
        inside = (self.lon_edges[0] <= lon <= self.lon_edges[-1]
                  and self.lat_edges[0] <= lat <= self.lat_edges[-1])
        row, col = np.argmin(abs(self.lat - lat)), np.argmin(abs(self.lon - lon))
        series = []
        for hour in hours:
            availability, values, reason = "available", None, None
            if hour not in self.frames:
                availability, reason = "insufficient_context", "Hora sin predicción materializada."
            elif not inside:
                availability, reason = "no_coverage", "Punto fuera del dominio de celdas."
            else:
                data = self.fields[self.frames[hour], row, col]
                if np.isfinite(data).all():
                    values = dict(zip(UNITS, data.tolist()))
                else:
                    availability, reason = "no_coverage", "Celda sin los cuatro campos físicos."
            series.append(dict(valid_at=hour, availability=availability, values=values, reason=reason))
        return dict(forecast_id=self.id, method="nearest_center", series=series,
                    cell=[self.lon[col], self.lat[row]] if inside else None)

    def response(self, target):
        if len(target) > 2048:
            return error(414, "query_too_long", "Consulta demasiado larga.")
        try:
            url = urlsplit(target)
            pairs = parse_qsl(url.query, strict_parsing=True, max_num_fields=6)
            params = dict(pairs)
            if len(params) != len(pairs):
                raise ValueError("Parámetros repetidos.")
            if url.path == ROUTE:
                check_keys(params, {"domain", "mode"}, {"from", "to"})
                hours = self.window(params)
                if params["domain"] != DOMAIN:
                    return error(422, "invalid_domain", "Dominio desconocido.")
                if params["mode"] not in ("historical", "live", "demo"):
                    raise ValueError("Modo desconocido.")
                if params["mode"] != "historical":
                    return error(503, "source_unavailable", "Solo está disponible el replay histórico privado.")
                return 200, {"forecasts": [dict(self.metadata, hours=hours, valid_from=hours[0],
                                              valid_to=hours[-1])] if hours else []}
            prefix = ROUTE + "/" + self.id
            if url.path == prefix + "/point":
                check_keys(params, {"lon", "lat"}, {"valid_at", "from", "to"})
                lon, lat = float(params["lon"]), float(params["lat"])
                if not (-180 <= lon <= 180 and -90 <= lat <= 90):
                    raise ValueError("Coordenadas WGS84 inválidas.")
                if "valid_at" in params and ("from" in params or "to" in params):
                    raise ValueError("Indique una hora o un rango.")
                if "valid_at" not in params and not {"from", "to"} <= params.keys():
                    raise ValueError("Indique una hora o un rango completo.")
                hours = [utc(params["valid_at"])] if "valid_at" in params else self.window(params)
                return 200, self.point(hours, lon, lat)
            if url.path == prefix + "/grid":
                check_keys(params, {"bbox", "valid_at", "variables"})
                west, south, east, north = map(float, params["bbox"].split(","))
                variables = params["variables"].split(",")
                if (not (-180 <= west <= east <= 180 and -90 <= south <= north <= 90)
                        or not set(variables) <= UNITS.keys() or len(set(variables)) != len(variables)):
                    raise ValueError("BBox o variables inválidos.")
                hour = utc(params["valid_at"])
                if hour not in self.frames:
                    return error(404, "hour_unavailable", "Hora sin predicción materializada.")
                return 200, self.grid(hour, (west, south, east, north), variables)
        except ValueError as exc:
            return error(422, "invalid_query", str(exc))
        return error(404, "not_found", "Recurso meteorológico desconocido.")

    def window(self, params):
        start = utc(params["from"]) if "from" in params else self.hours[0]
        end = utc(params["to"]) if "to" in params else self.hours[-1]
        if "from" in params and "to" in params and end < start:
            raise ValueError("Rango temporal invertido.")
        return [hour for hour in self.hours if start <= hour <= end]


def check_keys(params, required, optional=()):
    if not required <= params.keys() or params.keys() - required - set(optional):
        raise ValueError("Parámetros faltantes o desconocidos.")


def error(status, code, detail):
    return status, dict(code=code, detail=detail)


def server(replay, port, origins):
    # shortcut: un servidor loopback de desarrollo, revisar el borde HTTP antes de publicar.
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
                status, reply = error(400, "invalid_host", "Use la dirección loopback del servicio.")
            else:
                status, reply = replay.response(self.path)
            body = json.dumps(reply, allow_nan=False, ensure_ascii=False, separators=(",", ":")).encode()
            encodings = ",".join(self.headers.get_all("Accept-Encoding", []))
            gzip_quality = re.search(
                r"(?:^|,)\s*gzip\s*(?:;\s*q\s*=\s*(0(?:\.\d{0,3})?|1(?:\.0{0,3})?))?\s*(?=,|$)",
                encodings, re.IGNORECASE,
            )
            use_gzip = len(body) >= 1024 and gzip_quality and float(gzip_quality[1] or 1) > 0
            if use_gzip:
                body = compress(body, compresslevel=1, mtime=0)
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Vary", "Origin, Accept-Encoding")
            if use_gzip:
                self.send_header("Content-Encoding", "gzip")
            origin = self.headers.get("Origin")
            if origin in origins:
                self.send_header("Access-Control-Allow-Origin", origin)
            self.end_headers()
            try:
                self.wfile.write(body)
            except ConnectionError:
                return  # El cliente cancela consultas obsoletas al cambiar de hora.

        def log_message(self, *_):
            pass

    return HTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--origin", action="append", default=[])
    args = parser.parse_args()
    try:
        replay = Replay(args.artifact)
    except (OSError, ValueError, KeyError):
        parser.exit(1, "Artefacto histórico ausente, incompatible o sin autorización para P02.\n")
    with server(replay, args.port, args.origin) as http:
        print(f"Replay privado en http://127.0.0.1:{http.server_port}{ROUTE}", flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
