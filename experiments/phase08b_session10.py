"""Chronological correction and scale diagnostics on verified development forecasts."""

import argparse
from time import perf_counter

import numpy as np
import torch

from phase08b_session9 import FOLDS, VARS, moments, spatial
from phase08b_session7 import FULL, ROOT, audit, load_fit, p, peak_ram, read, write
from phase08b_session8 import predictions

RIDGE = .10
SCALES = (4, 8)



def gradient(field, lat, lon):
    """Latitude/longitude finite differences with signed physical distances."""
    radius = 6_371_000
    lat, lon = np.deg2rad(lat.astype(float)), np.deg2rad(lon.astype(float))
    dx = np.gradient(field, radius * lon, axis=2) / np.cos(lat)[None, :, None]
    dy = np.gradient(field, radius * lat, axis=1)
    return dx, dy


def smooth(field, size):
    # Even window averaged at both half-cell offsets, separable and centered.
    for axis in (1, 2):
        pad = [(0, 0)] * field.ndim
        pad[axis] = (size // 2, size // 2)
        padded = np.pad(field, pad, mode="reflect")
        windows = np.lib.stride_tricks.sliding_window_view(padded, size + 1, axis)
        field = (windows[..., 1:-1].sum(-1) +
                 .5 * (windows[..., 0] + windows[..., -1])) / size
    return field


def parts(field, size):
    regional = smooth(field, size)
    local = field - regional
    np.testing.assert_allclose(regional + local, field, rtol=0, atol=1e-10)
    return regional, local


def weather(raw, gfs, grid):
    derivatives = [gradient(raw[..., v], grid["gfs_lats"], grid["gfs_lons"])
                   for v in range(4)]
    up, vp = raw[..., 2], raw[..., 3]
    wind_x, wind_y = derivatives[2], derivatives[3]
    kin = [*wind_x, *wind_y, wind_x[0] + wind_y[1], wind_y[0] - wind_x[1]]
    thermal = [*derivatives[0], *derivatives[1],
               *(-up * dx - vp * dy for dx, dy in derivatives[:2])]
    fields = p.interpolate(np.stack(thermal + kin, axis=-1), grid)
    dem = grid["dem"].astype(float)[None]
    terrain = {}
    for size in (1, *SCALES):
        relief = smooth(dem, size) if size > 1 else dem
        sx, sy = gradient(relief, grid["wrf_lats"], grid["wrf_lons"])
        u, v = gfs[..., 2], gfs[..., 3]
        terrain.update({f"slope_E_{size}": sx, f"slope_N_{size}": sy,
                        f"flow_uphill_{size}": u * sx + v * sy,
                        f"flow_cross_{size}": -v * sx + u * sy})
        if size > 1:
            terrain[f"relative_elevation_{size}"] = dem - relief
    names = ("RH_E", "RH_N", "T_E", "T_N", "RH_advection", "T_advection",
             "U_E", "U_N", "V_E", "V_N", "div_h", "vort_relative")
    derived = dict(zip(names, np.moveaxis(fields, -1, 0)))
    return {"thermo": {k: derived[k] for k in names[:6]},
            "wind": {k: derived[k] for k in names[6:]}, "terrain": terrain}


def design(columns, shape):
    return np.column_stack([np.broadcast_to(a, shape).ravel() for a in columns.values()])


def statistics(x, y):
    return len(x), x.sum(0), x.T @ x, y.sum(0), x.T @ y


def fit(history, penalty):
    n, sx, xx, sy, xy = (sum(items) for items in zip(*history))
    center = sx / n
    cov = xx / n - np.outer(center, center)
    scale = np.sqrt(np.maximum(np.diag(cov), 0))
    scale[scale < 1e-14] = 1
    score = (xy / n - np.outer(center, sy / n)) / scale[:, None]
    coef = np.linalg.solve(cov / np.outer(scale, scale) + penalty*np.eye(len(sx)), score)
    slopes = coef / scale[:, None]
    return sy / n - center @ slopes, slopes, coef


def bootstrap_weights(times):
    days, ids = np.unique(times.astype("U8"), return_inverse=True)
    ordinal = p.hourly_index(np.char.add(days, "00")) // 24
    count = len(days)
    blocks = [np.arange(i, min(i + 3, count)) for i in range(count)]
    blocks = [b[ordinal[b] - ordinal[i] == b - i] for i, b in enumerate(blocks)]
    rng = np.random.default_rng(0)
    weights = np.stack([np.bincount(np.concatenate([blocks[i] for i in starts])[:count],
                                   minlength=count)
                        for starts in rng.integers(count, size=(2000, count))])
    return weights[:, ids].astype(float)


def evaluation(target, correction, weights):
    correction = np.broadcast_to(correction, target.shape)
    before = np.square(target).mean((1, 2))
    after = np.square(target - correction).mean((1, 2))
    mse0, mse1 = before.mean(0), after.mean(0)
    rmse_samples = np.sqrt(weights @ after / weights.sum(1, keepdims=True))
    difference = np.sqrt(weights @ before / weights.sum(1, keepdims=True)) - rmse_samples
    return dict(mse_zero=mse0.tolist(), mse=mse1.tolist(),
                mse_reduction=(mse0 - mse1).tolist(),
                r2=(1 - mse1 / target.var((0, 1, 2))).tolist(),
                rmse=np.sqrt(mse1).tolist(), bias=(target - correction).mean((0, 1, 2)).tolist(),
                rmse_gain_ci=np.percentile(difference, [2.5, 97.5], axis=0).tolist(),
                mse_gain_ci=np.percentile(
                    weights @ (before - after) / weights.sum(1, keepdims=True),
                    [2.5, 97.5], axis=0).tolist(),
                cross_term=(2 * (target * correction).mean((0, 1, 2))).tolist(),
                correction_energy=np.square(correction).mean((0, 1, 2)).tolist(),
                skill=float(1 - (np.sqrt(mse1) / p.REF).mean()) if mse1.size == 4 else None,
                skill_gain_ci=np.percentile((difference / p.REF).mean(1), [2.5, 97.5]).tolist()
                if mse1.size == 4 else None)


def by_hour(fields, truth, times, bounds):
    indices = p.hourly_index(times)
    hour = p.utc_hour(times)
    out = {}
    for h in range(24):
        rows = hour == h
        adjacent = (hour[1:] == h) & (np.diff(indices) == 1)
        paired = rows & np.isin(indices + 1, indices) & np.isin(indices - 1, indices)
        record = dict(observed=int(rows.sum()), expected=int(
            np.sum(p.utc_hour(bounds) == h)), contiguous_pairs=int(adjacent.sum()),
            official=h % 3 == 0, fields={})
        for name, field in fields.items():
            error = field[rows].astype(float) - truth[rows]
            jump = np.diff(field, axis=0)[adjacent]
            record["fields"][name] = dict(
                rmse=np.sqrt(np.square(error).mean((0, 1, 2))).tolist() if rows.any() else None,
                bias=error.mean((0, 1, 2)).tolist() if rows.any() else None,
                spread=field[rows].std((1, 2)).mean(0).tolist() if rows.any() else None,
                jump_rmse=np.sqrt(np.square(jump.astype(float)).mean((0, 1, 2))).tolist()
                if adjacent.any() else None)
            if h == 0 and paired.any():
                i = np.flatnonzero(paired)
                before = np.sqrt(np.square(field[i].astype(float)-field[i-1]).mean((0, 1, 2)))
                after = np.sqrt(np.square(field[i+1].astype(float)-field[i]).mean((0, 1, 2)))
                record["fields"][name]["matched_23_00_01"] = dict(
                    n=len(i), pre=before.tolist(), post=after.tolist())
        record["missing"] = record["expected"] - record["observed"]
        out[str(h)] = record
    return out


def check():
    lat = np.array([1., 0., -1.])
    lon = np.array([10., 11., 12.])
    field = (2*lon[None, :] + 3*lat[:, None])[None] * (np.pi/180 * 6_371_000)
    dx, dy = gradient(field, lat, lon)
    np.testing.assert_allclose(dx[0, :, 0], 2 / np.cos(np.deg2rad(lat)))
    np.testing.assert_allclose(dy, 3)
    np.testing.assert_allclose(smooth(np.ones((2, 9, 10)), 8), 1)
    impulse = np.zeros((1, 21, 21))
    impulse[0, 10, 10] = 1
    centered = smooth(impulse, 8)
    np.testing.assert_allclose(centered, centered[:, ::-1, ::-1])
    x = np.arange(10.)[:, None]
    a, b, _ = fit([statistics(x, 3*x+2)], 0)
    np.testing.assert_allclose([a.item(), b.item()], [2, 3])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(4)
    torch.set_grad_enabled(False)
    check()
    tick = perf_counter()
    data, runs = ROOT / "data", ROOT / ".local-runs"
    previous = runs / "phase08b-session9-verified"
    cfg = read(ROOT / "experiments/configs/phase08b_production_v2.json")
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == cfg["input_sha256"][name]
    x, y, dates, grid = load_fit(data, False)
    assert dates[-1] < audit.CUTS["Final"][0]
    hist, report = {}, {}
    for fold, expected in zip(FOLDS, (207, 239, 120)):
        start_time = perf_counter()
        start, end = audit.CUTS[fold]
        outer = (dates >= start) & (dates < end)
        prefix = dates < start
        times, truth = dates[outer], y[outer]
        assert (np.isfinite(x[outer]).all() and np.isfinite(truth).all())
        official = p.utc_hour(times) % 3 == 0
        assert official.sum() == expected
        old = read(previous / f"{fold}.json")
        members = (*FULL, "W01", "W02")
        for name in members:
            sha = audit.inventory(runs / "phase08b-s3" / fold / name / "outer.npz")["sha256"]
            assert sha == cfg["exterior"][fold][name]["outer.npz"] == old["archive_hashes"][name]
        reference, saved, core = predictions(runs, fold, times, truth)
        base = saved[reference]
        np.testing.assert_allclose(p.metrics(base, truth, times)["skill"],
                                   old["ranking"][reference]["skill"], rtol=0, atol=1e-7)
        raw = x[outer]
        gfs = p.interpolate(raw, grid)
        utc = p.utc_hour(times)
        climate = p.climatology(x[prefix], p.utc_hour(dates[prefix]))
        anomaly = p.interpolate(raw - climate[utc], grid)
        target = truth[official]
        control = base[official].astype(float)
        residual = control - target
        weights = bootstrap_weights(times[official])
        rec = dict(reference=reference, hours=expected, fit_folds=list(report),
                   calibration={}, moments={}, correction={}, scales={})
        step = {}
        phase = perf_counter()
        t = residual[..., 1:2]
        ta = anomaly[official, ..., 1]
        bands = {f"UTC{i}": (utc[official] // 6 == i)[:, None, None] for i in range(1, 4)}
        cal = {"C01": {}, "C02": {"GFS_T_anomaly": ta},
               "C03": {"GFS_T_anomaly": ta, **bands}}
        rec["calibration"]["C00"] = evaluation(t, 0, weights)
        rec["calibration"]["C00"]["skill"] = old["ranking"][reference]["skill"]
        intercept = np.zeros_like(t)
        for name, features in cal.items():
            d = design(features, t.shape[:3]) if features else np.empty((t[..., 0].size, 0))
            prior = hist.setdefault(name, [])
            if prior:
                a, b, _ = fit(prior, 0)
                correction = (a + d @ b).reshape(t.shape)
                pred = control.copy()
                pred[..., 1:2] -= correction
                np.testing.assert_array_equal(pred[..., [0, 2, 3]], control[..., [0, 2, 3]])
                cell = evaluation(t, correction, weights)
                cell.update(intercept=a.tolist(), slopes=dict(zip(features, b[:, 0].tolist())),
                            skill=p.metrics(pred, target, times[official])["skill"])
                if name == "C01":
                    intercept = correction
                else:
                    cell["vs_C01_ci"] = evaluation(t - intercept, correction - intercept,
                                                   weights)["rmse_gain_ci"]
                rec["calibration"][name] = cell
            prior.append(statistics(d, t.reshape(-1, 1)))
        step["calibration"] = perf_counter() - phase

        phase = perf_counter()
        core_error = {name: core[name][official].astype(float) - target for name in members}
        common = np.empty_like(residual)
        for v, label in enumerate(VARS):
            names = tuple(FULL) if v < 2 else members
            common[..., v] = np.mean([core_error[k][..., v] for k in names], axis=0)
            second, detail = moments(core_error, names, slice(None), v)
            rec["moments"][label] = dict(**detail, members=names,
                individual_mse_mean=float(np.diag(second).mean()),
                common_mse=float(np.square(common[..., v]).mean()),
                common_bias=float(common[..., v].mean()),
                reference_mse=float(np.square(residual[..., v]).mean()),
                reference_bias=float(residual[..., v].mean()))
        del core_error
        basic = {f"GFS_{v}": gfs[official, ..., i] for i, v in enumerate(VARS)}
        basic.update({f"anomaly_{v}": anomaly[official, ..., i] for i, v in enumerate(VARS)})
        basic.update(bands)
        basic["DEM"] = grid["dem"]
        groups = weather(raw[official], gfs[official], grid)
        designs = {"basic": basic, **{k: {**basic, **cols} for k, cols in groups.items()},
                   "full": {**basic, **{k: a for g in groups.values() for k, a in g.items()}}}
        rec["feature_groups"] = {k: list(d) for k, d in designs.items()}
        maps = {}
        for name, features in designs.items():
            d = design(features, common.shape[:3])
            prior = hist.setdefault(name, [])
            if prior:
                a, b, z = fit(prior, RIDGE)
                correction = (a + d @ b).reshape(common.shape)
                rec["correction"][name] = dict(
                    common=evaluation(common, correction, weights),
                    reference=evaluation(residual, correction, weights),
                    intercept=a.tolist(), slopes=b.tolist(), standardized_slopes=z.tolist())
                if name in ("basic", "full"):
                    maps[f"corrected_{name}_rmse"] = np.square(residual-correction).mean(0)**.5
                    maps[f"corrected_{name}_bias"] = (residual-correction).mean(0)
            prior.append(statistics(d, common.reshape(-1, 4)))
        step["moments_and_feature_ablations"] = perf_counter() - phase

        phase = perf_counter()
        wrf_clim = p.climatology(y[prefix], p.utc_hour(dates[prefix]))[utc]
        indices = np.arange(p.hourly_index(np.array([start, end]))[0],
                            p.hourly_index(np.array([start, end]))[1])
        # Hour coverage uses the exact UTC fold span, including missing endpoints.
        start_h = int(start[-2:])
        proper_h = (indices - indices[0] + start_h) % 24
        hours_as_dates = np.array([f"20000101{h:02}" for h in proper_h])
        rec["utc"] = by_hour({"GFS": gfs, "WRF": truth, "climate": wrf_clim,
                              "climate_anomaly": wrf_clim + anomaly,
                              **{k: v for k, v in saved.items() if k.startswith("Climate-")},
                              reference: base, **core}, truth, times, hours_as_dates)
        step["utc"] = perf_counter() - phase

        phase = perf_counter()
        rec["block_mse"] = {k: spatial(e) for k, e in ((reference, residual), ("common", common))}
        full = design(designs["full"], common.shape[:3])
        shaped = full.reshape(*common.shape[:3], -1)
        for size in SCALES:
            segments = parts(common, size)
            inputs = parts(shaped, size)
            combined = np.zeros_like(residual)
            rec["scales"][size] = scale = {}
            for label, goal, features in zip(("regional", "local"), segments, inputs):
                d = features.reshape(-1, full.shape[1])
                prior = hist.setdefault((size, label), [])
                maps[f"{size}_{label}_rmse"] = np.square(goal).mean(0)**.5
                maps[f"{size}_{label}_bias"] = goal.mean(0)
                scale[label] = dict(zero=evaluation(goal, 0, weights))
                if prior:
                    a, b, z = fit(prior, RIDGE)
                    correction = (a + d @ b).reshape(goal.shape)
                    combined += correction
                    scale[label].update(metrics=evaluation(goal, correction, weights),
                                        intercept=a.tolist(), standardized_slopes=z.tolist())
                    maps[f"{size}_{label}_corrected_rmse"] = np.square(goal-correction).mean(0)**.5
                prior.append(statistics(d, goal.reshape(-1, 4)))
            scale["cross_component_moment"] = (segments[0] * segments[1]).mean((0, 1, 2)).tolist()
            if report:
                scale["reference_reconstructed"] = evaluation(residual, combined, weights)
        for label, field in ((reference, residual), ("common", common)):
            maps[f"{label}_rmse"] = np.square(field).mean(0)**.5
            maps[f"{label}_bias"] = field.mean(0)
        np.savez_compressed(out / f"{fold}-maps.npz", **maps,
                            lats=grid["wrf_lats"], lons=grid["wrf_lons"])
        step["spatial"] = perf_counter() - phase
        rec.update(step_seconds=step, seconds=perf_counter()-start_time)
        write(out / f"{fold}.json", rec)
        report[fold] = rec
        print(fold, round(rec["seconds"], 2), flush=True)
    write(out / "results.json", dict(folds=report, ridge=RIDGE,
          seconds=perf_counter()-tick, peak_ram_bytes=peak_ram()))


if __name__ == "__main__":
    main()
