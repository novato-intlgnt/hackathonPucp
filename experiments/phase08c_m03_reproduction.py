"""Rebuild the M03 recipe from official inputs into a fresh directory."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import phase08b_sk02 as sk02
from phase08c_production import (
    FROZEN_M03_SHA256, blend, corners, fit_z06, infer, predict_local_ridge, refit, uv8,
)


def run(data, out):
    uv8.settings("cpu")
    config = uv8.read(uv8.CONFIG)
    uv8.inputs(data, config)
    base, wind = out / "base", out / "wind"
    out.mkdir(parents=True, exist_ok=False)
    historical = uv8.read(uv8.previous.CONFIG)
    uv8.previous.prepare_nets(data, base, None, historical, "cpu")
    uv8.previous.prepare_stats(data, base, historical)
    uv8.prepare_wind(data, wind, config, "cpu")
    sk, times = sk02.run(data, base, None, wind, out / "sk02", retrained=True)
    x, y, dates, grid = uv8.load_fit(data, True)
    train = uv8.audit.load_npz(data / "train.npz", "X", "times")
    test = uv8.audit.load_npz(data / "test.npz", "X", "times")
    np.testing.assert_array_equal(times, test["times"])
    official = uv8.p.utc_hour(times) % 3 == 0
    times = times[official]
    zero = uv8.p.utc_hour(times) == 0
    members = {}
    for name in ("C02", "C03"):
        refit(name, data, out / name)
        members[name], stamps = infer(out / name, name, train, test, grid)
        np.testing.assert_array_equal(stamps, times)
    fit_z06(x, y, dates, grid, out / "Z06.npz")
    with np.load(out / "Z06.npz", allow_pickle=False) as archive:
        z06 = predict_local_ridge(corners(test["X"][official][zero], grid),
                                  tuple(archive[f"arr_{i}"] for i in range(3)))
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    path = out / "submission.csv"
    result = uv8.export_csv(path, template, blend("B", sk[official], members, zero, z06), times)
    result["frozen_m03_sha256"] = FROZEN_M03_SHA256
    result["matches_frozen_csv"] = result["csv_sha256"] == FROZEN_M03_SHA256
    uv8.write(out / "validation.json", result)
    files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    hashes = uv8.hashes(out, files)
    (out / "manifest.sha256").write_text(
        "".join(f"{sha}  {name}\n" for name, sha in hashes.items()), encoding="ascii"
    )
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=uv8.ROOT / "data")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(run(args.data, args.out))
