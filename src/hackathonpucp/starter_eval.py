"""Evaluate the original starter CNN on development folds without touching the holdout."""

import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import time

import numpy as np
import torch
from torch.nn import functional as F

from hackathonpucp import data_audit, neural_models, pipeline as p

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK = ROOT / "train/starter_notebook.ipynb"


def network(grid, device, *, terrain=False, architecture="starter", context_channels=0):
    if terrain and architecture == "unet":
        raise ValueError("U-Net and terrain features are separate ablations")
    # Reuse the verified notebook's network definition and its static tensors.
    cells = json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]
    source, = ("".join(cell["source"]) for cell in cells
               if cell["cell_type"] == "code" and "class Net(nn.Module):" in "".join(cell["source"]))
    definition = source[source.index("glat, glon ="):source.index("def to_t(")]
    scope = dict(np=np, torch=torch, nn=torch.nn, F=F, st=grid, dem=grid["dem"], dev=device)
    exec(compile(definition, str(NOTEBOOK), "exec"), scope)
    model = scope["Net"]().to(device)
    if architecture == "dilated":
        model.dec[2] = neural_models.DilatedResidual(
            torch.nn.Conv2d(64, 64, 3, dilation=2, padding=2, device=device))
        model.dec[3] = torch.nn.Identity()
    if architecture == "unet":
        model.dec = neural_models.UNetDecoder().to(device)
    if context_channels or architecture in ("temporal_cnn", "convlstm"):
        model = neural_models.TemporalModel(model, scope["GRID"], scope["DEM"],
                                            architecture == "convlstm", context_channels).to(device)
    if terrain:
        slopes = p.terrain_features(grid, slopes=True)[1:]
        scale = slopes.std((1, 2), keepdims=True)
        slopes = (slopes - slopes.mean((1, 2), keepdims=True)) / np.where(scale > 0, scale, 1)
        features = torch.as_tensor(slopes, device=device)[None]
        old = model.dec[0]
        first = torch.nn.Conv2d(old.in_channels + features.shape[1], old.out_channels, 3,
                                padding=1, device=device)
        with torch.no_grad():
            first.weight.zero_()
            first.weight[:, :old.in_channels].copy_(old.weight)
            first.bias.copy_(old.bias)
        model.dec[0] = first
        model.dec.register_forward_pre_hook(
            lambda _, args: (torch.cat((args[0], features.expand(len(args[0]), -1, -1, -1)), 1),))
    return model


def masked_loss(pred, target, valid, loss, physical_scale=None):
    if loss == "weighted_mse":
        error = (pred[valid] - target[valid]) * physical_scale.expand_as(pred)[valid]
        return error.square().mean()
    pred, target = pred[valid], target[valid]
    return F.mse_loss(pred, target) if loss == "mse" else F.l1_loss(pred, target)


def prepare(x, times, arrays, config):
    window = p.windows(times, policy=config["window"])
    # NaN ages remain diagnostic metadata. This CNN only consumes GFS and UTC hour.
    values = window.values((x - arrays["x_mean"]) / arrays["x_std"])
    if config.get("architecture") in ("temporal_cnn", "convlstm"):
        mask = np.broadcast_to(window.availability[..., None, None, None], (*values.shape[:-1], 1))
        values = np.concatenate((np.where(mask, values, 0), mask), axis=-1)
    return values


def fields(x, times, arrays, config):
    return p.baseline_fields(x, p.utc_hour(times), arrays, arrays["gfs_climate"],
                             arrays["wrf_climate"], config["baseline"], arrays.get("anomaly_weights"))


@torch.inference_mode()
def predict(model, inputs, hour, base, arrays, device, batch=128):
    model.eval()
    output = []
    for start in range(0, len(hour), batch):
        s = slice(start, start + batch)
        residual = model(torch.as_tensor(inputs[s], device=device),
                         torch.as_tensor(hour[s], device=device).float()).cpu().numpy()
        output.append(base[s] + (residual * arrays["r_std"] + arrays["r_mean"]))
    return np.concatenate(output)


def load_bundle(out, device):
    config = json.loads((out / "config.json").read_text(encoding="utf-8"))
    with np.load(out / "processing.npz", allow_pickle=False) as saved:
        arrays = dict(saved)
    model = network(arrays, device, terrain=config.get("terrain", False),
                    architecture=config.get("architecture", "starter"))
    model.load_state_dict(torch.load(out / "weights.pt", map_location=device, weights_only=True))
    return model, arrays, config


def score(pred, truth, times, climatology, official):
    reference = p.metrics(climatology, truth, times, official_hours=official)["rmse"]
    result = p.metrics(pred, truth, times, official_hours=official, local_reference=reference)
    result["local_reference"] = reference
    result["coverage"] = [count / (truth.shape[1] * truth.shape[2] *
                                   (sum(p.utc_hour(times) % 3 == 0) if official else len(times)))
                          for count in result["count"]]
    return result


def diagnostics(pred, truth, times, dem, fit_y, official):
    h = p.utc_hour(times)
    rows = h % 3 == 0 if official else np.ones(len(h), dtype=bool)
    result = {"utc_hour": {}, "elevation_m": {}, "target_extremes": {}}
    for hour in np.unique(h[rows]):
        pick = rows & (h == hour)
        result["utc_hour"][str(hour)] = p.metrics(pred[pick], truth[pick], times[pick],
                                                official_hours=False)
    for lo, hi in ((0, 2000), (2000, 3000), (3000, 4000), (4000, 5000), (5000, 10000)):
        cells = (dem >= lo) & (dem < hi)
        if cells.any():
            result["elevation_m"][f"[{lo},{hi})"] = p.metrics(
                pred[rows][:, cells, None], truth[rows][:, cells, None], times[rows],
                official_hours=False)
    delta = pred[rows].astype(np.float64) - truth[rows]
    for channel, name in enumerate(data_audit.VARS):
        thresholds = np.quantile(fit_y[..., channel], (0.05, 0.95))
        for label, threshold, mask in (
            ("low", thresholds[0], truth[rows, ..., channel] <= thresholds[0]),
            ("high", thresholds[1], truth[rows, ..., channel] >= thresholds[1]),
        ):
            error = delta[..., channel][mask]
            result["target_extremes"][f"{name}_{label}"] = dict(
                threshold=float(threshold), count=len(error),
                rmse=float(np.sqrt(np.mean(error ** 2))) if len(error) else None,
                mae=float(np.abs(error).mean()) if len(error) else None,
                bias=float(error.mean()) if len(error) else None)
    return result


def original_statistics(x, y, hour, grid):
    cy = np.stack([y[hour == k].mean(0) for k in range(24)])
    return grid | dict(x_mean=x.mean((0, 1, 2)), x_std=x.std((0, 1, 2)),
                       wrf_climate=cy, gfs_climate=np.empty(0, np.float32),
                       r_mean=np.zeros(4, np.float32),
                       r_std=(y - cy[hour]).std((0, 1, 2)))


def train_epochs(model, w, hour, target, valid, indices, config, device, residual_std=None):
    opt = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-4)
    epochs = config["epochs"]
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=2e-3, total_steps=epochs * int(np.ceil(len(indices) / 32)))
    physical_scale = None
    if config["loss"] == "weighted_mse":
        physical_scale = torch.as_tensor(residual_std / p.REF, dtype=torch.float32, device=device)
    for epoch in range(1, epochs + 1):
        epoch_start = time.perf_counter()
        model.train()
        np.random.shuffle(indices)
        to_tensor = lambda array: torch.as_tensor(array, device=device)
        for start in range(0, len(indices), 32):
            idx = indices[start:start + 32]
            pred = model(to_tensor(w[idx]), to_tensor(hour[idx]).float())
            true = to_tensor(target[idx])
            if config["processing"] == "original" and config["loss"] == "mse":
                loss = F.mse_loss(pred, true)
            else:
                loss = masked_loss(pred, true, to_tensor(valid[idx]), config["loss"], physical_scale)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
        yield epoch, loss.item(), epoch_start


def run(data, out, config):
    before = {str(path): data_audit.inventory(path) for path in (
        *(data / name for name in data_audit.FILES), NOTEBOOK,
        *(path for path in (ROOT / "models/modelo.pt", ROOT / "train/submission.csv") if path.exists()))}
    out.mkdir(parents=True, exist_ok=False)
    x, y, times, grid = p.load_training(data)
    dev, _ = p.fold_masks(times, "Final")
    x, y, times = x[dev], y[dev], times[dev]
    train, val = p.fold_masks(times, config["fold"])
    hour = p.utc_hour(times)
    fit_y = y[train]
    if config["processing"] == "original":
        assert config["baseline"] == "climatology" and config["variant"] == "D0"
        arrays = original_statistics(x[train], fit_y, hour[train], grid)
    else:
        fit = p.FittedFold.fit(x, y, times, grid, config["fold"], config["variant"],
                              config["baseline"])
        arrays = grid | dict(x_mean=fit.x_scaling.mean, x_std=fit.x_scaling.std,
                             wrf_climate=fit.wrf_climate, gfs_climate=fit.gfs_climate,
                             r_mean=fit.residual_scaling.mean, r_std=fit.residual_scaling.std)
        if fit.anomaly_weights is not None:
            arrays["anomaly_weights"] = fit.anomaly_weights
    b = fields(x, times, arrays, config)
    w = prepare(x, times, arrays, config)
    if config["processing"] == "common":
        # Exercise the common sample layout against the batched CNN adapter.
        sample = fit.dataset(x, times, y, policy=config["window"])[0]
        if w.shape[-1] == 4:
            np.testing.assert_array_equal(np.moveaxis(sample["x_native"], 1, -1), w[0])
        np.testing.assert_allclose(np.moveaxis(sample["baseline"], 0, -1), b[0])
    valid = p.supervision(times, y, config["variant"])
    indices = np.flatnonzero(train & valid.any(axis=(1, 2, 3)))
    target = np.where(valid, (y - b - arrays["r_mean"]) / arrays["r_std"], 0)
    np.testing.assert_allclose((b + target * arrays["r_std"] + arrays["r_mean"])[valid],
                               y[valid], rtol=2e-6, atol=2e-5)
    assert np.isfinite(w).all()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.manual_seed(config["seed"])
    np.random.seed(config["seed"])
    model = network(arrays, device, terrain=config.get("terrain", False),
                    architecture=config.get("architecture", "starter"))
    v_x, v_h, v_b, v_y, v_t = w[val], hour[val], b[val], y[val], times[val]
    climate = arrays["wrf_climate"][v_h]
    local = np.sqrt(((climate - v_y) ** 2).mean(axis=(0, 1, 2)))
    best = -np.inf
    started = time.perf_counter()
    selection = config.get("selection", "local")
    alternate_best = -np.inf
    config.update(batch=32, prediction_batch=128, lr=0.002, weight_decay=0.0001,
                  scheduler="OneCycleLR", max_lag_age_hours=1, lags=[2, 1, 0],
                  checkpoint_selection=("starter local skill, all hours" if selection == "local"
                                        else "fixed reference skill, official hours"), width=64)
    (out / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    np.savez_compressed(out / "processing.npz", **arrays)
    for epoch, loss, epoch_start in train_epochs(
        model, w, hour, target, valid, indices, config, device, arrays["r_std"]
    ):
        val_pred = predict(model, v_x, v_h, v_b, arrays, device)
        rmse = np.sqrt(((val_pred - v_y) ** 2).mean(axis=(0, 1, 2)))
        skill = float(1 - (rmse / local).mean())
        official_skill = p.metrics(val_pred, v_y, v_t)["skill"]
        criterion = official_skill if selection == "official" else skill
        alternate = skill if selection == "official" else official_skill
        if config.get("compare_selection") and alternate > alternate_best:
            alternate_best, alternate_epoch = alternate, epoch
            alternate_prediction = val_pred
            torch.save(model.state_dict(), out / "weights_alternate.pt")
        if criterion > best:
            best, best_epoch = criterion, epoch
            best_local_skill = skill
            torch.save(model.state_dict(), out / "weights.pt")
            best_prediction = val_pred
        line = dict(epoch=epoch, last_batch_loss=loss, starter_local_skill=skill,
                    official_skill=official_skill,
                    rmse=rmse.tolist(), seconds=time.perf_counter() - epoch_start)
        with (out / "epochs.jsonl").open("a", encoding="utf-8") as log:
            print(json.dumps(line, allow_nan=False), file=log)
        print(json.dumps(line), flush=True)
    training_seconds = time.perf_counter() - started
    reloaded, saved, saved_config = load_bundle(out, device)
    saved_prediction = predict(reloaded, prepare(x, times, saved, saved_config)[val],
                               v_h, fields(x[val], v_t, saved, saved_config), saved, device)
    np.testing.assert_array_equal(best_prediction, saved_prediction)
    clipped = best_prediction.copy()
    clipped[..., 0] = np.clip(clipped[..., 0], 0, 100)
    latency = []
    for iteration in range(25):
        start = time.perf_counter()
        predict(reloaded, v_x[:1], v_h[:1], v_b[:1], saved, device)
        if iteration >= 5:
            latency.append((time.perf_counter() - start) * 1000)
    result = {
        "config": config, "inputs": before, "fixed_reference": p.REF.tolist(),
        "head": subprocess.check_output(["git.exe" if os.name == "nt" else "git",
                                         "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "sources": {str(path.relative_to(ROOT)): data_audit.inventory(path) for path in
                    (Path(__file__), Path(p.__file__), Path(data_audit.__file__),
                     Path(neural_models.__file__), NOTEBOOK)},
        "environment": dict(python=platform.python_version(), numpy=np.__version__,
                            torch=torch.__version__, platform=platform.platform(),
                            cpu=os.getenv("PROCESSOR_IDENTIFIER", platform.processor()),
                            threads=torch.get_num_threads(), cuda=torch.version.cuda,
                            gpu=torch.cuda.get_device_name() if device == "cuda" else None),
        "best_epoch": best_epoch, "starter_local_skill": best_local_skill, "serialization_parity": True,
        "training_seconds_including_epoch_validation": training_seconds,
        "parameters": sum(param.numel() for param in model.parameters() if param.requires_grad),
        "fit_hours_supervised": len(indices), "validation_hours": len(v_t),
        "latency_prepared_batch1_ms": dict(zip(("median", "p95"),
                                              np.percentile(latency, (50, 95)).tolist())),
        "peak_vram_mb": torch.cuda.max_memory_allocated() / 1e6 if device == "cuda" else None,
        "metrics": {},
    }
    for label, official in (("official_hours", True), ("all_hours", False)):
        result["metrics"][label] = {
            "starter": score(best_prediction, v_y, v_t, climate, official),
            "clipped": score(clipped, v_y, v_t, climate, official),
            "diagnostics": diagnostics(best_prediction, v_y, v_t, grid["dem"], fit_y, official),
        }
    if config.get("compare_selection"):
        reloaded.load_state_dict(torch.load(out / "weights_alternate.pt", map_location=device,
                                            weights_only=True))
        np.testing.assert_array_equal(alternate_prediction, predict(
            reloaded, v_x, v_h, v_b, saved, device))
        result["alternate_checkpoint"] = dict(
            epoch=alternate_epoch,
            selection="local" if selection == "official" else "official",
            official_hours=score(alternate_prediction, v_y, v_t, climate, True),
            all_hours=score(alternate_prediction, v_y, v_t, climate, False),
        )
    if os.name == "nt":
        try:
            import psutil
        except ImportError:
            pass
        else:
            result["peak_ram_mb"] = psutil.Process().memory_info().peak_wset / 1e6
    if any(info != data_audit.inventory(Path(path)) for path, info in before.items()):
        raise RuntimeError("Original inputs or artifacts changed")
    (out / "report.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("fold", choices=("F1", "F2", "F3"))
    parser.add_argument("--epochs", type=int, choices=(2, 25), default=25)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--processing", choices=("original", "common"), default="original")
    parser.add_argument("--variant", choices=("D0", "D1", "D2", "D3"), default="D0")
    parser.add_argument("--baseline", choices=("climatology", "anomaly", "anomaly_calibrated"), default="climatology")
    parser.add_argument("--window", choices=("starter", "previous", "exact"), default="starter")
    parser.add_argument("--loss", choices=("mse", "mae", "weighted_mse"), default="mse")
    parser.add_argument("--selection", choices=("local", "official"), default=argparse.SUPPRESS)
    parser.add_argument("--compare-selection", action="store_true", default=argparse.SUPPRESS)
    parser.add_argument("--architecture", choices=("starter", "dilated", "unet", "temporal_cnn", "convlstm"),
                        default=argparse.SUPPRESS)
    parser.add_argument("--terrain", action="store_true", default=argparse.SUPPRESS)
    args = vars(parser.parse_args())
    run(args.pop("data"), args.pop("out"), args)
