"""Evaluate archived E04 bundles and past-only ensemble and RH calibrators."""

import argparse
import json
from pathlib import Path
from platform import python_version
from time import perf_counter

import numpy as np
import torch

from hackathonpucp import data_audit, pipeline as p, residual_eval as r, starter_eval as cnn
from phase06_diagnostics import bootstrap, wind


def mix_weight(numerator, denominator):
    return np.clip(np.divide(numerator, denominator, out=np.zeros_like(numerator),
                             where=denominator > 0), 0, 1)


def vapour(fields):
    t = fields[..., 1].astype(np.float64) - 273.15
    es = 611.2 * np.exp(17.67 * t / (t + 243.5))
    return np.clip(fields[..., 0], 0, 100) * es / 100, es


def analyze(data, runs, out, architectures, fold=None, extension=None):
    torch.set_num_threads(4)
    out.mkdir(parents=True, exist_ok=False)
    x, y, dates, grid = p.load_training(data)
    dev, _ = p.fold_masks(dates, "Final")
    x, y, dates = x[dev], y[dev], dates[dev]
    train_hash = data_audit.inventory(data / "train.npz")["sha256"]
    static_hash = data_audit.inventory(data / "static.npz")["sha256"]
    previous = []
    for fold in (fold,) if fold else ("F1", "F2", "F3"):
        fit, val = p.fold_masks(dates, fold)
        times, truth = dates[val], y[val]
        hour = p.utc_hour(times)
        official = hour % 3 == 0
        obs = truth[official]
        bounds = np.quantile(np.hypot(y[fit, ..., 2], y[fit, ..., 3]), [.5, .9])
        strong = np.hypot(obs[..., 2], obs[..., 3]) >= bounds[1]
        sat = obs[..., 0] >= 100
        anchor = np.flatnonzero(val)[12]
        utc = p.hourly_index(dates)
        context = (utc >= utc[anchor] - 3) & (utc <= utc[anchor])
        bundles, predictions, costs, reports = {}, {}, {}, {}
        paths = {"E04": runs / f"phase05-anomaly-{fold}"}
        paths.update({name: runs / f"phase06b-{name}-{fold}" for name in architectures})
        if not architectures or extension is not None:
            paths["calibrated"] = runs / f"phase06-core-E04-calibrated-{fold}"
        for name, path in paths.items():
            model, arrays, config = bundles[name] = cnn.load_bundle(path, "cpu")
            report = reports[name] = json.loads((path / "report.json").read_text(encoding="utf-8"))
            inputs = {key.replace("\\", "/").rsplit("/", 1)[-1]: value["sha256"]
                      for key, value in report["inputs"].items()}
            assert inputs["train.npz"] == train_hash and inputs["static.npz"] == static_hash
            assert config["fold"] == fold and config["epochs"] == 25 and config["seed"] == 0
            if name in architectures:
                control = bundles["E04"][2]
                for key in ("baseline", "processing", "window", "variant", "loss",
                            "seed", "epochs", "batch", "lr", "weight_decay", "scheduler",
                            "checkpoint_selection", "lags", "max_lag_age_hours"):
                    assert config[key] == control[key], key
            raw = predictions[name] = cnn.predict(
                model, cnn.prepare(x, dates, arrays, config)[val], hour,
                cnn.fields(x[val], times, arrays, config), arrays, "cpu")
            for label, flag in (("official_hours", True), ("all_hours", False)):
                scores = cnn.score(raw, truth, times, arrays["wrf_climate"][hour], flag)
                expected = report["metrics"][label]["starter"]
                assert scores["count"] == expected["count"]
                assert scores["coverage"] == expected["coverage"] == [1.] * 4
                for key in ("skill", "rmse", "mae", "bias"):
                    np.testing.assert_allclose(scores[key], expected[key], rtol=1e-6, atol=1e-7)
            costs[name] = {
                "sha256": {f: data_audit.inventory(path / f)["sha256"]
                           for f in ("config.json", "processing.npz", "weights.pt")},
                "bytes": sum((path / f).stat().st_size for f in
                             ("config.json", "processing.npz", "weights.pt")),
            }

        base = predictions["E04"]
        with np.load(runs / f"phase05-diagnostics-{fold}/predictions_raw.npz") as archive:
            np.testing.assert_array_equal(base, archive["cnn_anomaly"])
        climate = bundles["E04"][1]["wrf_climate"][hour]
        variants = {name: ((name,), None) for name in bundles}
        result = {"fold": fold, "train_sha256": train_hash, "static_sha256": static_hash,
                  "bundles": {name: str(path) for name, path in paths.items()},
                  "costs": costs, "wind_thresholds": bounds.tolist(),
                  "calibration_folds": [item["fold"] for item in previous], "metrics": {},
                  "environment": dict(python=python_version(), numpy=np.__version__,
                                      torch=torch.__version__, cpu_threads=torch.get_num_threads()),
                  "source_sha256": data_audit.inventory(Path(__file__))["sha256"]}
        if not architectures or extension is not None:
            other = predictions["calibrated"]
            pair = ("E04", "calibrated")
            result["fixed_weight_calibrated"] = .5
            variants["fixed"] = (pair, result["fixed_weight_calibrated"])
            d = (other[official] - base[official]).astype(np.float64)
            residual = obs - base[official]
            result["error_correlation"] = [
                float(np.corrcoef(-residual[..., i].ravel(), (d[..., i] - residual[..., i]).ravel())[0, 1])
                for i in range(4)]
            rh = base[..., 0]
            bins = np.array([0, 60, 80, 90, 95, 100])
            category = np.searchsorted(bins[1:], rh, side="right")
            e_truth, saturation_pressure = vapour(obs)
            e_pred, _ = vapour(base[official])
            assert np.all(np.isfinite(saturation_pressure) & (saturation_pressure > 0))
            np.testing.assert_allclose(100 * e_truth / saturation_pressure, obs[..., 0], atol=1e-10)
            result["vapour"] = dict(rmse_pa=float(np.sqrt(np.mean((e_pred - e_truth)**2))),
                                    zero_count=int(np.count_nonzero(e_truth == 0)),
                                    below_freezing_fraction=float(np.mean(obs[..., 1] < 273.15)),
                                    temperature_k=[float(obs[..., 1].min()), float(obs[..., 1].max())])
            result["rh_bins"] = []
            counts, sums, saturated = [], [], []
            for i, lower in enumerate([-np.inf, *bins[1:]]):
                selected = category[official] == i
                error = residual[..., 0][selected]
                counts.append(int(error.size))
                sums.append(float(error.sum(dtype=np.float64)))
                saturated.append(int(sat[selected].sum()))
                result["rh_bins"].append(dict(
                    lower=None if i == 0 else float(lower), count=int(error.size),
                    saturated=saturated[-1], error=r.error_summary(-error)))
            result["rh_detection"] = {}
            gfs = p.interpolate(x[val][official], grid)[..., 0]
            for name, feature in (("E04", rh[official]), ("GFS", gfs)):
                for threshold in (90, 95, 100):
                    flag = feature >= threshold
                    tp = np.count_nonzero(flag & sat)
                    result["rh_detection"][f"{name}>={threshold}"] = dict(
                        flagged=int(flag.sum()), precision=tp / int(flag.sum()) if flag.any() else None,
                        recall=tp / int(sat.sum()))
            result["rh_prevalence"] = float(sat.mean())
            variants["clip"] = (("E04",), None)
            result["rh_offsets"] = {}
            if previous:
                w = mix_weight(sum(item["cross"] for item in previous),
                               sum(item["square"] for item in previous))
                variants["learned"] = (pair, w)
                result["calibrated_weights"] = w.tolist()
                n = np.sum([item["counts"] for item in previous], axis=0)
                total = np.sum([item["sums"] for item in previous], axis=0)
                positives = np.sum([item["saturated"] for item in previous], axis=0)
                prior = positives.sum() / n.sum()
                probability = np.divide(positives, n, out=np.full(n.shape, prior),
                                        where=n > 0)
                evaluated = probability[category[official]]
                result["saturation_probability"] = dict(
                    past_probability=probability.tolist(), past_prevalence=float(prior),
                    brier=float(np.mean((evaluated - sat) ** 2)),
                    brier_prior=float(np.mean((prior - sat) ** 2)))
                result["rh_offsets"] = {"rh_constant": [float(total.sum() / n.sum())] * len(n),
                                        "rh_binned": np.divide(total, n, out=np.zeros_like(total),
                                                               where=n > 0).tolist()}
                variants.update({name: (("E04",), None) for name in result["rh_offsets"]})
            previous.append(dict(fold=fold, cross=(d * residual).sum(axis=(0, 1, 2)),
                                 square=(d * d).sum(axis=(0, 1, 2)), counts=counts, sums=sums,
                                 saturated=saturated))

        def combine(name, get):
            members, weight = variants[name]
            raw = get(members[0])
            if weight is not None:
                return raw + (get(members[1]) - raw) * np.asarray(weight, dtype=np.float32)
            if name == "clip" or name.startswith("rh_"):
                raw = raw.copy()
                rh = raw[..., 0]
                offsets = result["rh_offsets"].get(name)
                if offsets is not None:
                    rh += np.asarray(offsets)[np.searchsorted(bins[1:], rh, side="right")]
                np.clip(rh, 0, 100, out=rh)
            return raw

        def single(name):
            model, arrays, config = bundles[name]
            return cnn.predict(model, cnn.prepare(x[context], dates[context], arrays, config)[-1:],
                               hour[12:13], cnn.fields(x[anchor:anchor + 1], times[12:13],
                                                        arrays, config), arrays, "cpu")

        for name, (members, _) in variants.items():
            raw = combine(name, predictions.__getitem__)
            pred = raw[official]
            latency = []
            for iteration in range(35):
                start = perf_counter()
                one = combine(name, single)
                if iteration >= 5:
                    latency.append((perf_counter() - start) * 1000)
            np.testing.assert_allclose(one[0], raw[12], rtol=2e-6, atol=2e-5)
            result["metrics"][name] = dict(
                official=cnn.score(raw, truth, times, climate, True),
                all_hours=cnn.score(raw, truth, times, climate, False),
                strong_uv_rmse=np.sqrt(np.square((pred - obs)[strong, 2:]).mean(axis=0)).tolist(),
                wind=wind(pred, obs, bounds),
                sat_rh=r.error_summary((pred[..., 0] - obs[..., 0])[sat]),
                unsat_rh=r.error_summary((pred[..., 0] - obs[..., 0])[~sat]),
                delta_ci95={days: bootstrap(base[official], pred, obs, times[official], days)
                            for days in (1, 3)},
                latency_ms=np.percentile(latency, [50, 95]).tolist(),
                bundle_bytes=sum(costs[member]["bytes"] for member in members),
                parameters=sum(reports[member]["parameters"] for member in members))
        if extension is not None:
            result["phase07"] = extension(result, predictions, single, x[val], truth, times, grid,
                                           climate, official, strong, context, x, anchor)
        (out / f"{fold}.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("runs", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--fold", choices=("F1", "F2", "F3"))
    parser.add_argument("--architectures", nargs="+", choices=("dilated", "unet"), default=[])
    args = parser.parse_args()
    if args.fold and not args.architectures:
        parser.error("The ensemble and RH calibrators require the preceding folds")
    analyze(**vars(args))
