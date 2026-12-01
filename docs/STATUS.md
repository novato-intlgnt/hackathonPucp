# Estado operativo

**Fase 06 aprobada técnicamente. Extensión 06B en revisión del equipo. S00 sigue local.**

| Fase | Estado |
|---|---|
| 00_repository_audit | COMPLETE |
| 01_data_audit | TECHNICAL_COMPLETE |
| 02_eda_cleaning | TECHNICAL_COMPLETE |
| 03_data_pipeline | TECHNICAL_COMPLETE |
| 04_starter_baseline | TECHNICAL_COMPLETE |
| 04b_reference_submission | GENERATED_PENDING_UPLOAD |
| 05_physics_residual | TECHNICAL_COMPLETE |
| 06_neural_models | TECHNICAL_COMPLETE |
| 06b_neural_extension | IN_REVIEW |
| 07_symbolic_support | NOT_STARTED |
| 08_final_evaluation | NOT_STARTED |
| 09_product | DEFERRED |

## Última sesión

El cotejo de [A03](phases/03_data_pipeline.md#cotejo-de-aprobación-técnica) reprodujo las 12 pruebas y el informe byte a byte. La climatología WRF más anomalías GFS con peso 1 superó a ambos controles estadísticos en los tres folds. [Fase 04](phases/04_starter_baseline.md) completó 25 épocas por fold con adaptación temporal y verificó la paridad de las predicciones del notebook en QUICK. Las 15 pruebas pasan y los bundles de F1–F3 reproducen las métricas en un proceso limpio. El holdout final queda reservado.

Fase 05 repitió 16 pruebas y verificó los hashes de E00. E03/E08 sin red y el diagnóstico de referencia terminaron en F1–F3. E07 QUICK y los seis entrenamientos completos E00 común/E04 quedaron registrados. Las recargas reprodujeron sus métricas y quedaron guardadas las predicciones crudas. [Informe de fase 05](phases/05_physics_residual.md)

Fase 06 cotejó los seis bundles comunes y amplió a 19 pruebas. Se completaron ocho corridas QUICK y nueve a 25 épocas. E04 peso 1 superó a E00 común en dos semillas en F1. Las mejoras de las ablaciones en F1 no se sostuvieron en Skill y viento entre folds. [Informe de fase 06](phases/06_neural_models.md)

En 06B pasaron 19 pruebas y dos autocontroles sintéticos. Se cotejaron 69 hashes de 23 bundles históricos. Recargas independientes reprodujeron las métricas y los intervalos de E16. La mezcla 50/50 superó a E04 en F1–F3, con mediana CPU de 12,02–18,95 ms y dos bundles de 3,06–3,07 MB en conjunto. Las seis corridas completas de CNN dilatada y U-Net reprodujeron sus métricas y mostraron resultados mixtos. [Informe de 06B](phases/06b_neural_extension.md)

## Pendientes

Procedencia y cotejo oficial de NPZ, reglas completas de Kaggle, 5 vs 10 envíos diarios, origen del bloque WRF y verificación independiente del pareado físico y geográfico. Las semillas adicionales cubren F1. El holdout final sigue reservado.

## Próxima acción

Revisar con el equipo E16 50/50, E04 como referencia individual y los controles propuestos de saturación RH. La apertura de fase 07 queda para decisión del equipo. [Fase 06B](phases/06b_neural_extension.md)

## Handoff

- En 04B pasaron 16 pruebas. Se recargó S00 y se regeneró el CSV byte a byte en otro proceso. [Registro de submissions](../experiments/submissions.json) · [Registro experimental](../experiments/registry.csv)
- CSV local en `.local-runs/phase04b-S00-export/submission.csv`. Entrenamiento y exportación en `src/hackathonpucp/train_s00.py` y `src/hackathonpucp/submission.py`.
- [Informe de fase 04](phases/04_starter_baseline.md) con comandos, entorno y métricas. Los bundles quedan en `.local-runs/`.
- En fase 05 se añadió `src/hackathonpucp/residual_eval.py`, la opción topográfica del runner y `experiments/phase05_report.py`. Los artefactos de entrenamiento e inferencia permanecen locales.
- Fase 06 añade modelos en `src/hackathonpucp/neural_models.py`, calibración y pérdidas en el runner común, controles sintéticos y scripts de configuración, diagnóstico y registro en `experiments/`. Los bundles y diagnósticos están en `.local-runs/`. [Registro experimental](../experiments/registry.csv)
- Fase 06B añade `experiments/phase06b.py` y `experiments/phase06b_report.py` para reproducir, evaluar y registrar ensemble, controles RH y arquitecturas espaciales. [Comandos y resultados](phases/06b_neural_extension.md)
- HEAD de referencia `99a4111`. Sin commit de esta sesión.
