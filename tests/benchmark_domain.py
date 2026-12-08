"""Synthetic local domain benchmark. Run from the repository root."""

from concurrent.futures import ThreadPoolExecutor
import json
from math import cos, pi, sin
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import tracemalloc
from uuid import uuid4

from app.herds import HerdStore


def sample(results, label, call, *args):
    started = perf_counter_ns()
    response = call(*args)
    results.setdefault(label, []).append((perf_counter_ns() - started) / 1e6)
    return response


def payload():
    return dict(id=str(uuid4()), name="Sintético", head_count=0)


def run(results, size):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "bench.sqlite3"
        store = sample(results, "start", HerdStore, path)
        # A single installation with one first page and a second cursor for each collection.
        ring = [[cos(i * 2 * pi / 1999), sin(i * 2 * pi / 1999)] for i in range(1999)]
        ring.append(ring[0])
        for _ in range(size):
            draft = payload()
            herd = sample(results, "create_herd", store.register, draft)[1]
            key = herd["id"]
            sample(results, "detail", store.get, key)
            sample(results, "edit", store.edit, "herds", key,
                   dict(base_version=1, operation_id=str(uuid4()), changes={"name": "Nuevo"}))
            sample(results, "record_count", store.record, key, dict(
                id=str(uuid4()), kind="count", base_version=2, head_count=3, observed_at="2026-01-01T00:00:00Z"))
            sample(results, "history", store.list, "", 20, "records", key)
            sample(results, "route", store.terrain, "routes", dict(
                id=str(uuid4()), name="Ruta", herd_id=key,
                geometry=dict(type="LineString", coordinates=[[0, 0], [1, 1]])))
            sample(results, "polygon_2000", store.terrain, "zones", dict(
                id=str(uuid4()), name="Pastura", geometry=dict(type="Polygon", coordinates=[ring])))
        for collection in ("herds", "routes", "zones"):
            sample(results, "list_" + collection, store.list, "", 20, collection)
        retry = payload()
        with ThreadPoolExecutor(4) as pool:
            outcomes = sample(results, "four_concurrent_retries", lambda: list(pool.map(store.register, [retry] * 4)))
        assert sum(created for created, _ in outcomes) == 1
        return path.stat().st_size


if __name__ == "__main__":
    timings = {}
    sizes = [run(timings, 25) for _ in range(5)]
    tracemalloc.start()
    run({}, 25)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(json.dumps(dict(
        milliseconds={key: dict(samples=len(values), median=round(median(values), 3),
                                max=round(max(values), 3)) for key, values in timings.items()},
        database_bytes=sizes, peak_traced_python_bytes=peak,
    ), indent=2))
