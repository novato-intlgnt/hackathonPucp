"""Train frozen RAL members and export the approved local 08C candidates."""
import argparse
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader, Subset

import phase08b_sk02 as sk02_runner
from phase08b_sk02 import uv8
from phase08b_z06 import export_candidate, export_csv, submission
from phase08b_session12 import corners, fit_local_ridge, predict_local_ridge
from phase08b_session13 import fit_predict, midnight
from phase08c import RegionalTask, load_bundle

SK02_HASH = "9abac62500cb114f76f3f4c960e5d75fe2c6535c425fc4c3fc12a96188da10cc"
NAMES = {"A": "SK02_Z06", "B": "M03", "C": "M02"}
POLICY = uv8.read(uv8.ROOT / "experiments/configs/production.json")
WEIGHTS = POLICY["weights_outside_00_utc"]
FROZEN_M03_SHA256 = POLICY["csv_sha256"]["B"]
EPOCHS = {"C02": [30, 29, 25], "C03": [28, 25, 26]}
FILES = ("model.pt", "model_config.json", "processing.npz")


def refit(name, data, out):
    cfg = uv8.read(uv8.ROOT / "experiments/configs/phase08c.json")
    pins = uv8.read(uv8.CONFIG)["input_sha256"]
    hashes = uv8.hashes(data, ("train.npz", "static.npz"))
    if hashes != {key: pins[key] for key in hashes}:
        raise ValueError("Train or static hash mismatch")
    torch.set_num_threads(cfg["threads"])
    x, y, times, grid = uv8.load_fit(data, True)
    if len(times) != 2935:
        raise ValueError("Expected full official training period")
    args = SimpleNamespace(variant=name, seed=0, loss="L01", device="cpu",
                           batch=16, probe=False, fold="production", out=out)
    out.mkdir(parents=True, exist_ok=False)
    selected = int(np.median(EPOCHS[name]))
    policy = dict(config=cfg, name=name, seed=0, batch=16, loss="L01", device="cpu",
                  selection=EPOCHS[name], selected=selected, fit_hours=len(times), inputs=hashes)
    uv8.write(out / "policy.json", policy)
    report, _ = fit_predict(x, y, times, grid, np.ones(len(times), dtype=bool),
                            np.zeros(len(times), dtype=bool), args, cfg,
                            epochs=selected, task=RegionalTask(name, cfg))
    uv8.write(out / "training.json", policy | report | {
        "bundle_sha256": uv8.hashes(out, FILES), "torch": torch.__version__})


@torch.inference_mode()
def load_regional(folder, name, grid):
    report = uv8.read(folder / "training.json")
    cfg = uv8.read(uv8.ROOT / "experiments/configs/phase08c.json")
    if (report["bundle_sha256"] != uv8.hashes(folder, FILES)
            or report["config"] != cfg or report["name"] != name
            or report["fit_hours"] != 2935 or report["seed"] != 0
            or report["batch"] != 16 or report["loss"] != "L01"
            or report["selected"] != int(np.median(EPOCHS[name]))
            or report["curve"][-1]["epoch"] != report["selected"]
            or report["inputs"] != {k: v for k, v in uv8.read(uv8.CONFIG)["input_sha256"].items()
                                     if k in ("train.npz", "static.npz")}):
        raise ValueError(f"Unexpected production bundle {folder}")
    task, fitted, model = load_bundle(folder)
    if task.settings != RegionalTask(name, cfg).settings:
        raise ValueError("Bundle architecture differs")
    for key in grid:
        np.testing.assert_array_equal(fitted.grid[key], grid[key])
    return task, fitted, model


@torch.inference_mode()
def predict_regional(bundle, train, test, rows):
    task, fitted, model = bundle
    times = test["times"]
    context = np.r_[train["times"][-2:], times]
    values = np.concatenate((train["X"][-2:], test["X"]))
    dataset = task.dataset(fitted)(values, context, slopes=True)
    loader = DataLoader(Subset(dataset, rows + 2), batch_size=16)
    scale = torch.as_tensor(fitted.residual_scaling.std)[None, :, None, None]
    mean = torch.as_tensor(fitted.residual_scaling.mean)[None, :, None, None]
    prediction = []
    stamps = []
    for batch in loader:
        stamps.extend(batch.pop("timestamp"))
        residual = model(batch)[:, task.center]
        prediction.append((batch["baseline"] + residual * scale + mean).permute(0, 2, 3, 1).numpy())
    np.testing.assert_array_equal(stamps, times[rows])
    fields = np.concatenate(prediction)
    if fields.shape != (len(rows), 70, 35, 4) or not np.isfinite(fields).all():
        raise ValueError("Invalid physical RAL prediction")
    return fields, times[rows]


@torch.inference_mode()
def infer(folder, name, train, test, grid):
    rows = np.flatnonzero(uv8.p.utc_hour(test["times"]) % 3 == 0)
    if len(rows) != 264:
        raise ValueError("Expected 264 official hours")
    return predict_regional(load_regional(folder, name, grid), train, test, rows)


def blend(which, sk02, members, zero, replacement):
    weights = WEIGHTS[which]
    field = sk02.copy() if which == "A" else weights["SK02"] * sk02
    for name, weight in weights.items():
        if name != "SK02":
            field += weight * members[name].astype("float64")
    field[zero] = replacement
    return field


def fit_z06(x, y, dates, grid, destination):
    start = perf_counter()
    fit = uv8.p.utc_hour(dates) == 0
    design = corners(x[fit], grid)
    if design.shape[-1] != 20:
        raise ValueError("Expected 20 Z06 predictors")
    coefficients = fit_local_ridge(design, y[fit], 1)
    with destination.open("xb") as stream:
        np.savez(stream, *coefficients)
    with np.load(destination, allow_pickle=False) as saved:
        for index, expected in enumerate(coefficients):
            np.testing.assert_array_equal(saved[f"arr_{index}"], expected)
    uv8.write(destination.with_suffix(".json"), dict(
        fit_hours=int(fit.sum()), seconds=perf_counter() - start,
        bundle_sha256=uv8.hashes(destination.parent, [destination.name])[destination.name]))


def export(which, data, sk02_path, archive, production, out, rules_review, team_review,
           filename=None):
    if not rules_review.strip() or not team_review.strip():
        raise ValueError("Se requieren referencias al cotejo autenticado y a la revisión del equipo")
    start = perf_counter()
    torch.set_num_threads(4)
    cfg = uv8.read(uv8.CONFIG)
    inputs = uv8.inputs(data, cfg)
    if uv8.hashes(archive.parent, [archive.name])[archive.name] != SK02_HASH:
        raise ValueError("SK02 hash mismatch")
    train = uv8.audit.load_npz(data / "train.npz", "X", "times")
    x, y, dates, grid = uv8.load_fit(data, True)
    test = uv8.audit.load_npz(data / "test.npz", "X", "times")
    times = test["times"]
    uv8.p.check_grid(grid)
    uv8.p.check_fields(x, dates, grid, y)
    uv8.p.check_fields(test["X"], times, grid)
    official = uv8.p.utc_hour(times) % 3 == 0
    with np.load(sk02_path, allow_pickle=False) as saved:
        np.testing.assert_array_equal(saved["times"], times)
        sk02 = saved["prediction"][official]
    if sk02.shape != (264, 70, 35, 4) or not np.isfinite(sk02).all():
        raise ValueError("Invalid SK02 physical reconstruction")
    times = times[official]
    zero = uv8.p.utc_hour(times) == 0
    df = pd.read_csv(archive, dtype=str, keep_default_na=False)
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    _, baseline = submission.align(template, sk02, times)
    baseline[:, 0] = baseline[:, 0].clip(0, 100)
    np.testing.assert_array_equal(np.char.mod("%.3f", baseline), df[list(uv8.audit.VARS)].to_numpy())

    out.mkdir(parents=True, exist_ok=True)
    members = {}
    for name in reversed(tuple(WEIGHTS[which])[1:]):
        tick = perf_counter()
        destination = out / f"{name}-physical.npz"
        evidence = out / f"{name}-inference.json"
        bundle_hashes = uv8.hashes(production / name, (*FILES, "training.json"))
        if destination.exists():
            provenance = uv8.read(evidence)
            if (provenance["inputs"] != inputs or provenance["bundle_sha256"] != bundle_hashes
                    or provenance["physical_sha256"] != uv8.hashes(out, [destination.name])):
                raise ValueError(f"Cached prediction differs: {name}")
            with np.load(destination, allow_pickle=False) as saved:
                members[name], stamps = saved["prediction"], saved["times"]
        else:
            members[name], stamps = infer(production / name, name, train, test, grid)
            with destination.open("xb") as stream:
                np.savez(stream, prediction=members[name], times=stamps)
            uv8.write(evidence, dict(seconds=perf_counter() - tick, inputs=inputs,
                                     bundle_sha256=bundle_hashes,
                                     physical_sha256=uv8.hashes(out, [destination.name])))
        np.testing.assert_array_equal(stamps, times)

    fit = uv8.p.utc_hour(dates) == 0
    query = test["X"][official][zero]
    bundle = production / "Z06.npz"
    if not bundle.exists():
        bundle = out / bundle.name
    if not bundle.exists():
        fit_z06(x, y, dates, grid, bundle)
    report = uv8.read(bundle.with_suffix(".json"))
    if report["bundle_sha256"] != uv8.hashes(bundle.parent, [bundle.name])[bundle.name]:
        raise ValueError("Z06 bundle hash mismatch")
    with np.load(bundle, allow_pickle=False) as saved:
        replacement = predict_local_ridge(corners(query, grid),
                                          tuple(saved[key] for key in ("arr_0", "arr_1", "arr_2")))
    replacement[..., 0] = replacement[..., 0].clip(0, 100)
    np.testing.assert_array_equal(replacement, midnight(x, y, grid, fit, query))
    path = out / (filename or f"submission_phase08c_{which}_{NAMES[which]}.csv")
    field = blend(which, sk02, members, zero, replacement)
    result = (export_candidate(path, template, field, times, df) if which == "A"
              else export_csv(path, template, field, times))
    saved = pd.read_csv(path, dtype=str, keep_default_na=False)
    indices = template["id"].str.split("_", expand=True).astype(int).to_numpy()
    t = pd.Index(times.astype(int)).get_indexer(indices[:, 0])
    ix = (t, indices[:, 1], indices[:, 2])
    expected = sk02[ix].copy()
    weights = WEIGHTS[which]
    if which != "A":
        expected *= weights["SK02"]
    for name, weight in weights.items():
        if name != "SK02":
            expected += weight * members[name][ix].astype("float64")
    at_zero = zero[t]
    expected[at_zero] = replacement[np.cumsum(zero)[t[at_zero]] - 1,
                                    ix[1][at_zero], ix[2][at_zero]]
    expected[:, 0] = np.clip(expected[:, 0], 0, 100)
    np.testing.assert_array_equal(np.char.mod("%.3f", expected), saved[list(uv8.audit.VARS)].to_numpy())
    for other in NAMES.keys() - {which}:
        sibling = out / f"submission_phase08c_{other}_{NAMES[other]}.csv"
        if sibling.exists():
            other_rows = pd.read_csv(sibling, dtype=str, keep_default_na=False)
            pd.testing.assert_frame_equal(saved.loc[at_zero], other_rows.loc[at_zero])
    uv8.write(out / f"validation-{which}.json", dict(result=result, inputs=inputs,
              rules_review=rules_review, team_review=team_review, seconds=perf_counter() - start,
              z06_fit_hours=int(fit.sum()), unit_order=submission.UNITS,
              independent_member_parity=True, z06_reload_parity=True))
    return path


def replay(which, data, runs, out):
    """Rebuild physical fields and verify the frozen CSV from trusted local bundles."""
    weights = WEIGHTS[which]
    tick = perf_counter()
    production = runs / "phase08c-production"
    manifest = production / "manifest.sha256"
    if uv8.hashes(production, [manifest.name])[manifest.name] != POLICY["manifest_sha256"]:
        raise ValueError("El manifiesto congelado de M03 cambió")
    entries = dict(tuple(reversed(line.split(maxsplit=1))) for line in manifest.read_text().splitlines())
    if uv8.hashes(production, entries) != entries:
        raise ValueError("Los artefactos locales de M03 cambiaron")
    uv8.inputs(data, uv8.read(uv8.CONFIG))
    out.mkdir(parents=True)
    archive = runs / "phase08b-production-sk02"
    sk, times = sk02_runner.run(data, runs / "phase08b-production/bundles", runs / "phase08/full",
                         runs / "phase08b-production-v2/bundles", out / "sk02", archive / "sk02.npz")
    train = uv8.audit.load_npz(data / "train.npz", "X", "times")
    test = uv8.audit.load_npz(data / "test.npz", "X", "times")
    grid = uv8.audit.load_npz(data / "static.npz")
    np.testing.assert_array_equal(times, test["times"])
    keep = uv8.p.utc_hour(times) % 3 == 0
    times = times[keep]
    zero = uv8.p.utc_hour(times) == 0
    members = {}
    for name in tuple(weights)[1:]:
        members[name], stamps = infer(production / name, name, train, test, grid)
        np.testing.assert_array_equal(times, stamps)
    with np.load(production / "Z06.npz", allow_pickle=False) as z:
        midnight = predict_local_ridge(corners(test["X"][keep][zero], grid),
                                       tuple(z[f"arr_{i}"] for i in range(3)))
    field = blend(which, sk[keep], members, zero, midnight)
    field[..., 0] = field[..., 0].clip(0, 100)
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    validation = uv8.export_csv(out / f"{NAMES[which].lower()}-regression.csv", template, field, times)
    if validation["csv_sha256"] != POLICY["csv_sha256"][which]:
        raise ValueError("El replay no reproduce el CSV congelado")
    seconds = perf_counter() - tick
    uv8.write(out / "validation.json", dict(validation, candidate=NAMES[which], seconds=seconds,
                                           manifest_sha256=POLICY["manifest_sha256"]))
    return field, times, grid, seconds


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=(*EPOCHS, *NAMES))
    cli.add_argument("--data", type=Path, default=uv8.ROOT / "data")
    cli.add_argument("--out", required=True, type=Path)
    cli.add_argument("--replay", action="store_true", help="Reconstruct from frozen bundles")
    cli.add_argument("--runs", type=Path, default=uv8.ROOT / ".local-runs")
    cli.add_argument("--rules-review", default="")
    cli.add_argument("--team-review", default="")
    args = cli.parse_args()
    if args.replay:
        if args.stage not in NAMES:
            cli.error("--replay requires a candidate A, B or C")
        replay(args.stage, args.data, args.runs, args.out)
    elif args.stage in EPOCHS:
        refit(args.stage, args.data, args.out / args.stage)
    else:
        archive = (uv8.ROOT / ".local-runs/phase08b-production-sk02"
                   / "submission_phase08b_UV8_UTC_SK02.csv")
        export(args.stage, args.data, args.out / "SK02-physical.npz", archive, args.out,
               args.out, args.rules_review, args.team_review)
