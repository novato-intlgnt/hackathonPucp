"""Fit the frozen S00 reference on development only."""

import argparse
import json
from pathlib import Path
import platform
import subprocess
import time

import numpy as np
import torch

from hackathonpucp import data_audit as audit, eda, pipeline as p, starter_eval as starter


def train(data, out):
    paths = [data / name for name in audit.FILES] + [starter.NOTEBOOK]
    paths += [path for path in (starter.ROOT / "models/modelo.pt",
                                starter.ROOT / "train/submission.csv") if path.exists()]
    inputs = {str(path): audit.inventory(path) for path in paths}
    x, y, times, grid = p.load_training(data)
    dev, _ = p.fold_masks(times, "Final")
    x, y, times = x[dev], y[dev], times[dev]
    p.check_grid(grid)
    p.check_fields(x, times, grid, y)
    if len(times) != 2599 or not np.isfinite(y).all():
        raise ValueError("S00 requires 2599 finite development labels")
    config = dict(model="starter CNN", processing="original", baseline="climatology",
                  variant="D0", loss="mse", window="starter", lags=[2, 1, 0],
                  seed=0, batch=32, prediction_batch=128, optimizer="AdamW",
                  scheduler="OneCycleLR", epochs=25, lr=0.002, weight_decay=0.0001,
                  width=64, selected_epoch=20, selection="median of E00 F1–F3",
                  development_best_epochs={"F1": 20, "F2": 18, "F3": 21},
                  fit_hours=len(times), first_fit=str(times[0]), last_fit=str(times[-1]),
                  device="cpu", threads=4)
    out.mkdir(parents=True, exist_ok=False)
    (out / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    sources = [Path(m.__file__) for m in (audit, eda, p, starter)] + [
        Path(__file__), starter.NOTEBOOK]
    source_info = {path.relative_to(starter.ROOT).as_posix(): audit.inventory(path)
                   for path in sources}
    hour = p.utc_hour(times)
    arrays = starter.original_statistics(x, y, hour, grid)
    w = starter.prepare(x, times, arrays, config)
    target = (y - arrays["wrf_climate"][hour]) / arrays["r_std"]
    if not (np.isfinite(w).all() and np.isfinite(target).all()):
        raise ValueError("Normalization produced nonfinite values")
    np.savez_compressed(out / "processing.npz", **arrays)
    torch.set_num_threads(config["threads"])
    torch.manual_seed(config["seed"])
    np.random.seed(config["seed"])
    device = config["device"]
    model = starter.network(arrays, device)
    started = time.perf_counter()
    with (out / "epochs.jsonl").open("x", encoding="utf-8") as log:
        for epoch, loss, start in starter.train_epochs(
                model, w, hour, target, None, np.arange(len(times)), config, device):
            if epoch == config["selected_epoch"]:
                torch.save(model.state_dict(), out / "weights.pt")
                # Keep a probe from the live checkpoint for the fresh-process reload.
                probe = starter.predict(model, w[:8], hour[:8],
                                        arrays["wrf_climate"][hour[:8]], arrays, device)
                np.save(out / "checkpoint-probe.npy", probe, allow_pickle=False)
            line = json.dumps(dict(epoch=epoch, last_batch_loss=loss,
                                   seconds=time.perf_counter() - start), allow_nan=False)
            print(line, file=log, flush=True)
            print(line, flush=True)
    if any(audit.inventory(Path(path)) != info for path, info in inputs.items()):
        raise RuntimeError("An original input or artifact changed")
    result = dict(config=config, inputs=inputs, sources=source_info,
                  head=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=starter.ROOT,
                                               text=True).strip(),
                  environment=dict(python=platform.python_version(), numpy=np.__version__,
                                   torch=torch.__version__, platform=platform.platform()),
                  training_seconds=time.perf_counter() - started,
                  parameters=sum(v.numel() for v in model.parameters() if v.requires_grad),
                  bundle={name: audit.inventory(out / name)
                          for name in ("config.json", "processing.npz", "weights.pt",
                                       "checkpoint-probe.npy", "epochs.jsonl")})
    (out / "training.json").write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    train(args.data, args.out)
