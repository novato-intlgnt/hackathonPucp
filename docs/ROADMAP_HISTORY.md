# Roadmap

Orden por dependencias; 06 y 07 son opcionales y pueden investigarse en paralelo tras 05. No sacrificar entrega por investigación.

| Fase | Dependencias | Alcance | Puerta de salida |
|---|---|---|---|
| [00 — Auditoría del repositorio](phases/00_repository_audit.md) | Ninguna | Inventario de archivos, dependencias, reglas, hardware y estado Git; verificar NPZ disponibles y conservar starter. | Inventario verificable, bloqueadores, comandos y entorno registrados. |
| [01 — Auditoría de datos](phases/01_data_audit.md) | 00 | Validar shapes, tipos, variables, unidades, timestamps, orientación, NaN/Inf, duplicados y hashes. Definir cortes temporales antes de EDA que influya en selección. | Reporte de calidad real, contrato actualizado y splits reproducibles; no fabricar datos. |
| [02 — EDA y data cleaning](phases/02_eda_cleaning.md) | 01 | Analizar distribuciones y relaciones meteorológicas, huecos, residuos y cambio temporal. Decidir limpieza caso por caso. | EDA reproducible, decisiones de limpieza con evidencia, originales intactos y tests. |
| [03 — Pipeline común](phases/03_data_pipeline.md) | 02 | Interpolación georreferenciada, ventanas y máscaras, features, baselines, fit/transform por fold, métrica y exportación. | Tests de orientación, timestamps, leakage, métricas, IDs y normalización. |
| [04 — Reproducción del starter](phases/04_starter_baseline.md) | 03 | Ejecutar starter intacto, registrar E00/E01; revisar cinco observaciones como hipótesis, no cambios automáticos. | Score local/oficial, RMSE, config, semillas, logs, checkpoint y límites registrados. |
| [04B — Submission de referencia S00](phases/04b_reference_submission.md) | 04 | Congelar la época con F1–F3, entrenar con desarrollo y generar el candidato local. | Recarga exacta, CSV alineado con plantilla y SHA-256 registrado. |
| [05 — Aprendizaje residual físico-estadístico](phases/05_physics_residual.md) | 04B y autorización del equipo | Comparar climatología/anomalías/Ridge, loss, ventanas y topografía; corrección térmica según EDA. Ablaciones E02–E08. | Comparaciones justas con control y candidato reproducible; documentar negativos. |
| [06 — Arquitecturas alternativas](phases/06_neural_models.md) | 05 | U-Net y ConvLSTM ligeros, boosting opcional; ensemble solo si errores complementarios. | Comparación score/costo con mismos folds y entradas; seleccionar o descartar. |
| [07 — Soporte neurosimbólico](phases/07_symbolic_support.md) | 05; consultar 06 si procede | Gradiente paramétrico antes de PySR, coherencia RH-T, regresión de residuos, destilación opcional. No componente troncal. | Evidencia de ventaja frente a control sencillo o descarte explícito; no bloquear entrega. |
| [08 — Evaluación final](phases/08_final_evaluation.md) | 05; 06/07 si se ejecutan | Congelar configuración, evaluar holdout, medir eficiencia, reentrenar train completo, validar submission y paridad inferencia. | Notebook reproducible, pesos y artefactos autorizados, CSV válido y métricas registradas. |
| [08B — Optimización competitiva](phases/08b_competitive_optimization.md) | 08 | Preservar UV8-UTC y candidatos históricos. | Z06 y SK02 + Z06 sujetos a autorización y cotejo de reglas. [Sesión 13](phases/08b/13_regional_cross_attention.md). |
| [08C — Rediseño regional-local](phases/08c_regional_redesign.md) | Infraestructura 03 y protocolo cronológico 08B | Conservar M03 competitivo y M02 eficiente. | Cerrar la admisibilidad de M03 y conservar M02 como respaldo. [Consolidación](phases/08c/10_delivery_consolidation.md) |
| [09 — Pastoreo Andino](product/STATUS.md) | M03 congelado | Replay privado verificado. | Validación de GFS operativo, permisos y revisión del equipo. |

## 13. Próximas acciones concretas y puertas de avance

- **Paso 1 — Inventario:** comprobar NPZ, sample, repo, dependencias, hardware. Reportar bloqueos. No entrenar si no existen datos válidos.
- **Paso 2 — Auditoría y EDA:** generar notebooks y reporte, definir calidad y split. Entregable: hallazgos medidos, decisiones justificadas, tests de datos.
- **Paso 3 — Pipeline común:** verificar orientación, interpolación, ventanas, fit/transform, métricas y submission. Entregable: tests, manifiesto y baseline reproducible.
- **Paso 4 — Reproducir starter:** control intacto, score oficial/local, RMSE, tiempos, predicciones y checkpoint. Reexaminar las cinco observaciones antes de modificarlo. Entregable: registro de referencia.
- **Paso 5 — Núcleo físico-neuronal:** baselines estadísticos, EDA térmico, features seleccionadas, loss y ventanas candidatas. Entregable: ablaciones y mejor CNN validada.
- **Paso 6 — Alternativas:** U-Net/ConvLSTM y ensemble si presupuesto suficiente. Entregable: comparación justa.
- **Paso 7 — Soporte simbólico:** primero gradiente adaptativo paramétrico y coherencia si hay evidencia; PySR y destilación solo cuando controles lo justifiquen. Entregable: comparación y decisión de incluir/descartar.
- **Paso 8 — Cierre:** congelar modelo, evaluar holdout, reentrenar todo train, generar submission, verificar IDs y paridad de inferencia en proceso limpio. Entregable: notebook reproducible, pesos y procesamiento autorizado, documentación y métricas. No enviar a Kaggle automáticamente.

RAL-Lite conserva E04 tras el resultado desfavorable de EF01/EF02. REF01 continúa como referencia de 08C y 08B conserva el respaldo competitivo. El replay de producto conserva la receta M03 y la fuente operativa sigue en validación.
