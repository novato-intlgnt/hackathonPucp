"""Local P03 stage timings with the authorized replay and disposable fixtures."""

from concurrent.futures import ThreadPoolExecutor
import gzip
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
from statistics import median, quantiles
from tempfile import TemporaryDirectory
from threading import Thread
from time import perf_counter
import tracemalloc
from urllib.request import Request, urlopen

import numpy as np

from app.planning import apply_rules, compare
from test_planning import (PlanStore, Replay, HerdStore, cell_support, characterize,
                           payload, refs, server, uid)


def measure(func, repeats=5):
    timings = []
    for _ in range(repeats):
        start = perf_counter()
        result = func()
        timings.append((perf_counter() - start) * 1000)
    return result, dict(median=round(median(timings), 3), iqr=[round(x, 3) for x in quantiles(timings)[::2]])


def main():
    path = Path(os.environ["PASTOREO_REPLAY"])
    replay, load_ms = measure(lambda: Replay(path))
    print(json.dumps(dict(snapshot_load_ms=load_ms, resident_arrays_bytes=replay.fields.nbytes)))
    west, east = replay.lon_edges[[0, -1]]
    south, north = replay.lat_edges[[0, -1]]
    first = datetime.fromisoformat(replay.hours[0])
    for positions, count, hours, distinct, routes in [
        (5, 1, 1, False, False), (100, 3, 12, True, True),
        (2000, 8, 24, False, False), (2000, 8, 24, True, False), (2000, 8, 24, True, True),
    ]:
        angles = np.linspace(0, 2 * np.pi, positions - 1, endpoint=False)
        scale = 0.02 if positions == 5 else 0.499
        ring = [[float(x), float(y)] for x, y in zip(
            (west + east) / 2 + scale * (east - west) * np.cos(angles),
            (south + north) / 2 + scale * (north - south) * np.sin(angles), strict=True)]
        geometry = dict(type="Polygon", coordinates=[ring + ring[:1]])
        with TemporaryDirectory() as directory:
            store = HerdStore(Path(directory) / "bench.sqlite3")
            request = payload(refs(store, geometry))
            for index in range(count):
                ticks = [(first + timedelta(hours=3 * (index + offset))).strftime("%Y-%m-%dT%H:%M:%SZ")
                         for offset in range(hours)]
                option = dict(request["alternatives"][0], id=uid(), **{"from": ticks[0], "to": ticks[-1]})
                if distinct and index:
                    shifted = [[float(x - (x - (west + east) / 2) * index / 40), y] for x, y in ring]
                    _, zone = store.terrain("zones", dict(id=uid(), name="Synthetic zone",
                        geometry=dict(type="Polygon", coordinates=[shifted + shifted[:1]])))
                    option["zone"] = {key: zone[key] for key in ("id", "version")}
                if routes:
                    _, route = store.terrain("routes", dict(id=uid(), name="Synthetic route",
                        geometry=dict(type="LineString", coordinates=[
                            [float(west), float(south + (north - south) * index / 10)], [float(east), float(north)]])))
                    option["route"] = {key: route[key] for key in ("id", "version")}
                if index == 0:
                    request["alternatives"][0] = option
                else:
                    request["alternatives"].append(option)
                option["constraints"] = [dict(scope="zone", metric="temperature_c", statistic="mean",
                                              operator="at_most", limit=30)]
            request["preferences"] = [dict(scope="zone", metric="temperature_c", statistic="mean",
                                            direction="maximize")]
            plans = PlanStore(store, replay)
            # Warm GEOS and resident arrays before stage measurements.
            plans.execute(request)
            support, spatial_ms = measure(lambda: cell_support(replay, geometry))
            _, features_ms = measure(lambda: characterize(replay, support, ticks))
            evaluation, evaluation_ms = measure(lambda: plans.execute(request))
            _, comparison_ms = measure(lambda: compare(request["alternatives"], evaluation["results"],
                                                       request["preferences"]))
            _, rules_ms = measure(lambda: [apply_rules(result["status"], result["territories"], option["constraints"])
                                           for option, result in zip(request["alternatives"], evaluation["results"], strict=True)])
            encoded, json_ms = measure(lambda: json.dumps(evaluation, separators=(",", ":")).encode())
            zipped, gzip_ms = measure(lambda: gzip.compress(encoded, compresslevel=1, mtime=0))
            decoded, gunzip_ms = measure(lambda: gzip.decompress(zipped))
            assert decoded == encoded
            saved = dict(request, alternatives=request["alternatives"][:1])
            receipt, save_ms = measure(lambda: plans.execute(dict(saved, id=uid()), save=True))
            tracemalloc.start()
            plans.execute(request)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            with server(store, 0, replay) as http:
                worker = Thread(target=http.serve_forever, daemon=True)
                worker.start()
                url = f"http://127.0.0.1:{http.server_port}/api/v1/plans/compare"
                body = json.dumps(request).encode()

                def response(target=url, data=body, encoding="identity"):
                    with urlopen(Request(target, data=data, headers={
                        "Content-Type": "application/json", "Accept-Encoding": encoding,
                    }), timeout=8) as stream:
                        raw = stream.read()
                        return raw, stream.headers.get("Content-Encoding"), dict(stream.headers)

                base = url.removesuffix("/compare")
                list_url = base + "?herd_id=" + saved["alternatives"][0]["herd"]["id"]
                detail_url = base + "/" + receipt[1]["id"]

                def concurrent():
                    with ThreadPoolExecutor(max_workers=3) as pool:
                        writes = pool.submit(response, base, json.dumps(dict(saved, id=uid())).encode())
                        comparison = pool.submit(response)
                        reading = pool.submit(response, detail_url, None)
                        return [future.result() for future in (writes, comparison, reading)]

                try:
                    _, http_ms = measure(response)
                    _, concurrent_ms = measure(concurrent, 5)
                    sizes = {}
                    for label, target, data in (("compare", url, body), ("detail", detail_url, None), ("list", list_url, None)):
                        raw, _, headers = response(target, data)
                        compressed, encoding, negotiated = response(target, data, "gzip")
                        assert headers["Cache-Control"] == negotiated["Cache-Control"] == "no-store"
                        assert negotiated["Vary"] == "Accept-Encoding"
                        assert int(negotiated["Content-Length"]) == len(compressed)
                        assert (gzip.decompress(compressed) if encoding == "gzip" else compressed) == raw
                        sizes[label] = [len(raw), len(compressed)]
                finally:
                    http.shutdown()
                    worker.join()
            print(json.dumps(dict(positions=positions, alternatives=count, ticks=hours,
                                  distinct=distinct, routes=routes, cells=support[0][0].size, spatial_ms=spatial_ms, features_ms=features_ms,
                                  evaluation_with_rules_ms=evaluation_ms, rules_ms=rules_ms,
                                  comparison_ms=comparison_ms, save_one_ms=save_ms, json_ms=json_ms,
                                  http_ms=http_ms, concurrent_ms=concurrent_ms, gzip_ms=gzip_ms, gunzip_ms=gunzip_ms,
                                  response_bytes=len(encoded), http_sizes=sizes, traced_peak_bytes=peak)))


if __name__ == "__main__":
    main()
