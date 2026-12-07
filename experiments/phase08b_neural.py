"""Development-only global residual experiments and controlled E04 trajectories."""

import argparse
import json
import os
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch import nn

from phase08b import ROOT, PROTOCOL, audit, cnn, environment, eof, features, load_fit
from phase08b import p, peak_ram, read, ridge_weights, summarize, write


CONFIG = ROOT / "experiments/configs/phase08b_neural.json"


def compose(baseline, global_residual, local_residual=0):
    return baseline + global_residual + local_residual


def self_check():
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(0)
        model = GlobalCNN((3, 5, 7, 4), 16, 8, .15).eval()
        inputs = torch.randn(2, 3 * 5 * 7 * 4 + 5)
        value = model(inputs)
        assert value.shape == (2, 8) and torch.isfinite(value).all()
        value.square().mean().backward()
        assert all(param.grad is not None for param in model.parameters())
        basis = torch.linalg.qr(torch.randn(12, 8)).Q
        torch.testing.assert_close((value @ basis.T).square().sum(), value.square().sum())
        torch.testing.assert_close(compose(value, value, -value), value)


class GlobalCNN(nn.Module):
    def __init__(self, shape, width, outputs, dropout):
        super().__init__()
        lags, height, columns, channels = shape
        self.shape = shape
        self.spatial_size = int(np.prod(shape))
        self.encoder = nn.Sequential(
            nn.Conv2d(lags * channels, 24, 3, stride=2, padding=1), nn.GELU(),
            nn.Conv2d(24, 16, 3, stride=2, padding=1), nn.GELU(), nn.Flatten())
        self.head = nn.Sequential(
            nn.Linear(16 * ((height + 3) // 4) * ((columns + 3) // 4) + lags + 2, width),
            nn.GELU(), nn.Dropout(dropout), nn.Linear(width, outputs))

    def forward(self, inputs):
        grid = native_grid(inputs[:, :self.spatial_size], self.shape)
        return self.head(torch.cat((self.encoder(grid), inputs[:, self.spatial_size:]), dim=1))


def native_grid(values, shape):
    lags, height, columns, channels = shape
    grid = values.reshape(-1, lags, height, columns, channels).permute(0, 1, 4, 2, 3)
    return grid.reshape(-1, lags * channels, height, columns)


class LocalCNN(nn.Module):
    def __init__(self, shape, grid, dropout, width=94, outputs=4):
        super().__init__()
        self.shape = shape
        self.spatial_size = int(np.prod(shape))
        self.conv = nn.Sequential(
            nn.Conv2d(shape[0] * shape[-1] + shape[0] + 2, width, 3, padding=1), nn.GELU(),
            nn.Conv2d(width, width, 3, padding=1), nn.GELU(),
            nn.Conv2d(width, width, 3, padding=1), nn.GELU(),
            nn.Dropout2d(dropout), nn.Conv2d(width, outputs, 1))
        lat, lon = grid["gfs_lats"], grid["gfs_lons"]
        yi = np.interp(grid["wrf_lats"], lat[::-1], np.linspace(1, -1, len(lat)))
        xi = np.interp(grid["wrf_lons"], lon, np.linspace(-1, 1, len(lon)))
        points = np.stack(np.meshgrid(xi, yi), axis=-1)
        self.register_buffer("points", torch.as_tensor(points[None], dtype=torch.float32))

    def forward(self, inputs):
        spatial = native_grid(inputs[:, :self.spatial_size], self.shape)
        context = inputs[:, self.spatial_size:, None, None].expand(-1, -1, *spatial.shape[-2:])
        output = self.conv(torch.cat((spatial, context), dim=1))
        field = nn.functional.grid_sample(output, self.points.expand(len(output), -1, -1, -1),
                                          align_corners=True)
        return field.permute(0, 2, 3, 1).flatten(1)


def run(args, cfg):
    started = perf_counter()
    source_hash = audit.inventory(Path(__file__))["sha256"]
    device = args.device
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    protocol = read(PROTOCOL)
    hashes = {name: audit.inventory(args.data / name)["sha256"] for name in ("train.npz", "static.npz")}
    if any(protocol["input_sha256"][name] != value for name, value in hashes.items()):
        raise ValueError("Unexpected development input hash")
    x, y, times, grid = load_fit(args.data, False)
    start, end = (("2024031600", "2024040100") if args.fold == "I1" else audit.CUTS[args.fold])
    use = times < end
    x, y, times = x[use], y[use], times[use]
    inner = cfg["inner_start"][args.fold]
    fit = times < (start if args.historical else inner)
    valid = (times >= inner) & (times < start)
    outer = times >= start
    fitted = p.FittedFold.fit(x[fit], y[fit], times[fit], grid, None)
    base = fitted.baseline(x, times)
    climate = fitted.wrf_climate[p.utc_hour(times)]
    bounds = np.quantile(np.hypot(y[fit, ..., 2], y[fit, ..., 3]), [.5, .9])
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    channels = slice(2, 4) if args.uv else slice(None)
    residual = torch.from_numpy((y - base)[..., channels].copy())
    if not torch.isfinite(residual).all():
        raise ValueError("Expected complete finite D0 supervision")
    field_shape = residual.shape[1:]
    reports = {}
    if args.model == "e04":
        config = {"window": "starter", "baseline": "anomaly"}
        arrays = grid | dict(x_mean=fitted.x_scaling.mean, x_std=fitted.x_scaling.std,
                             r_mean=fitted.residual_scaling.mean, r_std=fitted.residual_scaling.std)
        inputs = torch.from_numpy(cnn.prepare(x, times, arrays, config))
        hours = torch.from_numpy(p.utc_hour(times)).float()
        model = cnn.network(grid, device)
        offset, scale = (torch.as_tensor(arrays[key], device=device) for key in ("r_mean", "r_std"))
        target = (residual - offset.cpu()) / scale.cpu()
        def forward(idx):
            return model(inputs[idx].to(device), hours[idx].to(device))
    else:
        inputs = features(x, times, fit, [2, 1, 0])
        shape = (3, *x.shape[1:])
        if args.model in ("deepesd", "local"):
            offset = residual[fit].mean(0).to(device)
            scale = residual[fit].std(dim=(0, 1, 2)).clamp_min(1e-6).to(device)
            target = ((residual - offset.cpu()) / scale.cpu()).flatten(1)
            if args.model == "deepesd":
                model = nn.Sequential(GlobalCNN(shape, args.width, 12, cfg["dropout"]),
                                      nn.Linear(12, target.shape[1])).to(device)
            else:
                model = LocalCNN(shape, grid, cfg["dropout"]).to(device)
        else:
            official = p.utc_hour(times) % 3 == 0
            offset, scale, centered, basis, _ = eof(residual[fit], residual[valid & official], [args.rank])
            normalized = ((residual - offset) / scale).flatten(1)
            coefficients = normalized @ basis
            coeff_std = coefficients[fit].std(0).clamp_min(1e-6)
            target = coefficients / coeff_std
            for tag, rows in (("inner", valid & official), ("outer", outer & official)):
                ideal = ((coefficients[rows] @ basis.T - normalized[rows]).reshape(-1, *field_shape)
                         * scale)
                reports[tag] = dict(ideal_rmse=ideal.square().mean((0, 1, 2)).sqrt().tolist())
            reports["explained_variance"] = float((centered @ basis).square().sum() / centered.square().sum())
            if args.model == "mlp":
                model = nn.Sequential(nn.Linear(inputs.shape[1], args.width), nn.GELU(),
                                      nn.Dropout(cfg["dropout"]), nn.Linear(args.width, args.rank)).to(device)
            else:
                model = GlobalCNN(shape, args.width, args.rank, cfg["dropout"]).to(device)
            decoder = (coeff_std[:, None] * basis.T).to(device)
            offset, scale = offset.to(device), scale.to(device)
        def forward(idx):
            return model(inputs[idx].to(device))

    def decode(value):
        if args.model in ("mlp", "cnn"):
            value = value @ decoder
        return value.reshape(-1, *field_shape) * scale + offset

    @torch.inference_mode()
    def predict(rows):
        model.eval()
        value = torch.cat([forward(idx).cpu() for idx in
                           np.array_split(np.flatnonzero(rows), int(np.ceil(rows.sum() / cfg["batch"])))])
        return field(value, rows), value

    def field(value, rows):
        forecast = base[rows].copy()
        forecast[..., channels] = compose(forecast[..., channels], decode(value.to(device)).cpu().numpy())
        return forecast

    if args.model not in ("e04", "deepesd") and not args.benchmark:
        xf, xv = inputs[fit], inputs[outer]
        xf_mean = xf.mean(0)
        centered_target = target[fit] - target[fit].mean(0) if args.model == "local" else target[fit]
        value = ridge_weights(xf - xf_mean, xv - xf_mean, .1) @ centered_target
        reports["ridge_matched"] = summarize(field(value, outer), y[outer], times[outer],
                                             climate[outer], bounds, base[outer])
    indices = np.flatnonzero(fit)
    e04 = args.model == "e04"
    lr = .002 if e04 else cfg["learning_rate"]
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4 if e04 else cfg["weight_decay"])
    epochs = 1 if args.benchmark else args.epochs
    horizon = 50 if args.policy == "cycle50" else 25
    scheduler = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=lr, total_steps=horizon * int(np.ceil(len(indices) / cfg["batch"]))) if e04 else None
    params = sum(item.numel() for item in model.parameters())
    write(args.out / "config.json", cfg | {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()})
    preprocessing_seconds = perf_counter() - started
    best = -np.inf
    # The historical run uses fixed epoch 25 and has no checkpoint selection.
    monitor = outer if args.historical else valid
    ref = torch.as_tensor(p.REF[channels], dtype=torch.float32, device=device)
    for epoch in range(1, epochs + 1):
        before = perf_counter()
        model.train()
        np.random.shuffle(indices)
        lr_start = optimizer.param_groups[0]["lr"]
        mean_loss = 0.
        step_rates = []
        for batch_start in range(0, len(indices), cfg["batch"]):
            idx = indices[batch_start:batch_start + cfg["batch"]]
            value = forward(idx)
            if args.loss == "field":
                loss = ((decode(value) - residual[idx].to(device)) / ref).square().mean()
            else:
                loss = (value - target[idx].to(device)).square().mean()
            if not torch.isfinite(loss):
                raise FloatingPointError(f"Nonfinite loss at epoch {epoch}")
            optimizer.zero_grad()
            loss.backward()
            step_rates.append(optimizer.param_groups[0]["lr"])
            optimizer.step()
            if scheduler and (args.policy != "tail" or epoch <= 25):
                scheduler.step()
            mean_loss += loss.item() * len(idx) / len(indices)
        training_seconds = perf_counter() - before
        prediction, value = predict(monitor)
        score = cnn.score(prediction, y[monitor], times[monitor], climate[monitor], True)
        row = dict(epoch=epoch, loss=mean_loss, last_batch_loss=loss.item(), lr_start=lr_start,
                   lr_end=step_rates[-1], lr_mean=float(np.mean(step_rates)),
                   official=score, train_seconds=training_seconds, seconds=perf_counter()-before)
        if e04:
            row["starter_local_skill"] = cnn.score(prediction, y[monitor], times[monitor],
                                                    climate[monitor], False)["local_skill"]
        if args.model in ("mlp", "cnn"):
            row["standardized_coefficient_mse"] = float((value - target[monitor]).square().mean())
        with (args.out / "epochs.jsonl").open("a", encoding="utf-8") as log:
            print(json.dumps(row, allow_nan=False), file=log)
        if not args.historical and score["skill"] > best:
            best, best_epoch = score["skill"], epoch
            torch.save(model.state_dict(), args.out / "best.pt")
        if e04 and epoch in (25, 50):
            torch.save(dict(model=model.state_dict(), optimizer=optimizer.state_dict(),
                            scheduler=scheduler.state_dict(), epoch=epoch), args.out / f"epoch-{epoch}.pt")
            external, _ = predict(outer)
            reports[f"fixed_epoch_{epoch}"] = cnn.score(external, y[outer], times[outer], climate[outer], True)
        if args.policy == "tail" and epoch == 25:
            optimizer.param_groups[0]["lr"] = cfg["e04_tail_lr"]

    if not (args.benchmark or args.historical):
        model.load_state_dict(torch.load(args.out / "best.pt", map_location=device, weights_only=True))
        prediction, value = predict(outer)
        reports["selected_epoch"] = best_epoch
        reports.setdefault("outer", {}).update(
            summarize(prediction, y[outer], times[outer], climate[outer], bounds, base[outer]))
        if args.model in ("mlp", "cnn"):
            official = p.utc_hour(times[outer]) % 3 == 0
            error = (value[official] - target[outer][official]) * coeff_std
            reports["outer"]["coefficient_rmse"] = error.square().mean(0).sqrt().tolist()
        np.save(args.out / "outer.npy", prediction)
    reports.update(parameters=params, preprocessing_seconds=preprocessing_seconds,
                   total_seconds=perf_counter()-started, peak_ram_bytes=peak_ram(),
                   peak_vram_bytes=torch.cuda.max_memory_allocated() if device == "cuda" else None,
                   environment=environment(), logical_cpus=os.cpu_count(), device=device,
                   torch_cuda=torch.version.cuda, gpu=torch.cuda.get_device_name() if device == "cuda" else None,
                   fit_hours=int(fit.sum()), inner_hours=int(valid.sum()), outer_hours=int(outer.sum()),
                   fit_last=str(times[fit][-1]), inner_start=inner, outer_start=start, hashes=hashes,
                   source_sha256=source_hash)
    write(args.out / "report.json", reports)


def main():
    cfg = read(CONFIG)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=("mlp", "cnn", "e04", "deepesd", "local"), required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--fold", choices=("F1", "F2", "F3", "I1"), default="F1")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--rank", type=int, choices=cfg["ranks"], default=64)
    parser.add_argument("--width", type=int, choices=cfg["widths"], default=128)
    parser.add_argument("--seed", type=int, choices=cfg["seeds"], default=0)
    parser.add_argument("--epochs", type=int, choices=(25, 50), default=cfg["epochs"])
    parser.add_argument("--loss", choices=("coefficients", "field"), default="coefficients")
    parser.add_argument("--policy", choices=("cycle25", "tail", "cycle50"), default="cycle25")
    parser.add_argument("--uv", action="store_true")
    parser.add_argument("--historical", action="store_true")
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA unavailable in this PyTorch environment")
    if args.model == "e04":
        if args.uv or args.loss == "field" or (args.epochs == 50) == (args.policy == "cycle25"):
            parser.error("E04 uses four outputs, historical MSE, and a policy matched to its horizon")
    elif args.policy != "cycle25" or args.historical or (args.model in ("deepesd", "local") and args.uv):
        parser.error("Invalid policy or mode for the selected architecture")
    if args.historical and args.epochs != 25:
        parser.error("Historical reproduction has a fixed 25-epoch horizon")
    args.out.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(cfg["threads"])
    torch.set_num_interop_threads(1)
    self_check()
    run(args, cfg)


if __name__ == "__main__":
    main()
