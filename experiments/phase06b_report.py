"""Register checked phase-06B results and print tables from local JSON reports."""

import argparse
import csv
from pathlib import Path

from phase05_report import FIELDS, REGISTRY, ROOT, read, row


def register(paths):
    with REGISTRY.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames
        rows = {(item["experiment_id"], item["run_id"]): item for item in reader}
    lines = ["| Fold | Variante | Skill oficial / todas | RMSE RH/T/U/V | U/V fuerte | ΔSkill IC95 % 3 días | RH saturada sesgo | CPU p50/p95 ms | Bytes |",
             "|---|---|---|---|---|---|---:|---|---:|"]
    for path in paths:
        files = sorted(path.glob("F[123].json"))
        if not files:
            raise FileNotFoundError(f"No fold reports in {path}")
        for result_file in files:
            result = read(result_file)
            fold = result["fold"]
            source = Path(result["bundles"]["E04"]).resolve()
            head = read(source / "report.json")["head"]
            relative = result_file.resolve().relative_to(ROOT).as_posix()
            for variant, metric in result["metrics"].items():
                official, all_hours = metric["official"], metric["all_hours"]
                ci = metric["delta_ci95"]["3"]
                lines += [
                    f"| {fold} | {variant} | {official['skill']:.6f}/{all_hours['skill']:.6f} | "
                    + "/".join(f"{v:.3f}" for v in official["rmse"]) + " | "
                    + "/".join(f"{v:.3f}" for v in metric["strong_uv_rmse"])
                    + f" | [{ci[0]:+.5f}, {ci[1]:+.5f}] | {metric['sat_rh']['bias']:+.2f} | "
                    + "/".join(f"{v:.2f}" for v in metric["latency_ms"])
                    + f" | {metric['bundle_bytes']} |"
                ]
                if variant in {"E04", "calibrated"}:
                    continue
                latency = metric["latency_ms"][0]
                if variant in {"dilated", "unet"}:
                    run = Path(result["bundles"][variant]).resolve()
                    report = read(run / "report.json")
                    label = "E04-dilated" if variant == "dilated" else "E09"
                    item = row(report, "starter", run, label, variant, "anomaly", head)
                    item.update(peak_ram_mb=report.get("peak_ram_mb"), latency_ms=latency)
                    item["notes"] += f" Recarga independiente y diagnóstico en {relative}."
                else:
                    label = "E16" if variant in {"fixed", "learned"} else "E11-RH-control"
                    item = dict(
                        experiment_id=label, run_id=f"phase06b-{variant}-{fold}",
                        git_commit=head, data_hash=result["train_sha256"], config_path=relative,
                        results_path=relative, fold=fold, seed=0, model=variant, baseline="anomaly",
                        features="E04 y E04 calibrado" if label == "E16" else "RH predicha E04",
                        skill_score=official["skill"], local_skill=official["local_skill"],
                        parameters=metric["parameters"], latency_ms=latency, training_seconds=0,
                        status="IN_REVIEW", notes=f"All-hours {all_hours['skill']:.6f}. "
                        f"Bundle {metric['bundle_bytes']} bytes. Sin reentrenamiento.",
                        **dict(zip(FIELDS, official["rmse"])),
                    )
                rows[item["experiment_id"], item["run_id"]] = item
    temporary = REGISTRY.with_suffix(".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        writer.writerows(rows.values())
    temporary.replace(REGISTRY)
    print("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", nargs="+", type=Path)
    register(parser.parse_args().results)
