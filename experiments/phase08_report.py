"""Record the verified phase-08 results in the phase report and experiment ledger."""

import argparse
import csv
import json
from pathlib import Path
from statistics import median
import subprocess

from phase08 import ROOT, PROTOCOL, read


MODELS = ("E00", "E04", "E16")
PHASE = ROOT / "docs/phases/08_final_evaluation.md"
REGISTRY = ROOT / "experiments/registry.csv"


def vector(values, digits=3):
    return " / ".join(f"{x:.{digits}f}" for x in values)


def epoch_summary(run):
    lines = ["| Miembro | Épocas | Mediana s/época | Máximo s/época |",
             "|---|---:|---:|---:|"]
    for member in ("E00", "E04", "calibrated"):
        records = [json.loads(line) for line in (run / f"dev/{member}/epochs.jsonl").read_text().splitlines()]
        seconds = [record["seconds"] for record in records]
        lines.append(f"| {member} | {len(seconds)} | {median(seconds):.2f} | {max(seconds):.2f} |")
    return lines


def summarize(run):
    evaluation = read(run / "holdout/evaluation.json")
    reload = read(run / "holdout/reload.json")
    assert reload["exact"] is True
    costs = {model: read(run / f"benchmark/{model}.json") for model in MODELS}
    accepted = evaluation["accepted"]
    relative = run.relative_to(ROOT).as_posix()
    gate = ("E16 cumple el criterio predictivo congelado." if accepted else
            "E16 conserva su condición de candidato de desarrollo. La promoción se detiene y requiere revisión.")
    lines = ["## Resultados de fase 08", "", gate, "",
             f"Apertura de {evaluation['hours']} horas y {evaluation['checks']['official_hours']} horas oficiales. "
             "La recarga desde un segundo proceso reprodujo exactamente todas las predicciones archivadas. "
             f"Controles de la puerta: {', '.join(f'{k}={v}' for k, v in evaluation['checks'].items())}.",
             "", "| Horas | Modelo | Skill fijo | Skill local | RMSE RH/T/U/V | MAE RH/T/U/V | Sesgo RH/T/U/V | Cobertura |",
             "|---|---|---:|---:|---|---|---|---|"]
    for label, results in evaluation["metrics"].items():
        for model in MODELS:
            score = results[model]["score"]
            lines.append(f"| {label} | {model} | {score['skill']:.6f} | {score['local_skill']:.6f} | "
                         f"{vector(score['rmse'])} | {vector(score['mae'])} | {vector(score['bias'])} | "
                         f"{vector(score['coverage'], 1)} |")
    lines += ["", "| Horas | Comparación | ΔSkill | IC95 % 1 día | IC95 % 3 días |",
              "|---|---|---:|---|---|"]
    for label, result in evaluation["metrics"].items():
        for control, intervals in result["paired"].items():
            gain = result["E16"]["score"]["skill"] - result[control]["score"]["skill"]
            lines.append(f"| {label} | E16 − {control} | {gain:+.6f} | "
                         f"{vector(intervals['1'], 6)} | {vector(intervals['3'], 6)} |")
    lines += ["", "Los IC condicionan la comparación a los checkpoints y a este tramo de junio. "
              "Con semilla única no estiman la varianza de reentrenamiento. "
              "El JSON local incluye RMSE, MAE, sesgo y conteos por hora UTC, estrato de elevación y "
              f"extremos de ajuste. [Evaluación detallada](../../{relative}/holdout/evaluation.json)",
              "", "### Viento, saturación y rangos", "",
              "| Horas | Modelo | RMSE velocidad m/s | RMSE dirección ° | RMSE U/V viento intenso | "
              "Sesgo RH saturada | TP / FP / FN | RH <0 / >100 | T≤0 K |",
              "|---|---|---:|---:|---|---:|---|---|---:|"]
    for label, results in evaluation["metrics"].items():
        for model in MODELS:
            item = results[model]
            wind = item["wind"]["all"]
            sat, ranges = item["saturation"], item["range_violations"]
            lines.append(f"| {label} | {model} | {wind['speed']['rmse']:.3f} | "
                         f"{wind['direction_deg']['rmse']:.2f} | {vector(item['strong_uv']['rmse'])} | "
                         f"{sat['bias']:.3f} | {sat['tp']} / {sat['fp']} / {sat['fn']} | "
                         f"{ranges['rh_below_0']} / {ranges['rh_above_100']} | {ranges['t_at_or_below_0']} |")
    lines += ["", f"Umbrales de desarrollo p50/p90 de velocidad en m/s, "
              f"{vector(evaluation['wind_thresholds'])}. La dirección usa diferencia circular "
              "y se mide a partir de p50 con ambos vectores de magnitud positiva.",
              "", "### Desarrollo frente al holdout", "",
              "| Fold | Modelo | Skill oficial | Skill all-hours | RMSE oficial RH/T/U/V |",
              "|---|---|---:|---:|---|"]
    for fold in ("F1", "F2", "F3"):
        history = ROOT / ".local-runs"
        scores = {}
        for model, baseline in (("E00", "climatology"), ("E04", "anomaly")):
            archived = read(history / f"phase05-{baseline}-{fold}/report.json")["metrics"]
            scores[model] = archived["official_hours"]["starter"], archived["all_hours"]["starter"]
        ensemble = read(history / f"phase07-verified/{fold}.json")["phase07"]["variants"]["E16"]
        scores["E16"] = ensemble["official"], ensemble["all_hours"]
        for model, (official, all_hours) in scores.items():
            lines.append(f"| {fold} | {model} | {official['skill']:.6f} | {all_hours['skill']:.6f} | "
                         f"{vector(official['rmse'])} |")
    lines += ["", "F1–F3 seleccionaron checkpoints en su validación y difieren en estación y tamaño de ajuste. "
              "La evaluación final usa la mediana histórica por miembro.", "",
              "### Eficiencia", "",
              "Resultados CPU secuenciales. Cada columna de tiempo de inferencia muestra p50/p95 en ms.",
              "", "| Modelo | Parámetros | Pesos MB | Bundle MB | RAM pico ajuste/inferencia MB | "
              "Preproceso/ajuste s | Preproceso B1 | Inferencia B1 | Total B1 | Preproceso B32 | Inferencia B32 | Total B32 |",
              "|---|---:|---:|---:|---|---|---|---|---|---|---|---|"]
    for model, r in costs.items():
        timing = [vector(r["timings"][batch][key], 2) for batch in ("1", "32")
                  for key in ("preprocessing_ms", "inference_ms", "total_ms")]
        lines.append(f"| {model} | {r['parameters']} | {r['weights_bytes']/1e6:.3f} | "
                     f"{r['bundle_bytes']/1e6:.3f} | {r['train_peak_ram_bytes']/1e6:.1f} / "
                     f"{r['peak_ram_bytes']/1e6:.1f} | {r['train_preprocessing_seconds']:.2f} / "
                     f"{r['train_seconds']:.2f} | " + " | ".join(timing) + " |")
    env = costs["E00"]["environment"]
    lines += ["", f"Entorno registrado: {env['cpu']}, {env['platform']}, Python {env['python']}, "
              f"NumPy {env['numpy']}, PyTorch {env['torch']}, {env['threads']} hilos intraop y "
              f"{env['interop']} interop. Cinco calentamientos y 30 mediciones en un segmento fijo de desarrollo "
              f"desde {costs['E00']['first_case']}. RAM pico incluye intérprete, carga y sondas. "
              "Los bundles excluyen los archivos de diagnóstico. La latencia excluye I/O, carga de pesos, "
              "escritura CSV y servicios del producto.", "", *epoch_summary(run),
              "", "### Reajuste definitivo y CSV", ""]
    if accepted:
        exported = read(run / "submission/submission.json")
        repeated = read(run / "submission-repeat/submission.json")
        assert exported["csv"] == repeated["csv"]
        lines += [f"E04 y calibrado se reajustaron con 2.935 horas. Recargas independientes generaron un CSV "
                  f"idéntico byte a byte, con {exported['rows']:,} IDs en orden de plantilla, 264 horas oficiales, "
                  "orientación WRF, unidades originales y cobertura completa. Valores finitos e IDs únicos. "
                  f"SHA-256: `{exported['csv']['sha256']}`. CSV y bundles locales."]
        lines.append("")
        for model in ("E04", "calibrated"):
            final = read(run / f"full/{model}/training.json")
            lines.append(f"- {model} ajustó {final['fit_hours']:,} horas del {final['first']} al "
                         f"{final['last']} UTC en {final['training_seconds']:.2f} s de reloj.")
    else:
        lines += ["El ajuste de 2.935 horas y la exportación de test quedan detenidos por la puerta congelada. "
                  "El procedimiento está implementado y protegido por esa puerta."]
    lines += ["", f"Evidencia local en `{relative}`. Fase 08 en revisión del equipo.", ""]
    saved = PHASE.read_text(encoding="utf-8")
    if "## Resultados de fase 08" in saved:
        print(f"Canonical report kept. Reproduction artifacts: {relative}")
        return
    PHASE.write_text(saved.replace("Estado: protocolo congelado antes de abrir las etiquetas. Solo fase 08 autorizada.",
                                   "Estado: IN_REVIEW.") + "\n" + "\n".join(lines), encoding="utf-8")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    with REGISTRY.open(encoding="utf-8", newline="") as stream:
        columns = next(csv.reader(stream))
    with REGISTRY.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, columns)
        for model, r in costs.items():
            score = evaluation["metrics"]["official"][model]["score"]
            writer.writerow(dict(experiment_id=model, run_id=f"phase08-{model}-holdout", git_commit=head,
                                 data_hash=read(PROTOCOL)["input_sha256"]["train.npz"],
                                 config_path="experiments/configs/phase08.json",
                                 results_path=f"{relative}/holdout/evaluation.json", fold="Final", seed=0,
                                 model=model, baseline={"E00": "climatology", "E04": "anomaly",
                                                        "E16": "anomaly+calibrated"}[model],
                                 features="D0; DEM; UTC; lags 2/1/0", loss="mse",
                                 skill_score=score["skill"], local_skill=score["local_skill"],
                                 parameters=r["parameters"], latency_ms=r["timings"]["1"]["total_ms"][0],
                                 training_seconds=r["train_seconds"], peak_ram_mb=r["train_peak_ram_bytes"]/1e6,
                                 status="IN_REVIEW", notes=gate if model == "E16" else "Control",
                                 **dict(zip(("rmse_rh", "rmse_t", "rmse_u", "rmse_v"), score["rmse"]))))
        if accepted:
            for member in ("E04", "calibrated"):
                final = read(run / f"full/{member}/training.json")
                writer.writerow(dict(
                    experiment_id="E16", run_id=f"phase08-{member}-full", git_commit=head,
                    data_hash=final["inputs"]["train.npz"]["sha256"], model=member, seed=0,
                    config_path="experiments/configs/phase08.json",
                    results_path=f"{relative}/full/{member}/training.json", fold="Full", loss="mse",
                    training_seconds=final["training_seconds"], peak_ram_mb=final["peak_ram_bytes"]/1e6,
                    status="IN_REVIEW", notes="Reajuste definitivo con 2.935 horas. Sin métrica de test."))
    status = ROOT / "docs/STATUS.md"
    content = status.read_text(encoding="utf-8").replace(
        "Fase 08 autorizada y en ejecución.", "Fase 08 en revisión del equipo.").replace(
        "| 08_final_evaluation | IN_PROGRESS |", "| 08_final_evaluation | IN_REVIEW |").replace(
        "El holdout final sigue reservado.", "El holdout se evaluó bajo el protocolo congelado.")
    if accepted:
        content = content.replace("E16 50/50 es el candidato de desarrollo.",
                                  "E16 50/50 pasó la evaluación independiente y tiene CSV local.")
    start = content.index("## Próxima acción")
    end = content.index("## Handoff", start)
    status.write_text(content[:start] + "## Próxima acción\n\n" + gate + " Revisar evidencia y permisos. "
                      "[Resultados de fase 08](phases/08_final_evaluation.md#resultados-de-fase-08)\n\n" +
                      content[end:], encoding="utf-8")
    with (ROOT / "docs/DECISIONS.md").open("a", encoding="utf-8") as stream:
        stream.write("\n### D026 — Resultado de la evaluación independiente\n\n"
                     f"**2026-12-01 · PROPOSED.** {gate} "
                     "El equipo conserva la revisión. Cualquier selección posterior informada por junio "
                     "requiere registrar la pérdida de independencia para esa decisión. "
                     "[Resultados](phases/08_final_evaluation.md#resultados-de-fase-08)\n")
    with (ROOT / "docs/research/HYPOTHESES.md").open("a", encoding="utf-8") as stream:
        stream.write(f"\n{gate} [Medición independiente](../phases/08_final_evaluation.md#resultados-de-fase-08)\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    summarize(parser.parse_args().run.resolve())
