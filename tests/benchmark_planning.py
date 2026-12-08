"""Local P03 stage timings with the authorized replay and disposable fixtures."""

from datetime import datetime, timedelta
import json
import os
from pathlib import Path
from statistics import median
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
    return result, round(median(timings), 3)


def main():
    path = Path(os.environ["PASTOREO_REPLAY"])
    replay, load_ms = measure(lambda: Replay(path))
    print(json.dumps(dict(snapshot_load_ms=load_ms, resident_arrays_bytes=replay.fields.nbytes)))
    west, east = replay.lon_edges[[0, -1]]
    south, north = replay.lat_edges[[0, -1]]
    first = datetime.fromisoformat(replay.hours[0])
    for positions, count, hours in [(5, 1, 1), (2000, 8, 24)]:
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
            encoded, json_ms = measure(lambda: json.dumps(evaluation))
            saved = dict(request, alternatives=request["alternatives"][:1])
            _, save_ms = measure(lambda: plans.execute(dict(saved, id=uid()), save=True))
            tracemalloc.start()
            plans.execute(request)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            with server(store, 0, replay) as http:
                worker = Thread(target=http.serve_forever, daemon=True)
                worker.start()
                url = f"http://127.0.0.1:{http.server_port}/api/v1/plans/compare"
                body = json.dumps(request).encode()

                def response():
                    with urlopen(Request(url, data=body, headers={"Content-Type": "application/json"})) as stream:
                        return stream.read()

                try:
                    _, http_ms = measure(response)
                finally:
                    http.shutdown()
                    worker.join()
            print(json.dumps(dict(positions=positions, alternatives=count, ticks=hours,
                                  cells=support[0][0].size, spatial_ms=spatial_ms, features_ms=features_ms,
                                  evaluation_with_rules_ms=evaluation_ms, rules_ms=rules_ms,
                                  comparison_ms=comparison_ms, save_one_ms=save_ms, json_ms=json_ms,
                                  http_ms=http_ms, response_bytes=len(encoded), traced_peak_bytes=peak)))


if __name__ == "__main__":
    main()
