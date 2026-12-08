"""Local HTTP API for livestock and declared territories."""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit

from app.domain_geometry import TopologyUnavailable
from app.http_encoding import gzip_response
from app.herds import HerdConflict, HerdStore, MissingRecord, TERRITORIES, herd_id

from app.planning import EvaluationTimeout
from app.planning_store import PlanStore, SnapshotUnavailable

ROUTE = "/api/v1/herds"
PREFIX = "/api/v1/"
RESOURCE = re.compile(r"/api/v1/(herds|zones|routes)(?:/([^/]+)(/records)?)?")
PLANS = re.compile(r"/api/v1/plans(?:/([^/]+))?")
CONFLICTS = {
    "territory_link_conflict": "El recorrido pertenece a otro rebaño o pastura.",
    "id_conflict": "El ID ya identifica otra operación o registro.",
    "revision_conflict": "La revisión base está desactualizada.",
    "archived_record": "El registro está archivado.",
    "observation_out_of_order": "El conteo es anterior al último aceptado.",
}


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Campos JSON repetidos.")
    return fields


def invalid_constant(_):
    raise ValueError("El JSON no admite constantes no finitas.")


def pagination(query, collection, parent):
    allowed = {"after", "limit"}
    if collection == "routes":
        allowed.add("zone_id")
    if collection == "plans":
        allowed.add("herd_id")
    params = parse_qs(query, keep_blank_values=True, max_num_fields=len(allowed), errors="strict")
    if params.keys() - allowed or any(len(values) != 1 for values in params.values()):
        raise ValueError("Parámetros de listado inválidos o repetidos.")
    limit = params.get("limit", ["50"])[0]
    if not re.fullmatch(r"[1-9][0-9]?|100", limit):
        raise ValueError("limit debe estar entre 1 y 100.")
    after = herd_id(params["after"][0]) if "after" in params else ""
    if collection == "plans":
        return after, int(limit), herd_id(params.get("herd_id", [""])[0])
    return after, int(limit), params["zone_id"][0] if "zone_id" in params else parent


def server(store, port, replay=None):
    plans = PlanStore(store, replay)

    # shortcut: local single-user HTTP, replace or harden the edge before network deployment.
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(5)
            super().setup()

        def respond(self):
            host = f"127.0.0.1:{self.server.server_port}"
            origins = self.headers.get_all("Origin", [])
            self.allowed = None
            self.location = None
            self.plan_response = False
            if self.headers.get_all("Host", []) != [host]:
                status, reply = 400, dict(code="invalid_host", detail="Use la dirección loopback.")
            elif origins and origins != [f"http://{host}"]:
                status, reply = 403, dict(code="invalid_origin", detail="Origen no autorizado.")
            else:
                try:
                    status, reply = self.dispatch()
                except RecursionError:
                    status, reply = 422, dict(code="invalid_input", detail="JSON demasiado anidado.")
                except (UnicodeError, json.JSONDecodeError):
                    status, reply = 422, dict(code="invalid_input", detail="Se requiere JSON UTF-8 válido.")
                except ValueError as exc:
                    status, reply = 422, dict(code="invalid_input", detail=str(exc))
                except HerdConflict as exc:
                    status, reply = 409, dict(code=exc.code, detail=CONFLICTS[exc.code])
                except MissingRecord:
                    status, reply = 404, dict(code="not_found", detail="Registro o ruta inexistente.")
                except EvaluationTimeout:
                    status, reply = 503, dict(code="evaluation_timeout", detail="Reduzca las alternativas o la ventana.")
                except SnapshotUnavailable:
                    status, reply = 503, dict(code="snapshot_unavailable", detail="Snapshot histórico no disponible.")
                except TopologyUnavailable:
                    status, reply = 503, dict(code="topology_unavailable", detail="Instale el soporte de topología de pasturas.")
                except TimeoutError:
                    status, reply = 408, dict(code="request_timeout", detail="Tiempo de lectura agotado.")
                except sqlite3.Error as exc:
                    busy = getattr(exc, "sqlite_errorcode", 0) & 255 in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
                    status = 503 if busy else 500
                    reply = dict(code="storage_unavailable", detail="Error al acceder al registro local.")
            body = json.dumps(reply, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
            use_gzip = False
            if self.plan_response and status in (200, 201):
                body, use_gzip = gzip_response(self.headers, body)
            try:
                self.send_response(status)
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                if self.plan_response and status in (200, 201):
                    self.send_header("Vary", "Accept-Encoding")
                if use_gzip:
                    self.send_header("Content-Encoding", "gzip")
                if self.location:
                    self.send_header("Location", self.location)
                if status == 405:
                    self.send_header("Allow", self.allowed)
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(body)
            except (ConnectionError, TimeoutError):
                pass

        do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = do_HEAD = respond

        def dispatch(self):
            if len(self.path) > 2048:
                raise ValueError("Ruta demasiado larga.")
            target = urlsplit(self.path)
            if target.scheme or target.netloc or target.fragment:
                raise ValueError("Ruta inválida.")
            plan = PLANS.fullmatch(target.path)
            if plan:
                self.plan_response = True
                return self.plan(plan[1], target.query)
            match = RESOURCE.fullmatch(target.path)
            if match is None:
                raise MissingRecord
            collection, key, records = match.groups()
            if records:
                if collection != "herds":
                    raise MissingRecord
                collection = "records"
            listing = key is None or records
            self.allowed = "GET, POST" if listing else "GET, PUT"
            if self.command not in self.allowed.split(", "):
                return 405, dict(code="method_not_allowed", detail="Método no permitido.")
            if self.command == "GET" and listing:
                after, limit, parent = pagination(target.query, collection, key)
                return 200, store.list(after, limit, collection, parent)
            if target.query:
                raise ValueError("La operación no admite parámetros.")
            if self.command == "GET":
                row = store.get(key, collection)
                if row is None:
                    raise MissingRecord
                return 200, row
            body_status, payload = self.body(131072 if collection in TERRITORIES else 4096)
            if body_status != 200:
                return body_status, payload
            if self.command == "PUT":
                return 200, store.edit(collection, key, payload)
            if collection == "herds":
                created, row = store.register(payload)
            elif collection == "records":
                created, row = store.record(key, payload)
            else:
                created, row = store.terrain(collection, payload)
            if created and collection != "records":
                self.location = f"{PREFIX}{collection}/{row['id']}"
            return (201 if created else 200), row

        def plan(self, key, query):
            self.allowed = "GET, POST" if key is None else "POST" if key == "compare" else "GET"
            if self.command not in self.allowed.split(", "):
                return 405, dict(code="method_not_allowed", detail="Método no permitido.")
            if key is None and self.command == "GET":
                after, limit, parent = pagination(query, "plans", None)
                return 200, plans.list(parent, after, limit)
            if query:
                raise ValueError("La operación no admite parámetros.")
            if self.command == "GET":
                return 200, plans.get(key)
            status, payload = self.body(32768)
            if status != 200:
                return status, payload
            # Saved requests may still be replayed when the NPZ is unavailable.
            if replay is None and key == "compare":
                raise SnapshotUnavailable
            if key == "compare":
                return 200, plans.execute(payload)
            created, plan = plans.execute(payload, save=True)
            if created:
                self.location = f"{PREFIX}plans/{plan['id']}"
            return (201 if created else 200), plan

        def body(self, limit):
            if self.headers.get_content_type() != "application/json":
                return 415, dict(code="unsupported_media_type", detail="Use application/json UTF-8.")
            lengths = self.headers.get_all("Content-Length", [])
            if "Transfer-Encoding" in self.headers or len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,10}", lengths[0]):
                return 400, dict(code="invalid_length", detail="Se requiere Content-Length válido.")
            size = int(lengths[0])
            if size > limit:
                return 413, dict(code="payload_too_large", detail=f"El límite es {limit} bytes.")
            data = self.rfile.read(size)
            if len(data) != size:
                return 400, dict(code="invalid_length", detail="Contenido incompleto.")
            return 200, json.loads(data.decode("utf-8"), object_pairs_hook=unique_fields, parse_constant=invalid_constant)

        def log_message(self, *_):
            pass

    return HTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=Path(".local-runs/pastoreo-domain/herds.sqlite3"))
    parser.add_argument("--port", type=int, default=8001)
    parser.add_argument("--replay", type=Path, help="NPZ histórico autorizado de M03@1.")
    args = parser.parse_args()
    try:
        store = HerdStore(args.database)
    except (OSError, sqlite3.Error, ValueError):
        parser.exit(1, "No se pudo abrir o inicializar la base de dominio.\n")
    replay = None
    if args.replay:
        try:
            from app.weather_api import Replay

            replay = Replay(args.replay)
        except (ImportError, OSError, ValueError, KeyError):
            parser.exit(1, "No se pudo cargar el replay histórico autorizado.\n")
    with server(store, args.port, replay) as http:
        print(f"Dominio en http://127.0.0.1:{http.server_port}{PREFIX}", flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
