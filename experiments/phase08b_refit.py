"""Phase 08B session 3: chronological selection, fresh refit, and fixed mixtures."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch import nn

from phase08b import PROTOCOL, ROOT, audit, cnn, environment, eof, features, load_fit
from phase08b import bootstrap, p, peak_ram, read, ridge_weights, summarize, write
from phase08b_neural import CONFIG as NEURAL_CONFIG

NETWORKS = ("E04", "calibrated", "dilated", "unet")
RAL_LITE = ("08C-RL-EF01", "08C-RL-EF02")
EXTENDED_LAGS = (-24, -12, -5, -4, -3, -2, -1, 0)
STATISTICS = ("ridge_eof", "kernel_residual")
RIDGE_SELECTED = "ridge_selected"
RIDGE_CANDIDATES = (.03, .1, .3)
MIX4 = dict.fromkeys(NETWORKS, .25)
E16 = dict.fromkeys(NETWORKS[:2], .5)
FULL = {name: (MIX4.get(name, 0) + E16.get(name, 0) + (name in STATISTICS)) / 4
        for name in (*NETWORKS, *STATISTICS)}
FULL_RIDGE30 = {RIDGE_SELECTED if name == "ridge_eof" else name: weight
                for name, weight in FULL.items()}


def temporal_inputs(x, times, scaling, length):
    window = p.windows(times, length, policy="exact")
    values = window.values(scaling.normalize(x))
    mask = window.availability[..., None, None, None]
    delta = np.zeros_like(values)
    delta[:, 1:] = (values[:, 1:] - values[:, :-1]) * (mask[:, 1:] & mask[:, :-1])
    age = np.broadcast_to(np.arange(length - 1, -1, -1, dtype=np.float32)[None, :, None, None, None]
                          / 12 * mask, (*values.shape[:-1], 1))
    return np.concatenate((values, np.broadcast_to(mask, age.shape), delta, age), axis=-1)


def objective(pred, truth, ref, kind):
    loss = ((pred - truth) / ref).square().mean()
    if kind in ("speed", "angle", "rmse"):
        pred_speed = (pred.square().sum(-1) + 1e-6).sqrt()
        speed = (truth.square().sum(-1) + 1e-6).sqrt()
        if kind == "speed":
            loss = loss + .1 * ((pred_speed - speed) / ref.mean()).square().mean()
        elif kind == "angle":
            cosine = (pred * truth).sum(-1) / (speed * pred_speed)
            loss = loss + .1 * (speed / ref.mean() * (1 - cosine)).mean()
        else:
            loss = (((pred - truth) / ref).square().mean((0, 1, 2)) + 1e-8).sqrt().mean()
    return loss


def compact_model(name, grid, device):
    if name == "E04":
        return cnn.network(grid, device)
    model = cnn.network(grid, device, architecture="temporal_cnn")
    model.configure_encoder(False, len(EXTENDED_LAGS), 4, 32)
    if name == "08C-RL-EF02":
        model.enc[2] = nn.Conv2d(64, 48, 3, padding=1, device=device)
        model.dec = nn.Sequential(nn.Conv2d(57, 48, 3, padding=1), nn.GELU(),
                                  nn.Conv2d(48, 48, 3, padding=1), nn.GELU(),
                                  nn.Conv2d(48, 4, 1)).to(device)
    return model


def fit_predict(name, fit_x, fit_y, fit_dates, eval_x, eval_dates, grid, args, cfg,
                run, epochs=None, monitor=None, ridge_alpha=.1, checkpoint=None,
                fitted_override=None, temporal_weights=None, context=None, train_baseline=None):
    started = perf_counter()
    torch.manual_seed(args.seed)
    rng = np.random.default_rng(args.seed)
    if args.device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    window_length = int(name[-2:]) if name.startswith(("TC", "CL")) else 3
    wind = name.startswith(("W", "TC", "CL"))
    thermo = name == "TH"
    channels = slice(2, 4) if wind else slice(0, 2) if thermo else slice(None)
    baseline = "anomaly_calibrated" if name == "calibrated" else "anomaly"
    fitted = fitted_override or p.FittedFold.fit(fit_x, fit_y, fit_dates, grid, None, baseline=baseline)
    x, dates = np.concatenate((fit_x, eval_x)), np.concatenate((fit_dates, eval_dates))
    n = len(fit_dates)
    fit = np.arange(len(dates)) < n
    base = fitted.baseline(x, dates)
    if train_baseline is not None:
        if train_baseline.shape != fit_y.shape:
            raise ValueError("Training baseline must cover exactly the training targets")
        base[:n] = train_baseline
    residual = torch.from_numpy((fit_y - base[:n])[..., channels])
    truth_shape = residual.shape[1:]
    climate = None if checkpoint is not None else fitted.wrf_climate[p.utc_hour(eval_dates)]
    decoder = None
    if name in (*STATISTICS, RIDGE_SELECTED, "MLP64"):
        inputs = features(x, dates, fit, [2, 1, 0])
        if name != "kernel_residual":
            offset, scale, centered, basis, _ = eof(residual, residual[:1], [64])
            coefficients = centered @ basis
            decoder = basis.T
        if name in (*STATISTICS, RIDGE_SELECTED):
            if name != "kernel_residual":
                mean = inputs[:n].mean(0)
                scores = {}
                best = -np.inf
                for alpha in RIDGE_CANDIDATES if monitor is not None else (ridge_alpha,):
                    weights = ridge_weights(inputs[:n] - mean, inputs[n:] - mean, alpha)
                    value = ((weights @ coefficients) @ decoder).reshape(-1, *truth_shape) * scale + offset
                    if monitor is not None:
                        field = base[n:] + value.numpy()
                        score = cnn.score(field, monitor, eval_dates, climate, True)["skill"]
                        scores[str(alpha)] = score
                        if score > best:
                            best, ridge_alpha, chosen = score, alpha, field
                if monitor is not None:
                    return chosen, climate, dict(ridge_alpha=ridge_alpha, inner_scores=scores,
                                                 seconds=perf_counter() - started)
            else:
                weights = ridge_weights(inputs[:n], inputs[n:], .01, kernel=True)
                mean = residual.mean(0)
                value = (weights @ (residual - mean).flatten(1)).reshape(-1, *truth_shape) + mean
            return base[n:] + value.numpy(), climate, dict(seconds=perf_counter() - started,
                                                           peak_ram_bytes=peak_ram())
        spread = coefficients.std(0).clamp_min(1e-6)
        decoder = decoder * spread[:, None]
        model = nn.Sequential(nn.Linear(inputs.shape[1], 128), nn.GELU(), nn.Dropout(.15),
                              nn.Linear(128, 64)).to(args.device)

        def forward(idx):
            return model(inputs[idx].to(args.device))
    else:
        offset = torch.as_tensor(fitted.residual_scaling.mean[channels])
        scale = torch.as_tensor(fitted.residual_scaling.std[channels])
        if name == "W03":
            scale = scale.square().mean().sqrt().expand_as(scale)
        arrays = dict(x_mean=fitted.x_scaling.mean, x_std=fitted.x_scaling.std)
        if name.startswith(("TC", "CL")):
            inputs = torch.from_numpy(temporal_inputs(x, dates, fitted.x_scaling, window_length))
            model = cnn.network(grid, args.device, architecture="temporal_cnn")
            model.configure_encoder(name.startswith("CL"), window_length, 10, 32)
        elif name in RAL_LITE:
            window = p.windows(dates, policy="starter", lags=EXTENDED_LAGS)
            normalized = fitted.x_scaling.normalize(x)
            values = window.values(normalized)
            np.testing.assert_array_equal(
                values[:, -3:], cnn.prepare(x, dates, arrays, {"window": "starter"}))
            inputs = torch.from_numpy(values)
            model = compact_model(name, grid, args.device)
        else:
            inputs = torch.from_numpy(cnn.prepare(x, dates, arrays, {"window": "starter"}))
            context_channels = 0 if context is None else context.shape[-1]
            model = cnn.network(grid, args.device, architecture=name if name in ("dilated", "unet")
                                else "starter", context_channels=context_channels)
        if wind or thermo:
            model.dec[-1] = nn.Conv2d(64, 2, 1, device=args.device)
        hour = torch.from_numpy(p.utc_hour(dates)).float()

        def forward(idx):
            extra = () if context is None else (context[idx].to(args.device),)
            return model(inputs[idx].to(args.device), hour[idx].to(args.device), *extra)

    offset, scale = offset.to(args.device), scale.to(args.device)
    if decoder is not None:
        decoder = decoder.to(args.device)
    ref = torch.tensor(p.REF[channels], device=args.device, dtype=torch.float32)
    base_tensor = torch.from_numpy(base[:n, ..., channels].copy())
    target = (residual - offset.cpu()) / scale.cpu()
    lr = .001 if name == "MLP64" else .002
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr,
                                  weight_decay=.001 if name == "MLP64" else .0001)
    batch = cfg["batch"]
    horizon = cfg["epochs"]
    scheduler = None if name == "MLP64" else torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=lr, epochs=horizon, steps_per_epoch=(n + batch - 1) // batch)

    def decode(value):
        if decoder is not None:
            value = (value @ decoder).reshape(-1, *truth_shape)
        return value * scale + offset

    @torch.inference_mode()
    def predict():
        model.eval()
        field = base[n:].copy()
        for start in range(n, len(dates), batch):
            stop = min(start + batch, len(dates))
            field[start-n:stop-n, ..., channels] += decode(forward(slice(start, stop))).cpu().numpy()
        return field

    best, selected = -np.inf, None
    params = sum(param.numel() for param in model.parameters())
    preprocessing = perf_counter() - started
    if temporal_weights is not None:
        if name != "E04" or temporal_weights.shape != (n,) or not np.all(temporal_weights > 0):
            raise ValueError("Expected positive E04 weights for every fitting timestamp")
        weight_tensor = torch.as_tensor(temporal_weights, dtype=torch.float32, device=args.device)
    for epoch in range(1, (epochs if epochs is not None else horizon) + 1):
        tick = perf_counter()
        model.train()
        running = 0.
        plain_sum, weighted_sum, grad_max = 0., 0., 0.
        order = rng.permutation(n)
        for start in range(0, n, batch):
            idx = order[start:start + batch]
            value = forward(idx)
            if name in (*NETWORKS, *RAL_LITE, "W01", "W03", "TH"):
                squared = (value - target[idx].to(args.device)).square()
                if temporal_weights is None:
                    loss = squared.mean()
                else:
                    per_hour = squared.mean(dim=(1, 2, 3))
                    weights = weight_tensor[idx]
                    numerator = (weights * per_hour).sum()
                    loss = numerator / weights.sum()
                    plain_sum += per_hour.detach().sum().item()
                    weighted_sum += numerator.detach().item()
            else:
                pred = decode(value) + base_tensor[idx].to(args.device)
                truth = torch.from_numpy(fit_y[idx, ..., channels]).to(args.device)
                loss = objective(pred, truth, ref, name.removeprefix("W02-"))
            if not torch.isfinite(loss):
                raise FloatingPointError(f"{name}: nonfinite loss in epoch {epoch}")
            optimizer.zero_grad()
            loss.backward()
            if temporal_weights is not None:
                grad_max = max(grad_max, float(torch.nn.utils.clip_grad_norm_(
                    model.parameters(), float("inf"), error_if_nonfinite=True)))
            optimizer.step()
            if scheduler is not None:
                scheduler.step()
            running += loss.item() * len(idx) / n
        row = dict(epoch=epoch, loss=running, train_seconds=perf_counter() - tick)
        if temporal_weights is not None:
            row.update(unweighted_mse=plain_sum / n, weighted_mse=weighted_sum / temporal_weights.sum(),
                       max_gradient_norm=grad_max)
        if monitor is not None:
            prediction = predict()
            if wind or thermo:
                official = p.utc_hour(eval_dates) % 3 == 0
                error = prediction[official, ..., channels] - monitor[official, ..., channels]
                score = float(1 - (np.sqrt(np.mean(error ** 2, axis=(0, 1, 2))) / p.REF[channels]).mean())
            else:
                score = cnn.score(prediction, monitor, eval_dates, climate, True)["skill"]
            row["inner_skill"] = score
            if score > best:
                best, selected, best_pred = score, epoch, prediction
        row["seconds"] = perf_counter() - tick
        with run.open("a", encoding="utf-8") as log:
            print(json.dumps(row, allow_nan=False), file=log)
    cost = dict(seconds=perf_counter() - started, preprocessing_seconds=preprocessing,
                peak_ram_bytes=peak_ram(), parameters=params,
                peak_vram_bytes=torch.cuda.max_memory_allocated() if args.device == "cuda" else None)
    if name in RAL_LITE:
        cost["lag_coverage"] = dict(zip(EXTENDED_LAGS, window.availability.mean(0).tolist()))
    if monitor is not None:
        return best_pred, climate, cost | dict(selected_epoch=selected, inner_skill=best)
    if checkpoint is not None:
        if name not in ("W01", "W02"):
            raise ValueError("Expected a wind specialist")
        torch.save(model.state_dict(), checkpoint / "weights.pt")
        np.savez_compressed(checkpoint / "processing.npz", **grid, **arrays,
                            wrf_climate=fitted.wrf_climate, gfs_climate=fitted.gfs_climate,
                            r_mean=offset.cpu().numpy(), r_std=scale.cpu().numpy())
        return None, None, cost
    tick = perf_counter()
    prediction = predict()
    if args.benchmark or name in RAL_LITE:
        cost["batch_inference_ms_per_hour"] = 1000 * (perf_counter() - tick) / len(eval_dates)
    if name in RAL_LITE or (name == "E04" and getattr(args, "save_compact", False)):
        if epochs is not None and not args.benchmark:
            torch.save(model.state_dict(), run.parent / "weights.pt")
            processing = run.parent / "processing.npz"
            np.savez_compressed(processing, **grid, **arrays, r_mean=offset.cpu().numpy(),
                                r_std=scale.cpu().numpy(), gfs_climate=fitted.gfs_climate,
                                wrf_climate=fitted.wrf_climate)
            cost["bundle_bytes"] = sum((run.parent / key).stat().st_size
                                       for key in ("weights.pt", "processing.npz", "config.json"))
    return prediction, climate, cost


def validate_run(path, fold, cfg, hashes, seed, benchmark=False):
    start, end = audit.CUTS[fold]
    expected = dict(model=path.name, fold=fold, hashes=hashes, seed=seed, benchmark=benchmark,
                    inner_start=cfg["inner_start"][fold], outer_start=start, outer_end=end,
                    schedule_epochs=cfg["epochs"], batch=cfg["batch"])
    actual = read(path / "config.json")
    if any(actual.get(key) != value for key, value in expected.items()):
        raise ValueError(f"Unexpected run provenance: {path}")
    return actual


def run_fold(args, name, fold, data, cfg, hashes):
    x, y, dates, grid = data
    start, end = audit.CUTS[fold]
    inner = cfg["inner_start"][fold]
    small, inner_rows = dates < inner, (dates >= inner) & (dates < start)
    fit, outer = dates < start, (dates >= start) & (dates < end)
    out = args.out / fold / name
    if not args.benchmark and (out / "outer.npz").is_file() and (out / "report.json").is_file():
        prior = validate_run(out, fold, cfg, hashes, args.seed)
        if prior["device"] != args.device:
            raise ValueError(f"Device differs from completed run: {out}")
        if (name in RAL_LITE or (name == "E04" and args.save_compact)) and not (out / "weights.pt").is_file():
            raise ValueError(f"Compact bundle missing: {out}")
        print(f"{fold} {name}: reusing completed run", flush=True)
        return
    out.mkdir(parents=True, exist_ok=False)
    write(out / "config.json", dict(model=name, fold=fold, seed=args.seed, device=args.device,
                                   hashes=hashes, inner_start=inner, outer_start=start,
                                   outer_end=end, schedule_epochs=cfg["epochs"], batch=cfg["batch"],
                                   benchmark=args.benchmark, environment=environment(),
                                   source_sha256=audit.inventory(Path(__file__))["sha256"],
                                   cuda=torch.version.cuda,
                                   gpu=torch.cuda.get_device_name() if args.device == "cuda" else None))
    if args.benchmark:
        _, _, cost = fit_predict(name, x[small], y[small], dates[small], x[inner_rows],
                                  dates[inner_rows], grid, args, cfg, out / "profile.jsonl", epochs=1)
        write(out / "report.json", cost)
        return
    epoch = None
    ridge_alpha = .1
    if name not in STATISTICS:
        _, _, selected = fit_predict(name, x[small], y[small], dates[small], x[inner_rows],
                                     dates[inner_rows], grid, args, cfg, out / "selection.jsonl",
                                     monitor=y[inner_rows])
        write(out / "selection.json", selected)
        epoch = selected.get("selected_epoch")
        ridge_alpha = selected.get("ridge_alpha", .1)
    predict, climate, cost = fit_predict(name, x[fit], y[fit], dates[fit], x[outer], dates[outer], grid,
                                         args, cfg, out / "refit.jsonl", epochs=epoch,
                                         ridge_alpha=ridge_alpha)
    bounds = np.quantile(np.hypot(y[fit, ..., 2], y[fit, ..., 3]), [.5, .9])
    hours = p.utc_hour(dates[outer])
    hourly = {str(hour): p.metrics(predict[hours == hour], y[outer][hours == hour],
                                   dates[outer][hours == hour], official_hours=False)
              for hour in np.unique(hours)}
    metrics = summarize(predict, y[outer], dates[outer], climate, bounds, None)
    temporary = out / "outer.partial.npz"
    np.savez(temporary, dates=dates[outer], pred=predict)
    temporary.replace(out / "outer.npz")
    write(out / "report.json", cost | dict(fit_hours=int(fit.sum()), reduced_hours=int(small.sum()),
          inner_hours=int(inner_rows.sum()), selected_epoch=epoch, outer_hours=int(outer.sum()),
          ridge_alpha=ridge_alpha if name in ("ridge_eof", RIDGE_SELECTED) else None, hourly=hourly,
          metrics=metrics))
    print(f"{fold} {name}: {cost['seconds']:.1f}s refit, selected epoch {epoch}", flush=True)


def evaluate_mixtures(args, fold, data, cfg, hashes):
    x, y, dates, grid = data
    start, end = audit.CUTS[fold]
    fit, outer = dates < start, (dates >= start) & (dates < end)
    fitted = p.FittedFold.fit(x[fit], y[fit], dates[fit], grid, None)
    base = fitted.baseline(x[outer], dates[outer])
    truth = y[outer]
    climate = fitted.wrf_climate[p.utc_hour(dates[outer])]
    bounds = np.quantile(np.hypot(y[fit, ..., 2], y[fit, ..., 3]), [.5, .9])
    paths = args.out / fold
    predictions = {}
    for path in paths.iterdir():
        if not (path / "outer.npz").is_file() or not (path / "report.json").is_file():
            continue
        validate_run(path, fold, cfg, hashes, args.seed)
        with np.load(path / "outer.npz", allow_pickle=False) as bundle:
            np.testing.assert_array_equal(bundle["dates"], dates[outer])
            value = bundle["pred"]
        if value.shape != truth.shape or not np.isfinite(value).all():
            raise ValueError(f"Invalid prediction: {path}")
        predictions[path.name] = value

    def blend(weights):
        return sum(predictions[name] * np.float32(weight) for name, weight in weights.items())

    if E16.keys() - predictions.keys():
        raise ValueError(f"{fold}: comparable E16 needs both E04 and calibrated predictions")
    control = blend(E16)
    metrics, correlation = {}, {}
    official = p.utc_hour(dates[outer]) % 3 == 0
    reference_errors = (control[official] - truth[official]).reshape(-1, 4)

    def compare(name, value, paired):
        paired_name, paired_value = paired
        metrics[name]["paired_comparison"] = {
            "control": paired_name,
            "delta_skill": metrics[name]["official"]["skill"] - metrics[paired_name]["official"]["skill"],
            "delta_ci95": {d: bootstrap(paired_value[official], value[official], truth[official],
                                       dates[outer][official], d) for d in (1, 3)},
        }

    def record(name, value, paired=None):
        metrics[name] = summarize(value, truth, dates[outer], climate, bounds, control)
        errors = (value[official] - truth[official]).reshape(-1, 4)
        correlation[name] = [float(np.corrcoef(a, b)[0, 1])
                             for a, b in zip(errors.T, reference_errors.T)]
        if paired is not None:
            compare(name, value, paired)

    weights_by_name = dict(E16=E16, A=MIX4, B=FULL, C=dict(RH_T=E16, U_V=FULL),
                           **{"B-Ridge30": FULL_RIDGE30,
                              "C-Ridge30": dict(RH_T=E16, U_V=FULL_RIDGE30)})
    record("E16", control)
    if MIX4.keys() <= predictions.keys():
        record("A", blend(MIX4))
    c = None
    if FULL.keys() <= predictions.keys():
        b = blend(FULL)
        c = b.copy()
        c[..., :2] = control[..., :2]
        record("B", b)
        record("C", c)
        if FULL_RIDGE30.keys() <= predictions.keys():
            if read(paths / RIDGE_SELECTED / "report.json")["ridge_alpha"] != .3:
                raise ValueError(f"{fold}: Ridge30 requires internally selected alpha 0.30")
            variant = blend(FULL_RIDGE30)
            record("B-Ridge30", variant, ("B", b))
            variant[..., :2] = control[..., :2]
            record("C-Ridge30", variant, ("C", c))

    def replace_wind(base_field, value, weight):
        combined = base_field.copy()
        combined[..., 2:] = (1 - weight) * base_field[..., 2:] + weight * value[..., 2:]
        return combined

    matched = {"W01": "E04", "W02": "W01", "W03": "W01", "TC03": "W02",
               "TC06": "TC03", "TC12": "TC06", "CL03": "TC03", "CL06": "TC06"}
    for name, value in predictions.items():
        record(name, value)
    for name in ("E04", *matched, *(name for name in predictions if name.startswith("W02-"))):
        if name not in predictions:
            continue
        for weight in (.5, 1.):
            key = f"{name}_uv_{weight}"
            record(key, replace_wind(control, predictions[name], weight))
            if c is not None and name != "E04":
                record(f"C_{key}", replace_wind(c, predictions[name], weight), ("C", c))
    for name, baseline in matched.items():
        if {name, baseline} <= predictions.keys():
            compare(f"{name}_uv_1.0", replace_wind(control, predictions[name], 1.),
                    (f"{baseline}_uv_1.0", replace_wind(control, predictions[baseline], 1.)))
    if "W02" in predictions:
        record("E04_W02_uv_0.5", replace_wind(predictions["E04"], predictions["W02"], .5),
               ("E04", predictions["E04"]))
    write(paths / args.mix_report, dict(metrics=metrics, error_correlation_with_E16=correlation,
          weights=weights_by_name,
          wind_reference=summarize(base, truth, dates[outer], climate, bounds, control)))
    return {name: result["official"]["skill"] for name, result in metrics.items()}


def rank_mixtures(scores):
    common = set.intersection(*(set(results) for results in scores.values()))
    frozen = {"E16", "A", "B", "C"}
    candidates = {name for name in common
                  if name in frozen | {"B-Ridge30", "C-Ridge30"}
                  or ("_uv_" in name and not name.startswith("E04"))}
    means = {name: float(np.mean([results[name] for results in scores.values()])) for name in candidates}
    control = max(frozen & common, key=lambda name: (means[name], name))
    ranking = [dict(name=name, mean_skill=means[name], delta_best_frozen=means[name] - means[control],
                    delta_E16=means[name] - means["E16"],
                    fold_skill={fold: results[name] for fold, results in scores.items()})
               for name in sorted(candidates, key=lambda name: (-means[name], name))]
    return dict(best_frozen_control=control, ranking=ranking)


def self_check():
    dates = np.array(["2024030100", "2024030101", "2024030400"])
    x = np.ones((3, 2, 2, 4), np.float32)
    values = temporal_inputs(x, dates, p.Scaling.fit(x), 6)
    assert values.dtype == np.float32 and values.shape == (3, 6, 2, 2, 10)
    assert not values[2, :-1].any() and values[2, -1, ..., 4].all()
    assert values[1, -2, 0, 0, -1] == np.float32(1/12)
    assert sum(FULL.values()) == sum(E16.values()) == sum(MIX4.values()) == 1
    assert tuple(FULL.values()) == (.1875, .1875, .0625, .0625, .25, .25)
    assert "ridge_eof" not in FULL_RIDGE30
    assert FULL_RIDGE30 | {"ridge_eof": .25} == FULL | {RIDGE_SELECTED: .25}
    ranked = rank_mixtures({"F1": {"E16": .4, "B": .5, "W02_uv_0.5": .3},
                            "F2": {"E16": .5, "B": .6}})
    assert ranked["best_frozen_control"] == "B"
    assert [row["name"] for row in ranked["ranking"]] == ["B", "E16"]
    zero = torch.zeros(1, 2, 2, 2, requires_grad=True)
    for kind in ("field", "speed", "angle", "rmse"):
        objective(zero, zero.detach(), torch.ones(2), kind).backward()
        assert torch.isfinite(zero.grad).all()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--models", nargs="+", choices=(*NETWORKS, *STATISTICS, RIDGE_SELECTED, "MLP64",
                        "W01", "W02", "W03", "W02-speed", "W02-angle", "W02-rmse",
                        "TC03", "TC06", "TC12", "CL03", "CL06", *RAL_LITE), default=[])
    parser.add_argument("--folds", nargs="+", choices=tuple(audit.CUTS)[:3], default=["F1"])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--save-compact", action="store_true", help="Save the E04 inference bundle")
    parser.add_argument("--mix", action="store_true")
    parser.add_argument("--mix-report")
    args = parser.parse_args()
    if not (args.models or args.mix) or (args.mix and args.benchmark):
        parser.error("Choose models or mixture evaluation, with benchmarks kept separate")
    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA unavailable")
    if args.mix_report is None:
        suffix = "-" + "-".join(args.models) if args.models else ""
        args.mix_report = f"mixtures-session4{suffix}.json"
    if Path(args.mix_report).name != args.mix_report or not args.mix_report.endswith(".json"):
        parser.error("--mix-report must be a JSON filename")
    cfg = read(NEURAL_CONFIG)
    torch.set_num_threads(cfg["threads"])
    torch.set_num_interop_threads(1)
    self_check()
    hashes = {name: audit.inventory(args.data / name)["sha256"] for name in ("train.npz", "static.npz")}
    if any(read(PROTOCOL)["input_sha256"][name] != value for name, value in hashes.items()):
        raise ValueError("Development inputs differ from A01")
    data = load_fit(args.data, False)
    scores = {}
    for fold in args.folds:
        for name in args.models:
            run_fold(args, name, fold, data, cfg, hashes)
        if args.mix:
            scores[fold] = evaluate_mixtures(args, fold, data, cfg, hashes)
    if scores.keys() == {"F1", "F2", "F3"}:
        write(args.out / args.mix_report, rank_mixtures(scores))


if __name__ == "__main__":
    main()
