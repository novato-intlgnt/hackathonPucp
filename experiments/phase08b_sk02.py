"""Export UV8-UTC with only the Kernel residual member replaced by SK02."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
import torch

import phase08b_production_v2 as uv8
from phase08b_session7 import load_fit, ridge_weights, seasonal_fit

UV8_UTC_SHA256 = "96b36333494290ddcbd8574bade0a6d732360b79bbc056e07fa76f822810019c"


def run(data, base, frozen, wind, out, bundle=None, *, retrained=False):
    started = perf_counter()
    if not retrained:
        uv8.settings("cpu")
    cfg = uv8.read(uv8.CONFIG)
    uv8.check_weights(cfg)
    if retrained:
        historical = uv8.read(uv8.previous.CONFIG)
        folders = {name: uv8.previous.resolve_net(name, base, None, historical) for name in uv8.NETS}
        folders["statistical"] = base / "statistical"
    else:
        folders = uv8.resolve_b(base, frozen, cfg)
    hashes = uv8.inputs(data, cfg)
    stat = uv8.read(uv8.previous.CONFIG)["statistics"]
    out.mkdir(parents=True, exist_ok=False)
    policy = dict(climate="half15", cutoff="last training timestamp + one hour",
                  statistics=stat, weights=cfg["weights"]["UV8_UTC"],
                  fallback=cfg["weights"]["UV8"], input_hashes=hashes)
    uv8.write(out / "policy.json", policy)
    train = uv8.audit.load_npz(data / "train.npz", "X", "times")
    test = uv8.audit.load_npz(data / "test.npz", "X", "times")
    times = test["times"]
    fit_seconds = None
    if bundle is None:
        tick = perf_counter()
        x, y, dates, grid = load_fit(data, True)
        cutoff = (uv8.audit.parse_stamp(dates[-1]) + pd.Timedelta(hours=1)).strftime("%Y%m%d%H")
        fit, _ = seasonal_fit(x, y, dates, grid, cutoff, "half15")
        residual = torch.from_numpy(y - fit.baseline(x, dates))
        mean = residual.mean(0)
        bundle = out / "sk02.npz"
        np.savez(bundle, **grid, dates=dates, gfs_climate=fit.gfs_climate,
                 wrf_climate=fit.wrf_climate, mean=mean.numpy(),
                 target=(residual - mean).flatten(1).numpy())
        fit_seconds = perf_counter() - tick
    else:
        assert uv8.read(bundle.parent / "policy.json") == policy
        assert uv8.read(bundle.parent / "validation.json")["bundle_sha256"] == uv8.hashes(bundle.parent, [bundle.name])[bundle.name]

    fields = uv8.previous.predict_stats(folders["statistical"], train, test, stat)
    for name in uv8.NETS:
        device = uv8.read(folders[name] / "training.json").get("device", "cpu")
        fields[name], _ = uv8.previous.predict_net(folders[name], test, device)
    for name in uv8.WIND:
        fields[name], _ = uv8.predict_wind(wind / name, test, cfg)
    xf, xv = uv8.previous.stat_context(train, test, stat)
    with np.load(bundle) as z:
        np.testing.assert_array_equal(z["dates"], train["times"])
        baseline = uv8.p.baseline_fields(test["X"], uv8.p.utc_hour(times), z,
                                         z["gfs_climate"], z["wrf_climate"], "anomaly")
        kernel = ridge_weights(xf, xv, stat["kernel_alpha_per_row"], kernel=True)
        sk02 = baseline + ((kernel @ torch.from_numpy(z["target"])).numpy().reshape(baseline.shape) + z["mean"])
    assert sk02.shape == (792, 70, 35, 4) and np.isfinite(sk02).all()
    groups = uv8.p.utc_hour(times) // 6
    official = uv8.p.utc_hour(times) % 3 == 0
    original = np.empty(sk02.shape, dtype=np.float64)
    candidate = np.empty_like(original)
    for group in range(4):
        rows = groups == group
        vector = policy["weights"].get(str(group), policy["fallback"])
        members = {name: field[rows] for name, field in fields.items()}
        original[rows], _ = uv8.mix(members, vector, official[rows])
        members["kernel_residual"] = sk02[rows]
        candidate[rows], _ = uv8.mix(members, vector, official[rows])
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    control = uv8.export_csv(out / "control_UV8_UTC.csv", template, original, times)
    if not retrained:
        assert control["csv_sha256"] == UV8_UTC_SHA256
    result = uv8.export_csv(out / "submission_phase08b_UV8_UTC_SK02.csv", template, candidate, times)
    assert uv8.inputs(data, cfg) == hashes
    uv8.write(out / "validation.json", dict(result=result, control_sha256=control["csv_sha256"],
              bundle_sha256=uv8.hashes(bundle.parent, [bundle.name])[bundle.name],
              fit_seconds=fit_seconds, seconds=perf_counter()-started))
    return candidate, times


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--bundle", type=Path)
    args = parser.parse_args()
    runs = uv8.ROOT / ".local-runs"
    run(uv8.ROOT / "data", runs / "phase08b-production/bundles", runs / "phase08/full",
        runs / "phase08b-production-v2/bundles", args.out, args.bundle)
