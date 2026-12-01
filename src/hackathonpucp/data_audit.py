"""Read-only audit of the competition inputs. Emit deterministic JSON."""

import argparse
import csv
import hashlib
import itertools
import json
import platform
import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np


VARS = ("RH", "T", "U", "V")
STAMP = "%Y%m%d%H"
HOUR = timedelta(hours=1)
CUTS = {
    "F1": ("2024040100", "2024050100"),
    "F2": ("2024050100", "2024060100"),
    "F3": ("2024060100", "2024061600"),
    "Final": ("2024061600", "2024070100"),
}
FILES = ("train.npz", "test.npz", "static.npz", "sample_submission.csv")


def load_npz(path, *keys):
    with np.load(path, allow_pickle=False) as archive:
        return {key: archive[key] for key in keys or archive.files}


def inventory(path):
    with path.open("rb") as stream:
        return {"bytes": path.stat().st_size, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()}


def numeric(values):
    finite = values[np.isfinite(values)]
    result = {
        "nan": int(np.isnan(values).sum()),
        "posinf": int(np.isposinf(values).sum()),
        "neginf": int(np.isneginf(values).sum()),
        "min": float(finite.min()) if finite.size else None,
        "max": float(finite.max()) if finite.size else None,
    }
    return result


def channels(array):
    if array.shape[-1] != len(VARS):
        raise ValueError(f"Unexpected channel dimension: {array.shape}")
    stats = {name: numeric(array[..., i]) for i, name in enumerate(VARS)}
    rh = array[..., 0]
    stats["RH"]["finite_outside_0_100"] = int((np.isfinite(rh) & ((rh < 0) | (rh > 100))).sum())
    return stats


def parse_stamp(value):
    if not re.fullmatch(r"[0-9]{10}", value):
        raise ValueError(f"Invalid timestamp: {value!r}")
    return datetime.strptime(value, STAMP).replace(tzinfo=timezone.utc)


def time_quality(times):
    parsed = [parse_stamp(value) for value in times]
    ordered = sorted(set(parsed))
    set_times = set(ordered)
    gaps = [
        {"after": left.strftime(STAMP), "before": right.strftime(STAMP),
         "missing_hours": (right - left) // HOUR - 1}
        for left, right in itertools.pairwise(ordered) if right - left > HOUR
    ]
    return {
        "first": ordered[0].strftime(STAMP), "last": ordered[-1].strftime(STAMP),
        "count": len(times), "unique": len(ordered),
        "duplicate_excess": len(times) - len(ordered),
        "descending_pairs": sum(left > right for left, right in itertools.pairwise(parsed)),
        "hour_histogram": dict(sorted(Counter(t.hour for t in parsed).items())),
        "missing_hours": sum(gap["missing_hours"] for gap in gaps),
        "gaps": gaps,
        "starter_fallbacks": {lag: sum(t - lag * HOUR not in set_times for t in parsed)
                              for lag in (1, 2)},
    }


def repeated_frames(array, times):
    # Byte equality detects repeated complete fields, independently of timestamps.
    groups = {}
    for frame, stamp in zip(array, times, strict=True):
        digest = hashlib.sha256(np.ascontiguousarray(frame)).digest()
        groups.setdefault(digest, []).append(str(stamp))
    return [group for group in groups.values() if len(group) > 1]


def axis_quality(axis):
    delta = np.diff(axis.astype(np.float64))
    return {
        **numeric(axis), "first": float(axis[0]), "last": float(axis[-1]),
        "strictly_increasing": bool((delta > 0).all()),
        "strictly_decreasing": bool((delta < 0).all()),
        "step_min": float(delta.min()), "step_max": float(delta.max()),
        "uniform_at_1e_5_degrees": bool(np.allclose(delta, delta.mean(), rtol=0, atol=1e-5)),
    }


def sample_quality(path, times, shape):
    rows, cols = shape
    positions = {stamp: i for i, stamp in enumerate(times)}
    evaluated = [stamp for stamp in sorted(positions) if int(stamp[-2:]) % 3 == 0]
    expected = {f"{stamp}_{r:02d}_{c:02d}" for stamp in evaluated
                for r in range(rows) for c in range(cols)}
    seen = set()
    values = np.full((len(expected), len(VARS)), np.nan)
    counts = Counter()
    missing = Counter()
    invalid = Counter()
    by_hour = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader)
        for i, row in enumerate(reader):
            counts["rows"] += 1
            if i == len(values):
                values = np.concatenate((values, np.full((max(1, i), len(VARS)), np.nan)))
            if len(row) != 5:
                counts["wrong_width"] += 1
                continue
            key = row[0]
            counts["missing_id"] += not key.strip()
            counts["duplicate_ids"] += key in seen
            seen.add(key)
            match = re.fullmatch(r"([0-9]{10})_([0-9]{2})_([0-9]{2})", key)
            if match:
                stamp, r, c = match.groups()
                by_hour[stamp] += 1
                counts["starter_unindexable"] += (
                    stamp not in positions or int(r) >= rows or int(c) >= cols
                )
                block, cell = divmod(i, rows * cols)
                counts["order_mismatches"] += (
                    block >= len(evaluated) or stamp != evaluated[block]
                    or (int(r), int(c)) != divmod(cell, cols)
                )
            else:
                counts["malformed_id"] += 1
                counts["starter_unindexable"] += 1
                counts["order_mismatches"] += 1
            for k, (name, item) in enumerate(zip(VARS, row[1:])):
                if not item.strip():
                    missing[name] += 1
                    continue
                try:
                    values[i, k] = float(item)
                except ValueError:
                    invalid[name] += 1
    return {
        "header": header, "header_matches": header == ["id", *VARS],
        "counts": {key: counts[key] for key in (
            "rows", "wrong_width", "missing_id", "duplicate_ids", "malformed_id",
            "starter_unindexable", "order_mismatches")},
        "unique_ids": len(seen), "expected_rows": len(expected),
        "missing_expected_ids": len(expected - seen), "unexpected_ids": len(seen - expected),
        "timestamp_count": len(by_hour), "rows_per_timestamp_histogram": dict(Counter(by_hour.values())),
        "missing_numeric_fields": {name: missing[name] for name in VARS},
        "invalid_numeric_fields": {name: invalid[name] for name in VARS},
        "channels": channels(values[:counts["rows"]]),
    }


def splits(times):
    return {
        name: {"validation_start_inclusive_utc": start, "validation_end_exclusive_utc": end,
               "fit_hours": int((times < start).sum()),
               "validation_hours": int(((times >= start) & (times < end)).sum()),
               "validation_evaluated_hours": sum(start <= t < end and int(t[-2:]) % 3 == 0 for t in times)}
        for name, (start, end) in CUTS.items()
    }


def audit(data):
    before = {name: inventory(data / name) for name in FILES}
    arrays = {name: load_npz(data / name) for name in FILES[:3]}
    train, test, static = (arrays[name] for name in FILES[:3])
    variables = static["vars"].astype(str).tolist()
    if variables != list(VARS):
        raise ValueError(f"Channel order differs from the documented contract: {variables}")
    ttr, tte = (archive["times"].astype(str) for archive in (train, test))
    grids = {name: axis_quality(static[name]) for name in
             ("gfs_lats", "gfs_lons", "wrf_lats", "wrf_lons")}
    gfs_shape, wrf_shape = [
        tuple(len(static[f"{grid}_{axis}"]) for axis in ("lats", "lons"))
        for grid in ("gfs", "wrf")
    ]
    fields = {"train.X": (train["X"], ttr), "train.Y": (train["Y"], ttr), "test.X": (test["X"], tte)}
    duplicates = {name: repeated_frames(array, times) for name, (array, times) in fields.items()}
    wrf_repeats = duplicates["train.Y"]
    result = {
        "environment": {"python": platform.python_version(), "numpy": np.__version__},
        "inventory": before,
        "npz": {name: {key: {"shape": array.shape, "dtype": str(array.dtype)}
                       for key, array in members.items()} for name, members in arrays.items()},
        "variables_static": variables,
        "time": {"train": time_quality(ttr), "test": time_quality(tte),
                 "train_test_overlap": len(set(ttr) & set(tte)),
                 "missing_hours_between_train_and_test": (parse_stamp(min(tte)) - parse_stamp(max(ttr))) // HOUR - 1,
                 "shared_train_time_axis_lengths_equal": len(ttr) == len(train["X"]) == len(train["Y"]),
                 "test_time_axis_length_matches": len(tte) == len(test["X"])},
        "grids": grids,
        "spatial": {
            "gfs_axes_match_X": all(a.shape[1:3] == gfs_shape for a in (train["X"], test["X"])),
            "wrf_axes_match_Y_and_dem": train["Y"].shape[1:3] == static["dem"].shape == wrf_shape,
            "wrf_inside_gfs": all(grids[f"gfs_{axis}"]["min"] <= grids[f"wrf_{axis}"]["min"]
                                  <= grids[f"wrf_{axis}"]["max"] <= grids[f"gfs_{axis}"]["max"]
                                  for axis in ("lats", "lons")),
            "dem": numeric(static["dem"]),
            "dem_nonconstant": bool(np.ptp(static["dem"]) > 0),
        },
        "fields": {name: {"channels": channels(array),
                          "byte_duplicate_frames": sum(len(group) - 1 for group in duplicates[name]),
                          "repeated_frame_timestamps": duplicates[name]}
                   for name, (array, _) in fields.items()},
        "sample": sample_quality(data / FILES[-1], tte, wrf_shape),
        "splits": splits(ttr),
        "wrf_repeat_groups_crossing_fit_validation": {
            name: sum(any(t < start for t in group) and any(start <= t < end for t in group)
                      for group in wrf_repeats)
            for name, (start, end) in CUTS.items()
        },
        "starter": {
            "example_timestamp_count": int((ttr == "2024050118").sum()),
            "fit_utc_hour_histogram": dict(sorted(Counter(t[-2:] for t in ttr[ttr < CUTS["Final"][0]]).items())),
        },
    }
    if before != {name: inventory(data / name) for name in FILES}:
        raise RuntimeError("Inputs changed during audit")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.data), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
