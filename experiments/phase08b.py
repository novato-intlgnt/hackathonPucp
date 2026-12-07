"""Measure phase 08B controls on development only. Reports stay local."""

import argparse
import shutil
from itertools import combinations
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from hackathonpucp import data_audit as audit, pipeline as p, starter_eval as cnn
from phase06_diagnostics import bootstrap, wind
from phase08 import ROOT, PROTOCOL, environment, load_fit, peak_ram, read, write


CONFIG = ROOT / "experiments/configs/phase08b.json"


def freeze(out, archived=None):
    manifest = archived / "freeze.sha256" if archived else ROOT / ".local-runs/phase08/freeze.sha256"
    source_root = archived or ROOT
    snapshot = out / "e16-frozen"
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected, name = line.split(maxsplit=1)
        source = source_root / name
        if audit.inventory(source)["sha256"] != expected:
            raise ValueError(f"E16 freeze mismatch: {name}")
        target = snapshot / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if audit.inventory(target)["sha256"] != expected:
            raise ValueError(f"E16 snapshot mismatch: {name}")
    shutil.copyfile(manifest, snapshot / manifest.name)


def curves(path):
    import json

    rows = [json.loads(line) for line in (path / "epochs.jsonl").read_text().splitlines()]
    losses = np.array([row.get("loss", row.get("last_batch_loss")) for row in rows])
    result = dict(config=read(path / "config.json"), epochs=rows,
                  median_epoch_seconds=float(np.median([row["seconds"] for row in rows])),
                  first5_loss=float(np.median(losses[:5])), last5_loss=float(np.median(losses[-5:])))
    if "starter_local_skill" in rows[0]:
        local = np.array([row["starter_local_skill"] for row in rows])
        result.update(best_local_epoch=int(local.argmax() + 1), best_local=float(local.max()),
                      last_local=float(local[-1]), epoch20_local=float(local[19]),
                      last_fixed_all_hours=float(1 - (np.array(rows[-1]["rmse"]) / p.REF).mean()))
    if "official_skill" in rows[0]:
        official = np.array([row["official_skill"] for row in rows])
        result.update(best_official_epoch=int(official.argmax() + 1),
                      best_official=float(official.max()), last_official=float(official[-1]))
    return result


def eof(train, val, ranks):
    """Train-only EOF in normalized space, via the temporal Gram matrix."""
    mean = train.mean(0)
    scale = (train - mean).std(dim=(0, 1, 2)).clamp_min(1e-6)
    centered = ((train - mean) / scale).flatten(1)
    eigenvalues, eigenvectors = torch.linalg.eigh(centered @ centered.T)
    values = eigenvalues.flip(0)[:max(ranks)]
    if values[-1] <= 0:
        raise ValueError("Requested EOF rank exceeds positive spectrum")
    basis = (centered.T @ eigenvectors.flip(1)[:, :max(ranks)]) / values.sqrt()
    energy = centered.square().sum()
    diagnostic = ((val - mean) / scale).flatten(1)
    projection = diagnostic @ basis
    metrics = {}
    for rank in ranks:
        error = (projection[:, :rank] @ basis[:, :rank].T - diagnostic).reshape_as(val) * scale
        metrics[str(rank)] = dict(
            explained_variance=float(values[:rank].sum() / energy),
            reconstruction_rmse=error.square().mean(dim=(0, 1, 2)).sqrt().tolist())
    return mean, scale, centered, basis, metrics


def features(x, times, fit, lags):
    window = p.windows(times, length=len(lags), policy="exact")
    if lags != list(range(len(lags) - 1, -1, -1)):
        raise ValueError("Expected consecutive causal lags ending at zero")
    normal = p.Scaling.fit(x[fit])
    values = window.values((x - normal.mean) / normal.std).reshape(len(x), -1)
    hour = p.utc_hour(times) * (np.pi / 12)
    return torch.from_numpy(np.column_stack(
        (values, window.availability, np.sin(hour), np.cos(hour))).astype(np.float32))


def ridge_weights(train, val, alpha_per_row, kernel=False):
    train_gram, cross = train @ train.T, val @ train.T
    if kernel:
        norm = train.square().sum(1)
        gamma = 1 / train.shape[1]
        train_gram = torch.exp(-gamma * (norm[:, None] + norm - 2 * train_gram).clamp_min(0))
        cross = torch.exp(-gamma * (val.square().sum(1)[:, None] + norm - 2 * cross).clamp_min(0))
    train_gram.diagonal().add_(alpha_per_row * len(train))
    return torch.cholesky_solve(cross.T.contiguous(), torch.linalg.cholesky(train_gram)).T


def summarize(pred, truth, times, climate, bounds, control):
    official = p.utc_hour(times) % 3 == 0
    obs, field = truth[official], pred[official]
    strong = np.hypot(obs[..., 2], obs[..., 3]) >= bounds[1]
    result = dict(official=cnn.score(pred, truth, times, climate, True),
                  all_hours=cnn.score(pred, truth, times, climate, False),
                  wind=wind(field, obs, bounds),
                  strong_uv_rmse=np.sqrt(np.square(field[strong, 2:] - obs[strong, 2:]).mean(0)).tolist())
    if control is not None:
        result["delta_ci95"] = {d: bootstrap(control[official], field, obs, times[official], d)
                                for d in (1, 3)}
    return result


def bundles(runs, cfg, fold, x, dates, truth, val, climate, hashes):
    predictions, cost = {}, {}
    for name, template in cfg["members"].items():
        start = perf_counter()
        path = runs / template.format(fold=fold)
        model, arrays, config = cnn.load_bundle(path, "cpu")
        report = read(path / "report.json")
        inputs = {key.replace("\\", "/").rsplit("/", 1)[-1]: item["sha256"]
                  for key, item in report["inputs"].items()}
        if (any(inputs.get(key) != value for key, value in hashes.items())
                or (config["fold"], config["seed"]) != (fold, 0)):
            raise ValueError(f"Wrong bundle provenance: {path}")
        times = dates[val]
        prepared = cnn.prepare(x, dates, arrays, config)[val]
        base = cnn.fields(x[val], times, arrays, config)
        prediction = predictions[name] = cnn.predict(model, prepared, p.utc_hour(times), base, arrays, "cpu")
        pack = [path / name for name in ("weights.pt", "config.json", "processing.npz")]
        cost[name] = dict(seconds=perf_counter() - start, bytes=sum(file.stat().st_size for file in pack),
                          parameters=sum(param.numel() for param in model.parameters()),
                          sha256={file.name: audit.inventory(file)["sha256"] for file in pack})
        scored = cnn.score(prediction, truth, times, climate, True)
        expected = report["metrics"]["official_hours"]["starter"]
        for key in ("skill", "rmse", "mae", "bias"):
            np.testing.assert_allclose(scored[key], expected[key], rtol=1e-6, atol=1e-7)
    return predictions, cost


def evaluate(data, runs, out, cfg, blend_only=False):
    hashes = {name: audit.inventory(data / name)["sha256"] for name in ("train.npz", "static.npz")}
    if any(read(PROTOCOL)["input_sha256"][name] != value for name, value in hashes.items()):
        raise ValueError("Development inputs differ from A01")
    x, y, dates, grid = load_fit(data, False)
    write(out / "environment.json", dict(environment=environment(), hashes=hashes, config=cfg,
          source_sha256=audit.inventory(Path(__file__))["sha256"]))
    for fold in ("F1", "F2", "F3", "I1"):
        if blend_only and fold == "I1":
            continue
        started = perf_counter()
        if fold == "I1":
            start, end = cfg["internal_cut"]
        else:
            start, end = audit.CUTS[fold]
        fit, val = dates < start, (dates >= start) & (dates < end)
        times, truth = dates[val], y[val]
        official = p.utc_hour(times) % 3 == 0
        fitted = p.FittedFold.fit(x[fit], y[fit], dates[fit], grid, None)
        climate = fitted.wrf_climate[p.utc_hour(times)]
        base_fit, base = fitted.baseline(x[fit], dates[fit]), fitted.baseline(x[val], times)
        bounds = np.quantile(np.hypot(y[fit, ..., 2], y[fit, ..., 3]), [.5, .9])
        result = dict(fit_hours=int(fit.sum()), val_hours=int(val.sum()),
                      official_hours=int(official.sum()), fit_last=str(dates[fit][-1]),
                      val_first=str(times[0]), val_last=str(times[-1]), wind_thresholds=bounds.tolist())
        pred, reference = {"B_stat": base}, base
        result["delta_reference"] = "B_stat"
        if fold != "I1":
            existing, result["bundle_cost"] = bundles(runs, cfg, fold, x, dates, truth, val, climate, hashes)
            pred.update(existing)
            for name, members in cfg["ensembles"].items():
                pred[name] = np.mean([existing[member] for member in members], axis=0)
            reference = pred["E16"] = pred["E04"] + (pred["calibrated"] - pred["E04"]) * np.float32(.5)
            result["delta_reference"] = "E16"
            archived = read(runs / "phase07-verified" / f"{fold}.json")
            np.testing.assert_allclose(cnn.score(reference, truth, times, climate, True)["skill"],
                                       archived["phase07"]["variants"]["E16"]["official"]["skill"], atol=1e-9)
            errors = {key: (field[official] - truth[official]).reshape(-1, 4)
                      for key, field in existing.items()}
            result["error_correlation"] = {f"{a}+{b}": [
                float(np.corrcoef(errors[a][:, i], errors[b][:, i])[0, 1]) for i in range(4)]
                for a, b in combinations(existing, 2)}
        timer = perf_counter()
        residual = torch.from_numpy(y[fit] - base_fit)
        diagnostic = torch.from_numpy(truth[official] - base[official])
        result["eof"] = {name: eof(residual[..., index], diagnostic[..., index], cfg["eof_ranks"])[-1]
                         for name, index in zip(("RH", "T", "U", "V", "UV"),
                                                (slice(0, 1), slice(1, 2), slice(2, 3), slice(3, 4), slice(2, 4)))}
        rank = cfg["ridge_eof_rank"]
        mean, scale, centered, patterns, result["eof_joint"] = eof(residual, diagnostic, [rank])
        result["eof_seconds"] = perf_counter() - timer
        timer = perf_counter()
        inputs = features(x[fit | val], dates[fit | val], fit[fit | val], cfg["lags_hours"])
        n = int(fit.sum())
        xf, xv = inputs[:n], inputs[n:]
        xf_mean = xf.mean(0)
        linear = ridge_weights(xf - xf_mean, xv - xf_mean, cfg["ridge_alpha_per_row"])
        kernel = ridge_weights(xf, xv, cfg["kernel_alpha_per_row"], kernel=True)
        result["feature_and_solve_seconds"] = perf_counter() - timer
        result["features"] = xf.shape[1]
        result["predict_seconds"] = {}
        for name, weights, target, offset in (
            ("ridge_direct", linear, torch.from_numpy(y[fit]), 0),
            ("ridge_residual", linear, residual, base),
            ("kernel_direct", kernel, torch.from_numpy(y[fit]), 0),
            ("kernel_residual", kernel, residual, base),
        ):
            timer = perf_counter()
            target_mean = target.mean(0)
            value = (weights @ (target - target_mean).flatten(1)).reshape(truth.shape)
            pred[name] = (value + target_mean).numpy() + offset
            result["predict_seconds"][name] = perf_counter() - timer
        timer = perf_counter()
        forecast = ((linear @ (centered @ patterns)) @ patterns.T).reshape(truth.shape)
        pred["ridge_eof"] = base + (forecast * scale + mean).numpy()
        result["predict_seconds"]["ridge_eof"] = perf_counter() - timer
        if blend_only:
            members = ("E16", "mix4", "ridge_eof", "kernel_residual")
            selected = {name: pred[name] for name in members}
            selected["fixed_full"] = np.mean(list(selected.values()), axis=0)
            for name in (*members[1:], "fixed_full"):
                blend = reference.copy()
                blend[..., 2:] = (reference[..., 2:] + selected[name][..., 2:]) / 2
                if name == "fixed_full":
                    blend[..., 2:] = selected[name][..., 2:]
                selected[f"uv_{name}"] = blend
            errors = {name: (pred[name][official] - truth[official]).reshape(-1, 4)
                      for name in members}
            result["error_correlation"] = {
                f"{a}+{b}": [float(np.corrcoef(errors[a][:, i], errors[b][:, i])[0, 1])
                             for i in range(4)] for a, b in combinations(members, 2)}
            pred = selected
        result["metrics"] = {name: summarize(field, truth, times, climate, bounds, reference)
                             for name, field in pred.items()}
        result["seconds"], result["peak_ram_bytes"] = perf_counter() - started, peak_ram()
        write(out / f"{fold}.json", result)
        print(f"{fold}: {result['seconds']:.1f}s", flush=True)


def self_check():
    torch.manual_seed(0)
    train = torch.randn(12, 2, 3, 2)
    mean, scale, centered, basis, report = eof(train, train[:4], [1, 4])
    _, singular, right = torch.linalg.svd(centered, full_matrices=False)
    torch.testing.assert_close(basis @ basis.T, right[:4].T @ right[:4], atol=1e-5, rtol=1e-5)
    np.testing.assert_allclose(report["4"]["explained_variance"],
                               float(singular[:4].square().sum() / singular.square().sum()), atol=1e-6)
    assert (np.array(report["4"]["reconstruction_rmse"]) < report["1"]["reconstruction_rmse"]).all()
    x, val = torch.randn(8, 4), torch.randn(3, 4)
    target = torch.randn(8, 3)
    primal = val @ torch.linalg.solve(x.T @ x + .8 * torch.eye(4), x.T @ target)
    torch.testing.assert_close(ridge_weights(x, val, .1) @ target, primal)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--freeze-source", type=Path, help="Prior e16-frozen directory for repeat runs")
    parser.add_argument("--blend-only", action="store_true")
    args = parser.parse_args()
    cfg = read(CONFIG)
    torch.set_num_threads(cfg["threads"])
    torch.set_num_interop_threads(1)
    self_check()
    runs = ROOT / ".local-runs"
    args.out.mkdir(parents=True, exist_ok=False)
    if args.blend_only:
        evaluate(args.data, runs, args.out, cfg, blend_only=True)
        return
    freeze(args.out, args.freeze_source)
    paths = [runs / f"phase08/{segment}/{name}" for segment in ("dev", "full")
             for name in ("E04", "calibrated")]
    paths += [runs / cfg["members"][name].format(fold=fold)
              for fold in ("F1", "F2", "F3") for name in ("E04", "calibrated")]
    write(args.out / "curves.json", {str(path.relative_to(runs)).replace("\\", "/"): curves(path)
                                    for path in paths})
    evaluate(args.data, runs, args.out, cfg)


if __name__ == "__main__":
    main()
