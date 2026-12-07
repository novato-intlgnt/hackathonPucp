"""Train full-width causal models or evaluate the frozen Z06 development transfer."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch.utils.data import DataLoader, Subset

from hackathonpucp.rfpl import RegionalUNet
from phase08b_session11 import FOLDS, ROOT, audit, bootstrap, load_fit, p, peak_ram, read, wind_diagnostics, write
from phase08b_session12 import corners, ridge
from phase08b_session8 import predictions


def midnight(x, y, grid, fit, query):
    pred = ridge(corners(x[fit], grid), y[fit], corners(query, grid), 1)
    pred[..., 0] = pred[..., 0].clip(0, 100)
    return pred


def transfer(x, y, dates, grid, prefix, outer, base):
    hour = p.utc_hour(dates)
    result = base.copy()
    result[hour[outer] == 0] = midnight(x, y, grid, prefix & (hour == 0), x[outer & (hour == 0)])
    return result


def compare(base, pred, y, times):
    official = p.utc_hour(times) % 3 == 0
    metrics = p.metrics(pred, y, times)
    assert metrics["count"] == [int(official.sum()) * 2450] * 4
    return dict(**metrics, delta=metrics["skill"] - p.metrics(base, y, times)["skill"],
                ci95=bootstrap(base[official], pred[official], y[official], times[official], 3))


def fit_predict(x, y, dates, grid, fit, query, args, cfg, *, epochs, select=False, task=None):
    start = perf_counter()
    torch.manual_seed(args.seed)
    device = args.device
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()

    def vram():
        return torch.cuda.max_memory_allocated() if device == "cuda" else None

    fitted = p.FittedFold.fit(x[fit], y[fit], dates[fit], grid, None)
    if task is not None:
        fitted = task.fitted(fitted, x[fit], y[fit], dates[fit])
    dataset = fitted.dataset if task is None else task.dataset(fitted)
    train = dataset(x[fit], dates[fit], y[fit], slopes=True)
    if query.any():
        context = fit | query
        evaluation = dataset(x[context], dates[context], slopes=True)
        validation = DataLoader(Subset(evaluation, np.flatnonzero(query[context])), batch_size=args.batch)
    loader = DataLoader(train, batch_size=args.batch, shuffle=True,
                        generator=torch.Generator().manual_seed(args.seed))
    model = (RegionalUNet(grid, train.terrain.shape[0], args.variant, cfg["width"])
             if task is None else task.model(fitted, train.terrain.shape[0]))
    if task is None:
        model = model.to(device=device, memory_format=torch.channels_last)
    else:
        model = torch.nn.utils.convert_conv2d_weight_memory_format(model.to(device), torch.channels_last)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"], weight_decay=cfg["wd"])
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=cfg["lr"], epochs=cfg["epochs"], steps_per_epoch=len(loader), pct_start=.15)
    amp = device == "cuda" and torch.cuda.is_bf16_supported()
    ema = torch.optim.swa_utils.AveragedModel(
        model, multi_avg_fn=torch.optim.swa_utils.get_ema_multi_avg_fn(cfg["ema"])
    ) if cfg.get("ema") else None
    scale = torch.as_tensor(fitted.residual_scaling.std, device=device)[None, :, None, None]
    mean = torch.as_tensor(fitted.residual_scaling.mean, device=device)[None, :, None, None]
    denom = torch.tensor(p.REF, dtype=torch.float32, device=device)[None, :, None, None]
    weights = dict.fromkeys(dates[fit], 1.)
    if args.loss == "L03":
        hours = p.hourly_index(dates[fit])
        values = (1 + 2 * (hours - hours[0]) / (hours[-1] - hours[0]))
        values *= np.where(p.utc_hour(dates[fit]) % 3 == 0, 2, 1)
        weights = dict(zip(dates[fit], values, strict=True))

    def prepare(batch):
        if task is not None:
            return {k: v.to(device) for k, v in batch.items() if k != "timestamp"}
        keys = ("x_native", "terrain", "availability", "age_hours", "time_features",
                "baseline", "supervision", "residual_normalized")
        batch = {k: batch[k].to(device) for k in keys if k in batch}
        batch["terrain"] = batch["terrain"].float() / 1000
        return batch

    @torch.inference_mode()
    def infer(diagnostics=False, *, raw_weights=False, horizon_metrics=None, horizon_archive=None):
        predictor = ema.module if ema is not None and ema.n_averaged.item() and not raw_weights else model
        predictor.eval()
        preds, ablated, effects = [], [], []
        auxiliary = []
        average_attention = None
        before_clip = 0
        tick = perf_counter()
        for raw in validation:
            batch = prepare(raw)
            pred, effect, attention = (predictor(batch, diagnostic=True) if diagnostics
                                       else (predictor(batch), 0, None))
            if task is not None:
                if horizon_metrics is not None:
                    auxiliary.append(pred.float().permute(0, 1, 3, 4, 2).cpu().numpy())
                pred = pred[:, task.center]
                if diagnostics and predictor.linear is not None:
                    effect = effect[:, task.center]
            physical = batch["baseline"] + pred * scale + mean
            if diagnostics and model.linear is not None:
                effect = effect * scale
                if task is not None:
                    effect = effect + mean
                without = physical - effect
                without[:, 0].clamp_(0, 100)
                ablated.append(without.permute(0, 2, 3, 1).cpu().numpy())
                effects.append(effect.square().mean((0, 2, 3)).cpu().numpy() * len(pred))
            if attention is not None:
                total = attention.sum(0).cpu().numpy()
                average_attention = total if average_attention is None else average_attention + total
            if task is not None and diagnostics:
                if not torch.isfinite(physical).all():
                    raise ValueError("Nonfinite physical prediction")
                before_clip += int(((physical[:, 0] < 0) | (physical[:, 0] > 100)).sum())
            physical[:, 0].clamp_(0, 100)
            preds.append(physical.permute(0, 2, 3, 1).cpu().numpy())
        if horizon_metrics is not None:
            anomalies = np.concatenate(auxiliary)
            query_times = dates[query]
            hours = p.hourly_index(query_times)
            utc = p.utc_hour(query_times)
            if horizon_archive is not None:
                horizon_archive["dates"] = query_times
                horizon_archive["horizons"] = np.asarray(task.settings["horizons"])
            for index, horizon in enumerate(task.settings["horizons"]):
                requested = hours + horizon
                rows = np.searchsorted(hours, requested).clip(max=len(hours) - 1)
                available = hours[rows] == requested
                target_times = query_times[rows[available]]
                target = y[query][rows[available]]
                physical = (fitted.wrf_climate[(utc + horizon) % 24] + anomalies[:, index]
                            * fitted.residual_scaling.std + fitted.residual_scaling.mean)
                physical[..., 0] = physical[..., 0].clip(0, 100)
                valid = p.supervision(target_times, target, fitted.variant)
                horizon_metrics[str(horizon)] = {
                    "matched_hours": int(available.sum()), "masked_hours": int((~available).sum()),
                    "metrics": p.metrics(physical[available], target, target_times, valid=valid),
                }
                if horizon_archive is not None:
                    horizon_archive[f"prediction_{horizon:+d}"] = physical
                    horizon_archive[f"matched_{horizon:+d}"] = available
        return np.concatenate(preds), ablated, effects, average_attention, before_clip, perf_counter() - tick

    curve = []
    probe_steps = []
    stage = "selection" if select else "refit"
    for epoch in range(1, epochs + 1):
        model.train()
        total = 0.
        for raw in loader:
            tick = perf_counter()
            batch = prepare(raw)
            opt.zero_grad(set_to_none=True)
            with torch.autocast(device, dtype=torch.bfloat16, enabled=amp):
                pred = model(batch)
            weight = torch.tensor([weights[t] for t in raw["timestamp"]], device=device, dtype=torch.float32)
            if task is None:
                error = (pred.float() - batch["residual_normalized"]) * scale / denom
                mask = batch["supervision"] * weight[:, None, None, None]
                loss = ((error.square() * mask).sum((0, 2, 3)) /
                        mask.sum((0, 2, 3)).clamp_min(1) + 1e-8).sqrt().mean()
            else:
                loss = task.loss(pred, batch, scale / denom, weight)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1, error_if_nonfinite=True)
            opt.step()
            schedule.step()
            if ema is not None and epoch > cfg["ema_warmup_epochs"]:
                ema.update_parameters(model)
            if args.probe:
                if device == "cuda":
                    torch.cuda.synchronize()
                probe_steps.append(perf_counter() - tick)
                if len(probe_steps) == 4:
                    return dict(batch=args.batch, variant=args.variant, fold=args.fold,
                                device=device, threads=torch.get_num_threads(), loss=loss.item(),
                                parameters=sum(v.numel() for v in model.parameters()),
                                seconds=perf_counter() - start, step_seconds=probe_steps,
                                steps_per_epoch=len(loader), bf16=amp, peak_ram_bytes=peak_ram(),
                                gpu_total_bytes=torch.cuda.get_device_properties(0).total_memory
                                if device == "cuda" else None,
                                peak_vram_bytes=vram())
            total += loss.item() * len(pred)
        row = dict(epoch=epoch, loss=total / len(train))
        if select:
            row["inner_skill"] = p.metrics(infer()[0], y[query], dates[query])["skill"]
            if cfg.get("report_weight_metrics"):
                row.update(raw_inner_skill=p.metrics(infer(raw_weights=True)[0], y[query], dates[query])["skill"],
                           ema_updates=int(ema.n_averaged) if ema is not None else 0)
        curve.append(row)
        with (args.out / f"{stage}_curve.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, allow_nan=False) + "\n")
        print(args.variant, args.fold, stage, row, flush=True)
    report = dict(curve=curve, parameters=sum(v.numel() for v in model.parameters()),
                  seconds=perf_counter() - start, peak_vram_bytes=vram(), peak_ram_bytes=peak_ram(),
                  bf16=amp)
    if ema is not None:
        report.update(optimizer_steps=epochs * len(loader), ema_updates=int(ema.n_averaged))
    if select:
        return report
    if not query.any():
        torch.save(model.state_dict(), args.out / "model.pt")
        task.save(fitted, args.out)
        return report, None
    if cfg.get("archive_raw_ema") and ema is not None and ema.n_averaged.item():
        torch.save(model.state_dict(), args.out / "model_raw.pt")
        raw_prediction = infer(raw_weights=True)[0]
        np.savez_compressed(args.out / "outer_raw.npz", dates=dates[query], prediction=raw_prediction)
        report["raw_vs_ema"] = compare(raw_prediction, infer()[0], y[query], dates[query])
    if cfg.get("report_weight_metrics"):
        weight_metrics = {}
        horizon_archive = {}
        for label, raw_weights in (("raw", True), ("ema", False)):
            horizons = {}
            if raw_weights or (ema is not None and ema.n_averaged.item()):
                infer(raw_weights=raw_weights, horizon_metrics=horizons,
                      horizon_archive=horizon_archive if not raw_weights else None)
                weight_metrics[label] = horizons
        if horizon_archive:
            np.savez_compressed(args.out / "horizons_ema.npz", **horizon_archive)
        report["weight_metrics"] = weight_metrics
        report["training_horizon_masks"] = {
            str(horizon): {"timestamps_present": int((train.rows[:, i] >= 0).sum()),
                           "timestamps_missing": int((train.rows[:, i] < 0).sum())}
            for i, horizon in enumerate(task.settings["horizons"])
        }
        report["ema_decay"] = cfg["ema"]
        report["ema_warmup_epochs"] = cfg["ema_warmup_epochs"]
    pred, ablated, effects, attention, before_clip, inference_seconds = infer(True)
    if ema is not None and ema.n_averaged.item():
        model = ema.module
    if task is not None:
        report.update(rh_before_clip_all_hours=before_clip,
                      diagnostic_inference_ms_per_hour=1000 * inference_seconds / len(pred),
                      ema_updates=int(ema.n_averaged) if ema is not None else 0)
    report.update(seconds=perf_counter() - start, peak_vram_bytes=vram(), peak_ram_bytes=peak_ram())
    if ablated:
        coefficients = (model.linear.detach().cpu().numpy() *
                        (fitted.residual_scaling.std / fitted.x_scaling.std)[None, :, None, None])
        np.save(args.out / "linear_physical.npy", coefficients)
        if task is not None:
            report["linear_intercept_physical"] = (
                model.intercept.detach().cpu().numpy().squeeze((2, 3))
                * fitted.residual_scaling.std + fitted.residual_scaling.mean).tolist()
        report["linear_norms_physical"] = np.linalg.norm(coefficients, axis=(2, 3)).tolist()
        report["linear_effect_rms"] = np.sqrt(np.sum(effects, axis=0) / len(pred)).tolist()
        report["linear_ablation"] = compare(pred, np.concatenate(ablated), y[query], dates[query])
    if attention is not None:
        np.save(args.out / "attention_mean.npy", attention / len(pred))
    torch.save(model.state_dict(), args.out / "model.pt")
    if task is not None:
        task.save(fitted, args.out)
        report["bundle_bytes"] = sum((args.out / name).stat().st_size for name in
                                     ("model.pt", "processing.npz", "model_config.json"))
    return report, pred


def main(*, config_name="phase08b_session13", task_type=None):
    cli = argparse.ArgumentParser(description=task_type.__doc__ if task_type else __doc__)
    cli.add_argument("--variant", choices=None if task_type else ("R10", "R11", "R12", "R13", "R14", "R15", "R14-control"),
                     required=task_type is not None)
    cli.add_argument("--fold", choices=FOLDS)
    cli.add_argument("--seed", type=int, default=0)
    cli.add_argument("--batch", type=int, choices=(16, 32), default=16)
    cli.add_argument("--loss", choices=("L01", "L03"), default="L01")
    cli.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    cli.add_argument("--probe", action="store_true", help="Measure four updates without scoring")
    cli.add_argument("--against", type=Path, nargs="+", default=[],
                     help="Completed paired run directories (same fold, seed, loss and batch)")
    if task_type is None:
        cli.add_argument("--prediction", type=Path, help="Score a saved outer.npz against private controls")
    else:
        cli.set_defaults(prediction=None)
    cli.add_argument("--data", type=Path, default=ROOT / "data")
    cli.add_argument("--runs", type=Path, default=ROOT / ".local-runs")
    cli.add_argument("--out", required=True, type=Path)
    if task_type is not None:
        cli.add_argument("--config", type=Path, help="Override the frozen experiment configuration")
        cli.add_argument("--reuse-selection", type=Path, help="Verified completed run with the same training policy")
    args = cli.parse_args()
    if args.prediction and (args.variant or not args.fold):
        cli.error("--prediction requires --fold and a saved run, without --variant")
    if (args.variant and not args.fold) or (args.probe and not args.variant):
        cli.error("Training requires --variant and --fold")
    if args.variant and args.device == "cuda" and not torch.cuda.is_available():
        cli.error("CUDA is unavailable")
    cfg_path = getattr(args, "config", None) or ROOT / "experiments/configs" / f"{config_name}.json"
    cfg_path = cfg_path.resolve()
    cfg = read(cfg_path)
    if "required_batch" in cfg and (args.batch, args.loss) != (cfg["required_batch"], cfg["required_loss"]):
        cli.error(f"This configuration requires --batch {cfg['required_batch']} --loss {cfg['required_loss']}")
    if task_type is not None and args.variant not in cfg["variants"]:
        cli.error(f"--variant must be defined in {cfg_path}: {', '.join(cfg['variants'])}")
    task = task_type(args.variant, cfg) if task_type else None
    sources = (Path(__file__).resolve(), cfg_path, ROOT / "src/hackathonpucp/rfpl.py",
               ROOT / "src/hackathonpucp/pipeline.py", *(task.sources if task is not None else ()))
    source_hashes = {str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path):
                     audit.inventory(path)["sha256"] for path in dict.fromkeys(sources)}
    torch.set_num_threads(cfg["threads"])
    pinned = read(ROOT / "experiments/configs/phase08b_production_v2.json")
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(args.data / name)["sha256"] == pinned["input_sha256"][name]
    x, y, dates, grid = load_fit(args.data, False)
    args.out.mkdir(parents=True, exist_ok=False)
    for fold in (args.fold,) if args.fold else FOLDS:
        prefix, outer = p.fold_masks(dates, fold)
        times, target = dates[outer], y[outer]
        report = {}
        if args.prediction:
            with np.load(args.prediction) as saved:
                np.testing.assert_array_equal(saved["dates"], times)
                pred = saved["prediction"]
        if args.variant:
            cutoff = cfg["inner_start"][fold]
            reuse = getattr(args, "reuse_selection", None)
            if reuse:
                if args.probe:
                    cli.error("--reuse-selection is incompatible with --probe")
                previous = read(reuse / f"{fold}.json")
                def policy(config, variant):
                    return ({k: v for k, v in config.items() if k not in ("variants", "min_epochs")},
                            config["variants"][variant])

                if (policy(previous["config"], previous["variant"]) != policy(cfg, args.variant)
                        or any(previous[k] != getattr(args, k)
                               for k in ("seed", "batch", "loss", "device", "fold"))
                        or previous["torch"] != torch.__version__):
                    raise ValueError("Archived selection has a different training policy")
                hashes = {Path(key).as_posix().replace(chr(92), "/"): value
                          for key, value in previous["source_sha256"].items()}
                for path in (*task.sources, ROOT / "src/hackathonpucp/pipeline.py"):
                    if audit.inventory(path)["sha256"] != hashes[path.relative_to(ROOT).as_posix()]:
                        raise ValueError(f"Archived selection source differs: {path}")
                inner = read(reuse / "selection.json")
                source = reuse / "selection_curve.jsonl"
                curve = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines()]
                if curve != inner["curve"] or [row["epoch"] for row in curve] != list(range(1, cfg["epochs"] + 1)):
                    raise ValueError("Archived selection trajectory is incomplete or inconsistent")
                (args.out / source.name).write_bytes(source.read_bytes())
                inner["reused_from"] = str(reuse)
            else:
                inner = fit_predict(x, y, dates, grid, prefix & (dates < cutoff),
                                    prefix & (dates >= cutoff), args, cfg, epochs=cfg["epochs"], select=True, task=task)
            if args.probe:
                write(args.out / "probe.json", inner | {"config": cfg, "source_sha256": source_hashes})
                return
            best = max(inner["curve"][cfg["min_epochs"] - 1:], key=lambda row: row["inner_skill"])
            write(args.out / "selection.json", inner | {"selected_epoch": best["epoch"]})
            report, pred = fit_predict(x, y, dates, grid, prefix, outer, args, cfg, epochs=best["epoch"], task=task)
            report.update(config=cfg, variant=args.variant, fold=fold, seed=args.seed, loss=args.loss, batch=args.batch,
                          torch=torch.__version__, device=args.device,
                          gpu=torch.cuda.get_device_name() if args.device == "cuda" else None,
                          source_sha256=source_hashes)
            official = p.utc_hour(times) % 3 == 0
            threshold = np.quantile(np.hypot(y[prefix, ..., 2], y[prefix, ..., 3]), .9)
            report["metrics"] = p.metrics(pred, target, times)
            if task is not None:
                report["total_training_seconds"] = report["seconds"] + (0 if reuse else inner["seconds"])
                task.plot_curves(inner["curve"], report["curve"], best["epoch"], args.out)
            report["wind"] = wind_diagnostics(pred[official], target[official], threshold)
            report["by_hour"] = {h: p.metrics(pred[rows], target[rows], times[rows], official_hours=False)
                                 for h in range(24) if (rows := p.utc_hour(times) == h).any()}
            dem = grid["dem"]
            groups = np.digitize(dem, np.quantile(dem, [.25, .5, .75]))
            report["by_elevation"] = [p.metrics(pred, target, times,
                                      valid=np.broadcast_to((groups == i)[None, ..., None], target.shape))
                                      for i in np.unique(groups)]
            report["paired_architectures"] = {}
            for folder in args.against:
                control = read(folder / f"{fold}.json")
                ignored = {"model", "variants"} if task is not None else set()
                control_policy = {k: v for k, v in control["config"].items() if k not in ignored}
                policy = {k: v for k, v in cfg.items() if k not in ignored}
                if (control_policy != policy or any(control[key] != report[key]
                                                    for key in ("fold", "seed", "loss", "batch", "device"))):
                    raise ValueError(f"Unpaired training policy: {folder}")
                with np.load(folder / "outer.npz") as other:
                    np.testing.assert_array_equal(other["dates"], times)
                    report["paired_architectures"][control["variant"]] = compare(
                        other["prediction"], pred, target, times)
            np.savez_compressed(args.out / "outer.npz", dates=times, prediction=pred)
            if not (args.runs / "phase08b-s3").exists():
                write(args.out / f"{fold}.json", report)
                continue
        from phase08b_session11 import FULL, parity
        previous = read(args.runs / "phase08b-session9-verified" / f"{fold}.json")
        for name in (*FULL, "W01", "W02"):
            path = args.runs / "phase08b-s3" / fold / name / "outer.npz"
            assert audit.inventory(path)["sha256"] == pinned["exterior"][fold][name]["outer.npz"]
        paths = [(args.runs / "phase08b-session7" / f"{fold}.npz", "SK01/SK02 archive")]
        paths += [(args.runs / "phase08b-session7-neural" / fold / name / "outer.npz", name)
                  for name in ("S01", "S02")]
        for path, key in paths:
            assert audit.inventory(path)["sha256"] == previous["archive_hashes"][key]
        reference, fields, _ = predictions(args.runs, fold, times, target)
        base, sk = fields[reference], fields["SK02-replace"]
        parity(p.metrics(base, target, times), previous["ranking"][reference])
        z06 = transfer(x, y, dates, grid, prefix, outer, base)
        combination = sk.copy()
        at_zero = p.utc_hour(times) == 0
        combination[at_zero] = z06[at_zero]
        report.update(reference=reference, variants={key: compare(base, value, target, times)
                      for key, value in {"SK02": sk, "Z06": z06, "SK02+Z06": combination}.items()},
                      combination_vs_z06=compare(z06, combination, target, times),
                      combination_vs_sk02=compare(sk, combination, target, times))
        if args.variant or args.prediction:
            report["comparisons"] = {name: compare(control, pred, target, times)
                                     for name, control in ((reference, base), ("Z06", z06))}
            report["mix_25"] = compare(base, .75 * base + .25 * pred, target, times)
            if task is not None:
                report["comparisons"]["SK02+Z06"] = compare(combination, pred, target, times)
                residual = (pred - target)[official].reshape(-1, 4)
                ref_error = (base - target)[official].reshape(-1, 4)
                report["error_correlation"] = [float(np.corrcoef(a, b)[0, 1])
                                               for a, b in zip(residual.T, ref_error.T)]
                errors = (pred - target)[official]
                regional_error = errors.mean((1, 2), keepdims=True)
                report["spatial_rmse"] = {
                    "domain_mean": np.sqrt(np.mean(regional_error ** 2, axis=(0, 1, 2))).tolist(),
                    "within_domain": np.sqrt(np.mean((errors - regional_error) ** 2,
                                                     axis=(0, 1, 2))).tolist(),
                }
                archived = {}
                for member in FULL:
                    with np.load(args.runs / "phase08b-s3" / fold / member / "outer.npz") as other:
                        np.testing.assert_array_equal(other["dates"], times)
                        archived[member] = other["pred"]
                for label, control in (("E04", archived["E04"]), ("U-Net", archived["unet"]),
                                       ("B", sum(v * FULL[k] for k, v in archived.items()))):
                    report["comparisons"][label] = compare(control, pred, target, times)
                for label, suffix in (("R10", "-retry"), ("R11", "")):
                    folder = args.runs / f"phase08b-session13-cpu-{label.lower()}-f2-s0{suffix}"
                    if fold == "F2" and (folder / "outer.npz").exists():
                        history = read(folder / "F2.json")
                        with np.load(folder / "outer.npz") as other:
                            np.testing.assert_array_equal(other["dates"], times)
                            parity(p.metrics(other["prediction"], target, times), history["metrics"])
                            report["comparisons"][label] = compare(other["prediction"], pred, target, times)
        write(args.out / f"{fold}.json", report)


if __name__ == "__main__":
    main()
