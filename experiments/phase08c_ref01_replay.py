"""Recompute REF01 development predictions from a saved CPU or CUDA bundle."""
import argparse
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader, Subset

from phase08b_session13 import ROOT, audit, load_fit, p, read
from phase08c import load_bundle
from phase08c_ref01 import ReferenceTask


@torch.inference_mode()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    folder = args.bundle
    manifest = folder / "manifest.sha256"
    if manifest.is_file():
        for line in manifest.read_text(encoding="utf8").splitlines():
            digest, name = line.split("  ", 1)
            if Path(name).name != name or audit.inventory(folder / name)["sha256"] != digest:
                raise ValueError(f"Bundle integrity check failed: {name}")
    report, = folder.glob("F[23].json")
    report = read(report)
    pins = read(ROOT / "experiments/configs/phase08b_production_v2.json")["input_sha256"]
    for name in ("train.npz", "static.npz"):
        if audit.inventory(args.data / name)["sha256"] != pins[name]:
            raise ValueError(f"Unexpected data version: {name}")
    torch.set_num_threads(4)
    x, y, dates, grid = load_fit(args.data, False)
    fit, outer = p.fold_masks(dates, report["fold"])
    task, fitted, model = load_bundle(folder, task_type=ReferenceTask)
    for name, field in grid.items():
        np.testing.assert_array_equal(fitted.grid[name], field)
    context = fit | outer
    data = task.dataset(fitted)(x[context], dates[context], slopes=True)
    loader = DataLoader(Subset(data, np.flatnonzero(outer[context])), batch_size=report["batch"])
    scale = torch.as_tensor(fitted.residual_scaling.std)[None, :, None, None]
    mean = torch.as_tensor(fitted.residual_scaling.mean)[None, :, None, None]
    fields = []
    for batch in loader:
        batch.pop("timestamp")
        field = batch["baseline"] + model(batch)[:, task.center] * scale + mean
        field[:, 0].clamp_(0, 100)
        fields.append(field.permute(0, 2, 3, 1).numpy())
    prediction = np.concatenate(fields)
    times = dates[outer]
    with np.load(folder / "outer.npz", allow_pickle=False) as saved:
        np.testing.assert_array_equal(saved["dates"], times)
        reference = saved["prediction"]
    if prediction.shape != reference.shape or not np.isfinite(prediction).all():
        raise ValueError("Invalid replay prediction")
    metrics = p.metrics(prediction, y[outer], times)
    delta = prediction - reference
    print({"cpu_skill": metrics["skill"], "archived_skill": report["metrics"]["skill"],
           "max_abs_per_variable": np.max(np.abs(delta), axis=(0, 1, 2)).tolist(),
           "rmse_difference_per_variable": np.sqrt(np.mean(delta**2, axis=(0, 1, 2))).tolist()})


if __name__ == "__main__":
    main()
