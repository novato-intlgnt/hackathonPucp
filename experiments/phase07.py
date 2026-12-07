"""Evaluate fixed ensembles and past-only saturation calibration on development."""
import argparse
import json
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numpy as np

from hackathonpucp import pipeline as p, residual_eval as r, starter_eval as cnn
from phase06_diagnostics import bootstrap
from phase06b import analyze

BINS = [60, 80, 90, 95, 100]
PAIRS = (("E04", "dilated"), ("calibrated", "dilated"),
         ("E04", "unet"), ("calibrated", "unet"))


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -40, 40)))


def features(pred, gfs, times, dem):
    angle = p.utc_hour(times)[:, None, None] * (2 * np.pi / 24)
    rh = pred[..., 0]
    return np.stack(np.broadcast_arrays(rh / 10 - 9, (pred[..., 1] - 273.15) / 10,
                    gfs[..., 0] / 10 - 9, (gfs[..., 1] - 273.15) / 10,
                    np.sin(angle), np.cos(angle), dem / 1000 - 3), axis=-1)


def logistic(folds):
    # Aggregate the Newton equations across completed folds in float64.
    beta = np.zeros(folds[0][0].shape[1])
    n = sum(len(y) for _, y in folds)
    penalty = np.diag([0., *([0.001] * (len(beta) - 1))])
    for _ in range(30):
        gradient = penalty @ beta
        hessian = penalty.copy()
        for design, event in folds:
            q = sigmoid(design @ beta)
            gradient += design.T @ (q - event) / n
            hessian += design.T @ (design * (q * (1 - q))[:, None]) / n
        step = np.linalg.solve(hessian, gradient)
        beta -= step
        if np.max(np.abs(step)) < 1e-8:
            return beta
    raise RuntimeError("Saturation logistic fit did not converge")


def detection(flag, event):
    tp = int(np.count_nonzero(flag & event))
    fp = int(np.count_nonzero(flag & ~event))
    return dict(flagged=tp + fp, tp=tp, fp=fp,
                precision=tp / (tp + fp) if tp + fp else None,
                recall=tp / int(event.sum()), fpr=fp / int((~event).sum()))


def probability(q, event):
    q = np.broadcast_to(q, event.shape)
    bins = np.minimum((q * 10).astype(int), 9)
    reliability = []
    for i in range(10):
        selected = bins == i
        if selected.any():
            reliability.append(dict(bin=i, count=int(selected.sum()),
                                    forecast=float(q[selected].mean()),
                                    observed=float(event[selected].mean())))
    return dict(brier=float(np.mean((q - event)**2)), reliability=reliability,
                thresholds={v: detection(q >= v, event) for v in (.1, .3, .5)})


def bins_mean(labels, values, fallback):
    counts = np.bincount(labels, minlength=6)
    sums = np.bincount(labels, weights=values, minlength=6)
    return np.divide(sums, counts, out=np.full(6, fallback, dtype=float), where=counts > 0)


def run(data, runs, out):
    prior_reports = runs / "phase06b-ensemble-verified"
    with np.load(data / "static.npz") as static:
        dem = static["dem"]
    past = {"E04": [], "E16": []}

    def evaluate(report, pred, single, gfs_native, truth, times, grid, climate, official,
                 strong, context, x, anchor):
        fold = report["fold"]
        archive = json.loads((prior_reports / f"{fold}.json").read_text(encoding="utf-8"))
        architecture = json.loads(
            (runs / f"phase06b-architectures/{fold}.json").read_text(encoding="utf-8"))
        for keys, saved in ((("E04", "calibrated", "fixed"), archive),
                            (("dilated", "unet"), architecture)):
            for key in keys:
                if key != "fixed":
                    assert report["costs"][key] == saved["costs"][key], (fold, key)
                for metric in ("official", "all_hours"):
                    assert report["metrics"][key][metric] == saved["metrics"][key][metric]
        for key in ("rh_detection", "saturation_probability", "rh_prevalence"):
            assert report.get(key) == archive.get(key), (fold, key)
        assert report["metrics"]["fixed"]["official"]["skill"] > report["metrics"]["E04"]["official"]["skill"]
        assert np.all(np.array(report["metrics"]["fixed"]["official"]["rmse"]) <
                      report["metrics"]["E04"]["official"]["rmse"])

        def blend(get, a, b):
            first = get(a)
            return first + (get(b) - first) * np.float32(.5)

        base = blend(pred.__getitem__, "E04", "calibrated")
        e16 = lambda: blend(single, "E04", "calibrated")
        obs = truth[official]
        event = obs[..., 0] >= 100
        gfs = p.interpolate(gfs_native, grid)
        residuals = {name: (raw[official] - obs).reshape(-1, 4) for name, raw in pred.items()}
        result = dict(error_correlation={}, variants={}, saturation={}, fitted={})
        for a, b in combinations(pred, 2):
            result["error_correlation"][f"{a}+{b}"] = [
                float(np.corrcoef(residuals[a][:, i], residuals[b][:, i])[0, 1]) for i in range(4)]

        def measure(name, raw, online, members, control, extra=()):
            field = raw[official]
            err = field - obs
            latency = []
            for i in range(35):
                start = perf_counter()
                one = online()
                if i >= 5:
                    latency.append((perf_counter() - start) * 1000)
            np.testing.assert_allclose(one[0], raw[12], rtol=2e-6, atol=2e-5)
            result["variants"][name] = dict(
                official=cnn.score(raw, truth, times, climate, True),
                all_hours=cnn.score(raw, truth, times, climate, False),
                sat_rh=r.error_summary(err[..., 0][event]),
                detection=detection(field[..., 0] >= 100, event),
                strong_uv_rmse=np.sqrt(np.square(err[strong, 2:]).mean(axis=0)).tolist(),
                delta_ci95={label: {d: bootstrap(ref[official], field, obs, times[official], d)
                                     for d in (1, 3)}
                            for label, ref in (("E16", base), ("E04", pred["E04"]), *control)},
                parameters=sum(report["metrics"][m]["parameters"] for m in members) + len(extra),
                bundle_bytes=sum(report["costs"][m]["bytes"] for m in members) + 8 * len(extra),
                latency_ms=np.percentile(latency, [50, 95]).tolist())

        measure("E16", base, e16, ("E04", "calibrated"), ())
        for a, b in PAIRS:
            measure(f"{a}+{b}", blend(pred.__getitem__, a, b),
                    lambda: blend(single, a, b), (a, b),
                    tuple((m, pred[m]) for m in (a, b) if m != "E04"))

        for name, raw, online, members in (
                ("E04", pred["E04"], lambda: single("E04"), ("E04",)),
                ("E16", base, e16, ("E04", "calibrated"))):
            sat = result["saturation"][name] = {
                "rh_detection": {v: detection(raw[official, ..., 0] >= v, event)
                                 for v in (90, 95, 100)}}
            f = features(raw, gfs, times, dem)
            shap = f.shape[:-1]
            design = np.concatenate([np.ones((*shap, 1)), f], axis=-1)
            labels = np.searchsorted(BINS, raw[..., 0], side="right")
            fit = past[name]
            # Residual signal uses available fields only. No terrain-derived GFS elevation.
            t_resid = (truth[official, ..., 1] - raw[official, ..., 1]).ravel()
            fitted_x = design[official].reshape(-1, 8)
            result.setdefault("thermal_residual_correlation", {})[name] = [
                float(np.corrcoef(fitted_x[:, i], t_resid)[0, 1]) for i in range(1, 8)]
            if fit:
                old_events = np.concatenate([item["event"] for item in fit])
                old_labels = np.concatenate([item["label"] for item in fit])
                old_truth = np.concatenate([item["rh"] for item in fit])
                old_raw = np.concatenate([item["raw"] for item in fit])
                prevalence = float(old_events.mean())
                binned = bins_mean(old_labels, old_events, prevalence)
                beta = logistic([(item["design"], item["event"]) for item in fit])
                q = sigmoid(design @ beta)
                sat.update(prior=probability(prevalence, event),
                           binned=probability(binned[labels[official]], event),
                           logistic=probability(q[official], event))
                unsat = bins_mean(old_labels[~old_events], old_truth[~old_events],
                                  float(old_truth[~old_events].mean()))
                offsets = old_truth - old_raw
                p_old = np.concatenate([sigmoid(item["design"] @ beta) for item in fit])
                # Fixed grid search on prior folds, with clipping in the objective.
                centered = p_old - prevalence
                scale = int(min(range(-5, 6), key=lambda v: np.mean(
                    (np.clip(old_raw + v * centered, 0, 100) - old_truth)**2)))
                bin_offsets = bins_mean(old_labels, offsets, 0)
                constant = float(offsets.mean())
                result["fitted"][name] = dict(folds=[item["fold"] for item in fit],
                    prevalence=prevalence, binned=binned.tolist(), beta=beta.tolist(),
                    unsat=unsat.tolist(), scale=scale, constant=constant, offsets=bin_offsets.tolist())

                for method, params in (("clip", ()), ("constant", (constant,)),
                                       ("binned", bin_offsets),
                                       ("bounded", [*beta, prevalence, scale]),
                                       ("two_part", [*beta, *unsat])):
                    def corrected(fields, predictors=None):
                        fields = fields.copy()
                        rh = fields[..., 0]
                        category = np.searchsorted(BINS, rh, side="right")
                        if method == "constant":
                            rh += constant
                        if method == "binned":
                            rh += bin_offsets[category]
                        if method in ("bounded", "two_part"):
                            intercept = beta[0]
                            chance = sigmoid(intercept + predictors @ beta[1:])
                            if method == "bounded":
                                rh += scale * (chance - prevalence)
                            else:
                                rh[:] = 100 * chance + (1 - chance) * unsat[category]
                        np.clip(rh, 0, 100, out=rh)
                        return fields

                    def single_corrected():
                        fields = online()
                        predictors = None
                        if method in ("bounded", "two_part"):
                            predictors = features(fields, p.interpolate(x[anchor:anchor+1], grid),
                                                  times[12:13], dem)
                        return corrected(fields, predictors)

                    measure(f"{name}-{method}", corrected(raw, f), single_corrected, members,
                            (), params)
            fit.append(dict(fold=fold, event=event.ravel(), label=labels[official].ravel(),
                            rh=obs[..., 0].ravel(), raw=raw[official, ..., 0].ravel(),
                            design=fitted_x, thermal=t_resid))

        if len(past["E16"]) > 1:
            fit = past["E16"][:-1]
            xx = sum(row["design"].T @ row["design"] for row in fit)
            xy = sum(row["design"].T @ row["thermal"] for row in fit)
            n = sum(len(row["thermal"]) for row in fit)
            beta_t = np.linalg.solve(xx + n * np.diag([0., *([.01] * 7)]), xy)
            result["fitted"]["thermal_beta"] = beta_t.tolist()

            def thermal(fields, gfs_fields, dates):
                fields = fields.copy()
                fields[..., 1] += np.clip(beta_t[0] + features(fields, gfs_fields, dates, dem)
                                          @ beta_t[1:], -1, 1)
                return fields

            def thermal_single():
                fields = e16()
                return thermal(fields, p.interpolate(x[anchor:anchor+1], grid), times[12:13])

            measure("E16-thermal", thermal(base, gfs, times), thermal_single,
                    ("E04", "calibrated"), (), beta_t)
        return result

    analyze(data, runs, out, ["dilated", "unet"], extension=evaluate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("data", "runs", "out"):
        parser.add_argument(arg, type=Path)
    run(**vars(parser.parse_args()))
