"""Train and export the fixed Phase 08B candidates using official inputs only."""

import argparse
import csv
import json
import shutil
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
import torch

from phase08 import ROOT, audit, cnn, inputs, load_fit, p, read, write, submission
from phase08b import eof, features, ridge_weights

CONFIG = ROOT / "experiments/configs/phase08b_production.json"
NETS = ("E04", "calibrated", "dilated", "unet")
STATS = ("ridge_eof", "kernel_residual")
RELOAD_ATOL = 0.0005
CHECKPOINT = ("config.json", "processing.npz", "weights.pt")


def hashes(folder, names):
    return {name: audit.inventory(folder / name)["sha256"] for name in names}


def train_net(out, trained, config, device):
    out.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    x, y, times, grid = trained
    fit = p.FittedFold.fit(x, y, times, grid, None, config["variant"], config["baseline"])
    arrays = grid | dict(x_mean=fit.x_scaling.mean, x_std=fit.x_scaling.std,
                         wrf_climate=fit.wrf_climate, gfs_climate=fit.gfs_climate,
                         r_mean=fit.residual_scaling.mean, r_std=fit.residual_scaling.std)
    if fit.anomaly_weights is not None:
        arrays["anomaly_weights"] = fit.anomaly_weights
    w = cnn.prepare(x, times, arrays, config)
    hour = p.utc_hour(times)
    base = cnn.fields(x, times, arrays, config)
    target = (y - base - arrays["r_mean"]) / arrays["r_std"]
    valid = p.supervision(times, y, config["variant"])
    if not (valid.all() and np.isfinite(w).all() and np.isfinite(target).all()):
        raise ValueError("Invalid production supervision")
    write(out / "config.json", config)
    np.savez_compressed(out / "processing.npz", **arrays)
    torch.manual_seed(config["seed"])
    np.random.seed(config["seed"])
    model = cnn.network(grid, device, architecture=config["architecture"])
    with (out / "epochs.jsonl").open("x", encoding="utf-8") as log:
        for epoch, loss, clock in cnn.train_epochs(
                model, w, hour, target, valid, np.arange(len(times)), config, device):

            print(json.dumps(dict(epoch=epoch, loss=loss, seconds=perf_counter()-clock),
                             allow_nan=False), file=log, flush=True)
            print(f"{out.name} epoch {epoch}/{config['selected_epoch']} loss={loss:.5f}", flush=True)
            if epoch == config["selected_epoch"]:
                torch.save(model.state_dict(), out / "weights.pt")
                break
    write(out / "training.json", dict(fit_hours=len(times), first=str(times[0]), last=str(times[-1]),
          seconds=perf_counter()-start, device=device, torch=torch.__version__,
          config_sha256=hashes(CONFIG.parent, [CONFIG.name])[CONFIG.name],
          bundle_sha256=hashes(out, CHECKPOINT)))


def net_config(cfg, name):
    if name in cfg["neural"]:
        return cfg["neural"][name]
    return cfg["common"] | cfg["frozen_members"][name]


def resolve_net(name, bundles, frozen, cfg):
    if name in cfg["frozen_hashes"] and frozen is not None:
        folder = frozen / name
        expected = cfg["frozen_hashes"][name]
        if hashes(folder, expected) != expected:
            raise ValueError(f"Frozen E16 member changed: {folder}")
    else:
        folder = bundles / name
        info = read(folder / "training.json")
        if (info["fit_hours"] != 2935 or info["bundle_sha256"] != hashes(folder, CHECKPOINT)
                or info["config_sha256"] != hashes(CONFIG.parent, [CONFIG.name])[CONFIG.name]):
            raise ValueError(f"Production bundle mismatch: {folder}")
    if read(folder / "config.json") != net_config(cfg, name):
        raise ValueError(f"Unexpected neural configuration: {folder}")
    return folder


def settings(device):
    torch.set_num_threads(4)
    torch.set_num_interop_threads(1)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    return ("cuda" if torch.cuda.is_available() else "cpu") if device == "auto" else device


def prepare_nets(data, bundles, frozen, cfg, device, names=NETS):
    inputs(data, cfg)
    todo = [name for name in names if not (bundles / name).exists()
            and (name in cfg["neural"] or frozen is None)]
    for name in names:
        if name not in todo:
            resolve_net(name, bundles, frozen, cfg)
    if todo:
        trained = load_fit(data, True)
        for name in todo:
            train_net(bundles / name, trained, net_config(cfg, name), device)


def train_stats(folder, trained, cfg):
    folder.mkdir(parents=True, exist_ok=False)
    start = perf_counter()
    x, y, times, grid = trained
    fit = p.FittedFold.fit(x, y, times, grid, None)
    residual = torch.from_numpy(y - fit.baseline(x, times))
    rank = cfg["ridge_eof_rank"]
    mean, scale, centered, basis, _ = eof(residual, residual[:1], [rank])
    kernel_mean = residual.mean(0)
    np.savez(folder / "statistics.npz", **grid, wrf_climate=fit.wrf_climate,
             gfs_climate=fit.gfs_climate, dates=times, eof_mean=mean.numpy(),
             eof_scale=scale.numpy(), basis=basis.numpy(),
             coefficients=(centered @ basis).numpy(), kernel_mean=kernel_mean.numpy(),
             kernel_target=(residual - kernel_mean).flatten(1).numpy())
    dimensions = int(np.prod(x.shape[1:]) * 3 + 5)
    write(folder / "training.json", dict(fit_hours=len(times), device="cpu", config=cfg,
          feature_dimension=dimensions, gamma=1/dimensions, seconds=perf_counter()-start,
          input_sha256=read(CONFIG)["input_sha256"],
          sha256=hashes(folder, ["statistics.npz"])["statistics.npz"]))


def stat_context(train, test, cfg):
    dates = np.concatenate((train["times"], test["times"]))
    n = len(train["times"])
    if n != 2935 or dates[n-1] >= dates[n]:
        raise ValueError("Expected training dates strictly before test")
    inputs = features(np.concatenate((train["X"], test["X"])), dates,
                      np.arange(len(dates)) < n, cfg["lags_hours"])
    return inputs[:n], inputs[n:]


def load_stats(folder, cfg):
    info = read(folder / "training.json")
    if (info["fit_hours"] != 2935 or info["config"] != cfg
            or info["input_sha256"] != read(CONFIG)["input_sha256"]
            or info["sha256"] != hashes(folder, ["statistics.npz"])["statistics.npz"]):
        raise ValueError("Unexpected statistical bundle")
    return audit.load_npz(folder / "statistics.npz"), info["feature_dimension"]


def predict_stats(folder, train, test, cfg, *, loaded=None):
    z, dimensions = load_stats(folder, cfg) if loaded is None else loaded
    xf, xv = stat_context(train, test, cfg)
    if xf.shape[1] != dimensions:
        raise ValueError("Unexpected statistical feature dimension")
    np.testing.assert_array_equal(train["times"], z["dates"])
    p.check_grid(z)
    p.check_fields(test["X"], test["times"], z)
    base = p.baseline_fields(test["X"], p.utc_hour(test["times"]), z,
                             z["gfs_climate"], z["wrf_climate"], "anomaly")
    mean = xf.mean(0)
    linear = ridge_weights(xf-mean, xv-mean, cfg["ridge_alpha_per_row"])
    fields = ((linear @ torch.from_numpy(z["coefficients"]))
              @ torch.from_numpy(z["basis"]).T).numpy().reshape(base.shape)
    ridge = base + (fields * z["eof_scale"] + z["eof_mean"])
    kernel = ridge_weights(xf, xv, cfg["kernel_alpha_per_row"], kernel=True)
    fields = (kernel @ torch.from_numpy(z["kernel_target"])).numpy().reshape(base.shape)
    return dict(ridge_eof=ridge, kernel_residual=(fields + z["kernel_mean"]) + base)


def prepare_stats(data, bundles, cfg):
    folder = bundles / "statistical"
    if not folder.exists():
        inputs(data, cfg)
        train_stats(folder, load_fit(data, True), cfg["statistics"])


def predict_net(folder, test, device, *, loaded=None):
    bundle = cnn.load_bundle(folder, device) if loaded is None else loaded
    model, arrays, config = bundle
    x, times = test["X"], test["times"]
    p.check_grid(arrays)
    p.check_fields(x, times, arrays)
    windows = cnn.prepare(x, times, arrays, config)
    hour = p.utc_hour(times)
    base = cnn.fields(x, times, arrays, config)
    predicted = cnn.predict(model, windows, hour, base, arrays, device, batch=128)
    if loaded is not None:
        return predicted, None
    model, arrays, _ = cnn.load_bundle(folder, device)
    # Retain the original full-size first batch for kernel and padding parity.
    probe = cnn.predict(model, windows[:128], hour[:128], base[:128], arrays, device, batch=128)
    np.testing.assert_allclose(probe, predicted[:128], atol=RELOAD_ATOL, rtol=0)
    return predicted, float(np.abs(probe - predicted[:128]).max())


def mixtures(fields, cfg):
    order = cfg["member_order"]
    weights = cfg["weights"]
    def average(key):
        return sum(weight * fields[name] for name, weight in zip(order, weights[key]) if weight)
    full = average("B")
    e16 = average("C_RH_T")
    combined = full.copy()
    combined[..., :2] = e16[..., :2]
    return dict(B=full, C=combined), e16


def export_csv(path, template, field, times):
    import re

    ids, values = submission.align(template, field, times)
    if len(ids) != 646800:
        raise ValueError("Wrong official WRF coverage")
    rh = values[:, 0]
    violations = dict(below_zero=int((rh < 0).sum()), above_100=int((rh > 100).sum()))
    rh[:] = rh.clip(0, 100)
    if not ((values[:, 1] >= 180) & (values[:, 1] <= 350)).all():
        raise ValueError("T outside validation range in Kelvin")
    frame = pd.DataFrame(values, columns=audit.VARS)
    frame.insert(0, "id", ids)
    frame.to_csv(path, index=False, float_format="%.3f", lineterminator="\n", mode="x")
    saved = pd.read_csv(path, dtype={"id": str})
    numeric = saved[list(audit.VARS)].to_numpy()
    if (tuple(saved.columns) != submission.COLUMNS or not saved["id"].equals(ids)
            or not saved["id"].is_unique or not np.isfinite(numeric).all()
            or not ((numeric[:, 0] >= 0) & (numeric[:, 0] <= 100)).all()):
        raise ValueError("Invalid CSV after independent parsing")
    counts = saved["id"].str.slice(0, 10).value_counts()
    if len(counts) != 264 or not counts.eq(2450).all():
        raise ValueError("Wrong count by date")
    decimal = re.compile(r"-?\d+\.\d{3}")
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.reader(stream)
        next(reader)
        if any(not all(decimal.fullmatch(cell) for cell in row[1:]) for row in reader):
            raise ValueError("Expected three decimal digits in every value")
    np.testing.assert_allclose(numeric, values, atol=0.000501, rtol=0)
    return dict(rows=len(ids), official_hours=len(counts), cells_per_hour=2450, coverage=1.0,
                columns=submission.COLUMNS, units=submission.UNITS, template_order=True,
                finite=True, unique_ids=True, decimals=3,
                wrf_orientation="south to north, west to east",
                rh_clipping=violations, csv_sha256=hashes(path.parent, [path.name])[path.name],
                csv_reload_max_abs=float(np.abs(numeric-values).max()),
                ranges={name: [float(col.min()), float(col.max())]
                        for name, col in zip(audit.VARS, numeric.T)})


def run(data, bundles, frozen, out, mode, candidate, device):
    if mode not in ("train", "inference") or candidate not in ("B", "C"):
        raise ValueError("Select train/inference and B/C")
    if out.exists():
        raise FileExistsError(out)
    cfg = read(CONFIG)
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    info = inputs(data, cfg)
    if mode == "train":
        prepare_nets(data, bundles, frozen, cfg, device)
    prepare_stats(data, bundles, cfg)
    folders = {name: resolve_net(name, bundles, frozen, cfg) for name in NETS}
    test = audit.load_npz(data / "test.npz", "X", "times")
    train = audit.load_npz(data / "train.npz", "X", "times")
    dates = test["times"]
    if (len(dates), int((p.utc_hour(dates) % 3 == 0).sum())) != (792, 264):
        raise ValueError("Wrong test timestamps")
    fields, reload_errors = {}, {}
    for name, folder in folders.items():
        placement = "cpu" if frozen is not None and name in cfg["frozen_hashes"] else device
        fields[name], reload_errors[name] = predict_net(folder, test, placement)
        print(f"{name}: full prediction and reload probe verified", flush=True)
    statistical = bundles / "statistical"
    fields.update(predict_stats(statistical, train, test, cfg["statistics"]))
    probe = predict_stats(statistical, train, {key: value[:8] for key, value in test.items()},
                          cfg["statistics"])
    for name in STATS:
        np.testing.assert_allclose(fields[name][:8], probe[name], atol=RELOAD_ATOL, rtol=0)
        reload_errors[name] = float(np.abs(fields[name][:8] - probe[name]).max())
    for name, field in fields.items():
        if field.shape != (792, 70, 35, 4) or not np.isfinite(field).all():
            raise ValueError(f"Invalid physical NHWC predictions for {name}")
    mixed, e16 = mixtures(fields, cfg)
    np.testing.assert_array_equal(mixed["C"][..., :2], e16[..., :2])
    np.testing.assert_array_equal(mixed["B"][..., 2:], mixed["C"][..., 2:])
    official = p.utc_hour(dates) % 3 == 0
    contribution = {}
    for candidate_name, combined in mixed.items():
        contribution[candidate_name] = {}
        for i, name in enumerate(cfg["member_order"]):
            weights = [cfg["weights"]["B"][i]] * 4
            if candidate_name == "C":
                weights[:2] = [cfg["weights"]["C_RH_T"][i]] * 2
            # Exact perturbation from replacing just this member with the ensemble.
            effect = (fields[name][official] - combined[official]) * weights
            contribution[candidate_name][name] = dict(
                weights=weights, rms_perturbation=np.sqrt(np.mean(effect**2, axis=(0, 1, 2))).tolist())
    if inputs(data, cfg) != info:
        raise RuntimeError("Original inputs changed")
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    out.mkdir(parents=True, exist_ok=False)
    for name, field in mixed.items():
        np.savez(out / f"prediction_{name}.npz", times=dates, prediction=field)
        with np.load(out / f"prediction_{name}.npz", allow_pickle=False) as reloaded:
            np.testing.assert_array_equal(reloaded["times"], dates)
            np.testing.assert_array_equal(reloaded["prediction"], field)
    reports = {name: export_csv(out / f"submission_phase08b_{name}.csv", template, field, dates)
               for name, field in mixed.items()}
    shutil.copyfile(out / f"submission_phase08b_{candidate}.csv", out / "submission.csv")
    write(out / "validation.json", dict(status="PREPARED_PENDING_UPLOAD", test_hours=len(dates),
          selected=candidate, input_hashes=info, device=device, torch=torch.__version__,
          frozen_E16_reused=frozen is not None, results=reports, contribution=contribution,
          reload_max_abs=reload_errors, reload_atol=RELOAD_ATOL, csv_atol=0.000501))
    manifest = []
    for directory in [out, *folders.values(), statistical]:
        for file in sorted(directory.iterdir()):
            if file.is_file():
                scope = "output" if directory == out else f"bundles/{directory.name}"
                manifest.append(f"{hashes(directory, [file.name])[file.name]}  {scope}/{file.name}")
    manifest.append(f"{hashes(CONFIG.parent, [CONFIG.name])[CONFIG.name]}  config/{CONFIG.name}")
    (out / "manifest.sha256").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--bundles", required=True, type=Path)
    parser.add_argument("--frozen-e16", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--mode", choices=("train", "inference"), default="inference")
    parser.add_argument("--candidate", choices=("B", "C"), default="B")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    args = parser.parse_args()
    run(args.data, args.bundles, args.frozen_e16, args.out, args.mode, args.candidate,
        settings(args.device))


if __name__ == "__main__":
    main()
