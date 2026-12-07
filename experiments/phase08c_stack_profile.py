"""Time cold SK02/Z06 replay with pinned bundles and rebased development GFS."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

import phase08b_production_v2 as uv8
from phase08b_session13 import midnight
from phase08b_session7 import load_fit, ridge_weights
from phase08c_exposure import inputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    uv8.settings("cpu")
    runs = uv8.ROOT / ".local-runs"
    data = uv8.ROOT / "data"
    cfg = uv8.read(uv8.CONFIG)
    uv8.check_weights(cfg)
    folders = uv8.resolve_b(runs / "phase08b-production/bundles", runs / "phase08/full", cfg)
    stat = uv8.read(uv8.previous.CONFIG)["statistics"]
    sk02 = runs / "phase08b-production-sk02"
    bundle = sk02 / "sk02.npz"
    assert uv8.hashes(sk02, [bundle.name])[bundle.name] == uv8.read(sk02 / "validation.json")["bundle_sha256"]
    x, y, dates, grid = load_fit(data, True)
    dev, _, stamps, _ = inputs()
    train = dict(X=x, times=dates)
    with np.load(bundle, allow_pickle=False) as saved:
        arrays = dict(saved)
    np.testing.assert_array_equal(arrays["dates"], dates)
    ticks = []
    for start in (0, 24, 48, 72, 96):
        # Replay is for timing only. Shift the calendar beyond the pinned training prefix.
        times = np.array(["2025" + date[4:] for date in stamps[start:start+24]])
        query = dict(X=dev[start:start+24], times=times)
        hours = uv8.p.utc_hour(times)
        tick = perf_counter()
        fields = uv8.previous.predict_stats(folders["statistical"], train, query, stat)
        xf, xv = uv8.previous.stat_context(train, query, stat)
        base = uv8.p.baseline_fields(query["X"], hours, arrays, arrays["gfs_climate"],
                                     arrays["wrf_climate"], "anomaly")
        weights = ridge_weights(xf, xv, stat["kernel_alpha_per_row"], kernel=True)
        fields["kernel_residual"] = base + (
            (weights @ torch.from_numpy(arrays["target"])).numpy().reshape(base.shape) + arrays["mean"])
        for name in uv8.NETS:
            fields[name], _ = uv8.previous.predict_net(folders[name], query, "cpu")
        for name in uv8.WIND:
            fields[name], _ = uv8.predict_wind(runs / "phase08b-production-v2/bundles" / name, query, cfg)
        combined = np.empty_like(base, dtype=np.float64)
        for group in range(4):
            rows = hours // 6 == group
            if rows.any():
                weights = cfg["weights"]["UV8_UTC"].get(str(group), cfg["weights"]["UV8"])
                combined[rows], _ = uv8.mix({name: value[rows] for name, value in fields.items()},
                                           weights, hours[rows] % 3 == 0)
        zero = hours == 0
        sk_seconds = perf_counter() - tick
        previous = combined.copy()
        previous[..., 0] = previous[..., 0].clip(0, 100)
        if zero.any():
            combined[zero] = midnight(x, y, grid, uv8.p.utc_hour(dates) == 0, query["X"][zero])
        combined[..., 0] = combined[..., 0].clip(0, 100)
        ticks.append([sk_seconds, perf_counter() - tick])
        np.testing.assert_array_equal(combined[~zero], previous[~zero])
        assert np.isfinite(combined).all() and zero.any()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.out.exists():
        raise FileExistsError(args.out)
    uv8.write(args.out, dict(scope="Cold 24 available hours, rebased development GFS, no CSV",
                             stages=["SK02", "SK02+Z06"], seconds=ticks,
                             p50_p95_seconds=np.percentile(ticks[1:], [50, 95], axis=0).tolist(),
                             threads=torch.get_num_threads()))


if __name__ == "__main__":
    main()
