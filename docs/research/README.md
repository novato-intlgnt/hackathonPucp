# Archivo de investigación

| Etapa | Evidencia |
|---|---|
| 00–03 · Proveniencia, EDA y contrato | [Auditoría](../phases/00_repository_audit.md) · [Datos](../phases/01_data_audit.md) · [EDA](../phases/02_eda_cleaning.md) · [Pipeline](../phases/03_data_pipeline.md) |
| 04–05 · Starter, S00, residuos | [Starter](../phases/04_starter_baseline.md) · [S00](../phases/04b_reference_submission.md) · [Residuos](../phases/05_physics_residual.md) |
| 06–08 · Redes, simbólico y E16 | [06](../phases/06_neural_models.md) · [06B](../phases/06b_neural_extension.md) · [07](../phases/07_symbolic_support.md) · [08](../phases/08_final_evaluation.md) · [E16](../../train/e16_training_archive.ipynb) |
| 08B · Ensembles, viento, adaptación estacional, UV8, SK02 y Z06 | [Índice de sesiones](../phases/08b_competitive_optimization.md) · [Archivo acumulado](../phases/08b_competitive_optimization_archive.md) |
| 08C · RAL, REF01, optimización, espectro, desplazamientos y producción | [Índice de sesiones](../phases/08c_regional_redesign.md) · [Sprint](../phases/08c/09_final_competitive_sprint.md) · [Diagnósticos finales](../phases/08c/10_delivery_consolidation.md) |
| Pastoreo Andino | [Diseño y evidencia histórica](../product/STATUS.md) · [Reporte activo](../../REPORTE_PRODUCTO.md) |

[Hipótesis](HYPOTHESES.md) · [Referencias](REFERENCES.md) · [Revisión estratégica](strategic_review/README.md) · [Decisiones](../DECISIONS.md) · [Protocolo y resultados por fase](../VALIDATION.md)

[Estado histórico](../STATUS_HISTORY.md) · [Roadmap histórico](../ROADMAP_HISTORY.md)

El [registro experimental](../../experiments/registry.csv) conserva el estado literal, configuración, fold, semilla, métricas y ruta privada de cada corrida cuando se registraron. Su clave es `(experiment_id, run_id, fold, seed)`. Las familias y sus hipótesis se interpretan junto con los informes de fase. `NOT_PROMOTED` y `FAILED` conservan evidencia negativa, `QUICK`, `PROBE` y `DIAGNOSTIC` señalan exploración, `INTERRUPTED` conserva interrupciones, y `DEFERRED` y `CONDITIONAL` identifican corridas aplazadas o condicionadas. Para producción consultar las políticas congeladas y el [registro de envíos](../../experiments/submissions.json). Los hashes Git históricos identifican la base indicada por el runner y los commits de consolidación agrupan archivos recuperados.
