"""08C development-only test of directional exposure on official GFS and DEM."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08b_session10 import fit, gradient, smooth, statistics
from phase08b_session13 import FOLDS, ROOT, audit, bootstrap, load_fit, p, peak_ram, predictions, read, transfer, write

CALM = 0.5
PENALTIES = (.01, .1, 1.)


def rotate(wind, unit, inverse=False):
    u, v = np.moveaxis(wind, -1, 0)
    a, b = np.moveaxis(unit, -1, 0)
    if inverse:
        return np.stack((a * u - b * v, b * u + a * v), axis=-1)
    return np.stack((a * u + b * v, -b * u + a * v), axis=-1)


def exposure(grid, unit):
    dem = grid["dem"]
    lat, lon = (np.deg2rad(grid[f"wrf_{axis}"].astype(float)) for axis in ("lats", "lons"))
    radius = 6_371_000
    up = []
    for distance in (6000, 12000):
        y = lat[:, None] - distance * unit[..., 1] / radius
        x = lon - distance * unit[..., 0] / (radius * np.cos(lat[:, None]))
        iy = np.interp(y, lat, np.arange(len(lat)), left=np.nan, right=np.nan)
        ix = np.interp(x, lon, np.arange(len(lon)), left=np.nan, right=np.nan)
        valid = np.isfinite(iy + ix)
        iy, ix = np.where(valid, iy, 0), np.where(valid, ix, 0)
        j = iy.astype(int).clip(max=len(lat) - 2)
        i = ix.astype(int).clip(max=len(lon) - 2)
        a, b = iy - j, ix - i
        z = ((1-a)*((1-b)*dem[j,i]+b*dem[j,i+1]) + a*((1-b)*dem[j+1,i]+b*dem[j+1,i+1]))
        up.append(np.where(valid, (z - dem) / distance, np.nan))
    return np.stack(up, axis=-1)


def design(raw, grid):
    gfs = p.interpolate(raw, grid).astype(float)
    wind = gfs[..., 2:]
    speed = np.linalg.norm(wind, axis=-1)
    unit = wind / np.maximum(speed[..., None], 1e-8)
    sx, sy = gradient(grid["dem"][None], grid["wrf_lats"], grid["wrf_lons"])
    u, v = np.moveaxis(unit, -1, 0)
    shape = speed.shape
    local = np.stack(np.broadcast_arrays(*np.moveaxis(gfs, -1, 0), speed, grid["dem"],
                                        sx*u+sy*v, -sx*v+sy*u), axis=-1)
    aligned = exposure(grid, unit)
    placebo = exposure(grid, np.stack((-v, u), axis=-1))
    eligible = ((speed >= CALM) & np.isfinite(local).all(-1)
                & np.isfinite(aligned).all(-1) & np.isfinite(placebo).all(-1))
    return unit, eligible, [local[eligible],
                            np.column_stack((local[eligible], aligned[eligible],
                                             aligned[eligible]*speed[eligible,None])),
                            np.column_stack((local[eligible], placebo[eligible],
                                             placebo[eligible]*speed[eligible,None]))]


def summaries(error, correction):
    out = {}
    for size in (4, 8):
        e, c = smooth(error, size), smooth(correction, size)
        regional, local = e-c, (error-correction)-(e-c)
        mse = lambda a: np.square(a).mean((0, 1, 2))
        out[str(3*size)] = dict(regional_gain=(mse(e)-mse(regional)).tolist(),
                               local_gain=(mse(error-e)-mse(local)).tolist(),
                               cross_before=(2*np.mean(e*(error-e), axis=(0,1,2))).tolist(),
                               cross_after=(2*np.mean(regional*local, axis=(0,1,2))).tolist())
    return out


def paired_mse(control, candidate, times):
    loss_gain = (control*control-candidate*candidate).mean((1,2))
    days, ids = np.unique(times.astype("U8"), return_inverse=True)
    ordinal = p.hourly_index(np.char.add(days, "00"))//24
    by_day = np.stack([loss_gain[ids==i].sum(0) for i in range(len(days))])
    counts = np.bincount(ids)
    intervals = {}
    for width in (1,3,5):
        blocks = [np.arange(i,min(i+width,len(days))) for i in range(len(days))]
        blocks = [b[ordinal[b]-ordinal[i]==b-i] for i,b in enumerate(blocks)]
        draws = np.random.default_rng(0).integers(len(days), size=(2000,len(days)))
        sampled = np.stack([np.concatenate([blocks[i] for i in draw])[:len(days)] for draw in draws])
        gain = by_day[sampled].sum(1)/counts[sampled].sum(1,keepdims=True)
        intervals[width] = np.percentile(gain,[2.5,97.5],axis=0).tolist()
    return dict(gain=loss_gain.mean(0).tolist(), ci=intervals)


def wind_scores(pred, truth, threshold):
    sp, st = (np.linalg.norm(a, axis=-1) for a in (pred, truth))
    sq = (pred - truth)**2
    active = (sp >= CALM) & (st >= CALM)
    direction = np.rad2deg(np.arctan2(pred[...,0]*truth[...,1] - pred[...,1]*truth[...,0],
                                      (pred*truth).sum(-1)))
    intense = st >= threshold
    return dict(rmse=np.sqrt(sq.mean((0,1,2))).tolist(), vector_rmse=float(np.sqrt(sq.sum(-1).mean())),
                speed_rmse=float(np.sqrt(np.mean((sp-st)**2))),
                direction_mae=float(np.abs(direction[active]).mean()) if active.any() else None,
                direction_count=int(active.sum()),
                intense_rmse=np.sqrt(sq[intense].mean(0)).tolist() if intense.any() else None,
                intense_count=int(intense.sum()))


def inputs():
    data = ROOT / "data"
    pins = read(ROOT / "experiments/configs/phase08b_production_v2.json")["input_sha256"]
    for name in ("train.npz", "static.npz"):
        if audit.inventory(data / name)["sha256"] != pins[name]:
            raise ValueError(f"Official input fingerprint mismatch: {name}")
    return load_fit(data, False)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    tick = perf_counter()
    x, y, dates, grid = inputs()
    p.check_grid(grid)
    np.testing.assert_allclose(rotate(rotate(np.array([3., 4.]), np.array([.6, .8])),
                                      np.array([.6, .8]), inverse=True), [3, 4])
    np.testing.assert_allclose(smooth(np.ones((1, 8, 8, 2)), 8), 1)
    args.out.mkdir(parents=True)
    history = {"E04": [], "common": []}
    for fold in FOLDS:
        prefix, outer = p.fold_masks(dates, fold)
        times_all, truth_all = dates[outer], y[outer]
        reference, fields, members = predictions(ROOT / ".local-runs", fold, times_all, truth_all)
        sk = transfer(x, y, dates, grid, prefix, outer, fields["SK02-replace"])
        hour = p.utc_hour(times_all)
        rows = (hour % 3 == 0) & (hour != 0)
        unit, mask, designs = design(x[outer][rows], grid)
        truth = truth_all[rows, ..., 2:]
        threshold = float(np.quantile(np.linalg.norm(y[prefix & (p.utc_hour(dates)%3==0), ..., 2:], axis=-1), .9))
        unique = []
        for member in members.values():
            if not any(np.array_equal(member, old) for old in unique):
                unique.append(member)
        out = {}
        fold_started = perf_counter()
        for name, base in (("E04", members["E04"][rows, ..., 2:]),
                           ("common", np.mean([a[rows, ..., 2:] for a in unique], axis=0))):
            error = truth - base
            target = rotate(error, unit)[mask]
            records = [statistics(a, target) for a in designs]
            if fold == "F1":
                early = np.broadcast_to((times_all[rows] < "2024041600")[:,None,None], mask.shape)[mask]
                trained = statistics(designs[1][early], target[early])
                def internal_loss(alpha):
                    intercept, weights, _ = fit([trained], alpha)
                    return np.mean((target[~early] - intercept - designs[1][~early]@weights)**2)
                alpha = min(PENALTIES, key=internal_loss)
                history[name].append((records, alpha))
                continue
            alpha = history[name][0][1]
            correction = {"D0": np.zeros_like(error, dtype=float)}
            mean = sum(r[0][3] for r, _ in history[name]) / sum(r[0][0] for r, _ in history[name])
            for label, values in [("D1", np.broadcast_to(mean, target.shape))] + [
                (f"D{i+2}", (lambda b: b[0] + a@b[1])(fit([r[i] for r, _ in history[name]], alpha)))
                for i, a in enumerate(designs)
            ]:
                corr = np.zeros_like(error, dtype=float)
                corr[mask] = rotate(values, unit[mask], inverse=True)
                correction[label] = corr
            history[name].append((records, alpha))
            out[name] = {"penalty": alpha, "variants": {}}
            operating = members["E04"] if name == "E04" else np.mean(unique, axis=0)
            for label, corr in correction.items():
                delta = error - corr
                op, blend = operating.copy(), sk.copy()
                op[rows, ..., 2:] += corr
                blend[rows, ..., 2:] += corr
                np.testing.assert_array_equal(blend[..., :2], sk[..., :2])
                np.testing.assert_array_equal(blend[hour == 0], sk[hour == 0])
                official = hour % 3 == 0
                result = out[name]["variants"][label] = dict(
                    metrics=p.metrics(op, truth_all, times_all), ensemble=p.metrics(blend, truth_all, times_all),
                    wind=wind_scores(base+corr, truth, threshold), bands=summaries(error, corr),
                    mse_gain=(np.mean(error**2-delta**2, axis=(0,1,2))).tolist(),
                    r2=(1-np.mean(delta**2, axis=(0,1,2))/error.var((0,1,2))).tolist(),
                    ci={d: bootstrap(operating[official],op[official],truth_all[official],times_all[official],d)
                        for d in (1,3,5)},
                    ensemble_ci={d: bootstrap(sk[official],blend[official],truth_all[official],
                                               times_all[official],d) for d in (1,3,5)})
            for control in ("D2", "D4"):
                out[name][f"regional24_D3_vs_{control}"] = paired_mse(
                    smooth(error-correction[control],8), smooth(error-correction["D3"],8), times_all[rows])
        angle = np.arctan2(unit[...,1], unit[...,0])
        write(args.out / f"{fold}.json", dict(
            fold=fold, results=out, unique_members=len(unique), eligible=int(mask.sum()), total=mask.size,
            directional_bins=np.histogram(angle[mask], bins=np.linspace(-np.pi,np.pi,9))[0].tolist(),
            seconds=perf_counter()-fold_started, cumulative_seconds=perf_counter()-tick,
            peak_ram_bytes=peak_ram(), intense_threshold=threshold))


if __name__ == "__main__":
    main()
