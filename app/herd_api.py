"""Local HTTP foundation for livestock management."""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit

from app.herds import HerdConflict, HerdStore, herd_id

ROUTE = "/api/v1/herds"


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Campos JSON repetidos.")
    return fields


def server(store, port):
    # shortcut: local single-user HTTP, replace or harden the edge before network deployment.
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(5)
            super().setup()

        def do_GET(self):
            self.respond()

        def do_POST(self):
            self.respond()

        def respond(self):
            host = f"127.0.0.1:{self.server.server_port}"
            origins = self.headers.get_all("Origin", [])
            if self.headers.get_all("Host", []) != [host]:
                status, reply = 400, dict(code="invalid_host", detail="Use la dirección loopback.")
            elif origins and origins != [f"http://{host}"]:
                status, reply = 403, dict(code="invalid_origin", detail="Origen no autorizado.")
            else:
                try:
                    status, reply = self.dispatch()
                except RecursionError:
                    status, reply = 422, dict(code="invalid_input", detail="JSON demasiado anidado.")
                except ValueError as exc:
                    status, reply = 422, dict(code="invalid_input", detail=str(exc))
                except HerdConflict:
                    status, reply = 409, dict(code="id_conflict", detail="El ID ya identifica otro registro.")
                except TimeoutError:
                    status, reply = 408, dict(code="request_timeout", detail="Tiempo de lectura agotado.")
                except sqlite3.Error as exc:
                    busy = getattr(exc, "sqlite_errorcode", 0) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
                    status = 503 if busy else 500
                    reply = dict(code="storage_unavailable", detail="Error al acceder al registro local.")
            body = json.dumps(reply, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            if status == 201:
                self.send_header("Location", f"{ROUTE}/{reply['id']}")
            if status == 405:
                self.send_header("Allow", "GET")
            self.end_headers()
            try:
                self.wfile.write(body)
            except (ConnectionError, TimeoutError):
                pass

        def dispatch(self):
            if len(self.path) > 2048:
                raise ValueError("Ruta demasiado larga.")
            target = urlsplit(self.path)
            if target.scheme or target.netloc or target.fragment:
                raise ValueError("Ruta inválida.")
            if self.command == "POST" and target.path == ROUTE:
                if target.query:
                    raise ValueError("El registro no admite parámetros.")
                return self.register()
            if self.command == "GET" and target.path == ROUTE:
                params = parse_qs(target.query, keep_blank_values=True, max_num_fields=2)
                if params.keys() - {"after", "limit"} or any(len(values) != 1 for values in params.values()):
                    raise ValueError("Use after y limit sin repetir parámetros.")
                limit = params.get("limit", ["50"])[0]
                if not re.fullmatch(r"[1-9][0-9]?|100", limit):
                    raise ValueError("limit debe estar entre 1 y 100.")
                after = herd_id(params["after"][0]) if "after" in params else ""
                return 200, store.list(after, int(limit))
            if target.path.startswith(ROUTE + "/") and "/" not in target.path[len(ROUTE) + 1:]:
                if self.command != "GET":
                    return 405, dict(code="method_not_allowed", detail="Use GET.")
                if target.query:
                    raise ValueError("El detalle no admite parámetros.")
                row = store.get(target.path[len(ROUTE) + 1:])
                if row is not None:
                    return 200, row
            return 404, dict(code="not_found", detail="Registro o ruta inexistente.")

        def register(self):
            if self.headers.get_content_type() != "application/json":
                return 415, dict(code="unsupported_media_type", detail="Use application/json UTF-8.")
            lengths = self.headers.get_all("Content-Length", [])
            if "Transfer-Encoding" in self.headers or len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,10}", lengths[0]):
                return 400, dict(code="invalid_length", detail="Se requiere Content-Length válido.")
            size = int(lengths[0])
            if size > 4096:
                return 413, dict(code="payload_too_large", detail="El límite es 4096 bytes.")
            data = self.rfile.read(size)
            if len(data) != size:
                return 400, dict(code="invalid_length", detail="Contenido incompleto.")
            try:
                payload = json.loads(data.decode("utf-8"), object_pairs_hook=unique_fields)
            except (UnicodeError, json.JSONDecodeError):
                raise ValueError("Se requiere JSON UTF-8 válido.") from None
            created, row = store.register(payload)
            return (201 if created else 200), row

        def log_message(self, *_):
            pass

    return HTTPServer(("127.0.0.1", port), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=Path(".local-runs/pastoreo-domain/herds.sqlite3"))
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    try:
        store = HerdStore(args.database)
    except (OSError, sqlite3.Error, ValueError):
        parser.exit(1, "No se pudo abrir o inicializar la base de rebaños.\n")
    with server(store, args.port) as http:
        print(f"Rebaños en http://127.0.0.1:{http.server_port}{ROUTE}", flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
