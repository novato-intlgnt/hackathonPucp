from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import uuid4

from app.herd_api import ROUTE, server
from app.herds import HerdStore


class HerdApiTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "herds.sqlite3"
        self.payload = dict(id=str(uuid4()), name="Rebaño de prueba", head_count=0)

    @contextmanager
    def endpoint(self):
        with server(HerdStore(self.path), 0) as http:
            thread = Thread(target=http.serve_forever)
            thread.start()
            try:
                yield f"http://127.0.0.1:{http.server_port}{ROUTE}"
            finally:
                http.shutdown()
                thread.join()

    def request(self, url, payload=None, **headers):
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode() if payload is not None else None
        request = Request(url, body, {"Content-Type": "application/json", **headers})
        try:
            response = urlopen(request, timeout=5)
        except HTTPError as error:
            response = error
        with response:
            return response.status, json.load(response)

    def test_create_retry_pagination_and_restart(self):
        with self.endpoint() as url:
            self.assertEqual(self.request(url), (200, {"herds": [], "next_cursor": None}))
            status, row = self.request(url, self.payload)
            self.assertEqual(status, 201)
            self.assertEqual(row["head_count"], 0)
            self.assertEqual(row["name"], self.payload["name"])
            self.assertEqual(row["version"], 1)
            self.assertRegex(row["created_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
            self.assertEqual(row["created_at"], row["updated_at"])
            self.assertIsNone(row["archived_at"])
            self.assertEqual(self.request(url, self.payload), (200, row))
            self.assertEqual(self.request(url, {**self.payload, "head_count": 1})[0], 409)
            self.assertEqual(self.request(url, dict(id=str(uuid4()), name="Otro"))[0], 201)
            _, page = self.request(url + "?limit=1")
            _, second = self.request(url + "?after=" + page["next_cursor"])
            self.assertEqual(len(second["herds"]), 1)
            self.assertIsNone(second["next_cursor"])
            self.assertLess(page["herds"][0]["id"], second["herds"][0]["id"])
        with self.endpoint() as url:
            self.assertEqual(self.request(url + "/" + row["id"]), (200, row))
            self.assertEqual(self.request(url + "/" + str(uuid4()))[0], 404)

    def test_rejects_invalid_input_and_cross_origin_requests(self):
        with self.endpoint() as url:
            for overrides in (dict(id="bad"), dict(id=self.payload["id"].upper()),
                              dict(name=" "), dict(name="a\u0000b"), dict(head_count=True),
                              dict(head_count=-1), dict(head_count=2**31), dict(extra=1)):
                with self.subTest(overrides=overrides):
                    self.assertEqual(self.request(url, {**self.payload, **overrides})[0], 422)
            self.assertEqual(self.request(url, b'{"id":1,"id":2}')[0], 422)
            self.assertEqual(self.request(url, b"\xff")[0], 422)
            self.assertEqual(self.request(url, b"x" * 4097)[0], 413)
            self.assertEqual(self.request(url, self.payload, Origin="https://example.invalid")[0], 403)
            self.assertEqual(self.request(url, Host="example.invalid")[0], 400)
            self.assertEqual(self.request(url + "?limit=2&limit=2")[0], 422)
            self.assertEqual(self.request(url)[1]["herds"], [])

    def test_concurrent_retry_creates_one_record(self):
        store = HerdStore(self.path)
        with ThreadPoolExecutor(2) as executor:
            first, second = executor.map(store.register, [self.payload, self.payload])
        self.assertEqual({first[0], second[0]}, {True, False})
        self.assertEqual(first[1], second[1])
        self.assertEqual(store.list("", 100)["herds"], [first[1]])

    def test_schema_version_is_checked(self):
        HerdStore(self.path)
        with sqlite3.connect(self.path) as db:
            db.execute("PRAGMA user_version = 2")
        db.close()
        with self.assertRaises(ValueError):
            HerdStore(self.path)
