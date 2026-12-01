"""Register completed phase-06 bundles and print the reproducible results table."""

import argparse
import csv
from pathlib import Path
from statistics import mean, stdev

from phase05_report import REGISTRY, RUNS, read, row


def register(diagnostics):
    collected = []
    pairs = {}
    details = []
    print("| Run | Semilla | Skill oficial / all-hours | RMSE RH/T/U/V | MAE | Sesgo | Parámetros | Tiempo s | RAM/VRAM MB |")
    print("|---|---:|---|---|---|---|---:|---:|---|")
    paths = sorted(RUNS.glob("phase05-anomaly-F*")) + sorted(RUNS.glob("phase05-climatology-F*"))
    paths += sorted(RUNS.glob("phase06-*"))
    for run in paths:
        if not (run / "weights.pt").exists() or not (run / "report.json").exists():
            continue
        result = read(run / "report.json")
        config = result["config"]
        architecture = config.get("architecture", "starter")
        name = run.name
        values = result["metrics"]["official_hours"]["starter"]
        all_hours = result["metrics"]["all_hours"]["starter"]
        budget = config["epochs"]
        seed = config["seed"]
        for_reproduction = config["baseline"] in ("anomaly", "climatology")
        if budget == 25 and for_reproduction and (
            name.startswith("phase05-") or "-reseed-" in name
        ):
            pairs.setdefault(config["fold"], {}).setdefault(seed, {})[config["baseline"]] = values["skill"]

        def channels(key):
            return "/".join(f"{value:.3f}" for value in values[key])

        print(f"| {name} | {seed} | {values['skill']:.6f} / {all_hours['skill']:.6f} | "
              f"{channels('rmse')} | {channels('mae')} | {channels('bias')} | {result['parameters']} | "
              f"{result['training_seconds_including_epoch_validation']:.1f} | "
              f"{result.get('peak_ram_mb') or '—'} / {result.get('peak_vram_mb') or '—'} |")
        if name.startswith("phase05-"):
            item = None
        else:
            label = name.split("-")[2]
            item = row(result, "starter", run, label, architecture, config["baseline"], result["head"])
        if diagnostics and (diagnostics / f"{name}.json").is_file():
            detail = read(diagnostics / f"{name}.json")
            details.append((name, detail))
            if item is not None:
                item["latency_ms"] = detail["latency_ms"][0]
                item["notes"] += f" Bundle {detail['bundle_bytes']} bytes con latencia end-to-end CPU."
        if item is None:
            continue
        if config.get("terrain"):
            item["features"] += ", pendientes E/N y magnitud"
        if architecture in ("convlstm", "temporal_cnn"):
            item["features"] = "DEM, UTC, GFS L3 lags exactos y máscara, común, D0"
        item["peak_ram_mb"] = result.get("peak_ram_mb")
        if budget == 2:
            item["status"] = "QUICK"
        alt = result.get("alternate_checkpoint")
        if alt:
            item["notes"] += (f" Checkpoint alterno {alt['selection']} época {alt['epoch']}, "
                              f"Skill oficial {alt['official_hours']['skill']:.6f}.")
        collected.append(item)
    print("\nΔSkill E04 − E00 común por fold y semilla\n")
    for fold, seeds in pairs.items():
        differences = {}
        for seed, scores in seeds.items():
            if set(scores) == {"climatology", "anomaly"}:
                differences[seed] = scores["anomaly"] - scores["climatology"]
        if differences:
            for label, scores in (
                ("E00", {seed: seeds[seed]["climatology"] for seed in differences}),
                ("E04", {seed: seeds[seed]["anomaly"] for seed in differences}),
                ("Δ", differences),
            ):
                spread = f"{stdev(scores.values()):.6f}" if len(scores) > 1 else "—"
                individuals = ", ".join(f"s{seed} {value:.6f}" for seed, value in sorted(scores.items()))
                print(f"- {fold} {label} · {individuals} · media {mean(scores.values()):.6f} · DE {spread}")
    if details:
        print("\n| Run | RMSE U/V fuerte | RMSE velocidad global/fuerte | RMSE dirección global/fuerte (°) | "
              "Sesgo RH saturada crudo/clipping | CPU mediana/p95 ms | Bundle bytes |")
        print("|---|---|---|---|---|---|---:|")
        for name, result in details:
            strata = result["detail"]["strata"]
            wind = result["wind"]
            u, v = strata["strong"]["rmse"][2:]
            speed = "/".join(f"{wind[regime]['speed']['rmse']:.3f}" for regime in ("all", "strong"))
            direction = "/".join(f"{wind[regime]['direction_deg']['rmse']:.1f}"
                                 for regime in ("all", "strong"))
            print(f"| {name} | {u:.3f}/{v:.3f} | {speed} | {direction} | "
                  f"{strata['saturated']['bias'][0]:.2f}/{result['saturated_bias_clipped']:.2f} | "
                  f"{result['latency_ms'][0]:.2f}/{result['latency_ms'][1]:.2f} | {result['bundle_bytes']} |")
    with REGISTRY.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames
        rows = {(item["experiment_id"], item["run_id"]): item for item in reader}
    rows.update({(item["experiment_id"], item["run_id"]): item for item in collected})
    temporary = REGISTRY.with_suffix(".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        writer.writerows(rows.values())
    temporary.replace(REGISTRY)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnostics", type=Path)
    register(parser.parse_args().diagnostics)
