"""Register completed phase-05 runs and print tables from their local artifacts."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / ".local-runs"
REGISTRY = ROOT / "experiments/registry.csv"
FIELDS = ("rmse_rh", "rmse_t", "rmse_u", "rmse_v")
FOLDS = ("F1", "F2", "F3")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def row(result, key, run, label, model, baseline, head):
    report = run / "report.json"
    metric = result["metrics"]["official_hours"][key]
    config = result.get("config", {})
    weights = run / "weights.pt"
    note = f'All-hours {result["metrics"]["all_hours"][key]["skill"]:.6f}.'
    if config:
        steps = config["epochs"] * ((result["fit_hours_supervised"] + config["batch"] - 1) // config["batch"])
        checkpoint_hash = hashlib.sha256(weights.read_bytes()).hexdigest()
        note += (f' {config["epochs"]} épocas, {steps} pasos. Checkpoint época '
                 f'{result["best_epoch"]}, SHA-256 {checkpoint_hash}.')
    relative = report.relative_to(ROOT).as_posix()
    return dict(
        experiment_id=label, run_id=f"{run.name}:{key}", git_commit=result.get("head", head),
        data_hash=result["inputs"].get(str(Path("data/train.npz")), result["inputs"].get("train.npz"))["sha256"],
        config_path=(run / "config.json").relative_to(ROOT).as_posix() if config else relative,
        results_path=relative, fold=config.get("fold", result.get("fold")), seed=config.get("seed", ""),
        model=model, baseline=baseline, features="DEM, UTC, GFS L3 starter, común, D0" if config else "",
        loss=config.get("loss", ""), skill_score=metric["skill"], local_skill=metric["local_skill"],
        parameters=result.get("parameters", ""),
        latency_ms=result.get("latency_prepared_batch1_ms", {}).get("median", ""),
        training_seconds=result.get("training_seconds_including_epoch_validation", ""),
        peak_vram_mb=result.get("peak_vram_mb", ""), status="IN_REVIEW", notes=note,
        **dict(zip(FIELDS, metric["rmse"])),
    )


def finalize():
    diagnostics = {fold: read(RUNS / f"phase05-diagnostics-{fold}/report.json") for fold in FOLDS}
    lines = [
        "## Comparación completa E00 común frente a E04", "",
        "| Fold | Modelo | Skill oficial / all-hours | Skill local oficial / all-hours | RMSE oficial RH / T / U / V | Época | Tiempo (s) |",
        "|---|---|---:|---:|---|---:|---:|",
    ]
    deltas = []
    details = []
    for fold, result in diagnostics.items():
        control, anomaly = (read(RUNS / f"phase05-{name}-{fold}/report.json")
                            for name in ("climatology", "anomaly"))
        if (control["config"] | {"baseline": "anomaly"}) != anomaly["config"]:
            raise ValueError(f"Configurations differ beyond baseline in {fold}")
        if control["config"]["epochs"] != 25 or control["inputs"] != anomaly["inputs"]:
            raise ValueError(f"Optimization budget or inputs differ in {fold}")
        official, all_hours = (result["metrics"][name] for name in ("official_hours", "all_hours"))
        for period in (official, all_hours):
            if period["cnn_climatology"]["count"] != period["cnn_anomaly"]["count"]:
                raise ValueError(f"Evaluation coverage differs in {fold}")
        for name, path in (
            ("starter", f"phase04-E00-{fold}"),
            ("cnn_climatology", f"phase05-climatology-{fold}"),
            ("cnn_anomaly", f"phase05-anomaly-{fold}"),
        ):
            r = read(RUNS / path / "report.json")
            m, a = official[name], all_hours[name]
            rmse = " / ".join(f"{v:.3f}" for v in m["rmse"])
            lines.append(f'| {fold} | {name} | {m["skill"]:.6f} / {a["skill"]:.6f} | '
                         f'{m["local_skill"]:.6f} / {a["local_skill"]:.6f} | {rmse} | '
                         f'{r["best_epoch"]} | {r["training_seconds_including_epoch_validation"]:.1f} |')
            cost = result["raw_context_cpu_cost"][name]
            latency = cost["raw_context_batch1_latency_ms"]
            clipped = official[name + "_clipped"]
            wind = m["diagnostics"]["strata"]["wind_at_or_above_p90"]["rmse"][2:]
            detail = (f'- {fold} {name}. RMSE U/V en velocidad ≥p90 {wind[0]:.2f}/{wind[1]:.2f} m/s. '
                      f'Clipping RH {m["rh_outside"]} a {clipped["rh_outside"]} violaciones '
                      f'con ΔSkill {clipped["skill"] - m["skill"]:+.6f}. '
                      f'CPU batch 1 mediana/p95 {latency["median"]:.2f}/{latency["p95"]:.2f} ms, '
                      f'bundle {cost["bundle_bytes"]} bytes.')
            details.append(detail)
        delta = official["cnn_anomaly"]["skill"] - official["cnn_climatology"]["skill"]
        deltas.append(delta)
        details.append(f'- {fold} E04 frente al baseline de anomalías '
                       f'{official["cnn_anomaly"]["skill"] - official["anomaly"]["skill"]:+.6f} '
                       f'y frente a E00 original {official["cnn_anomaly"]["skill"] - official["starter"]["skill"]:+.6f}.')
    delta_text = ", ".join(f"{d:+.6f}" for d in deltas)
    decision = ("La mejora es consistente en los folds de desarrollo. El equipo puede revisar E04 como candidato."
                if min(deltas) > 0 else
                "El criterio de mejora en los tres folds no se cumple. Conservar el control común para comparaciones.")
    lines += ["", f"E04 frente al control común en F1–F3 obtuvo ΔSkill {delta_text}. {decision}",
              "", "Los bundles reproducen las métricas en otro proceso. La latencia incluye preparación, "
              "baseline, CNN y reconstrucción con contexto disponible. La concurrencia puede afectar estos tiempos.",
              "", *details]
    docs = ROOT / "docs"
    phase = docs / "phases/05_physics_residual.md"
    body = phase.read_text(encoding="utf-8")
    if lines[0] not in body:
        phase.write_text(body.replace("Estado: IN_PROGRESS · revisión del equipo al completar el cotejo",
                                      "Estado: IN_REVIEW").rstrip() +
                         "\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    for filename, heading in (
        ("DECISIONS.md", "### D017 — Revisión de E04"),
        ("research/HYPOTHESES.md", "### Comparación neuronal E04"),
    ):
        path = docs / filename
        content = path.read_text(encoding="utf-8")
        if heading not in content:
            link = ("phases/05_physics_residual.md" if "/" not in filename
                    else "../phases/05_physics_residual.md")
            note = "**2026-12-01 · PROPOSED.** " if filename == "DECISIONS.md" else ""
            path.write_text(content.rstrip() + f"\n\n{heading}\n\n{note}E04 frente a E00 común "
                            f"obtuvo ΔSkill {delta_text} en F1–F3. {decision} [Resultados]({link}).\n",
                            encoding="utf-8")
    status = docs / "STATUS.md"
    content = status.read_text(encoding="utf-8")
    status.write_text(content.replace("Fase 05 autorizada y en ejecución", "Fase 05 en revisión del equipo")
                      .replace("| 05_physics_residual | IN_PROGRESS |", "| 05_physics_residual | IN_REVIEW |")
                      .replace("E07 QUICK y la primera comparación completa E00 común/E04 en F1 están registrados. Los resultados completos y los diagnósticos adicionales se consolidan cuando terminan los seis entrenamientos.",
                               "E07 QUICK y los seis entrenamientos completos E00 común/E04 quedaron registrados. Las recargas reprodujeron sus métricas y quedaron guardadas las predicciones crudas.")
                      .replace("Completar los controles de 25 épocas y E04 en F1–F3, cotejar la inferencia y revisar las ablaciones con el equipo.",
                               "Revisar E04, los controles completos y las ablaciones con el equipo."),
                      encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--finalize", action="store_true")
    args = parser.parse_args()
    git = "git.exe" if os.name == "nt" else "git"
    head = subprocess.check_output([git, "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    added = []
    print("| Fold | Experimento | Skill oficial | Skill local oficial | RMSE RH / T / U / V |")
    print("|---|---|---:|---:|---|")
    for fold in FOLDS:
        stats = RUNS / f"phase05-stats-{fold}"
        if (stats / "report.json").exists():
            result = read(stats / "report.json")
            for key in ("climatology", "interpolation", "anomaly", "anomaly_calibrated",
                        "thermal_fixed", "thermal_calibrated"):
                label = "E08" if key.startswith("thermal") else "E03"
                added.append(row(result, key, stats, label, "Baseline", key, head))
        for baseline in ("climatology", "anomaly"):
            run = RUNS / f"phase05-{baseline}-{fold}"
            if (run / "report.json").exists():
                result = read(run / "report.json")
                for key, label in (("starter", "E04" if baseline == "anomaly" else "E00"),
                                   ("clipped", "E02")):
                    added.append(row(result, key, run, label, "CNN starter", baseline, head))
    run = RUNS / "phase05-quick-terrain-F1"
    if (run / "report.json").exists():
        variant = row(read(run / "report.json"), "starter", run, "E07", "CNN starter", "climatology", head)
        variant["features"] += ", pendientes E/N y magnitud"
        variant["notes"] = "QUICK F1. " + variant["notes"]
        added.append(variant)
    for item in added:
        rmse = " / ".join(f"{item[k]:.3f}" for k in FIELDS)
        name = item["run_id"].split(":", 1)[1]
        if item["model"] == "CNN starter":
            name = f'CNN {item["baseline"]} ({name})'
        print(f'| {item["fold"]} | {item["experiment_id"]} {name} | '
              f'{item["skill_score"]:.6f} | {item["local_skill"]:.6f} | {rmse} |')
    print("\n| Fold | E00 original | E00 común | E04 | Δ E04 vs común | Δ E04 vs baseline |")
    print("|---|---:|---:|---:|---:|---:|")
    for fold in FOLDS:
        original = read(RUNS / f"phase04-E00-{fold}/report.json")["metrics"]["official_hours"]["starter"]["skill"]
        scores = {item["baseline"]: item["skill_score"] for item in added
                  if item["fold"] == fold and item["experiment_id"] in ("E00", "E04")}
        control, anomaly = scores.get("climatology"), scores.get("anomaly")
        statistical = next((item["skill_score"] for item in added if item["fold"] == fold
                            and item["experiment_id"] == "E03" and item["baseline"] == "anomaly"), None)
        against_control = anomaly - control if anomaly is not None and control is not None else None
        against_baseline = anomaly - statistical if anomaly is not None and statistical is not None else None
        cells = [f"{value:.6f}" if value is not None else "Pendiente"
                 for value in (original, control, anomaly, against_control, against_baseline)]
        print(f"| {fold} | " + " | ".join(cells) + " |")
    with REGISTRY.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames
        rows = {(r["experiment_id"], r["run_id"]): r for r in reader}
    rows.update({(r["experiment_id"], r["run_id"]): r for r in added})
    temporary = REGISTRY.with_suffix(".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        writer.writerows(rows.values())
    temporary.replace(REGISTRY)
    if args.finalize:
        finalize()


if __name__ == "__main__":
    main()
