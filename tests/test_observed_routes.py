"""HTTP acceptance and optional synthetic upload timings (OBSERVED_BENCH=1)."""

from contextlib import closing
from datetime import UTC, datetime, timedelta
import gzip
from http.client import HTTPConnection
import json
import os
from pathlib import Path
from random import Random
import socket
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread
from time import perf_counter, sleep
import unittest
from uuid import uuid4

from app.herd_api import server
from app.herds import HerdStore
from app.observed_routes import MAX_GZIP, MAX_JSON, validate


def document(count):
    random = Random(41)
    start = datetime(2026, 12, 8, tzinfo=UTC)
    clock = start
    segments = []
    for index in range(count):
        if index % 137 == 0:
            segments.append(dict(id=str(uuid4()), positions=[]))
        clock += timedelta(milliseconds=random.randrange(3000, 12000))
        received = clock + timedelta(milliseconds=random.randrange(10, 1500))
        point = dict(id=str(uuid4()), acquired_at=iso(clock), received_at=iso(received),
                     coordinates=[-71.6 + random.uniform(-0.025, 0.025), -13.5 + random.uniform(-0.025, 0.025)],
                     accuracy=round(random.uniform(3, 100), 2))
        if index % 3:
            point.update(altitude=None if index % 4 else round(random.uniform(3300, 3800), 2),
                         speed=round(random.uniform(0, 3), 2), heading=round(random.uniform(0, 359), 1))
        segments[-1]["positions"].append(point)
    return dict(id=str(uuid4()), started_at=iso(start), ended_at=iso(received), segments=segments,
                consent=True, schema_version=1, source="device_geolocation", quality_version=1)


def iso(value):
    return value.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def encoded(value):
    return json.dumps(value, separators=(",", ":")).encode()


class ObservedRouteTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "domain.sqlite3"
        self.open()

    def open(self):
        self.http = server(HerdStore(self.path), 0, getattr(self, "replay", None))
        self.thread = Thread(target=self.http.serve_forever, kwargs={"poll_interval": .01}, daemon=True)
        self.thread.start()
        self.addCleanup(self.close)

    def close(self):
        if self.thread.is_alive():
            self.http.shutdown()
            self.thread.join()
            self.http.server_close()

    def request(self, method="POST", suffix="", body=None, encoding=None, length=None):
        conn = HTTPConnection("127.0.0.1", self.http.server_port, timeout=8)
        headers = {"Content-Type": "application/json"}
        if encoding:
            headers["Content-Encoding"] = encoding
        if length is not None:
            headers["Content-Length"] = str(length)
        try:
            conn.request(method, "/api/v1/observed-routes" + suffix, body, headers)
            response = conn.getresponse()
            return response.status, json.loads(response.read())
        finally:
            conn.close()

    def interrupted(self, body, partial):
        address = ("127.0.0.1", self.http.server_port)
        headers = (f"POST /api/v1/observed-routes HTTP/1.1\r\nHost: {address[0]}:{address[1]}\r\n"
                   f"Content-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n")
        with socket.create_connection(address, timeout=5) as conn:
            conn.sendall(headers.encode() + (body[:100] if partial else body))
            conn.shutdown(socket.SHUT_WR)
            if not partial:
                # Wait for acknowledgement on the wire without processing the receipt.
                self.assertTrue(conn.recv(1))

    def test_migration_restart_detail_and_deletion(self):
        self.close()
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO herds VALUES (?, ?, NULL, 1, 'a', 'a', NULL)", (str(uuid4()), "Existing"))
            for table in ("observed_positions", "observed_segments", "observed_sessions", "observed_receipts"):
                db.execute(f"DROP TABLE {table}")
            db.execute("PRAGMA user_version = 4")
        self.open()
        payload = document(138)
        raw = encoded(payload)
        key = "/" + payload["id"]
        status, first = self.request(body=gzip.compress(raw), encoding="gzip")
        self.assertEqual(status, 201)
        self.close()
        self.open()
        self.assertEqual(self.request(body=raw), (200, first))
        self.assertEqual(self.request(body=raw + b" ")[0], 409)
        self.assertEqual(self.request(body=encoded(document(1)))[0], 201)
        _, page = self.request("GET", "?limit=1")
        _, later = self.request("GET", "?after=" + page["next_cursor"])
        self.assertEqual(len(later["sessions"]), 1)
        _, detail = self.request("GET", key + "?offset=136&limit=1")
        self.assertEqual(detail["next_offset"], 137)
        self.assertEqual(detail["positions"][0]["segment_id"], payload["segments"][0]["id"])
        _, detail = self.request("GET", key + "?offset=137")
        self.assertEqual(detail["positions"][0]["segment_id"], payload["segments"][1]["id"])
        deleted = self.request("DELETE", key)
        self.assertEqual(deleted, self.request("DELETE", key))
        self.assertEqual(self.request("GET", key)[0], 404)
        self.assertEqual(self.request(body=raw)[1]["code"], "observed_deleted")
        with closing(sqlite3.connect(self.path)) as db, db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 5)
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(db.execute("SELECT name FROM herds").fetchone()[0], "Existing")
            self.assertEqual(db.execute("SELECT count(*) FROM observed_positions WHERE session_id = ?", (payload["id"],)).fetchone()[0], 0)

    def test_encoding_validation_and_interruption(self):
        payload = document(2)
        raw = encoded(payload)
        self.assertEqual(self.request(body=raw, encoding="br")[0], 415)
        self.assertEqual(self.request(body=gzip.compress(b"x" * (MAX_JSON + 1)), encoding="gzip")[0], 413)
        self.assertEqual(self.request(body=b"", encoding="gzip", length=MAX_GZIP + 1)[0], 413)
        self.assertEqual(self.request(body=gzip.compress(raw) + b"x", encoding="gzip")[0], 422)
        self.assertEqual(self.request(body=encoded(dict(payload, consent=False)))[0], 422)
        self.assertEqual(self.request(body=encoded(dict(payload, herd=dict(id=str(uuid4()), version="1"))))[0], 404)
        store = HerdStore(self.path)
        reference = {"id": str(uuid4()), "name": "QA"}
        store.register(reference)
        self.assertEqual(self.request(body=encoded(dict(payload, herd=dict(id=reference["id"], version="2"))))[1]["code"],
                         "revision_conflict")
        store.edit("herds", reference["id"],
                   dict(operation_id=str(uuid4()), base_version=1, changes={"archived": True}))
        self.assertEqual(self.request(body=encoded(dict(payload, herd=dict(id=reference["id"], version="2"))))[1]["code"],
                         "archived_record")
        self.interrupted(raw, partial=True)
        self.assertEqual(self.request("GET")[1]["sessions"], [])
        self.interrupted(raw, partial=False)
        self.assertEqual(self.request(body=raw)[0], 200)
        payload["id"] = str(uuid4())
        payload["segments"][0]["positions"].reverse()
        self.assertEqual(self.request(body=encoded(payload))[0], 422)

    @unittest.skipUnless(os.environ.get("OBSERVED_BENCH"), "benchmark opcional")
    def test_benchmark(self):
        for count in (360, 2880, 5760, 6000):
            raw = encoded(document(count))
            start = perf_counter()
            zipped = gzip.compress(raw, compresslevel=6)
            compressed = perf_counter()
            list(validate(json.loads(raw)))
            validated = perf_counter()
            status, receipt = self.request(body=zipped, encoding="gzip")
            committed = perf_counter()
            self.assertEqual(status, 201)
            self.assertEqual(self.request(body=zipped, encoding="gzip"), (200, receipt))
            print(f"{count}: {len(raw)} B JSON; {len(zipped)} B gzip; "
                  f"{1000 * (compressed - start):.1f} ms gzip; "
                  f"{1000 * (validated - compressed):.1f} ms JSON+validación; "
                  f"{1000 * (committed - validated):.1f} ms HTTP+SQLite")


    @unittest.skipUnless(os.environ.get("OBSERVED_NETWORK"), "benchmark de red opcional")
    def test_rate_limited_upload(self):
        matrix = os.environ.get("I04_MATRIX")
        from test_planning import forecast, payload, refs
        self.close()
        self.replay = forecast()
        store = HerdStore(self.path)
        references = refs(store, dict(type="Polygon", coordinates=[[[.1, .1], [.9, .1], [.9, .9], [.1, .9], [.1, .1]]]))
        self.plan_body = encoded(payload(references))
        self.open()
        with closing(HTTPConnection("127.0.0.1", self.http.server_port, timeout=5)) as client:
            client.request("POST", "/api/v1/plans", self.plan_body, {"Content-Type": "application/json"})
            reply = client.getresponse()
            self.assertEqual(reply.status, 201, reply.read() if reply.status != 201 else "")
            self.plan_id = json.loads(reply.read())["id"]
        for count in ((360, 2880, 5760, 6000) if matrix else (6000,)):
            for rate in (128, 512, 2000):
                for _ in range(3 if matrix else 1):
                    self.measure_upload(count, rate)

    def measure_upload(self, count, rate):
        raw = encoded(document(count))
        body = gzip.compress(raw, compresslevel=6)
        address = ("127.0.0.1", self.http.server_port)
        conn = HTTPConnection(*address, timeout=10)
        probes = []
        def probe(resource):
            other = HTTPConnection(*address, timeout=35)
            began = perf_counter()
            try:
                comparison = resource == "plans/compare"
                other.request("POST" if comparison else "GET", "/api/v1/" + resource,
                              self.plan_body if comparison else None,
                              {"Content-Type": "application/json"} if comparison else {})
                reply = other.getresponse()
                reply.read()
                probes.append((resource, reply.status, round(1000 * (perf_counter() - began), 1)))
            finally:
                other.close()
        workers = [Thread(target=probe, args=(resource,)) for resource in ("herds", "zones", "plans/" + self.plan_id, "plans/compare")]
        try:
            conn.putrequest("POST", "/api/v1/observed-routes")
            conn.putheader("Content-Type", "application/json")
            conn.putheader("Content-Encoding", "gzip")
            conn.putheader("Content-Length", str(len(body)))
            start = perf_counter()
            conn.endheaders()
            conn.send(body[:1])
            for worker in workers:
                worker.start()
            for offset in range(0, len(body), 4096):
                part = body[offset:offset + 4096]
                deadline = start + (offset + len(part)) / (rate * 125)
                sleep(max(0, deadline - perf_counter()))
                conn.send(part[1:] if offset == 0 else part)
            uploaded = perf_counter()
            response = conn.getresponse()
            receipt = json.loads(response.read())
            elapsed = perf_counter()
            self.assertEqual(response.status, 201)
            self.assertEqual(self.request(body=raw), (200, receipt))
            for worker in workers:
                worker.join()
            self.assertEqual(len(probes), len(workers))
            self.assertTrue(all(status == 200 for _, status, _ in probes), probes)
            print(f"{count} posiciones / {rate} kbps: {len(body)} B; subida {uploaded - start:.3f} s, "
                  f"confirmación posterior {1000 * (elapsed - uploaded):.1f} ms; consultas {sorted(probes)}", flush=True)
        finally:
            conn.close()
