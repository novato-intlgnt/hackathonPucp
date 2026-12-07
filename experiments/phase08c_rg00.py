"""Predict occupied RQ-02 regional U/V cells from contemporaneous official GFS."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from phase08c_exposure import inputs, paired_mse, smooth, wind_scores
from phase08c_field import SCALE, design, hourly_center, select
from phase08c_privileged import regional_support
from phase08b_session13 import p, peak_ram, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(4)
    raw, y, dates, grid = inputs()
    keep = (dates < "2024061600") & (p.utc_hour(dates) % 3 == 0)
    raw, y, dates = raw[keep], y[keep, ..., 2:], dates[keep]
    groups, ids, weights = regional_support(grid)

    def project(field):
        return weights.T @ field.reshape(len(field), -1, 2)

    def lift(field):
        return field[:, ids].reshape(-1, *grid["dem"].shape, 2)

    sample = np.arange(2 * len(groups)).reshape(1, len(groups), 2)
    np.testing.assert_allclose(project(lift(sample)), sample)
    target = project(y)
    gfs = project(p.interpolate(raw, grid)[..., 2:])
    features = raw.reshape(len(raw), -1).astype(float)
    args.out.mkdir(parents=True)
    for fold, cutoff in (("F2", "2024041600"), ("F3", "2024051600")):
        fit, query = p.fold_masks(dates, fold)
        tick = perf_counter()
        predictions = {"GFS": gfs[query], "RG00-C": hourly_center(target, fit, query, dates)[2]}
        alphas, costs = {}, {}
        x, q = design(features, fit, query, dates)
        for name, base in (("RG00-A", np.zeros_like(gfs)), ("RG00-B", gfs)):
            start = perf_counter()
            labels = ((target - base) / SCALE).reshape(len(target), -1)
            alpha = select(features, labels, dates, fit, cutoff)
            yy, _, center = hourly_center(labels, fit, query, dates)
            coef = np.linalg.solve(x.T @ x + alpha * np.eye(x.shape[1]), x.T @ yy)
            costs[name] = {"selection_refit_seconds": perf_counter() - start,
                           "slope_parameters": coef.size}
            start = perf_counter()
            predictions[name] = (q @ coef + center).reshape(-1, len(groups), 2) * SCALE + base[query]
            costs[name]["prepared_batch_ms_per_hour"] = 1000 * (perf_counter() - start) / len(q)
            alphas[name] = alpha

        threshold = float(np.quantile(np.linalg.norm(target[fit], axis=-1), .9))
        truth = target[query]
        hours = p.utc_hour(dates[query])
        missing_local = y[query] - lift(truth)
        errors = {}
        scores = {}
        for name, pred in predictions.items():
            error = pred - truth
            lifted = lift(error)
            errors[name] = smooth(lifted, 8)
            scores[name] = dict(
                wind=wind_scores(pred[:, None], truth[:, None], threshold),
                mse_24km=np.mean(errors[name]**2, axis=(0, 1, 2)).tolist(),
                mse_by_utc={int(h): np.mean(error[hours == h]**2, axis=(0, 1)).tolist()
                            for h in np.unique(hours)},
                cross_with_local=(-2 * (lifted * missing_local).mean((0, 1, 2))).tolist(),
                fine_rmse_without_decoder=np.sqrt(np.mean((lifted - missing_local)**2,
                                                         axis=(0, 1, 2))).tolist(),
                paired_regional=paired_mse((gfs[query] - truth)[:, None], error[:, None], dates[query]),
            )
        write(args.out / f"{fold}.json", dict(
            fold=fold, groups=len(groups), uncovered_native_cells=raw.shape[1]*raw.shape[2]-len(groups),
            fit_hours=int(fit.sum()), query_hours=int(query.sum()), threshold=threshold,
            alpha=alphas, scores=scores, costs=costs,
            oracle_lift_fine_rmse=np.sqrt(np.mean(missing_local**2, axis=(0, 1, 2))).tolist(),
            paired_24km={name: paired_mse(errors["GFS"], error, dates[query])
                         for name, error in errors.items() if name != "GFS"},
            seconds=perf_counter()-tick, peak_ram_bytes=peak_ram()))


if __name__ == "__main__":
    main()
