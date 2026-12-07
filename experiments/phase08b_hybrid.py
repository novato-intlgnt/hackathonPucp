"""Retrospective F3 pilot with a local UV correction fitted on temporal Ridge errors."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from phase08b import ROOT, PROTOCOL, audit, cnn, environment, eof, features
from phase08b import load_fit, p, peak_ram, read, ridge_weights, summarize, write
from phase08b_neural import CONFIG, LocalCNN, compose


def global_fields(x, y, times, grid, fit, query, rank):
    fitted = p.FittedFold.fit(x[fit], y[fit], times[fit], grid, None)
    baseline = fitted.baseline(x[query], times[query])
    residual = torch.from_numpy(y[fit] - fitted.baseline(x[fit], times[fit]))
    offset, scale, centered, basis, _ = eof(residual, residual[:1], [rank])
    inputs = features(x, times, fit, [2, 1, 0])
    xf, xq = inputs[fit], inputs[query]
    center = xf.mean(0)
    coeff = (ridge_weights(xf - center, xq - center, .1) @ (centered @ basis))
    correction = (coeff @ basis.T).reshape(baseline.shape) * scale + offset
    return baseline, correction.numpy(), fitted


def predict(model, inputs, rows, field, scale, batch, device):
    model.eval()
    with torch.inference_mode():
        values = torch.cat([model(idx.to(device)).cpu() for idx in inputs[rows].split(batch)])
    forecast = field.copy()
    forecast[..., 2:] = compose(forecast[..., 2:], values.reshape(forecast[..., 2:].shape).numpy() * scale)
    return forecast


def train(name, args, cfg, inputs, grid, x, y, times, fit, inner, outer, oof, ref, climate, scale):
    hybrid = cfg["hybrid"]
    torch.manual_seed(hybrid["seed"])
    generator = np.random.default_rng(hybrid["seed"])
    model = LocalCNN((3, *x.shape[1:]), grid, cfg["dropout"], hybrid["width"], 2).to(args.device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=cfg["learning_rate"], weight_decay=cfg["weight_decay"])
    residual = y[fit, ..., 2:] - oof[..., 2:]
    train_x = inputs[fit]
    target = torch.from_numpy((residual / scale).reshape(len(residual), -1))
    best, trajectory = -np.inf, []
    started = perf_counter()
    for epoch in range(1, (1 if args.benchmark else cfg["epochs"]) + 1):
        epoch_start = perf_counter()
        model.train()
        loss_sum = 0.
        for idx in np.array_split(generator.permutation(len(train_x)),
                                  int(np.ceil(len(train_x) / cfg["batch"]))):
            value = model(train_x[idx].to(args.device))
            loss = (value - target[idx].to(args.device)).square().mean()
            if not torch.isfinite(loss):
                raise FloatingPointError(f"{name}: nonfinite loss at epoch {epoch}")
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            loss_sum += loss.item() * len(idx)
        inner_pred = predict(model, inputs, inner, ref[inner], scale, cfg["batch"], args.device)
        score = cnn.score(inner_pred, y[inner], times[inner], climate[inner], True)
        trajectory.append(dict(epoch=epoch, loss=loss_sum / len(train_x), official=score,
                               seconds=perf_counter() - epoch_start))
        if score["skill"] > best:
            best, selected = score["skill"], epoch
            torch.save(model.state_dict(), args.out / f"{name}.pt")
    result = dict(parameters=sum(v.numel() for v in model.parameters()),
                  seconds=perf_counter() - started, selected_epoch=selected, epochs=trajectory)
    if not args.benchmark:
        model.load_state_dict(torch.load(args.out / f"{name}.pt", weights_only=True, map_location=args.device))
        result["outer"] = predict(model, inputs, outer, ref[outer], scale, cfg["batch"], args.device)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--benchmark", action="store_true")
    args = parser.parse_args()
    if args.device == "cuda":
        if not torch.cuda.is_available():
            parser.error("CUDA unavailable in this PyTorch environment")
        torch.cuda.reset_peak_memory_stats()
    cfg = read(CONFIG)
    torch.set_num_threads(cfg["threads"])
    torch.set_num_interop_threads(1)
    hashes = {name: audit.inventory(args.data / name)["sha256"] for name in ("train.npz", "static.npz")}
    expected = read(PROTOCOL)["input_sha256"]
    if any(h != expected[name] for name, h in hashes.items()):
        raise ValueError("Development inputs differ from A01")
    x, y, times, grid = load_fit(args.data, False)
    spec = cfg["hybrid"]
    start, end = audit.CUTS[spec["fold"]]
    internal = cfg["inner_start"][spec["fold"]]
    use = times < end
    x, y, times = x[use], y[use], times[use]
    outer, inner, prefix = times >= start, (times >= internal) & (times < start), times < internal
    edges = [*spec["oof_starts"], internal]
    fit = (times >= edges[0]) & prefix
    started = perf_counter()
    bases, globals_, blocks = [], [], []
    for begin, stop in zip(edges, edges[1:]):
        past, block = times < begin, (times >= begin) & (times < stop)
        assert times[past][-1] < times[block][0]
        baseline, correction, _ = global_fields(x, y, times, grid, past, block, spec["rank"])
        bases.append(baseline)
        globals_.append(correction)
        blocks.append(dict(fit_last=str(times[past][-1]), first=str(times[block][0]),
                           last=str(times[block][-1]), hours=int(block.sum())))
    baseline_oof, residual_oof = np.concatenate(bases), np.concatenate(globals_)
    assert len(baseline_oof) == int(fit.sum())
    baseline, correction, fitted = global_fields(x, y, times, grid, prefix, np.ones(len(times), bool), spec["rank"])
    matched_base, matched_correction, _ = global_fields(x, y, times, grid, fit, outer, spec["rank"])
    wind_only = np.zeros_like(correction)
    wind_only[..., 2:] = correction[..., 2:]
    with_global = compose(baseline, wind_only)
    oof_global = baseline_oof.copy()
    oof_global[..., 2:] = compose(oof_global[..., 2:], residual_oof[..., 2:])
    climate = fitted.wrf_climate[p.utc_hour(times)]
    bounds = np.quantile(np.hypot(y[prefix, ..., 2], y[prefix, ..., 3]), [.5, .9])
    inputs = features(x, times, fit, [2, 1, 0])
    args.out.mkdir(parents=True, exist_ok=False)
    write(args.out / "config.json", cfg | dict(device=args.device, benchmark=args.benchmark, hashes=hashes))
    preprocessing = perf_counter() - started
    controls = {"baseline": baseline[outer], "global": with_global[outer]}
    controls["global_matched_fit"] = matched_base
    controls["global_matched_fit"][..., 2:] += matched_correction[..., 2:]
    scale = (y[fit, ..., 2:] - baseline_oof[..., 2:]).std(axis=(0, 1, 2)).clip(1e-6)
    branches = {
        name: train(name, args, cfg, inputs, grid, x, y, times, fit, inner, outer, oof, field, climate, scale)
        for name, oof, field in (("local", baseline_oof, baseline), ("hybrid", oof_global, with_global))
    }
    if not args.benchmark:
        controls.update({name: report.pop("outer") for name, report in branches.items()})
        for name, forecast in controls.items():
            metrics = summarize(forecast, y[outer], times[outer], climate[outer], bounds, controls["global"])
            branches.setdefault(name, {})["outer"] = metrics
        branches["hybrid"]["delta_vs_local"] = summarize(
            controls["hybrid"], y[outer], times[outer], climate[outer], bounds, controls["local"])["delta_ci95"]
    shift = (with_global[fit] - oof_global)[..., 2:]
    write(args.out / "report.json", dict(
        models=branches, blocks=blocks, local_fit_hours=int(fit.sum()), global_fit_hours=int(prefix.sum()),
        refit_vs_oof_rmse_uv=np.sqrt(np.square(shift).mean((0, 1, 2))).tolist(),
        refit_vs_oof_bias_uv=shift.mean((0, 1, 2)).tolist(), preprocessing_seconds=preprocessing,
        total_seconds=perf_counter()-started, peak_ram_bytes=peak_ram(), environment=environment(),
        device=args.device, peak_vram_bytes=torch.cuda.max_memory_allocated() if args.device == "cuda" else None))


if __name__ == "__main__":
    main()
