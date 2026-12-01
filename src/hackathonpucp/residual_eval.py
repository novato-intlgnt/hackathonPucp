"""Evaluate fold-local statistical corrections and diagnose development predictions."""

import argparse
import json
from pathlib import Path
import time

import numpy as np
import torch

from hackathonpucp import data_audit, pipeline as p
from hackathonpucp import starter_eval as cnn


def slope(feature, residual, axes):
    feature = feature.astype(np.float64)
    return np.divide(
        np.sum(feature * residual, axis=axes),
        np.maximum(np.sum(feature ** 2, axis=axes), np.finfo(float).tiny),
    )


def relative_elevation(dem):
    padded = np.pad(dem, 4, mode="edge")
    return dem - np.lib.stride_tricks.sliding_window_view(padded, (9, 9)).mean((-2, -1))


def error_summary(error):
    count = len(error)
    return dict(count=count, rmse=np.sqrt(np.mean(error ** 2, axis=0)).tolist() if count else None,
                bias=np.mean(error, axis=0).tolist() if count else None)


def describe(pred, y, times, dem, smooth_delta, conditions, official):
    row = p.utc_hour(times) % 3 == 0 if official else np.ones(len(times), dtype=bool)
    error = pred[row].astype(np.float64) - y[row]
    bias = error.mean(axis=0)
    rmse = np.sqrt(np.mean(error ** 2, axis=0))
    spatial = {}
    for axis, distance in ((1, "north"), (2, "east")):
        # Normalize differences by overall error energy, retaining the physical axes.
        scale = np.mean(error ** 2, axis=(0, 1, 2))
        spatial[distance] = (np.mean(np.diff(error, axis=axis) ** 2, axis=(0, 1, 2)) /
                             np.maximum(scale, np.finfo(float).tiny)).tolist()
    return dict(
        strata={name: error_summary(error[mask[row]]) for name, mask in conditions.items()},
        thermal_slope_k_per_km={
            name: float(slope(np.broadcast_to(smooth_delta, mask[row].shape)[mask[row]],
                              -error[..., 1][mask[row]], None) * 1000)
            for name, mask in conditions.items() if mask[row].any()
        },
        spatial=spatial,
        utc_hour={str(h): error_summary(error[p.utc_hour(times[row]) == h].reshape(-1, 4))
                  for h in np.unique(p.utc_hour(times[row]))},
        elevation_m={f"{lo}-{hi}": error_summary(error[:, (dem >= lo) & (dem < hi)].reshape(-1, 4))
                     for lo, hi in zip((0, 2000, 3000, 4000, 5000), (2000, 3000, 4000, 5000, 10000))},
    ), bias, rmse


def study(data, runs, fold, stage):
    x, y, times, grid = p.load_training(data)
    dev, _ = p.fold_masks(times, "Final")
    x, y, times = x[dev], y[dev], times[dev]
    train, val = p.fold_masks(times, fold)
    fit = p.FittedFold.fit(x, y, times, grid, fold, "D0", "anomaly")
    h = p.utc_hour(times[val])
    target, dates = y[val], times[val]
    climate = fit.wrf_climate[h]
    fit_climate = fit.wrf_climate[p.utc_hour(times[train])]
    fit_anomaly = fit.baseline(x[train], times[train]) - fit_climate
    anomaly = fit.baseline(x[val], dates) - climate
    alpha = slope(fit_anomaly, y[train] - fit_climate, (0, 1, 2)).astype(np.float32)
    dem = grid["dem"]
    delta = relative_elevation(dem)
    # Center on the fitting distribution per hour/cell via the GFS anomaly.
    # This tests a terrain response to weather departures, preserving hourly WRF means.
    terrain_signal = delta * anomaly[..., 1] / p.REF[1]
    fit_signal = delta * fit_anomaly[..., 1] / p.REF[1]
    fit_error = y[train, ..., 1] - fit_climate[..., 1] - fit_anomaly[..., 1]
    gamma = float(slope(fit_signal, fit_error, None))
    base = climate + anomaly
    costs = {}
    predictions = {"climatology": climate, "anomaly": base, "anomaly_calibrated": climate + alpha * anomaly,
                   "interpolation": fit.baseline(x[val], dates, "interpolation")}
    for label, coefficient in (("thermal_fixed", -0.004), ("thermal_calibrated", gamma)):
        corrected = base.copy()
        corrected[..., 1] += coefficient * terrain_signal
        predictions[label] = corrected
    if stage in ("starter", "cnn"):
        bundles = {"starter": runs / f"phase04-E00-{fold}"}
        if stage == "cnn":
            bundles.update({f"cnn_{name}": runs / f"phase05-{name}-{fold}"
                            for name in ("climatology", "anomaly")})
        else:
            predictions = {name: predictions[name] for name in ("climatology", "anomaly")}
        for name, path in bundles.items():
            model, arrays, config = cnn.load_bundle(path, "cpu")
            predictions[name] = cnn.predict(
                model, cnn.prepare(x, times, arrays, config)[val], h,
                cnn.fields(x[val], dates, arrays, config), arrays, "cpu")
            for label, official in (("official_hours", True), ("all_hours", False)):
                report = json.loads((path / "report.json").read_text(encoding="utf-8"))
                assert cnn.score(predictions[name], target, dates, arrays["wrf_climate"][h],
                                 official) == report["metrics"][label]["starter"]
            predictions[name + "_clipped"] = predictions[name].copy()
            predictions[name + "_clipped"][..., 0] = np.clip(predictions[name][..., 0], 0, 100)
            index = np.flatnonzero(val)[12]
            hours = p.hourly_index(times)
            context = (hours >= hours[index] - 3) & (hours <= hours[index])
            source_x, source_times = x[context], times[context]
            durations = []
            for iteration in range(35):
                start = time.perf_counter()
                window = cnn.prepare(source_x, source_times, arrays, config)[-1:]
                baseline = cnn.fields(source_x[-1:], source_times[-1:], arrays, config)
                prediction = cnn.predict(model, window, h[12:13], baseline, arrays, "cpu")
                if iteration >= 5:
                    durations.append((time.perf_counter() - start) * 1000)
            np.testing.assert_allclose(prediction[0], predictions[name][12], rtol=2e-6, atol=2e-5)
            costs[name] = dict(
                raw_context_batch1_latency_ms=dict(zip(("median", "p95"),
                                                       np.percentile(durations, (50, 95)).tolist())),
                bundle_bytes=sum((path / name).stat().st_size
                                 for name in ("weights.pt", "processing.npz", "config.json")),
            )

    speed = np.hypot(target[..., 2], target[..., 3])
    bounds = np.quantile(np.hypot(y[train, ..., 2], y[train, ..., 3]), (0.5, 0.9))
    cool, warm = np.quantile(fit_anomaly[..., 1], (0.1, 0.9))
    conditions = dict(wind_below_p50=speed < bounds[0],
                      wind_p50_to_p90=(speed >= bounds[0]) & (speed < bounds[1]),
                      wind_at_or_above_p90=speed >= bounds[1],
                      rh_below_95=target[..., 0] < 95,
                      rh_95_to_100=(target[..., 0] >= 95) & (target[..., 0] < 100),
                      rh_saturated=target[..., 0] >= 100,
                      gfs_cold=anomaly[..., 1] <= cool,
                      gfs_warm=anomaly[..., 1] >= warm,
                      gfs_central=(anomaly[..., 1] > cool) & (anomaly[..., 1] < warm))
    result = dict(fold=fold, stage=stage, alpha=alpha.tolist(), thermal_fixed=-0.004,
                  thermal_calibrated=gamma, train_hours=int(train.sum()),
                  wind_thresholds=bounds.tolist(), temperature_anomaly_thresholds=[float(cool), float(warm)],
                  source=data_audit.inventory(Path(__file__)),
                  inputs={name: data_audit.inventory(data / name) for name in ("train.npz", "static.npz")},
                  raw_context_cpu_cost=costs, metrics={})
    maps = {}
    for label, official in (("official_hours", True), ("all_hours", False)):
        result["metrics"][label] = {}
        for name, pred in predictions.items():
            result["metrics"][label][name] = cnn.score(pred, target, dates, climate, official)
            detail, bias, rmse = describe(pred, target, dates, dem, delta, conditions, official)
            result["metrics"][label][name]["diagnostics"] = detail
            maps[f"{label}_{name}_bias"] = bias
            maps[f"{label}_{name}_rmse"] = rmse
    raw = {name: predictions[name] for name in costs}
    return result, maps, raw


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("runs", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("fold", choices=("F1", "F2", "F3"))
    parser.add_argument("stage", choices=("statistical", "starter", "cnn"))
    args = parser.parse_args()
    np.testing.assert_array_equal(relative_elevation(np.ones((10, 10))), np.zeros((10, 10)))
    np.testing.assert_allclose(slope(np.array([1., 2.]), np.array([-3., -6.]), None), -3.)
    torch.set_num_threads(4)
    args.out.mkdir(parents=True, exist_ok=False)
    report, spatial_maps, raw_predictions = study(args.data, args.runs, args.fold, args.stage)
    if raw_predictions:
        np.savez_compressed(args.out / "predictions_raw.npz", **raw_predictions)
    np.savez_compressed(args.out / "spatial.npz", **spatial_maps)
    (args.out / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
