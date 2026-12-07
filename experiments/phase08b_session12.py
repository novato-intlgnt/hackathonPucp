"""Development-only transfers onto verified exterior predictions."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08b_session11 import (
    FOLDS, FULL, ROOT, audit, bootstrap, load_fit, midnight_mix, p, parity,
    predictions, read, wind_diagnostics, write,
)


def box(x, width):
    for axis in (1, 2):
        pad = [(0, 0)] * x.ndim
        pad[axis] = (width // 2,) * 2
        x = np.lib.stride_tricks.sliding_window_view(
            np.pad(x, pad, mode="edge"), width, axis
        ).mean(-1)
    return x


def corners(x, grid):
    iy = (np.searchsorted(-grid["gfs_lats"], -grid["wrf_lats"], side="right") - 1)
    ix = (np.searchsorted(grid["gfs_lons"], grid["wrf_lons"], side="right") - 1)
    iy = iy.clip(0, x.shape[1] - 2)
    ix = ix.clip(0, x.shape[2] - 2)
    return np.concatenate([x[:, iy[:, None] + a, ix + b]
                           for a, b in ((0, 0), (0, 1), (1, 0), (1, 1))]
                          + [p.interpolate(x, grid)], axis=-1)


def fit_local_ridge(train, labels, alpha):
    x = train.astype("float64").transpose(1, 2, 0, 3)
    y = labels.astype("float64").transpose(1, 2, 0, 3)
    center = x.mean(-2, keepdims=True)
    intercept = y.mean(-2, keepdims=True)
    x -= center
    xt = x.swapaxes(-1, -2)
    weights = np.linalg.solve(xt @ x + alpha * np.eye(x.shape[-1]), xt @ (y - intercept))
    return center, intercept, weights


def predict_local_ridge(query, fitted):
    center, intercept, weights = fitted
    return (((query.transpose(1, 2, 0, 3) - center) @ weights + intercept)
            .transpose(2, 0, 1, 3).astype("float32"))


def ridge(train, labels, query, alpha):
    return predict_local_ridge(query, fit_local_ridge(train, labels, alpha))


def scales(anomaly, sigma):
    mean = anomaly.mean((1, 2), keepdims=True)
    regional = anomaly - highpass(anomaly, sigma)
    regional += mean - regional.mean((1, 2), keepdims=True)
    return np.stack(np.broadcast_arrays(mean, regional - mean, anomaly - regional), axis=-1)


def highpass(x, sigma):
    radius = round(4 * sigma)
    kernel = np.exp(-.5 * (np.arange(-radius, radius + 1) / sigma) ** 2)
    kernel = (kernel / kernel.sum()).astype("float32")
    blurred = x
    for axis in (1, 2):
        pad = [(0, 0)] * x.ndim
        pad[axis] = (radius, radius)
        samples = np.lib.stride_tricks.sliding_window_view(
            np.pad(blurred, pad, mode="edge"), len(kernel), axis
        )
        blurred = np.einsum("...k,k->...", samples, kernel)
    return x - blurred


def analog_detail(x, y, times, prefix, query, fitted, cfg):
    utc = p.utc_hour(times)
    ga = x - fitted.gfs_climate[utc]
    ga /= np.maximum(ga[prefix].std((0, 1, 2)), 1e-6)
    # Exact causal windows. Exclude incomplete library rows and leave queries unchanged.
    windows = p.windows(times, length=1 + max(cfg["analog_lags"]), policy="exact")
    sources = windows.source[:, -1 - np.array(cfg["analog_lags"])]
    complete = (sources >= 0).all(1)
    train = np.flatnonzero(prefix & complete)
    features = ga[sources.clip(0)]
    detail = highpass(y[train] - fitted.wrf_climate[utc[train]], cfg["sigma"])
    # Interpolated one-hot fields give the geographic weights of each active GFS node.
    shape = x.shape[1:3]
    basis = np.eye(np.prod(shape), dtype="float32").reshape(-1, *shape, 1)
    weights = p.interpolate(basis, fitted.grid)[..., 0]
    nodes = np.flatnonzero(weights.max((1, 2)) > 0)
    assert np.allclose(weights.sum(0), 1)
    result = np.zeros((len(query), *y.shape[1:]), dtype="float32")
    active = complete[query] & (utc[query] != 0)
    for row in np.flatnonzero(active):
        i = query[row]
        candidates = np.flatnonzero(utc[train] == utc[i])
        if len(candidates) < cfg["neighbors"]:
            active[row] = False
            continue
        distances = box(((features[train[candidates]] - features[i]) ** 2).sum((1, 4)),
                        cfg["gfs_box"]).reshape(len(candidates), -1)
        for node in nodes:
            near = np.argsort(distances[:, node], kind="stable")[:cfg["neighbors"]]
            result[row] += weights[node, ..., None] * detail[candidates[near]].mean(0)
    return result, active


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    example = np.arange(12, dtype=np.float32).reshape(6, 1, 1, 2)
    np.testing.assert_allclose(ridge(example, example * 0 + 7, example, 1), 7)
    np.testing.assert_array_equal(box(example, 3), example)
    cfg_path = ROOT / "experiments/configs/phase08b_session12.json"
    cfg = read(cfg_path)
    args.out.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    runs, data = ROOT / ".local-runs", ROOT / "data"
    pinned = read(ROOT / "experiments/configs/phase08b_production_v2.json")
    files = [cfg_path, Path(__file__), runs / "phase08b-s3/session6-regimes.json"]
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == pinned["input_sha256"][name]
        files.append(data / name)
    x, y, dates, grid = load_fit(data, False)
    assert dates[-1] < audit.CUTS["Final"][0]
    p.check_grid(grid)
    p.hourly_index(dates)
    lat, lon = np.meshgrid(grid["gfs_lats"], grid["gfs_lons"], indexing="ij")
    yl, xl = np.meshgrid(grid["wrf_lats"], grid["wrf_lons"], indexing="ij")
    np.testing.assert_allclose(corners(np.stack((lat, lon, lat * lon, lat * 0 + 1), -1)[None],
                                      grid)[0, ..., -4:],
                                np.stack((yl, xl, yl * xl, yl * 0 + 1), -1), atol=2e-4, rtol=0)
    utc = p.utc_hour(dates)
    history = []
    for fold, count in zip(FOLDS, (207, 239, 120)):
        tick = perf_counter()
        prefix, outer = p.fold_masks(dates, fold)
        previous = read(runs / "phase08b-session9-verified" / f"{fold}.json")
        for member in (*FULL, "W01", "W02"):
            path = runs / "phase08b-s3" / fold / member / "outer.npz"
            assert audit.inventory(path)["sha256"] == previous["archive_hashes"][member]
            assert previous["archive_hashes"][member] == pinned["exterior"][fold][member]["outer.npz"]
            files.append(path)
        for path, key in [(runs / "phase08b-session7" / f"{fold}.npz", "SK01/SK02 archive"),
                          *((runs / "phase08b-session7-neural" / fold / name / "outer.npz", name)
                            for name in ("S01", "S02"))]:
            assert audit.inventory(path)["sha256"] == previous["archive_hashes"][key]
            files.append(path)
        reference, fields, _ = predictions(runs, fold, dates[outer], y[outer])
        parity(p.metrics(fields[reference], y[outer], dates[outer]), previous["ranking"][reference])
        selected = outer & (utc % 3 == 0)
        query = np.flatnonzero(selected)
        t, truth = dates[query], y[query]
        base = fields[reference][utc[outer] % 3 == 0]
        midnight = utc[query] == 0
        assert len(t) == count and np.isfinite(truth).all()
        fit0 = prefix & (utc == 0)
        pred0 = ridge(corners(x[fit0], grid), y[fit0], corners(x[query[midnight]], grid),
                      cfg["ridge_alpha"])
        fitted = p.FittedFold.fit(x, y, dates, grid, fold)
        climate = fitted.wrf_climate[utc[query]]
        original = fitted.baseline(x[query], t)
        np.testing.assert_allclose(original, fields["Climate-original"][utc[outer] % 3 == 0],
                                   atol=1e-6, rtol=0)
        z05, z06 = base.copy(), base.copy()
        z05[midnight, ..., 2:] = pred0[..., 2:]
        z06[midnight] = pred0
        z06[midnight, ..., 0] = pred0[..., 0].clip(0, 100)
        smoothed = base.copy()
        wind = base[~midnight, ..., 2:]
        smoothed[~midnight, ..., 2:] = wind + np.asarray(cfg["uv_alpha"]) * (
            box(wind, cfg["uv_box"]) - wind)
        np.testing.assert_array_equal(smoothed[midnight], base[midnight])
        np.testing.assert_array_equal(smoothed[..., :2], base[..., :2])
        components = scales(base - climate, cfg["sigma"])
        np.testing.assert_allclose(components.sum(-1), base - climate, atol=2e-6)
        scale = base + (components * (np.asarray(cfg["beta"]) - 1)).sum(-1)
        details, active = analog_detail(x, y, dates, prefix, query, fitted, cfg)
        analog = base.copy()
        analog[active] += np.asarray(cfg["analog_alpha"]) * (
            details[active] - highpass(base[active] - climate[active], cfg["sigma"]))
        analog[active, ..., 0] = analog[active, ..., 0].clip(0, 100)
        z02 = midnight_mix(base, original, midnight, 1)
        np.testing.assert_array_equal(scale[..., 0], base[..., 0])
        np.testing.assert_array_equal(analog[~active], base[~active])
        np.testing.assert_array_equal(analog[..., 1], base[..., 1])
        variants = dict(Z00=base, Z02=z02, Z05=z05, Z06=z06, smooth=smoothed,
                        scale=scale, analog_causal=analog)
        # Learn scale transfer only from archived predictions of earlier cuts.
        if history:
            gram, rhs = map(sum, zip(*history))
            penalties = cfg["scale_ridge"] * np.trace(gram, axis1=1, axis2=2) / 3
            delta = np.linalg.solve(gram + penalties[:, None, None] * np.eye(3),
                                    rhs[..., None]).squeeze(-1)
            variants["scale_fit"] = base + (components * delta).sum(-1)
        a = components.astype("float64").reshape(-1, 4, 3)
        e = (truth - base).reshape(-1, 4)
        history.append((np.einsum("nvi,nvj->vij", a, a), np.einsum("nvi,nv->vi", a, e)))
        threshold = np.quantile(np.hypot(y[prefix, ..., 2], y[prefix, ..., 3]), .9)
        base_skill = p.metrics(base, truth, t)["skill"]
        metrics = {}
        for name, pred in variants.items():
            assert np.isfinite(pred).all()
            if name.startswith("Z"):
                np.testing.assert_array_equal(pred[~midnight], base[~midnight])
            if name == "scale_fit":
                pred[..., 0] = pred[..., 0].clip(0, 100)
            result = p.metrics(pred, truth, t)
            assert result["count"] == [count * 2450] * 4
            speed = np.hypot(pred[..., 2], pred[..., 3]) - np.hypot(truth[..., 2], truth[..., 3])
            metrics[name] = dict(**result, delta=result["skill"] - base_skill,
                                 midnight=p.metrics(pred[midnight], truth[midnight], t[midnight]),
                                 wind=wind_diagnostics(pred, truth, threshold),
                                 speed_bias=float(speed.mean()),
                                 spatial_rmse_quantiles=np.quantile(
                                     np.sqrt(((pred - truth)**2).mean(0)), [.1, .5, .9],
                                     axis=(0, 1)).tolist(),
                                 ci95=bootstrap(base, pred, truth, t, 3))
        write(args.out / f"{fold}.json", dict(reference=reference, variants=metrics,
              analog_active=int(active.sum()), scale_beta=(delta + 1).tolist() if fold != "F1" else None,
              seconds=perf_counter() - tick))
        print(fold, {name: round(m["delta"], 6) for name, m in metrics.items()}, flush=True)
    write(args.out / "manifest.json", dict(seconds=perf_counter()-started, config=cfg,
          files={str(path.resolve().relative_to(ROOT)): audit.inventory(path)["sha256"] for path in files}))


if __name__ == "__main__":
    main()
