"""Score fixed UV additions to archived development E16 predictions."""

import argparse
from pathlib import Path

import numpy as np
import torch

from phase08b import CONFIG, ROOT, PROTOCOL, audit, bundles, load_fit, p, read, summarize, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--runs", type=Path, default=ROOT / ".local-runs")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    cfg = read(CONFIG)
    torch.set_num_threads(cfg["threads"])
    hashes = {name: audit.inventory(args.data / name)["sha256"] for name in ("train.npz", "static.npz")}
    if any(read(PROTOCOL)["input_sha256"][key] != value for key, value in hashes.items()):
        raise ValueError("Development inputs differ from A01")
    x, y, times, grid = load_fit(args.data, False)
    args.out.mkdir(parents=True, exist_ok=False)
    for fold in ("F1", "F2", "F3"):
        start, end = audit.CUTS[fold]
        fit, rows = times < start, (times >= start) & (times < end)
        truth, dates = y[rows], times[rows]
        official = p.utc_hour(dates) % 3 == 0
        fitted = p.FittedFold.fit(x[fit], y[fit], times[fit], grid, None)
        climate = fitted.wrf_climate[p.utc_hour(dates)]
        bounds = np.quantile(np.hypot(y[fit, ..., 2], y[fit, ..., 3]), [.5, .9])
        members, _ = bundles(args.runs, cfg, fold, x, times, truth, rows, climate, hashes)
        e04, cal = members["E04"], members["calibrated"]
        reference = e04 + (cal - e04) * np.float32(.5)
        report = {}
        for rank in (64, 128):
            run = args.runs / f"phase08b-s2-{fold}-uv-{rank}"
            source = read(run / "report.json")
            config = read(run / "config.json")
            field = np.load(run / "outer.npy", allow_pickle=False)
            if (source["outer_start"] != start or source["hashes"] != hashes
                    or (config["fold"], config["model"], config["uv"], config["rank"], config["seed"])
                    != (fold, "cnn", True, rank, 0) or field.shape != truth.shape
                    or not np.isfinite(field).all()):
                raise ValueError(f"Unexpected prediction or provenance: {run}")
            combined = reference.copy()
            combined[..., 2:] += .5 * (field[..., 2:] - combined[..., 2:])
            assert np.array_equal(combined[..., :2], reference[..., :2])
            report[f"uv_cnn{rank}_half"] = summarize(combined, truth, dates, climate, bounds, reference)
            report[f"uv_cnn{rank}_half"]["error_correlation_uv"] = [
                float(np.corrcoef((field[official, ..., j] - truth[official, ..., j]).ravel(),
                                  (reference[official, ..., j] - truth[official, ..., j]).ravel())[0, 1])
                for j in (2, 3)]
        write(args.out / f"{fold}.json", report)


if __name__ == "__main__":
    main()
