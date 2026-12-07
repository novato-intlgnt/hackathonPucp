"""Evaluate fixed and chronological variable-weight ensembles on 08B development folds."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from phase08b_refit import (
    E16, FULL, MIX4, NEURAL_CONFIG, PROTOCOL, ROOT, audit, bootstrap, load_fit,
    p, read, validate_run, write,
)

D_WEIGHTS = {
    "D01": {"B": .5, "W02": .5},
    "D02": {"B": .5, "W01": .5},
    "D03": {"B": .5, "W01": .25, "W02": .25},
}
MATCHED = {
    "W01": "E04", "W02": "W01", "W03": "W01",
    "TC03": "W02", "TC06": "TC03", "TC12": "TC06",
    "CL03": "TC03", "CL06": "TC06",
}
PRIOR = np.array(list(FULL.values()))
REGULARIZATION = .1


def analog_fields(x, y, dates, fit, outer, grid):
    """Fixed k=8 and PCA rank 16, with scales and basis fit on the prefix."""
    fitted = p.FittedFold.fit(x[fit], y[fit], dates[fit], grid, None)
    if max(dates[fit]) >= min(dates[outer]):
        raise ValueError("Analog library overlaps evaluation")
    query_hours = p.utc_hour(dates[outer])
    library_hours = p.utc_hour(dates[fit])
    yield "climatology", fitted.wrf_climate[query_hours]
    yield "anomaly", fitted.baseline(x[outer], dates[outer])
    scaling = p.Scaling.fit(x[fit])
    library = torch.from_numpy(((x[fit] - scaling.mean) / scaling.std).reshape(fit.sum(), -1))
    query = torch.from_numpy(((x[outer] - scaling.mean) / scaling.std).reshape(outer.sum(), -1))
    labels = y[fit]
    distances = torch.cdist(query, library).square()
    center = library.mean(0)
    centered = library - center
    _, basis = torch.linalg.eigh(centered.T @ centered)
    basis = basis[:, -16:]
    reduced = torch.cdist((query - center) @ basis, centered @ basis).square()
    same_hour = np.count_nonzero(query_hours[:, None] == library_hours, axis=1)
    designs = {
        "analog-uniform": (distances, False),
        "analog-distance": (distances, True),
        "analog-pca": (reduced, True),
    }
    if np.all(same_hour >= 8):
        designs["analog-hour"] = (
            distances.masked_fill(torch.from_numpy(query_hours[:, None] != library_hours), float("inf")),
            True,
        )
    for name, (distance, weighted) in designs.items():
        values, indices = distance.topk(8, largest=False)
        weights = values.clamp_min(1e-12).rsqrt() if weighted else torch.ones_like(values)
        weights /= weights.sum(1, keepdim=True)
        field = sum(labels[index] * weight[:, None, None, None]
                    for index, weight in zip(indices.numpy().T, weights.numpy().T))
        yield name, field


def convex_weights(grams, prior=PRIOR, penalty=REGULARIZATION):
    """Minimize mean fold-normalized MSE plus a squared penalty toward B."""
    weights = []
    for fold_grams in zip(*grams):
        gram = np.mean(fold_grams, axis=0)
        hessian = gram + penalty * np.eye(len(prior))
        step = 1 / np.linalg.eigvalsh(hessian)[-1]
        weight = prior.copy()
        for _ in range(10000):
            point = weight - step * (hessian @ weight - penalty * prior)
            ordered = np.sort(point)[::-1]
            offsets = (ordered.cumsum() - 1) / np.arange(1, len(point) + 1)
            threshold = offsets[np.flatnonzero(ordered > offsets)[-1]]
            update = np.maximum(point - threshold, 0)
            if np.max(np.abs(update - weight)) < 1e-10:
                weights.append(update)
                break
            weight = update
        else:
            raise RuntimeError("Simplex optimization did not converge")
    return np.array(weights)


def error_moments(predictions, truth, members, variable):
    errors = np.column_stack([(predictions[name][..., variable] - truth[..., variable]).ravel()
                              for name in members]).astype(np.float64)
    return errors.T @ errors / len(errors)


def wind_diagnostics(field, truth, threshold):
    speed = np.hypot(truth[..., 2], truth[..., 3])
    mask = speed >= threshold
    return dict(cells=int(mask.sum()), threshold_ms=float(threshold),
                rmse=np.sqrt(np.mean((field[..., 2:][mask] - truth[..., 2:][mask])**2,
                                     axis=0)).tolist() if mask.any() else None)


def evaluate_fold(root, fold, data, cfg, hashes, history, pilots, terrain_history=None, regime_history=None):
    x, labels, dates, grid = data
    start, end = audit.CUTS[fold]
    outer = (dates >= start) & (dates < end)
    times = dates[outer]
    official = p.utc_hour(times) % 3 == 0
    truth = labels[outer][official]
    fit = labels[dates < start]
    threshold = np.quantile(np.hypot(fit[..., 2], fit[..., 3]), .9)
    predictions, provenance, metrics = {}, {}, {}

    def score(field):
        return p.metrics(field, truth, times[official], official_hours=True)

    def record(name, field, control=None, reference=None):
        metrics[name] = score(field)
        metrics[name]['strong_wind'] = wind_diagnostics(field, truth, threshold)
        if control is not None:
            baseline_score = score(reference)
            metrics[name].update(control=control,
                                 delta_skill=metrics[name]["skill"] - baseline_score["skill"],
                                 delta_rmse=(np.asarray(metrics[name]["rmse"]) - baseline_score["rmse"]).tolist(),
                                 ci95={d: bootstrap(reference, field, truth, times[official], d)
                                       for d in (1, 3)})

    for name in sorted(set(FULL) | set(MATCHED) | {"ridge_selected"}):
        path = root / fold / name
        artifacts = [path / filename for filename in ("config.json", "outer.npz", "report.json")]
        if not all(file.is_file() for file in artifacts):
            continue
        run = validate_run(path, fold, cfg, hashes, seed=0)
        report = read(artifacts[2])
        with np.load(artifacts[1], allow_pickle=False) as archive:
            np.testing.assert_array_equal(archive["dates"], times)
            field = archive["pred"]
        if field.shape != (len(times), *truth.shape[1:]) or not np.isfinite(field).all():
            raise ValueError(f"Invalid physical prediction array: {path}")
        if (report["outer_hours"] != len(times) or report["fit_hours"] != int((dates < start).sum())
                or run.get("device") not in {"cpu", "cuda"}):
            raise ValueError(f"Invalid run metadata: {path}")
        field = field[official]
        np.testing.assert_allclose(score(field)["rmse"], report["metrics"]["official"]["rmse"],
                                   rtol=1e-6, atol=1e-7, err_msg=str(path))
        provenance[name] = dict(path=str(path), source_sha256=run.get("source_sha256"),
                                sha256={file.name: audit.inventory(file)["sha256"] for file in artifacts},
                                refit_seconds=report["seconds"], selected_epoch=report["selected_epoch"])
        if "recovery_config" in report:
            recovery_path = ROOT / report["recovery_config"]
            recovery = read(recovery_path)
            if any(recovery.get(key) != value for key, value in run.items()):
                raise ValueError(f"Refit recovery config differs: {path}")
            selection_hash = audit.inventory(path / "selection.json")["sha256"]
            if (selection_hash != recovery["selection_sha256"]
                or recovery["selected_epoch"] != report["selected_epoch"]):
                raise ValueError(f"Refit recovery does not match selection: {path}")
            provenance[name]["recovery"] = dict(config=report["recovery_config"],
                                                sha256=audit.inventory(recovery_path)["sha256"],
                                                source_sha256=recovery["recovery_source_sha256"])
        predictions[name] = field
        record(name, field)

    def blend(weights):
        return sum(predictions[name] * np.float32(weight) for name, weight in weights.items())

    def wind(base, field, weight):
        combined = base.copy()
        combined[..., 2:] = (1 - weight) * base[..., 2:] + weight * field[..., 2:]
        return combined

    if E16.keys() <= predictions.keys():
        e16 = blend(E16)
        record("E16", e16)
        for name, control in MATCHED.items():
            if {name, control} <= predictions.keys():
                record(f"{name}-matched", wind(e16, predictions[name], 1),
                       control, wind(e16, predictions[control], 1))
        if "W02" in predictions:
            record("E16-W02", wind(e16, predictions["W02"], .5), "E16", e16)
            record("E04-W02", wind(predictions["E04"], predictions["W02"], .5),
                   "E04", predictions["E04"])

    weights, wind_weights, moments, comparisons = None, None, {}, {}
    regime_result = {}
    prior_folds = {"F1": (), "F2": ("F1",), "F3": ("F1", "F2")}[fold]
    wind_members = (*FULL, "W01", "W02")
    prior_wind = np.r_[PRIOR, 0., 0.]
    if FULL.keys() <= predictions.keys():
        b = blend(FULL)
        c = wind(e16, b, 1)
        candidates = dict(E16=e16, A=blend(MIX4), B=b, C=c)
        record("D00", b)
        if "ridge_selected" in predictions:
            ridge = read(root / fold / "ridge_selected" / "report.json")
            if ridge["ridge_alpha"] == .3:
                variant = b + .25 * (predictions["ridge_selected"] - predictions["ridge_eof"])
                candidates.update({"B-Ridge30": variant, "C-Ridge30": wind(e16, variant, 1)})
        predictions["B"] = b
        for name, mixture in D_WEIGHTS.items():
            if mixture.keys() <= predictions.keys():
                candidates[name] = wind(b, blend(mixture), 1)

        if prior_folds and all(previous in history for previous in prior_folds):
            if any(history[previous][0] > start for previous in prior_folds):
                raise ValueError("Weight fitting overlaps evaluation")
            weights = convex_weights([history[previous][1] for previous in prior_folds])
            weighted = sum(predictions[name] * weights[:, i].astype(np.float32)
                           for i, name in enumerate(FULL))
            candidates["B-variable"] = weighted
            wind_history = [history[previous][2] for previous in prior_folds]
            if all(value is not None for value in wind_history) and set(wind_members) <= predictions.keys():
                wind_weights = convex_weights(wind_history, prior_wind)
                extended = weighted.copy()
                extended[..., 2:] = sum(predictions[name][..., 2:] * wind_weights[:, i].astype(np.float32)
                                        for i, name in enumerate(wind_members))
                candidates["B-variable-UV8"] = extended
                for control in ("B-variable", "D03"):
                    reference = candidates[control]
                    comparisons[control] = dict(delta_skill=score(extended)["skill"] - score(reference)["skill"],
                                                ci95={d: bootstrap(reference, extended, truth, times[official], d)
                                                      for d in (1, 3)})

        record("B", b)
        for name, field in candidates.items():
            if name != "B":
                record(name, field, "B", b)
        grams = [error_moments(predictions, truth, FULL, v) for v in range(4)]
        normalizers = [max(PRIOR @ gram @ PRIOR, 1e-12) for gram in grams]
        moments["six"] = np.asarray(grams).tolist()
        wind_grams = None
        if set(wind_members) <= predictions.keys():
            wind_grams = [error_moments(predictions, truth, wind_members, v) for v in (2, 3)]
            moments["wind_eight"] = np.asarray(wind_grams).tolist()
            wind_grams = [gram / scale for gram, scale in zip(wind_grams, normalizers[2:])]
        history[fold] = (end, [gram / scale for gram, scale in zip(grams, normalizers)], wind_grams)
        if regime_history is not None and wind_grams is not None:
            from phase08b_session6 import regime_pilot
            regime_result = regime_pilot(x[outer][official], times[official], grid, truth, predictions, b,
                                         tuple(FULL), wind_members, weights, wind_weights,
                                         candidates.get("B-variable-UV8"), prior_folds, fold,
                                         regime_history, record, convex_weights)

    if pilots:
        from phase08b_session6 import evaluate_pilots
        pilot_results = evaluate_pilots(pilots, x, labels, dates, grid, start, outer, official,
                                       predictions.get("B"), record)
    else:
        pilot_results = {}
    if regime_result:
        pilot_results["regimes"] = regime_result
    if terrain_history is not None and "W01" in predictions and "E16" in metrics:
        from phase08b_session6 import topography_pilot
        control = wind(e16, predictions["W01"], 1)
        w02 = wind(e16, predictions["W02"], 1) if "W02" in predictions else None
        pilot_results["terrain"] = topography_pilot(
            x[outer][official], grid, truth, control, w02, terrain_history, fold, record)

    return dict(metrics=metrics, provenance=provenance, hours=int(official.sum()),
                missing=sorted((set(FULL) | set(MATCHED)) - predictions.keys()),
                weight_fit_folds=prior_folds if weights is not None else (),
                weights=weights.tolist() if weights is not None else None,
                wind_weights=wind_weights.tolist() if wind_weights is not None else None,
                second_moments=moments, expanded_comparisons=comparisons, pilots=pilot_results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pilots", nargs="+", choices=("climate", "boost", "terrain", "regimes"))
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new report path")
    started = perf_counter()
    np.testing.assert_allclose(convex_weights([np.zeros((4, 6, 6))]),
                               np.tile(PRIOR, (4, 1)), atol=1e-9)
    favor_first = np.tile(np.diag([0., 5., 5., 5., 5., 5.]), (4, 1, 1))
    trial = convex_weights([favor_first])
    np.testing.assert_allclose(trial.sum(axis=1), 1, atol=1e-9)
    assert np.min(trial) >= 0 and np.all(trial[:, 0] > .8)
    data_path = ROOT / "data"
    hashes = {name: audit.inventory(data_path / name)["sha256"] for name in ("train.npz", "static.npz")}
    if any(read(PROTOCOL)["input_sha256"][name] != value for name, value in hashes.items()):
        raise ValueError("Development inputs differ from A01")
    data, cfg, history = load_fit(data_path, False), read(NEURAL_CONFIG), {}
    torch.set_num_threads(2)
    terrain_history = {} if args.pilots and "terrain" in args.pilots else None
    regime_history = {} if args.pilots and "regimes" in args.pilots else None
    folds = {fold: evaluate_fold(args.runs, fold, data, cfg, hashes, history, args.pilots, terrain_history,
                                 regime_history)
             for fold in ("F1", "F2", "F3")}
    fixed = {"E16", "A", "B", "C", "B-Ridge30", "C-Ridge30", *D_WEIGHTS}
    common = set.intersection(*(set(fold["metrics"]) for fold in folds.values()))
    ranking = {name: float(np.mean([fold["metrics"][name]["skill"] for fold in folds.values()]))
               for name in sorted(common & fixed)}
    stability = {}
    for key in ("weights", "wind_weights"):
        previous, current = (folds[fold][key] for fold in ("F2", "F3"))
        if previous is not None and current is not None:
            stability[key] = np.abs(np.asarray(current) - previous).sum(axis=1).tolist()
    write(args.out, dict(folds=folds, ranking=dict(sorted(ranking.items(), key=lambda item: -item[1])),
                         members=list(FULL), wind_members=[*FULL, "W01", "W02"],
                         prior=FULL, d_weights=D_WEIGHTS, weight_stability_l1=stability,
                         weight_regularization=REGULARIZATION, input_sha256=hashes,
                         seconds=perf_counter() - started))


if __name__ == "__main__":
    main()
