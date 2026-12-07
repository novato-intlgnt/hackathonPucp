"""Prepare the authorized local Z06 candidate. Never submits to Kaggle."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from phase08b_production import export_csv, submission
from phase08b_session13 import ROOT, audit, load_fit, midnight, p, read, write
from phase08b_sk02 import UV8_UTC_SHA256


def export_candidate(path, template, fields, times, base):
    result = export_csv(path, template, fields, times)
    reloaded = pd.read_csv(path, dtype=str, keep_default_na=False)
    outside = ~base["id"].str.slice(8, 10).eq("00")
    pd.testing.assert_frame_equal(reloaded.loc[outside], base.loc[outside])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--sk02", type=Path, help="Use the frozen SK02 CSV outside 00 UTC")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--authorization", required=True, help="Reference to team approval and rules review")
    args = parser.parse_args()
    data = ROOT / "data"
    pins = read(ROOT / "experiments/configs/phase08b_production_v2.json")["input_sha256"]
    hashes = {name: audit.inventory(data / name)["sha256"] for name in pins}
    if hashes != pins or audit.inventory(args.base)["sha256"] != UV8_UTC_SHA256:
        raise ValueError("Input fingerprint mismatch")
    x, y, dates, grid = load_fit(data, True)
    test = audit.load_npz(data / "test.npz", "X", "times")
    times = test["times"]
    p.check_grid(grid)
    p.check_fields(test["X"], times, grid)
    p.check_fields(x, dates, grid, y)
    base = pd.read_csv(args.base, dtype=str, keep_default_na=False)
    candidate = "UV8-UTC-Z06"
    base_hash = UV8_UTC_SHA256
    if args.sk02:
        record = next(row for row in read(ROOT / "experiments/submissions.json")["submissions"]
                      if row["candidate_id"] == "UV8-UTC-SK02")
        base_hash = audit.inventory(args.sk02)["sha256"]
        if base_hash != record["csv_sha256"]:
            raise ValueError("SK02 fingerprint mismatch")
        base = pd.read_csv(args.sk02, dtype=str, keep_default_na=False)
        candidate = "UV8-UTC-SK02-Z06"
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    pd.testing.assert_series_equal(base["id"], template["id"])
    indices = base["id"].str.split("_", expand=True).astype("int64")
    time_index = pd.Index(times.astype("int64")).get_indexer(indices[0])
    if (time_index < 0).any() or tuple(base.columns) != submission.COLUMNS:
        raise ValueError("Unexpected baseline IDs or columns")
    fields = np.zeros((len(times), *grid["dem"].shape, 4), dtype="float64")
    fields[time_index, indices[1], indices[2]] = base[list(audit.VARS)].astype(float)
    at_zero = p.utc_hour(times) == 0
    fields[at_zero] = midnight(x, y, grid, p.utc_hour(dates) == 0, test["X"][at_zero])
    args.out.mkdir(parents=True, exist_ok=False)
    path = args.out / f"submission_phase08b_{candidate.replace('-', '_')}.csv"
    result = export_candidate(path, template, fields, times, base)
    write(args.out / "validation.json", dict(result=result, input_sha256=hashes, candidate=candidate,
          baseline_sha256=base_hash, authorization=args.authorization))


if __name__ == "__main__":
    main()
