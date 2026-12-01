"""Verify archived predictions and diagnose phase-06 runs without the holdout."""

import argparse
import csv
import json
from pathlib import Path
import time

import numpy as np
import torch

from hackathonpucp import data_audit, pipeline as p, residual_eval as r, starter_eval as cnn


def bootstrap(control, candidate, truth, dates, block, replicates=2000):
    days, day_id = np.unique(dates.astype("U8"), return_inverse=True)
    ordinal = np.array([f"{d[:4]}-{d[4:6]}-{d[6:]}" for d in days], dtype="datetime64[D]")
    available = np.arange(len(days))
    blocks = []
    for i in available:
        forward = available[i:i + block]
        consecutive = ordinal[forward] - ordinal[i] == np.arange(len(forward))
        blocks.append(forward[consecutive])
    counts = np.bincount(day_id) * truth.shape[1] * truth.shape[2]

    def daily_sse(pred):
        by_hour = np.square(pred.astype(np.float64) - truth).sum(axis=(1, 2))
        return np.stack([by_hour[day_id == i].sum(0) for i in available])

    sse_control, sse_candidate = daily_sse(control), daily_sse(candidate)
    rng = np.random.default_rng(0)
    differences = []
    for _ in range(replicates):
        if block == 1:
            sampled = rng.choice(available, size=len(days))
        else:
            starts = rng.choice(available, size=len(days))
            sampled = np.concatenate([blocks[i] for i in starts])[:len(days)]
        n = counts[sampled].sum()
        change = np.sqrt(sse_control[sampled].sum(0) / n) - np.sqrt(
            sse_candidate[sampled].sum(0) / n)
        differences.append((change / p.REF).mean())
    return np.percentile(differences, [2.5, 97.5]).tolist()


def wind(pred, truth, bounds):
    u, v = np.moveaxis(truth[..., 2:], -1, 0)
    pu, pv = np.moveaxis(pred[..., 2:], -1, 0)
    speed, forecast_speed = np.hypot(u, v), np.hypot(pu, pv)
    angle = np.rad2deg(np.arctan2(pv * u - pu * v, pu * u + pv * v))
    return {
        name: {
            "speed": r.error_summary((forecast_speed - speed)[selected]),
            "direction_deg": r.error_summary(angle[selected & (speed >= bounds[0]) &
                                                         (speed > 0) & (forecast_speed > 0)]),
        }
        for name, selected in (("all", np.ones(speed.shape, dtype=bool)),
                               ("strong", speed >= bounds[1]))
    }


def analyze(data, runs, out):
    torch.set_num_threads(4)
    out.mkdir(parents=True, exist_ok=False)
    x, y, dates, grid = p.load_training(data)
    development, _ = p.fold_masks(dates, "Final")
    x, y, dates = x[development], y[development], dates[development]
    dem = grid["dem"]
    thermal_feature = r.relative_elevation(dem)
    input_hashes = {name: data_audit.inventory(data / name) for name in data_audit.FILES}
    registry = Path(__file__).with_name("registry.csv")
    with registry.open(newline="", encoding="utf-8") as handle:
        registered = {item["run_id"]: item for item in csv.DictReader(handle)}
    for fold in ("F1", "F2", "F3"):
        fit, val = p.fold_masks(dates, fold)
        truth, vdates = y[val], dates[val]
        hour = p.utc_hour(vdates)
        official = hour % 3 == 0
        bounds = np.quantile(np.hypot(y[fit, ..., 2], y[fit, ..., 3]), [.5, .9])
        wind_speed = np.hypot(truth[..., 2], truth[..., 3])
        conditions = dict(strong=wind_speed >= bounds[1], saturated=truth[..., 0] >= 100)
        archive = runs / f"phase05-diagnostics-{fold}/predictions_raw.npz"
        replay = runs / f"phase06-verification-{fold}/predictions_raw.npz"
        with np.load(archive) as previous, np.load(replay) as current:
            for key in previous.files:
                np.testing.assert_array_equal(previous[key], current[key])
            e04 = current["cnn_anomaly"]
            e00 = current["cnn_climatology"]
        path = runs / f"phase05-anomaly-{fold}"
        _, saved_arrays, config = cnn.load_bundle(path, "cpu")
        anomaly_fit = cnn.fields(x[fit], dates[fit], saved_arrays, config)[..., 1] - (
            saved_arrays["wrf_climate"][p.utc_hour(dates[fit]), ..., 1])
        anomaly = cnn.fields(x[val], vdates, saved_arrays, config)[..., 1] - (
            saved_arrays["wrf_climate"][hour, ..., 1])
        low, high = np.quantile(anomaly_fit, [.1, .9])
        conditions.update(cold=anomaly <= low, warm=anomaly >= high,
                          central=(anomaly > low) & (anomaly < high))
        paths = [runs / f"phase05-climatology-{fold}", path]
        paths += sorted(path for path in runs.glob(f"phase06-*-{fold}")
                        if (path / "weights.pt").exists() and (path / "report.json").exists())
        for path in paths:
            model, arrays, config = cnn.load_bundle(path, "cpu")
            raw = cnn.predict(model, cnn.prepare(x, dates, arrays, config)[val],
                              hour, cnn.fields(x[val], vdates, arrays, config), arrays, "cpu")
            report = json.loads((path / "report.json").read_text(encoding="utf-8"))
            if config.get("compare_selection"):
                epochs = [json.loads(line) for line in
                          (path / "epochs.jsonl").read_text(encoding="utf-8").splitlines()]
                for checkpoint, selection in (
                    (report["best_epoch"], config.get("selection", "local")),
                    (report["alternate_checkpoint"]["epoch"],
                     report["alternate_checkpoint"]["selection"]),
                ):
                    key = "official_skill" if selection == "official" else "starter_local_skill"
                    assert max(epochs, key=lambda epoch: epoch[key])["epoch"] == checkpoint
            recorded_inputs = {name.replace("\\", "/").rsplit("/", 1)[-1]: info
                               for name, info in report["inputs"].items()}
            for name, info in input_hashes.items():
                expected = recorded_inputs[name]
                assert expected["sha256"] == info["sha256"], name
            for label, selected in (("official_hours", True), ("all_hours", False)):
                score = cnn.score(raw, truth, vdates, arrays["wrf_climate"][hour], selected)
                expected = report["metrics"][label]["starter"]
                assert score["count"] == expected["count"]
                assert score["coverage"] == expected["coverage"] == [1.] * len(p.REF)
                for key in ("rmse", "mae", "bias", "skill", "local_skill"):
                    np.testing.assert_allclose(score[key], expected[key], rtol=1e-6, atol=1e-7)
            detail, bias, rmse = r.describe(raw, truth, vdates, dem, thermal_feature,
                                            conditions, True)
            clipped = raw.copy()
            clipped[..., 0] = np.clip(clipped[..., 0], 0, 100)
            index = np.flatnonzero(val)[12]
            utc = p.hourly_index(dates)
            context = (utc >= utc[index] - 3) & (utc <= utc[index])
            durations = []
            for iteration in range(35):
                started = time.perf_counter()
                window = cnn.prepare(x[context], dates[context], arrays, config)[-1:]
                base = cnn.fields(x[index:index + 1], dates[index:index + 1], arrays, config)
                single = cnn.predict(model, window, hour[12:13], base, arrays, "cpu")
                if iteration >= 5:
                    durations.append((time.perf_counter() - started) * 1000)
            np.testing.assert_allclose(single[0], raw[12], atol=2e-5, rtol=2e-6)
            control = e00 if path.name == f"phase05-anomaly-{fold}" else e04
            result = dict(
                detail=detail, wind=wind(raw[official], truth[official], bounds),
                wind_fit_thresholds=bounds.tolist(),
                saturated_bias_clipped=r.error_summary((clipped[..., 0] - truth[..., 0])[
                    conditions["saturated"] & official[:, None, None]])["bias"],
                delta_skill_ci={day: bootstrap(control[official], raw[official], truth[official],
                                               vdates[official], day) for day in (1, 3)},
                bootstrap_reference="E00 seed 0" if path.name == f"phase05-anomaly-{fold}" else "E04 seed 0",
                latency_ms=np.percentile(durations, [50, 95]).tolist(),
                bundle_bytes=sum((path / name).stat().st_size for name in
                                 ("config.json", "processing.npz", "weights.pt")),
                bundle_sha256={name: data_audit.inventory(path / name)["sha256"] for name in
                               ("config.json", "processing.npz", "weights.pt")},
            )
            if path.name.startswith("phase05-"):
                expected = registered[path.name + ":starter"]
                assert result["bundle_sha256"]["weights.pt"] in expected["notes"]
                assert input_hashes["train.npz"]["sha256"] == expected["data_hash"]
            np.savez_compressed(out / f"{path.name}-maps.npz", bias=bias, rmse=rmse)
            (out / f"{path.name}.json").write_text(json.dumps(result, allow_nan=False, indent=2),
                                                   encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("runs", type=Path)
    parser.add_argument("out", type=Path)
    analyze(**vars(parser.parse_args()))
