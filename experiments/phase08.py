"""Frozen phase-08 training, evaluation and export."""

import argparse
import json
import os
from pathlib import Path
import platform
import time
from zipfile import ZipFile

import numpy as np
import torch

from hackathonpucp import data_audit as audit, pipeline as p, starter_eval as cnn, submission
from phase06_diagnostics import bootstrap, wind


BUNDLES = ("config.json", "weights.pt", "processing.npz", "probe.npy")
ROOT = cnn.ROOT
PROTOCOL = ROOT / "experiments/configs/phase08.json"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)


def inputs(data, protocol):
    info = {name: audit.inventory(data / name) for name in audit.FILES}
    if {k: v["sha256"] for k, v in info.items()} != protocol["input_sha256"]:
        raise ValueError("Inputs differ from A01")
    return info


def load_fit(data, full):
    path = data / "train.npz"
    raw = audit.load_npz(path, "X", "times")
    times = raw["times"]
    p.hourly_index(times)
    develop, final = p.fold_masks(times, "Final")
    if (len(times), develop.sum(), final.sum()) != (2935, 2599, 336):
        raise ValueError("Unexpected train or holdout partition")
    n = 2935 if full else 2599
    # Decode only the fitting prefix of the verified C-order NPY labels.
    with ZipFile(path) as archive, archive.open("Y.npy") as stream:
        if np.lib.format.read_magic(stream) != (1, 0):
            raise ValueError("Unexpected Y format")
        shape, fortran, dtype = np.lib.format.read_array_header_1_0(stream)
        if shape != (2935, 70, 35, 4) or fortran or dtype != np.dtype("<f4"):
            raise ValueError("Unexpected Y layout")
        count = n * 70 * 35 * 4
        y = np.frombuffer(stream.read(count * dtype.itemsize), dtype=dtype).reshape(n, 70, 35, 4)
    return raw["X"][:n], y, times[:n], audit.load_npz(data / "static.npz")


def prepare(bundle, x, times, rows):
    _, arrays, config = bundle
    return (cnn.prepare(x, times, arrays, config)[rows], p.utc_hour(times[rows]),
            cnn.fields(x[rows], times[rows], arrays, config))


def predict(bundle, prepared, batch=128):
    model, arrays, _ = bundle
    return cnn.predict(model, *prepared, arrays, "cpu", batch=batch)


def peak_ram():
    import ctypes
    from ctypes import wintypes

    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
            (name, ctypes.c_size_t) for name in ("peak", "working", "quota_peak", "quota",
                                                "nonpaged_peak", "nonpaged", "page", "page_peak")]

    if os.name != "nt":
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if platform.system() == "Darwin" else 1024)
    counters = Counters()
    counters.cb = ctypes.sizeof(counters)
    get_info = ctypes.windll.psapi.GetProcessMemoryInfo
    get_info.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
    if not get_info(-1, ctypes.byref(counters), counters.cb):
        raise ctypes.WinError()
    return counters.peak


def train(data, out, name, protocol, full):
    info = inputs(data, protocol)
    out.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    x, y, times, grid = load_fit(data, full)
    if not np.isfinite(y).all():
        raise ValueError("Expected full finite D0 supervision")
    config = protocol["common"] | protocol["members"][name]
    fit = p.FittedFold.fit(x, y, times, grid, None, config["variant"], config["baseline"])
    arrays = grid | dict(x_mean=fit.x_scaling.mean, x_std=fit.x_scaling.std,
                         wrf_climate=fit.wrf_climate, gfs_climate=fit.gfs_climate,
                         r_mean=fit.residual_scaling.mean, r_std=fit.residual_scaling.std)
    if fit.anomaly_weights is not None:
        arrays["anomaly_weights"] = fit.anomaly_weights
    write(out / "config.json", config)
    np.savez_compressed(out / "processing.npz", **arrays)
    torch.manual_seed(config["seed"])
    np.random.seed(config["seed"])
    model = cnn.network(grid, "cpu")
    bundle = (model, arrays, config)
    w, hour, base = prepare(bundle, x, times, slice(None))
    target = (y - base - arrays["r_mean"]) / arrays["r_std"]
    valid = p.supervision(times, y, config["variant"])
    if not (valid.all() and np.isfinite(w).all() and np.isfinite(target).all()):
        raise ValueError("Invalid normalized training data")
    preprocess = time.perf_counter() - start
    start = time.perf_counter()
    with (out / "epochs.jsonl").open("x", encoding="utf-8") as log:
        for epoch, loss, epoch_start in cnn.train_epochs(
                model, w, hour, target, valid, np.arange(len(times)), config, "cpu"):
            if epoch == config["selected_epoch"]:
                torch.save(model.state_dict(), out / "weights.pt")
                np.save(out / "probe.npy", predict(bundle, (w[:8], hour[:8], base[:8])))
            print(json.dumps(dict(epoch=epoch, loss=loss, seconds=time.perf_counter()-epoch_start),
                             allow_nan=False), file=log, flush=True)
            if epoch == config["selected_epoch"]:
                break
    seconds = time.perf_counter() - start
    members = {filename: audit.inventory(out / filename) for filename in BUNDLES}
    if inputs(data, protocol) != info:
        raise RuntimeError("Inputs changed")
    write(out / "training.json", dict(fit_hours=len(times), first=str(times[0]), last=str(times[-1]),
                                      training_seconds=seconds, preprocessing_seconds=preprocess,
                                      peak_ram_bytes=peak_ram(), inputs=info, bundle=members,
                                      protocol=audit.inventory(PROTOCOL),
                                      environment=environment()))


def environment():
    return dict(python=platform.python_version(), torch=torch.__version__, numpy=np.__version__,
                platform=platform.platform(), cpu=os.getenv("PROCESSOR_IDENTIFIER", platform.processor()),
                threads=torch.get_num_threads(), interop=torch.get_num_interop_threads())


def bundle_verified(data, path, fit_hours):
    report = read(path / "training.json")
    if (report["fit_hours"] != fit_hours or report["protocol"] != audit.inventory(PROTOCOL)
            or report["bundle"] != {name: audit.inventory(path / name) for name in BUNDLES}):
        raise ValueError(f"Bundle provenance mismatch: {path}")
    bundle = cnn.load_bundle(path, "cpu")
    raw = audit.load_npz(data / "train.npz", "X", "times")
    probe = prepare(bundle, raw["X"][:8], raw["times"][:8], slice(None))
    np.testing.assert_array_equal(predict(bundle, probe), np.load(path / "probe.npy", allow_pickle=False))
    return bundle


def names(model, protocol):
    return list(protocol["ensemble"]) if model == protocol["candidate"] else [model]


def infer(bundles, prepared, model, protocol, batch=128):
    predictions = [predict(bundle, features, batch) for bundle, features in zip(bundles, prepared)]
    if len(predictions) == 1:
        return predictions[0]
    return sum(protocol["ensemble"][name] * pred
               for name, pred in zip(names(model, protocol), predictions))


def load_members(data, runs, model, protocol, full=False):
    members = names(model, protocol)
    bundles = [bundle_verified(data, runs / name, 2935 if full else 2599) for name in members]
    for name, (_, _, config) in zip(members, bundles):
        if config != protocol["common"] | protocol["members"][name]:
            raise ValueError(f"Unexpected frozen member: {name}")
    return bundles


def holdout_predictions(data, runs, protocol):
    models = ("E00", "E04", "E16")
    bundles = {name: load_members(data, runs, name, protocol) for name in models}
    raw = audit.load_npz(data / "train.npz", "X", "times")
    times = raw["times"]
    dev, final = p.fold_masks(times, "Final")
    if (int(dev.sum()), int(final.sum()), int((p.utc_hour(times[final]) % 3 == 0).sum())) != (
            2599, 336, 112):
        raise ValueError("Unexpected holdout coverage")
    predictions = {}
    for name, members in bundles.items():
        features = [prepare(b, raw["X"], times, final) for b in members]
        predictions[name] = infer(members, features, name, protocol)
        np.testing.assert_array_equal(
            predictions[name], infer(members, features, name, protocol))
    return predictions, bundles["E00"][0][1], times, dev, final


def evaluation(data, runs, out, protocol):
    if out.exists():
        raise FileExistsError(out)
    info = inputs(data, protocol)
    predictions, arrays, times, dev, final = holdout_predictions(data, runs, protocol)
    models = tuple(predictions)
    out.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(out / "predictions.npz", times=times[final], **predictions)
    sources = [Path(__file__), Path(p.__file__), Path(cnn.__file__), Path(audit.__file__),
               cnn.NOTEBOOK, Path(__file__).with_name("phase06_diagnostics.py")]
    write(out / "before_labels.json", dict(
        protocol=audit.inventory(PROTOCOL), inputs=info,
        sources={str(path.resolve().relative_to(ROOT)): audit.inventory(path) for path in sources},
        bundles={name: read(runs / name / "training.json")["bundle"]
                 for name in protocol["members"]},
        predictions=audit.inventory(out / "predictions.npz")))
    y = audit.load_npz(data / "train.npz", "Y")["Y"]
    fit_y, truth, dates = y[dev], y[final], times[final]
    bounds = np.quantile(np.hypot(fit_y[..., 2], fit_y[..., 3]), (0.5, 0.9))
    climate = arrays["wrf_climate"][p.utc_hour(dates)]
    report = dict(wind_thresholds=bounds.tolist(), hours=len(dates), metrics={})
    for label, mask in (("official", p.utc_hour(dates) % 3 == 0),
                        ("all_hours", np.ones(len(dates), dtype=bool))):
        subset = report["metrics"][label] = {}
        y_eval, t_eval = truth[mask], dates[mask]
        for name, pred in predictions.items():
            pred_eval = pred[mask]
            rh, actual_rh = pred_eval[..., 0], y_eval[..., 0]
            saturated = actual_rh >= 100
            flagged = rh >= 100
            err = (rh.astype(np.float64) - actual_rh)[saturated]
            strong = np.hypot(y_eval[..., 2], y_eval[..., 3]) >= bounds[1]
            uv = (pred_eval.astype(np.float64) - y_eval)[strong, 2:]
            subset[name] = dict(
                score=cnn.score(pred, truth, dates, climate, label == "official"),
                strata=cnn.diagnostics(pred, truth, dates, arrays["dem"], fit_y, label == "official"),
                wind=wind(pred_eval, y_eval, bounds),
                strong_uv=dict(count=len(uv), rmse=np.sqrt((uv**2).mean(0)).tolist() if len(uv) else None,
                               mae=np.abs(uv).mean(0).tolist() if len(uv) else None,
                               bias=uv.mean(0).tolist() if len(uv) else None),
                saturation=dict(count=len(err), bias=float(err.mean()) if len(err) else None,
                                rmse=float(np.sqrt((err**2).mean())) if len(err) else None,
                                tp=int((flagged & saturated).sum()),
                                fp=int((flagged & ~saturated).sum()),
                                fn=int((~flagged & saturated).sum()),
                                tn=int((~flagged & ~saturated).sum())),
                range_violations=dict(rh_below_0=int((rh < 0).sum()),
                                      rh_above_100=int((rh > 100).sum()),
                                      t_at_or_below_0=int((pred_eval[..., 1] <= 0).sum())))
        subset["paired"] = {
            control: {str(block): bootstrap(predictions[control][mask], predictions["E16"][mask],
                                             y_eval, t_eval, block,
                                             protocol["bootstrap"]["replicates"])
                      for block in protocol["bootstrap"]["blocks_days"]}
            for control in ("E00", "E04")}
    official, all_hours = (report["metrics"][key] for key in ("official", "all_hours"))
    gate = protocol["acceptance"]
    checks = dict(
        coverage=all(result[name]["score"]["coverage"] == [gate["coverage"]] * 4
                     for result in (official, all_hours) for name in models),
        official_hours=int((p.utc_hour(dates) % 3 == 0).sum()),
        skill_vs_controls=all(
            official["E16"]["score"]["skill"] - official[control]["score"]["skill"]
            > gate["point_skill_gain_vs_each_control"] for control in ("E00", "E04")),
        positive_lower_bound=official["paired"]["E04"]["3"][0] >= gate["min_lower_95_bound_vs_E04_3day"],
        all_hours_gain=all_hours["E16"]["score"]["skill"] - all_hours["E04"]["score"]["skill"]
        >= gate["min_all_hours_skill_gain_vs_E04"])
    report["checks"] = checks
    report["accepted"] = all(value for key, value in checks.items() if key != "official_hours")
    write(out / "evaluation.json", report)


def verify_holdout(data, runs, out, protocol):
    inputs(data, protocol)
    opening = read(out / "before_labels.json")
    path = out / "predictions.npz"
    if opening["predictions"] != audit.inventory(path):
        raise ValueError("Saved holdout predictions changed")
    if opening["bundles"] != {
            name: read(runs / name / "training.json")["bundle"] for name in protocol["members"]}:
        raise ValueError("Holdout bundles changed")
    predictions, _, times, _, final = holdout_predictions(data, runs, protocol)
    with np.load(path, allow_pickle=False) as archived:
        np.testing.assert_array_equal(archived["times"], times[final])
        for name, value in predictions.items():
            np.testing.assert_array_equal(archived[name], value)
    write(out / "reload.json", dict(exact=True, rows=int(final.sum()), predictions=opening["predictions"]))


def benchmark(data, runs, out, model, protocol):
    inputs(data, protocol)
    bundles = load_members(data, runs, model, protocol)
    raw = audit.load_npz(data / "train.npz", "X", "times")
    x, times = raw["X"], raw["times"]
    dev, _ = p.fold_masks(times, "Final")
    index = np.flatnonzero(dev)[-64]
    stats = {}
    spec = protocol["benchmark"]
    for batch in spec["batches"]:
        source = slice(index - 2, index + batch)
        rows = slice(2, None)
        timings = []
        for iteration in range(spec["warmup"] + spec["repetitions"]):
            start = time.perf_counter()
            features = [prepare(b, x[source], times[source], rows) for b in bundles]
            ready = time.perf_counter()
            infer(bundles, features, model, protocol, batch)
            end = time.perf_counter()
            if iteration >= spec["warmup"]:
                timings.append([ready-start, end-ready, end-start])
        stats[batch] = dict(zip(("preprocessing_ms", "inference_ms", "total_ms"),
                                (np.percentile(timings, [50, 95], axis=0).T*1000).tolist()))
    reports = [read(runs / name / "training.json") for name in names(model, protocol)]
    out.parent.mkdir(parents=True, exist_ok=True)
    write(out, dict(model=model, spec=spec, environment=environment(), timings=stats,
                    first_case=str(times[index]), peak_ram_bytes=peak_ram(),
                    parameters=sum(param.numel() for bundle in bundles for param in bundle[0].parameters()),
                    weights_bytes=sum(r["bundle"]["weights.pt"]["bytes"] for r in reports),
                    bundle_bytes=sum(r["bundle"][f]["bytes"] for r in reports for f in BUNDLES[:3]),
                    train_seconds=sum(r["training_seconds"] for r in reports),
                    train_preprocessing_seconds=sum(r["preprocessing_seconds"] for r in reports),
                    train_peak_ram_bytes=max(r["peak_ram_bytes"] for r in reports)))


def export(data, runs, out, protocol):
    import pandas as pd

    info = inputs(data, protocol)
    bundles = load_members(data, runs, protocol["candidate"], protocol, full=True)
    raw = audit.load_npz(data / "test.npz", "X", "times")
    x, times = raw["X"], raw["times"]
    if (len(times), int((p.utc_hour(times) % 3 == 0).sum())) != (792, 264):
        raise ValueError("Unexpected test shape")
    prediction = infer(bundles, [prepare(b, x, times, slice(None)) for b in bundles],
                       protocol["candidate"], protocol)
    for bundle in bundles:
        p.check_grid(bundle[1])
        p.check_fields(x, times, bundle[1])
    if prediction.shape != (792, 70, 35, 4) or not np.isfinite(prediction).all():
        raise ValueError("Invalid test prediction")
    template = pd.read_csv(data / "sample_submission.csv", dtype=str, keep_default_na=False)
    ids, values = submission.align(template, prediction, times)
    if len(ids) != 646800:
        raise ValueError("Unexpected row count")
    rh = values[:, 0]
    violations = [int((rh < 0).sum()), int((rh > 100).sum())]
    rh[:] = np.clip(rh, *protocol["export_rh_clip"])
    frame = pd.DataFrame(values, columns=audit.VARS)
    frame.insert(0, "id", ids)
    out.mkdir(parents=True, exist_ok=False)
    path = out / "submission.csv"
    frame.to_csv(path, index=False, float_format="%.3f", lineterminator="\n", mode="x")
    saved = pd.read_csv(path, dtype={"id": str})
    numeric = saved[list(audit.VARS)].to_numpy()
    if (tuple(saved.columns) != submission.COLUMNS or not saved["id"].equals(ids)
            or not saved["id"].is_unique or not np.isfinite(numeric).all()
            or not ((numeric[:, 0] >= 0) & (numeric[:, 0] <= 100)).all()):
        raise ValueError("Invalid serialized submission")
    np.testing.assert_allclose(numeric, values, atol=0.000501, rtol=0)
    if inputs(data, protocol) != info:
        raise RuntimeError("Inputs changed")
    write(out / "submission.json", dict(rows=len(ids), columns=submission.COLUMNS,
                                        units=submission.UNITS, input_hashes=info,
                                        raw_rh_violations=violations, csv=audit.inventory(path),
                                        template_order=True, unique_ids=True, finite=True,
                                        resolution=[70, 35], orientation="WRF south-to-north, west-to-east",
                                        test_hours=792, official_hours=264, coverage=1,
                                        bundles={name: read(runs / name / "training.json")["bundle"]
                                                 for name in protocol["ensemble"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("train", "evaluate", "verify", "benchmark", "export"))
    parser.add_argument("data", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--runs", type=Path)
    parser.add_argument("--model", choices=("E00", "E04", "calibrated", "E16"))
    parser.add_argument("--gate", type=Path, help="Accepted phase-08 evaluation for full fit/export")
    args = parser.parse_args()
    protocol = read(PROTOCOL)
    np.testing.assert_array_equal(protocol["reference"], p.REF)
    torch.set_num_threads(protocol["common"]["threads"])
    torch.set_num_interop_threads(protocol["common"]["interop_threads"])
    torch.use_deterministic_algorithms(True)
    if args.gate or args.action == "export":
        if args.gate is None or read(args.gate)["accepted"] is not True:
            parser.error("An accepted independent evaluation is required")
        opening = read(args.gate.with_name("before_labels.json"))
        if (opening["protocol"] != audit.inventory(PROTOCOL)
                or read(args.gate.with_name("reload.json"))["exact"] is not True):
            parser.error("Evaluation protocol or exact reload is unverified")
    if args.action == "train":
        if args.model not in (protocol["ensemble"] if args.gate else protocol["members"]):
            parser.error("Choose an authorized member for this fit")
        train(args.data, args.out, args.model, protocol, args.gate is not None)
    elif args.action == "evaluate":
        evaluation(args.data, args.runs, args.out, protocol)
    elif args.action == "verify":
        verify_holdout(args.data, args.runs, args.out, protocol)
    elif args.action == "benchmark":
        benchmark(args.data, args.runs, args.out, args.model, protocol)
    else:
        export(args.data, args.runs, args.out, protocol)


if __name__ == "__main__":
    main()
