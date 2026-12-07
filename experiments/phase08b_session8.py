"""Evaluate fixed seasonal substitutions on archived development predictions."""

import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08b_session7 import FULL, ROOT, audit, bootstrap, evaluate as detailed, load_fit, p, read, write


def load_field(path, times):
    with np.load(path) as archive:
        np.testing.assert_array_equal(archive["dates"], times)
        return archive["pred"]


def predictions(runs, fold, times, truth):
    hist = runs / "phase08b-s3"
    members = {name: load_field(hist / fold / name / "outer.npz", times)
               for name in (*FULL, "W01", "W02")}
    saved = read(hist / "session6-regimes.json")["folds"][fold]
    if fold == "F1":
        reference = "B"
        weights = [np.float32(FULL.get(name, 0)) for name in members]
        official_key = "B"
    else:
        reference = "UV8-UTC"
        groups = saved["pilots"]["regimes"]["fitted"]["utc"]
        bands = np.array([[np.pad(v, (0, 8-len(v))) for v in groups[str(i)]]
                          for i in range(4)], dtype=np.float32)
        weights = bands[p.utc_hour(times) // 6].transpose(2, 0, 1)[:, :, None, None, :]
        official_key = "Regime-utc"
    base = sum(field * weight for field, weight in zip(members.values(), weights))
    fields = {reference: base, "S00": members["E04"]}
    if official_key in saved["metrics"]:
        np.testing.assert_allclose(p.metrics(base, truth, times)["skill"],
                                   saved["metrics"][official_key]["skill"], atol=1e-7, rtol=0)
    with np.load(runs / "phase08b-session7" / f"{fold}.npz") as archive:
        np.testing.assert_array_equal(archive["dates"], times)
        fields.update({name: archive[name] for name in archive.files
                       if name.startswith(("Climate-", "SK"))})
    for candidate in ("S01", "S02"):
        fields[candidate] = load_field(runs / "phase08b-session7-neural" / fold / candidate / "outer.npz", times)
        delta = weights[list(members).index("E04")] * (fields[candidate] - fields["S00"])
        for name, mask in {"RH": [1, 0, 0, 0], "T": [0, 1, 0, 0], "RH-T": [1, 1, 0, 0],
                           "UV": [0, 0, 1, 1], "all": [1, 1, 1, 1]}.items():
            fields[f"{candidate}-replace-{name}"] = base + delta * np.array(mask, np.float32)
        for fraction in (.25, .5):
            fields[f"{candidate}-mix-{fraction}"] = (1-fraction)*base + fraction*fields[candidate]
            mixed = base.copy()
            mixed[..., :2] += fraction * (fields[candidate][..., :2] - base[..., :2])
            fields[f"{candidate}-mix-RH-T-{fraction}"] = mixed
    fields["SK02-replace"] = base + weights[list(members).index("kernel_residual")] * (fields["SK02"] - fields["SK00"])
    return reference, fields, members


def evaluate(fields, reference, times, truth):
    controls = {"S01": "S00", "S02": "S00", "SK01": "SK00", "SK02": "SK00",
                "Climate-days30": "Climate-original", "Climate-half15": "Climate-original",
                "TH01": "S00", "TH02": "TH01"}
    results = {name: p.metrics(pred, truth, times) for name, pred in fields.items()}
    for name, metrics in results.items():
        control = controls.get(name, reference)
        if name == control:
            continue
        metrics["control"] = control
        metrics["delta_skill"] = metrics["skill"] - results[control]["skill"]
        if len(np.unique(times.astype("U8"))) > 1:
            for days in (1, 3):
                metrics[f"ci95_days{days}"] = bootstrap(fields[control], fields[name], truth, times, days)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--thermo", type=Path)
    parser.add_argument("--fold", choices=("F1", "F2", "F3"))
    args = parser.parse_args()
    started = perf_counter()
    data = ROOT / "data"
    config = read(ROOT / "experiments/configs/phase08b_production.json")
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == config["input_sha256"][name]
    _, labels, dates, grid = load_fit(data, False)
    report = {}
    for fold, expected in zip(("F1", "F2", "F3"), (207, 239, 120)):
        if args.fold and fold != args.fold:
            continue
        start, end = audit.CUTS[fold]
        selected = (dates >= start) & (dates < end)
        times, truth = dates[selected], labels[selected]
        reference, fields, members = predictions(ROOT / ".local-runs", fold, times, truth)
        diagnostics = {}
        official = p.utc_hour(times) % 3 == 0
        if args.thermo:
            correlation_fields = {name: members[name] for name in FULL}
            correlation_fields["SK02"] = fields["SK02"]
            fields = {name: fields[name] for name in (reference, "S00", "S01", "S02")}
            dem = grid["dem"]
            elevation = np.digitize(dem, np.quantile(dem, [1/3, 2/3]))
            previous = labels[dates < start]
            threshold = np.quantile(np.hypot(previous[..., 2], previous[..., 3]), .9)
            completed = [name for name in ("TH01", "TH02")
                         if (args.thermo / fold / name / "refit.json").is_file()]
            if "TH01" not in completed:
                raise ValueError(f"{fold}: TH01 is required for thermodynamic comparisons")
            for name in completed:
                folder = args.thermo / fold / name
                fields[name] = load_field(folder / "outer.npz", times)
                np.testing.assert_array_equal(fields[name][..., 2:], fields["S00"][..., 2:])
                comparable = fields["S00" if name == "TH01" else "TH01"]
                diagnostics[name] = detailed(fields[name], truth, times, elevation, threshold, comparable)
                diagnostics[name]["cost"] = read(folder / "refit.json")
                fields[f"{name}-with-{reference}-UV"] = np.concatenate(
                    (fields[name][..., :2], fields[reference][..., 2:]), axis=-1)
            correlation_fields.update({name: field for name, field in fields.items() if name != "S00"})
            observed = truth[official, ..., :2]
            errors = [(field[official, ..., :2] - observed).reshape(-1, 2)
                      for field in correlation_fields.values()]
            diagnostics["correlation"] = {var: np.corrcoef([err[:, i] for err in errors]).tolist()
                                          for i, var in enumerate(("RH", "T"))}
            diagnostics["correlation_order"] = list(correlation_fields)
        assert official.sum() == expected
        times, truth = times[official], truth[official]
        fields = {name: pred[official] for name, pred in fields.items()}
        cut_hour, end_hour = p.hourly_index(np.array([start, end]))
        hours = p.hourly_index(times) - cut_hour
        cut_width = int(end_hour - cut_hour)
        bands = {}
        for low, high in zip((0, 5, 10, 15, 20), (5, 10, 15, 20, 30)):
            mask = (hours >= low*24) & (hours < high*24)
            expected_hours = np.arange(low*24, min(cut_width, high*24))
            expected_hours = expected_hours[(expected_hours + int(str(start)[8:10])) % 3 == 0]
            covered = hours[mask]
            assert np.isin(covered, expected_hours).all()
            bands[f"{low}-{high}"] = dict(hours=int(mask.sum()), scheduled=len(expected_hours),
                missing_hours_since_cut=np.setdiff1d(expected_hours, covered).tolist(),
                utc_days=len(np.unique(times[mask].astype("U8"))),
                models=evaluate({k: v[mask] for k, v in fields.items()}, reference, times[mask], truth[mask])
                if mask.any() else {})
        report[fold] = dict(reference=reference, cut=str(start), end=str(end), hours=expected,
                            bands=bands, full=evaluate(fields, reference, times, truth),
                            diagnostics=diagnostics)
    report["seconds"] = perf_counter() - started
    args.out.parent.mkdir(parents=True, exist_ok=True)
    write(args.out, report)


if __name__ == "__main__":
    main()
