"""Score frozen 08C/02 development blends, with the midnight override last."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08b_session11 import ROOT, audit, load_fit, p, parity, read, write
from phase08b_session13 import bootstrap, compare, predictions, transfer, wind_diagnostics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--fold", choices=("F1", "F2", "F3"))
    parser.add_argument("--seed", type=int, default=0, help="Seed of the C02 and C03 comparison bundles")
    parser.add_argument("--extra", nargs="*", default=[], choices=("C03-S",))
    parser.add_argument("--ref01", nargs=2, type=Path, metavar=("F2_RUN", "F3_RUN"))
    args = parser.parse_args()
    if args.fold == "F1" and args.ref01:
        parser.error("--ref01 supplies F2/F3 only")
    runs, data = ROOT / ".local-runs", ROOT / "data"
    pinned = read(ROOT / "experiments/configs/phase08b_production_v2.json")
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == pinned["input_sha256"][name]
    x, y, dates, grid = load_fit(data, False)
    args.out.mkdir(parents=True)
    aggregate = []
    for index, fold in enumerate(("F1",) if args.fold == "F1" else ("F2", "F3")):
        if args.fold is not None and fold != args.fold:
            continue
        prefix, outer = p.fold_masks(dates, fold)
        times, target = dates[outer], y[outer]
        reference, fields, members = predictions(runs, fold, times, target)
        sk = fields[reference] if fold == "F1" else fields["SK02-replace"]
        base = transfer(x, y, dates, grid, prefix, outer, sk)
        actual = p.metrics(base, target, times)
        prior = read(runs / "phase08b-session13-z06" / f"{fold}.json")
        parity(actual, prior["variants"]["Z06" if fold == "F1" else "SK02+Z06"])
        midnight = p.utc_hour(times) == 0
        official = p.utc_hour(times) % 3 == 0
        models = {}
        curves = {}
        costs = {}
        folders = {variant: runs / f"phase08c-{variant}-{fold}-cpu-s{args.seed}"
                   for variant in ("C02", "C03", *args.extra)}
        if args.ref01:
            folders["REF01"] = args.ref01[index]
        for variant, folder in folders.items():
            report = read(folder / f"{fold}.json")
            if (report["variant"], report["fold"]) != (variant, fold):
                raise ValueError(f"Unexpected variant or fold in {folder}")
            with np.load(folder / "outer.npz") as archive:
                np.testing.assert_array_equal(archive["dates"], times)
                models[variant] = archive["prediction"]
            parity(p.metrics(models[variant], target, times), report["metrics"])
            selection = read(folder / "selection.json")
            curves[variant] = selection
            costs[variant] = {key: report.get(key) for key in ("seconds", "total_training_seconds",
                              "parameters", "diagnostic_inference_ms_per_hour", "peak_ram_bytes")}
        tick = perf_counter()
        blends = {"M00": sk, "M01": .75 * sk + .25 * models["C02"],
                  "M02": .75 * sk + .25 * models["C03"],
                  "M03": .75 * sk + .125 * models["C02"] + .125 * models["C03"]}
        for variant in models.keys() - {"C02", "C03"}:
            blends[f"25%-{variant}"] = .75 * sk + .25 * models[variant]
        if "C03-S" in models:
            blends["C02+C03-S"] = .75 * sk + .125 * models["C02"] + .125 * models["C03-S"]
        if "REF01" in models:
            partner = "C03-S" if "C03-S" in models else "C03"
            blends[f"{partner}+REF01"] = .75 * sk + .125 * models[partner] + .125 * models["REF01"]
        for blend in blends.values():
            blend[midnight] = base[midnight]
            np.testing.assert_array_equal(blend[midnight], base[midnight])
        aggregate.append((base[official], blends["M03"][official], target[official], times[official]))
        blend_seconds = perf_counter() - tick
        pairs = {}
        for name in ("M00", "M01", "M02"):
            pairs[name] = {days: bootstrap(blends[name][official], blends["M03"][official],
                                           target[official], times[official], days)
                           for days in (1, 3, 5)}
        control_name = "B+Z06" if fold == "F1" else "SK02+Z06"
        clipped = {name: pred.copy() for name, pred in blends.items()}
        clipping = {}
        for name, pred in clipped.items():
            rh = pred[..., 0]
            clipping[name] = int(((rh < 0) | (rh > 100)).sum())
            rh[:] = rh.clip(0, 100)
            np.testing.assert_array_equal(pred[midnight], base[midnight])
        prior_wind = y[prefix & (p.utc_hour(dates) % 3 == 0), ..., 2:]
        strong = np.quantile(np.linalg.norm(prior_wind, axis=-1), .9)
        controls = {"E04": members["E04"], "U-Net": members["unet"],
                    reference: fields[reference], control_name: base, **models}
        write(args.out / f"{fold}.json", {
            "fold": fold, "seed": args.seed, "selection": curves,
            "blend_baseline": "B + Z06 (historical proxy)" if fold == "F1" else "SK02 + Z06",
            "costs": costs, "blend_seconds": blend_seconds, "m03_paired": pairs,
            "rh_clipping_all_hours": clipping,
            "clipped_blends": {name: compare(clipped["M00"], pred, target, times)
                               for name, pred in clipped.items()},
            "blends": {name: compare(base, pred, target, times) for name, pred in blends.items()},
            "intense_wind": {name: wind_diagnostics(pred[official], target[official], strong)
                             for name, pred in blends.items()},
            "individual": {name: {key: compare(control, pred, target, times)
                                  for key, control in controls.items() if key != name}
                           for name, pred in models.items()},
        })
    if len(aggregate) == 2:
        control, candidate, target, times = (np.concatenate(series) for series in zip(*aggregate))
        write(args.out / "F2-F3.json", dict(
            contrast=compare(control,candidate,target,times),
            ci={days: bootstrap(control,candidate,target,times,days) for days in (1,3,5)}))


if __name__ == "__main__":
    main()
