"""Train frozen causal RFPL-Net pilots on development prefixes only."""
import argparse
import platform
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch.utils.data import DataLoader

from hackathonpucp.rfpl import RFPLNet
from hackathonpucp.starter_eval import masked_loss
from phase08b_session11 import FOLDS, FULL, ROOT, audit, bootstrap, load_fit, p, peak_ram, read, wind_diagnostics, write


def run(x, y, dates, grid, fold, mode, baseline, cfg, device, out, controls, threshold):
    start = perf_counter()
    torch.manual_seed(cfg["seed"])
    prefix, outer = p.fold_masks(dates, fold)
    fitted = p.FittedFold.fit(x, y, dates, grid, fold, baseline=baseline)
    train = fitted.dataset(x[prefix], dates[prefix], y[prefix], slopes=True)
    # Available prefix GFS can supply validation context without accessing prefix labels.
    context = prefix | outer
    evaluation = fitted.dataset(x[context], dates[context], slopes=True)
    rows = np.flatnonzero(outer[context])
    model = RFPLNet(grid, train.terrain.shape[0], mode=mode, width=cfg["width"]).to(device)
    native_ramp = np.stack(np.meshgrid(grid["gfs_lats"], grid["gfs_lons"], indexing="ij"), -1)
    projected = model.project(torch.tensor(native_ramp.transpose(2, 0, 1)[None],
                                           dtype=torch.float32, device=device))
    np.testing.assert_allclose(projected[0].permute(1, 2, 0).detach().cpu(),
                               p.interpolate(native_ramp[None], grid)[0], atol=2e-5)
    ema = None
    if cfg.get("ema"):
        ema = torch.optim.swa_utils.AveragedModel(
            model, multi_avg_fn=torch.optim.swa_utils.get_ema_multi_avg_fn(cfg["ema"]))
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    loader = DataLoader(train, batch_size=cfg["batch"], shuffle=True)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"], weight_decay=cfg["wd"])
    schedule = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=cfg["lr"], epochs=cfg["epochs"],
                                                   steps_per_epoch=len(loader), pct_start=.15)
    scale = torch.tensor(fitted.residual_scaling.std, device=device)[None, :, None, None]
    mean = torch.tensor(fitted.residual_scaling.mean, device=device)[None, :, None, None]
    denom = torch.tensor([25.360, 2.0652, 2.6776, 2.0876], device=device)[None, :, None, None]

    def move(batch):
        keys = ("x_native", "terrain", "availability", "age_hours", "time_features",
                "baseline", "supervision", "residual_normalized")
        batch = {k: batch[k].to(device) for k in keys if k in batch}
        batch["terrain"] = batch["terrain"].float() / 1000
        return batch

    loss_name = cfg["loss"]
    fit_times = dates[prefix]
    weights = np.ones(len(fit_times), dtype=np.float32)
    if loss_name in ("L02", "L03"):
        weights *= np.where(p.utc_hour(fit_times) % 3 == 0, 2, 1)
    if loss_name == "L03":
        hours = p.hourly_index(fit_times)
        weights *= 1 + 2 * (hours - hours[0]) / (hours[-1] - hours[0])
    weights_by_time = dict(zip(fit_times, weights, strict=True))
    curve = []
    for _ in range(cfg["epochs"]):
        model.train()
        total = 0.
        for batch in loader:
            stamps = batch["timestamp"]
            batch = move(batch)
            pred = model(batch)
            target, mask = batch["residual_normalized"], batch["supervision"]
            if loss_name == "L00":
                loss = masked_loss(pred, target, mask, "mse")
            else:
                weight = torch.tensor([weights_by_time[t] for t in stamps],
                                      dtype=pred.dtype, device=device)
                w = mask * weight[:, None, None, None]
                err = ((pred - target) * scale / denom).square()
                loss = ((err * w).sum((0, 2, 3)) / w.sum((0, 2, 3)).clamp_min(1) + 1e-8).sqrt().mean()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1)
            opt.step()
            schedule.step()
            if ema is not None:
                ema.update_parameters(model)
            total += loss.item() * len(pred)
        curve.append(total / len(train))

    model = ema.module if ema is not None else model
    model.eval()
    chunks = []
    branch = []
    with torch.no_grad():
        for batch in DataLoader(torch.utils.data.Subset(evaluation, rows), batch_size=cfg["batch"]):
            batch = move(batch)
            pred = model(batch)
            phys = batch["baseline"] + pred * scale + mean
            phys[:, 0].clamp_(0, 100)
            chunks.append(phys.permute(0, 2, 3, 1).cpu().numpy())
            if mode != "unet":
                fine = model.project(batch["x_native"].flatten(1, 2)).unflatten(1, model.linear.shape[:2])
                effect = (fine * model.linear).sum(1) * scale
                without = batch["baseline"] + pred * scale + mean - effect
                without[:, 0].clamp_(0, 100)
                branch.append(without.permute(0, 2, 3, 1).cpu().numpy())
    pred = np.concatenate(chunks)
    t, target = dates[outer], y[outer]
    assert pred.shape == target.shape and np.isfinite(pred).all()
    metrics = p.metrics(pred, target, t)
    official = p.utc_hour(t) % 3 == 0
    assert metrics["count"] == [int(official.sum()) * 2450] * 4
    report = dict(metrics=metrics, curve=curve, parameters=sum(w.numel() for w in model.parameters()),
                  peak_ram_bytes=peak_ram(), peak_vram_bytes=(
                      torch.cuda.max_memory_allocated() if device == "cuda" else None),
                  seconds=perf_counter() - start, wind=wind_diagnostics(pred[official], target[official], threshold),
                  controls={k: p.metrics(v, target, t) for k, v in controls.items()})
    ref = controls["reference"]
    mix = .75 * ref + .25 * pred
    report["mix_25"] = p.metrics(mix, target, t)
    report["mix_ci95"] = bootstrap(ref[official], mix[official], target[official], t[official], 3)
    if branch:
        report["without_linear"] = p.metrics(np.concatenate(branch), target, t)
        report["linear_norms"] = model.linear.detach().square().sum((2, 3)).sqrt().cpu().tolist()
    np.savez_compressed(out / "outer.npz", dates=t, prediction=pred)
    torch.save(model.state_dict(), out / "model.pt")
    write(out / "report.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--config", type=Path, default=ROOT / "experiments/configs/rfpl_pilot.json")
    args = parser.parse_args()
    config = args.config.resolve()
    cfg = read(config)
    torch.set_num_threads(cfg["threads"])
    device = "cuda" if torch.cuda.is_available() else "cpu"
    data, runs = ROOT / "data", ROOT / ".local-runs"
    pinned = read(ROOT / "experiments/configs/phase08b_production_v2.json")
    hashes = {}
    for name in ("train.npz", "static.npz"):
        hashes[name] = audit.inventory(data / name)["sha256"]
        assert hashes[name] == pinned["input_sha256"][name]
    args.out.mkdir(parents=True, exist_ok=False)
    write(args.out / "config.json", dict(config=cfg, data_sha256=hashes, device=device,
          platform=platform.platform(), torch=torch.__version__,
          source_sha256={str(path.relative_to(ROOT)): audit.inventory(path)["sha256"]
                         for path in (Path(__file__).resolve(), config,
                                      ROOT / "src/hackathonpucp/rfpl.py",
                                      ROOT / "src/hackathonpucp/pipeline.py")}))
    from phase08b_session8 import predictions
    x, y, dates, grid = load_fit(data, False)
    cases = cfg.get("loss_cases", [[cfg["loss"], None]])
    for fold in cfg.get("folds", FOLDS):
        prefix, outer = p.fold_masks(dates, fold)
        for name in (*FULL, "W01", "W02"):
            path = runs / "phase08b-s3" / fold / name / "outer.npz"
            assert audit.inventory(path)["sha256"] == pinned["exterior"][fold][name]["outer.npz"]
        reference, fields, members = predictions(runs, fold, dates[outer], y[outer])
        controls = dict(reference=fields[reference], E04=members["E04"], unet=members["unet"])
        b = sum(members[k] * np.float32(v) for k, v in
                FULL.items())
        controls["B"] = b
        threshold = np.quantile(np.hypot(y[prefix, ..., 2], y[prefix, ..., 3]), .9)
        for mode, baseline in cfg["variants"]:
            for loss, ema in cases:
                name = f"{mode}-{baseline}" if len(cases) == 1 else f"{mode}-{baseline}-{loss}"
                if ema:
                    name += "-ema"
                out = args.out / fold / name
                out.mkdir(parents=True)
                result = run(x, y, dates, grid, fold, mode, baseline, dict(cfg, loss=loss, ema=ema),
                             device, out, controls, threshold)
                print(fold, name, result["metrics"]["skill"], result["seconds"], flush=True)


if __name__ == "__main__":
    main()
