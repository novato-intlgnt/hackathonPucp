"""Audit the development ensemble ceiling with archived exterior forecasts."""

import argparse
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from phase08b_session7 import FULL, ROOT, audit, bootstrap, errors, load_fit, p, peak_ram, read, write
from phase08b_session8 import load_field, predictions

FOLDS = ("F1", "F2", "F3")
VARS = ("RH", "T", "U", "V")
AUX = ("S01", "S02", "SK01", "SK02")
THERMO = ("TH01", "TH02")


def simplex(gram):
    """Solve the convex quadratic on the simplex and check its KKT conditions."""
    gram = gram / np.max(np.diag(gram))
    n = len(gram)
    weight = np.zeros(n)
    first = np.argmin(np.diag(gram))
    weight[first] = 1
    active = [first]
    for _ in range(n * n * 4):
        g = gram[np.ix_(active, active)]
        system = np.block([[g, np.ones((len(g), 1))],
                           [np.ones((1, len(g))), np.zeros((1, 1))]])
        solution = np.linalg.lstsq(system, np.r_[np.zeros(len(g)), 1], rcond=None)[0][:-1]
        if np.min(solution) < -1e-11:
            current = weight[active]
            negative = solution < -1e-11
            step = np.min(current[negative] / (current - solution)[negative])
            weight[active] = current + step * (solution - current)
            active = [i for i in active if weight[i] > 1e-11]
            weight[weight <= 1e-11] = 0
            continue
        weight[active] = np.maximum(solution, 0)
        weight /= weight.sum()
        gradient = gram @ weight
        best = np.argmin(gradient)
        if gradient[best] >= weight @ gradient - 1e-10:
            np.testing.assert_allclose(gradient[weight > 1e-10], weight @ gradient, atol=1e-9)
            return weight
        assert best not in active
        active.append(best)
    raise RuntimeError("Simplex optimization did not converge")


def moments(residuals, names, rows, v):
    matrix = np.column_stack([residuals[k][rows, ..., v].ravel() for k in names])
    bias = matrix.mean(0)
    second = matrix.T @ matrix / len(matrix)
    cov = second - np.outer(bias, bias)
    sd = np.sqrt(np.diag(cov))
    corr = cov / np.outer(sd, sd)
    eig = np.linalg.eigvalsh(cov)
    result = dict(second=second.tolist(), covariance=cov.tolist(), correlation=corr.tolist(),
                  bias=bias.tolist(), rmse=np.sqrt(np.diag(second)).tolist(),
                  covariance_pc1_fraction=float(eig[-1]/eig.sum()))
    return second, result


def blend(fields, members, grams, band, history):
    out = np.empty_like(next(iter(fields.values())))
    weights = {}
    for group, rows in band.items():
        weights[group] = {}
        for v, names in enumerate(members):
            raw = [past[group][v] for past in history] if history else [grams[group][v]]
            if history:
                raw = [m / m[0, 0] for m in raw]
            w = simplex(np.mean(raw, axis=0))
            weights[group][VARS[v]] = dict(zip(names, w.tolist()))
            out[rows, ..., v] = sum(fields[name][rows, ..., v].astype(np.float64) * coef
                                    for name, coef in zip(names, w))
    return out, weights


def compare(field, control, truth, times, interval=False):
    result = p.metrics(field, truth, times)
    result["delta_skill"] = result["skill"] - p.metrics(control, truth, times)["skill"]
    if interval:
        result["ci95_days3"] = bootstrap(control, field, truth, times, 3)
    return result


def spatial(error):
    # Energy of block means is area-weighted, including partial edge blocks.
    energy = {}
    for size in (1, 2, 4, 8, 16):
        total = np.zeros(4)
        for i in range(0, error.shape[1], size):
            for j in range(0, error.shape[2], size):
                patch = error[:, i:i+size, j:j+size]
                total += np.square(patch.mean((1, 2))).sum(0) * patch.shape[1] * patch.shape[2]
        energy[str(size)] = (total / np.prod(error.shape[:-1])).tolist()
    energy["domain"] = np.square(error.mean((1, 2))).mean(0).tolist()
    return dict(block_mean_mse=energy,
                mean_spatial_std=error.std((1, 2)).mean(0).tolist())


def wind_groups(field):
    speed = np.hypot(field[..., 2], field[..., 3])
    direction = (np.degrees(np.arctan2(field[..., 3], field[..., 2])) + 360) % 360
    return np.digitize(speed, [2, 5]), np.where(speed < .5, 8, (direction // 45).astype(int))


def common_error(residuals, names, x, truth, times, grid, pref_x, pref_times, reference, path):
    dem = grid["dem"]
    elevation_limits = np.quantile(dem, [1/3, 2/3])
    utc = p.utc_hour(times)
    # Group using GFS predictors. UTC climatology and anomaly thresholds use the prefix.
    climate = p.climatology(pref_x, p.utc_hour(pref_times))
    pref_anomaly = pref_x - climate[p.utc_hour(pref_times)]
    bounds = np.quantile(pref_anomaly, [1/3, 2/3], axis=(0, 1, 2))
    anomaly = p.interpolate(x - climate[utc], grid)
    gfs = p.interpolate(x, grid)
    pref_spread = p.interpolate(pref_x, grid).std((1, 2))
    spread_limits = np.quantile(pref_spread, [1/3, 2/3], axis=0)
    groups = {"UTC": utc[:, None, None], "elevation": np.digitize(dem, elevation_limits)}
    for source, field in (("gfs", gfs), ("wrf", truth)):
        groups[source + "_speed"], groups[source + "_direction"] = wind_groups(field)
    for v, var in enumerate(VARS):
        groups["gfs_anomaly_" + var] = np.digitize(anomaly[..., v], bounds[:, v])
        groups["gfs_spread_" + var] = np.digitize(gfs[..., v].std((1, 2)),
                                                  spread_limits[:, v])[:, None, None]
    common = np.mean([residuals[name] for name in names], axis=0)
    outputs = {reference: residuals[reference], "common": common,
               **{name: residuals[name] for name in names}}
    diagnostics = dict(bounds=dict(elevation=elevation_limits.tolist(), anomaly=bounds.tolist(),
                                  spread=spread_limits.tolist()), models={})
    cells = {}
    for name, err in outputs.items():
        rmse = np.sqrt(np.square(err).mean(0))
        bias = err.mean(0)
        cells[name + "_rmse"] = rmse
        cells[name + "_bias"] = bias
        diagnostics["models"][name] = dict(global_error=errors(err), spatial=spatial(err),
            groups={label: {str(value): dict(pairs=int(rows.sum()), hours=int(rows.any((1, 2)).sum()),
                                                 **errors(err[rows]))
                            for value in np.unique(group)
                            if (rows := np.broadcast_to(group == value, err.shape[:-1])).any()}
                    for label, group in groups.items()})
    np.savez_compressed(path, **cells)
    diagnostics["common_mse_fraction"] = (np.square(common).mean((0, 1, 2)) /
        np.mean([np.square(residuals[k]).mean((0, 1, 2)) for k in names], axis=0)).tolist()
    return diagnostics


def cell_persistence(out):
    maps = {}
    for fold in FOLDS:
        with np.load(out / f"{fold}-cells.npz") as cells:
            maps[fold] = {name: cells["common_" + name].reshape(-1, 4)
                          for name in ("rmse", "bias")}
    correlations = {}
    for a, b in combinations(FOLDS, 2):
        correlations[f"{a}-{b}"] = {
            name: [float(np.corrcoef(maps[a][name][:, i], maps[b][name][:, i])[0, 1])
                   for i in range(4)] for name in ("rmse", "bias")}
    top = []
    for fold in FOLDS:
        rmse = maps[fold]["rmse"]
        top.append(rmse >= np.quantile(rmse, .9, axis=0))
    return dict(correlation=correlations,
                cells_in_all_top_deciles=np.logical_and.reduce(top).sum(0).tolist())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    torch.set_num_threads(4)
    tick = perf_counter()
    np.testing.assert_allclose(simplex(np.diag([1., 3.])), [.75, .25])
    np.testing.assert_allclose(simplex(np.array([[1., 2.], [2., 5.]])), [1, 0])
    data = ROOT / "data"
    runs = ROOT / ".local-runs"
    cfg = read(ROOT / "experiments/configs/phase08b_production_v2.json")
    for file in ("train.npz", "static.npz"):
        assert audit.inventory(data / file)["sha256"] == cfg["input_sha256"][file]
    x, y, dates, grid = load_fit(data, False)
    assert dates[-1] < audit.CUTS["Final"][0]
    args.out.mkdir(parents=True, exist_ok=False)
    hist = {}
    report = {}
    archived = read(runs / "phase08b-session8/diagnostics.json")
    for fold, expected in zip(FOLDS, (207, 239, 120)):
        start, end = audit.CUTS[fold]
        fit = dates < start
        outer = (dates >= start) & (dates < end)
        official = p.utc_hour(dates[outer]) % 3 == 0
        times, truth = dates[outer][official], y[outer][official]
        assert len(times) == expected
        hashes = {}
        for member, files in cfg["exterior"][fold].items():
            source = runs / "phase08b-s3" / fold / member / "outer.npz"
            hashes[member] = audit.inventory(source)["sha256"]
            assert hashes[member] == files["outer.npz"]
        reference, saved, core = predictions(runs, fold, dates[outer], y[outer])
        fields = {**core, **{name: saved[name] for name in (*AUX, reference, "SK02-replace")}}
        for name in AUX[:2] + THERMO:
            folder = runs / ("phase08b-session7-neural" if name in AUX else
                             "phase08b-session8-thermo") / fold / name
            source = folder / "outer.npz"
            if source.is_file():
                field = load_field(source, dates[outer])
                metric = read(folder / "refit.json")["metrics"]["official"]["skill"]
                np.testing.assert_allclose(p.metrics(field, y[outer], dates[outer])["skill"],
                                           metric, atol=1e-7, rtol=0)
                if name in THERMO:
                    np.testing.assert_array_equal(field[..., 2:], core["E04"][..., 2:])
                hashes[name] = audit.inventory(source)["sha256"]
                fields[name] = field
        for name in ("SK01", "SK02", "SK02-replace", reference):
            np.testing.assert_allclose(p.metrics(fields[name], y[outer], dates[outer])["skill"],
                                       archived[fold]["full"][name]["skill"], atol=1e-7, rtol=0)
        sk_source = runs / "phase08b-session7" / f"{fold}.npz"
        hashes["SK01/SK02 archive"] = audit.inventory(sk_source)["sha256"]
        fields = {k: field[official] for k, field in fields.items()}
        residuals = {k: field.astype(np.float64) - truth for k, field in fields.items()}
        control = fields[reference]
        full = tuple(FULL)
        wind = (*full, "W01", "W02")
        common = (*wind, *AUX)
        bands = {str(i): p.utc_hour(times) // 6 == i for i in range(4)}
        record = dict(reference=reference, hours=expected, archive_hashes=hashes,
                      ranking={k: p.metrics(v, truth, times) for k, v in fields.items()},
                      oracle={}, transfer={}, thermo={},
                      moments={v: moments(residuals, tuple(fields), slice(None), i)[1]
                               for i, v in enumerate(VARS)}, moments_order=list(fields))
        base = (full, full, wind, wind)
        extended = ((*full, *AUX), (*full, *AUX), common, common)
        thermo_names = tuple(k for k in THERMO if k in fields)
        thermo = ((*extended[0], *thermo_names), (*extended[1], *thermo_names), common, common)
        band_sets = {"constant": {"all": slice(None)}, "utc": bands}
        for family, members in {"core": base, "extended": extended,
                                **({"with_th": thermo} if thermo_names else {})}.items():
            for scheme, band in band_sets.items():
                key = family + "_" + scheme
                grams = {k: [moments(residuals, names, rows, v)[0] for v, names in enumerate(members)]
                         for k, rows in band.items()}
                field, w = blend(fields, members, grams, band, [])
                result = compare(field, control, truth, times)
                record["oracle"][key] = dict(**result, weights=w)
                previous = [name for name in hist if key in hist[name]]
                if previous:
                    field, w = blend(fields, members, grams, band, [hist[f][key] for f in previous])
                    result = compare(field, control, truth, times, interval=True)
                    record["transfer"][key] = dict(**result, weights=w, fit_folds=previous)
                hist.setdefault(fold, {})[key] = grams
        for name in thermo_names:
            for fraction in (.10, .25, .50):
                field = control.copy()
                field[..., :2] += fraction * (fields[name][..., :2] - control[..., :2])
                np.testing.assert_array_equal(field[..., 2:], control[..., 2:])
                record["thermo"][f"{name}-{fraction:.2f}"] = compare(field, control, truth, times, True)
        record["errors"] = common_error(residuals, wind, x[outer][official], truth, times, grid,
                                        x[fit], dates[fit], reference, args.out / f"{fold}-cells.npz")
        report[fold] = record
        write(args.out / f"{fold}.json", record)
        print(fold, "done", flush=True)
    write(args.out / "results.json", dict(folds=report, cell_persistence=cell_persistence(args.out),
                                        seconds=perf_counter()-tick, peak_ram_bytes=peak_ram()))


if __name__ == "__main__":
    main()
