"""Reproduce the phase 03 checks and baseline metrics on development only."""

import argparse
import json
from pathlib import Path
import platform

import numpy as np

from hackathonpucp import data_audit, eda, pipeline
from hackathonpucp.pipeline import BASELINES, FittedFold, fold_masks, metrics, windows

VARIANTS = ("D0", "D1", "D2", "D3")
EXPECTED = {"F1": (903, 617, 207), "F2": (1520, 719, 239),
            "F3": (2239, 360, 120), "Final": (2599, 336, 112)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(data, out):
    before = {name: data_audit.inventory(data / name) for name in data_audit.FILES}
    x, y, times, grid = pipeline.load_training(data)
    test_times = data_audit.load_npz(data / "test.npz", "times")["times"]
    pipeline.hourly_index(times)
    pipeline.hourly_index(test_times)
    require(times[-1] < test_times[0], "Train and test overlap")
    pipeline.check_grid(grid)
    split_info = data_audit.splits(times)
    for fold, row in split_info.items():
        counts = tuple(row[key] for key in ("fit_hours", "validation_hours", "validation_evaluated_hours"))
        require(counts == EXPECTED[fold], f"Unexpected counts for {fold}: {counts}")
    dev, _ = fold_masks(times, "Final")
    x, y, times = x[dev], y[dev], times[dev]
    pipeline.check_fields(x, times, grid, y)
    require(np.isfinite(y).all(), "Unexpected nonfinite development WRF")
    masks = eda.target_masks(times)
    counts = {key: int(value.sum()) for key, value in masks.items()}
    require(counts == dict(zip(("gfs_valid", *VARIANTS), (2599, 2599, 2575, 2575, 2551))),
            "Unexpected development supervision or GFS counts")
    groups = data_audit.repeated_frames(y, times)
    sample = data_audit.sample_quality(data / "sample_submission.csv", test_times, grid["dem"].shape)
    require(sample["header_matches"]
            and sample["counts"]["rows"] == sample["expected_rows"] == sample["unique_ids"]
            and not any(value for key, value in sample["counts"].items() if key != "rows")
            and not (sample["missing_expected_ids"] or sample["unexpected_ids"])
            and not any(sample["invalid_numeric_fields"].values())
            and not any(sample["missing_numeric_fields"].values())
            and not any(row[key] for row in sample["channels"].values()
                        for key in ("nan", "posinf", "neginf")), "Template IDs or values failed audit")
    report = {
        "inputs": before, "python": platform.python_version(), "numpy": np.__version__,
        "sources": {m.__name__: data_audit.inventory(Path(m.__file__))
                    for m in (data_audit, eda, pipeline)} | {
                        "validator": data_audit.inventory(Path(__file__))},
        "configuration": {"variants": VARIANTS, "layout": "NHWC arrays / LCHW samples",
                          "channels": data_audit.VARS, "units": ["%", "K", "m/s", "m/s"],
                          "timezone": "UTC", "baseline_anomaly_alpha": 1,
                          "window_length": 3, "previous_max_age_hours": 1},
        "splits_structural": split_info, "development_mask_counts": counts,
        "template": sample, "windows_development": {}, "metrics_development": {},
    }
    for policy in ("starter", "previous", "exact"):
        w = windows(times, policy=policy)
        report["windows_development"][policy] = {
            "exact": int(w.availability.sum()), "substituted": int(((w.source >= 0) & ~w.availability).sum()),
            "absent": int((w.source < 0).sum()),
        }
    require(report["windows_development"]["starter"]["substituted"] == 34,
            "Starter fallback differs from A02")
    for fold in ("F1", "F2", "F3"):
        start, end = data_audit.CUTS[fold]
        require(not any(any(t < start for t in g) and any(start <= t < end for t in g) for g in groups),
                f"Repeated target crosses {fold}")
        fit_mask, val = fold_masks(times, fold)
        validation = {}
        report["metrics_development"][fold] = validation
        for variant in VARIANTS:
            valid_fit = int((fit_mask & masks[variant]).sum())
            require(int(fit_mask.sum()) - valid_fit == (0, 24, 24, 48)[VARIANTS.index(variant)],
                    f"Unexpected supervision count in {fold}/{variant}")
            fit = FittedFold.fit(x, y, times, grid, fold, variant)
            scores = {}
            validation[variant] = {"fit_supervised_hours": valid_fit, "baselines": scores}
            for official in (True, False):
                reference = metrics(fit.baseline(x[val], times[val], "climatology"),
                                    y[val], times[val], official_hours=official)["rmse"]
                scores["evaluated_utc" if official else "all_hours"] = {
                    name: metrics(fit.baseline(x[val], times[val], name), y[val], times[val],
                                  official_hours=official, local_reference=reference)
                    for name in BASELINES
                }
    require(before == {name: data_audit.inventory(data / name) for name in data_audit.FILES},
            "Input files changed")
    out.mkdir(parents=True, exist_ok=False)
    (out / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.data, args.out)
