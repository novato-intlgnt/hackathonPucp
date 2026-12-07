"""Freeze six-session policies on development, then export three production CSVs."""

import argparse
import shutil
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import torch
from torch import nn

import phase08b_production as previous
from phase08b_production import (CHECKPOINT, NETS, RELOAD_ATOL, ROOT, STATS, audit, cnn,
                                 export_csv, hashes, inputs, load_fit, p, read, settings, write)
from phase08b_session5 import FULL, NEURAL_CONFIG, PRIOR, convex_weights, evaluate_fold
from phase08b_refit import fit_predict

CONFIG = ROOT / "experiments/configs/phase08b_production_v2.json"
LOCAL = ROOT / ".local-runs/phase08b-production-v2"
WIND = ("W01", "W02")
MEMBERS = (*FULL, *WIND)
FOLDS = ("F1", "F2", "F3")
CANDIDATES = ("UV8", "UV8_UTC", "D03")


def freeze(data, runs, destination):
    old = read(previous.CONFIG)
    development_hashes = hashes(data, ["train.npz", "static.npz"])
    if development_hashes != {name: old["input_sha256"][name] for name in development_hashes}:
        raise ValueError("Development inputs differ from A01")
    historic = read(runs / "session5-comparable.json")
    arrays = load_fit(data, False)
    history, regimes, folds = {}, {}, {}
    dev = read(NEURAL_CONFIG)
    for fold in FOLDS:
        # Check archived hashes before rerunning the evaluator.
        for name in MEMBERS:
            saved = historic["folds"][fold]["provenance"][name]["sha256"]
            if saved != hashes(runs / fold / name, saved):
                raise ValueError(f"Changed exterior artifacts: {fold}/{name}")
        folds[fold] = evaluate_fold(runs, fold, arrays, dev, development_hashes, history, None,
                                    regime_history=regimes)

    constant = np.zeros((4, 8))
    constant[:2, :6] = convex_weights([history[fold][1] for fold in FOLDS])[:2]
    constant[2:] = convex_weights([history[fold][2] for fold in FOLDS], np.r_[PRIOR, 0., 0.])
    utc = {}
    for group in range(4):
        if all(group in regimes[fold]["utc"] for fold in FOLDS):
            value = constant.copy()
            for var, width in enumerate((6, 6, 8, 8)):
                grams = [[regimes[fold]["utc"][group][var]] for fold in FOLDS]
                value[var, :width], = convex_weights(grams, constant[var, :width], penalty=.50)
            utc[str(group)] = value.tolist()
    d03 = np.tile(np.r_[PRIOR, 0., 0.], (4, 1))
    d03[2:, :6] *= .5
    d03[2:, 6:] = .25
    specialist = {}
    for name in WIND:
        epochs = [folds[fold]["provenance"][name]["selected_epoch"] for fold in FOLDS]
        specialist[name] = dict(architecture="starter", width=64, baseline="anomaly", variant="D0",
                                window="starter", lags=[2, 1, 0], channels=["U", "V"], seed=0,
                                epochs=dev["epochs"], batch=dev["batch"], selected_epoch=int(np.median(epochs)),
                                historical_epochs=epochs, optimizer="AdamW", lr=.002, weight_decay=.0001,
                                scheduler="OneCycleLR", loss="normalized-residual MSE" if name == "W01"
                                else "reference-normalized component MSE in physical units")
    manifest = runs.parent / "phase08b-production/output/manifest.sha256"
    b_hashes = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        sha, path = line.split("  ", 1)
        if path.startswith("bundles/"):
            _, member, filename = path.split("/")
            b_hashes.setdefault(member, {})[filename] = sha
    if set(b_hashes) != {*NETS, "statistical"} or tuple(old["member_order"]) != tuple(FULL):
        raise ValueError("Unexpected definitive B manifest")
    config = dict(input_sha256=old["input_sha256"], b_hashes=b_hashes,
                  b_manifest_sha256=hashes(manifest.parent, [manifest.name])[manifest.name],
                  members=MEMBERS, variables=["RH", "T", "U", "V"], fit_folds=FOLDS,
                  official_hours=[0, 3, 6, 9, 12, 15, 18, 21], fold_weighting="equal",
                  mse_reference="B per variable and fold (within regime for UTC)",
                  penalty=.10, utc_penalty=.50, utc_bands=[[0, 6], [6, 12], [12, 18], [18, 24]],
                  utc_min_hours=24, utc_min_pairs=10000, utc_fallback="UV8",
                  weights=dict(UV8=constant.tolist(), UV8_UTC=utc, D03=d03.tolist()),
                  specialist=specialist,
                  exterior={fold: {name: folds[fold]["provenance"][name]["sha256"]
                                   for name in MEMBERS} for fold in FOLDS})
    check_weights(config)
    write(destination, config)


def check_weights(config):
    if tuple(config["members"]) != MEMBERS:
        raise ValueError("Unexpected member order")
    weights = config["weights"]
    if set(weights["UV8_UTC"]) - {"0", "1", "2", "3"}:
        raise ValueError("Invalid UTC group")
    fixed = np.tile(np.r_[PRIOR, 0., 0.], (4, 1))
    fixed[2:, :6] *= .5
    fixed[2:, 6:] = .25
    np.testing.assert_array_equal(weights["D03"], fixed)
    for matrix in (weights["UV8"], weights["D03"], *weights["UV8_UTC"].values()):
        value = np.asarray(matrix)
        if value.shape != (4, 8) or not np.isfinite(value).all() or np.any(value < 0):
            raise ValueError("Invalid simplex weights")
        np.testing.assert_allclose(value.sum(axis=1), 1, atol=1e-12, rtol=0)
        np.testing.assert_array_equal(value[:2, 6:], 0)


def resolve_b(base, frozen, config):
    historical = read(previous.CONFIG)
    folders = {name: previous.resolve_net(name, base, frozen or base, historical) for name in NETS}
    folders["statistical"] = base / "statistical"
    for name, folder in folders.items():
        expected = config["b_hashes"][name]
        if hashes(folder, expected) != expected:
            raise ValueError(f"Definitive B bundle differs: {folder}")
        report = read(folder / "training.json")
        if report["fit_hours"] != 2935:
            raise ValueError(f"Unexpected fit coverage: {folder}")
    return folders


def prepare_wind(data, bundles, cfg, device):
    if all((bundles / name / "training.json").is_file() for name in WIND):
        return
    x, y, dates, grid = load_fit(data, True)
    for name in WIND:
        folder = bundles / name
        if (folder / "training.json").is_file():
            continue
        folder.mkdir(parents=True, exist_ok=False)
        policy = cfg["specialist"][name]
        write(folder / "config.json", policy)
        _, _, cost = fit_predict(name, x, y, dates, x[:0], dates[:0], grid,
                                 SimpleNamespace(seed=policy["seed"], device=device),
                                 policy, folder / "epochs.jsonl", epochs=policy["selected_epoch"],
                                 checkpoint=folder)
        write(folder / "training.json", dict(cost, fit_hours=len(dates), first=str(dates[0]),
              last=str(dates[-1]), device=device, torch=torch.__version__,
              input_sha256={key: cfg["input_sha256"][key] for key in ("train.npz", "static.npz")},
              bundle_sha256=hashes(folder, (*CHECKPOINT, "epochs.jsonl"))))
        print(f"{name} ready in {cost['seconds']:.1f}s", flush=True)


def load_wind(folder, cfg, *, device=None):
    name = folder.name
    policy = cfg["specialist"][name]
    report = read(folder / "training.json")
    if (report["fit_hours"] != 2935 or read(folder / "config.json") != policy
            or report["input_sha256"] != {key: cfg["input_sha256"][key] for key in ("train.npz", "static.npz")}
            or report["bundle_sha256"] != hashes(folder, (*CHECKPOINT, "epochs.jsonl"))):
        raise ValueError(f"Unexpected wind bundle: {folder}")
    if device is None:
        device = report["device"] if torch.cuda.is_available() else "cpu"
    arrays = audit.load_npz(folder / "processing.npz")
    p.check_grid(arrays)
    model = cnn.network(arrays, device, architecture=policy["architecture"])
    model.dec[-1] = nn.Conv2d(64, 2, 1, device=device)
    model.load_state_dict(torch.load(folder / "weights.pt", map_location=device, weights_only=True))
    return model.eval(), arrays, device


def predict_wind(folder, test, cfg, *, loaded=None):
    policy = cfg["specialist"][folder.name]
    x, dates = test["X"], test["times"]
    model, arrays, device = load_wind(folder, cfg) if loaded is None else loaded
    p.check_fields(x, dates, arrays)
    windows = cnn.prepare(x, dates, arrays, policy)
    hours = p.utc_hour(dates)
    base = cnn.fields(x, dates, arrays, policy)[..., 2:]

    @torch.inference_mode()
    def predict(net, prep, stop):
        pieces = []
        batch = policy["batch"]
        for start in range(0, stop, batch):
            rows = slice(start, min(start + batch, stop))
            normalized = net(torch.from_numpy(windows[rows]).to(device),
                             torch.from_numpy(hours[rows]).float().to(device)).cpu().numpy()
            pieces.append(base[rows] + (normalized * prep["r_std"] + prep["r_mean"]))
        return np.concatenate(pieces)

    field = predict(model, arrays, len(dates))
    if loaded is not None:
        return field, None
    probe = predict(*load_wind(folder, cfg)[:2], policy["batch"])
    np.testing.assert_allclose(field[:len(probe)], probe, atol=RELOAD_ATOL, rtol=0)
    return field, float(np.max(np.abs(field[:len(probe)] - probe)))


def mix(fields, weights, official):
    # Weight coefficients and accumulation stay in float64 until CSV formatting.
    combined = np.zeros((*fields["E04"].shape[:-1], 4), dtype=np.float64)
    for index, name in enumerate(MEMBERS):
        if name in WIND:
            combined[..., 2:] += fields[name] * np.asarray(weights)[2:, index]
        else:
            combined += fields[name] * np.asarray(weights)[:, index]
    contribution = {}
    for index, name in enumerate(MEMBERS):
        weight = np.asarray(weights)[:, index]
        effect = np.zeros_like(combined[official])
        channels = slice(2, 4) if name in WIND else slice(None)
        effect[..., channels] = (fields[name][official] - combined[official][..., channels]) * weight[channels]
        contribution[name] = dict(weights=weight.tolist(),
                                  rms_perturbation=np.sqrt(np.mean(effect**2, axis=(0, 1, 2))).tolist())
    return combined, contribution


def run(data, base, frozen, bundles, out, mode, candidate, device):
    if mode not in ("train", "inference") or candidate not in CANDIDATES:
        raise ValueError("Select train/inference and UV8/UV8_UTC/D03")
    if out.exists():
        raise FileExistsError(out)
    cfg = read(CONFIG)
    check_weights(cfg)
    folders = resolve_b(base, frozen, cfg)
    info = inputs(data, cfg)
    if mode == "train":
        prepare_wind(data, bundles, cfg, device)
    fields, reload_errors = {}, {}
    test = audit.load_npz(data / "test.npz", "X", "times")
    train = audit.load_npz(data / "train.npz", "X", "times")
    dates = test["times"]
    official = p.utc_hour(dates) % 3 == 0
    if (len(dates), int(official.sum())) != (792, 264):
        raise ValueError("Unexpected official timestamps")
    for name in NETS:
        historical_device = read(folders[name] / "training.json").get("device", "cpu")
        fields[name], reload_errors[name] = previous.predict_net(folders[name], test, historical_device)
    statistics = read(previous.CONFIG)["statistics"]
    fields.update(previous.predict_stats(folders["statistical"], train, test, statistics))
    probe = previous.predict_stats(folders["statistical"], train,
                                   {key: value[:8] for key, value in test.items()}, statistics)
    for name in STATS:
        np.testing.assert_allclose(fields[name][:8], probe[name], atol=RELOAD_ATOL, rtol=0)
        reload_errors[name] = float(np.max(np.abs(fields[name][:8] - probe[name])))
    for name in WIND:
        folders[name] = bundles / name
        fields[name], reload_errors[name] = predict_wind(folders[name], test, cfg)
    for name, value in fields.items():
        shape = (792, 70, 35, 2 if name in WIND else 4)
        if value.shape != shape or not np.isfinite(value).all():
            raise ValueError(f"Invalid physical predictions: {name}")
    weights = cfg["weights"]
    uv8, const_effect = mix(fields, weights["UV8"], official)
    d03, d03_effect = mix(fields, weights["D03"], official)
    # Preserve the original B arithmetic for D03 RH/T, including float32 rounding.
    b = sum(fields[name] * weight for name, weight in FULL.items())
    d03[..., :2] = b[..., :2]
    utc = uv8.copy()
    groups = p.utc_hour(dates) // 6
    reports, regime_effect = {}, {}
    for group in range(4):
        rows = groups == group
        vector = weights["UV8_UTC"].get(str(group), weights["UV8"])
        utc[rows], regime_effect[str(group)] = mix(
            {name: value[rows] for name, value in fields.items()}, vector, official[rows])
    if inputs(data, cfg) != info:
        raise ValueError("Official inputs changed during inference")
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    out.mkdir(parents=True, exist_ok=False)
    for name, field in zip(CANDIDATES, (uv8, utc, d03)):
        reports[name] = export_csv(out / f"submission_phase08b_{name}.csv", template, field, dates)
    shutil.copyfile(out / f"submission_phase08b_{candidate}.csv", out / "submission.csv")
    shutil.copyfile(CONFIG, out / "weights_and_config.json")
    write(out / "validation.json", dict(status="EXPLORATORY_PENDING_UPLOAD", selected=candidate,
          test_hours=len(dates), input_hashes=info, torch=torch.__version__, results=reports,
          contribution=dict(UV8=const_effect, UV8_UTC=regime_effect, D03=d03_effect),
          utc_evaluated_hours={str(group): int((official & (groups == group)).sum()) for group in range(4)},
          reload_max_abs=reload_errors, reload_atol=RELOAD_ATOL))
    manifest = []
    for scope, folder in [("output", out), *((f"bundles/{name}", folder)
                                            for name, folder in folders.items())]:
        for file in sorted(folder.iterdir()):
            if file.is_file():
                manifest.append(f"{hashes(folder, [file.name])[file.name]}  {scope}/{file.name}")
    (out / "manifest.sha256").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", choices=("freeze", "fit", "export"), required=True)
    parser.add_argument("--mode", choices=("train", "inference"), default="inference")
    parser.add_argument("--candidate", choices=CANDIDATES, default="UV8")
    parser.add_argument("--out", type=Path, default=LOCAL / "output")
    args = parser.parse_args()
    data = ROOT / "data"
    if args.action == "freeze":
        freeze(data, ROOT / ".local-runs/phase08b-s3", CONFIG)
    else:
        device = settings("cpu")
        base = ROOT / ".local-runs/phase08b-production/bundles"
        frozen = ROOT / ".local-runs/phase08/full"
        if args.action == "fit":
            cfg = read(CONFIG)
            check_weights(cfg)
            resolve_b(base, frozen, cfg)
            inputs(data, cfg)
            prepare_wind(data, LOCAL / "bundles", cfg, device)
        else:
            run(data, base, frozen, LOCAL / "bundles", args.out, args.mode, args.candidate, device)


if __name__ == "__main__":
    main()
