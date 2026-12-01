# Registro de decisiones

| ID | Estado | Decisión | Justificación / evidencia |
|---|---|---|---|
| D001 | ACCEPTED | Priorizar aprendizaje residual espacio-temporal | Dirección del equipo; starter residual climatológico. No implica superioridad demostrada. |
| D002 | ACCEPTED | Neurosimbólica como soporte opcional | Evidencia directa limitada; comparar controles. |
| D003 | ACCEPTED | Datos originales intactos; EDA antes de cambios | Calidad y reproducibilidad; reglas oficiales. |
| D004 | PROPOSED | Clipping RH | CSV previo fuera de rango; verificar targets y evaluación. |
| D005 | PROPOSED | Revisar métrica, horas, loss, ventanas y artefactos | Cinco observaciones del starter, no modificaciones obligatorias. |
| D006 | ACCEPTED | Producto aplazado | Solicitud explícita del equipo. |
| D007 | ACCEPTED | Versionar solo el registro entre los CSV | Excepción anclada y exclusiones para artefactos locales. [Verificación de fase 00](phases/00_repository_audit.md#cierre-controlado). |
| D008 | ACCEPTED | Preservar resultados previos y aislar cada ejecución del starter | Respaldo con SHA-256 y salidas en un directorio nuevo bajo `.local-runs/`. Las rutas fijas del starter pueden sobrescribir resultados. [Procedimiento de fase 00](phases/00_repository_audit.md#cierre-controlado). |
| D009 | ACCEPTED | Usar directorios escribibles por proceso para Jupyter local | La CLI y un notebook sintético funcionaron con configuración redirigida. Interfaz y starter completo pendientes. [Prueba de fase 00](phases/00_repository_audit.md#cierre-controlado). |

Para nuevas decisiones: ID, fecha, estado (PROPOSED/ACCEPTED/REJECTED/SUPERSEDED), alternativas, evidencia (ID de experimento, ruta, commit), limitaciones, responsable y revisión. No reescribir decisiones históricas: registrar sustitución.

### D010 — Cortes temporales de desarrollo y holdout

**2026-12-01 · PROPOSED.** Mantener los cuatro cortes expansivos de VALIDATION, con el último reservado para evaluación final. Alternativa considerada: cambiar bordes por repeticiones WRF. A01 no detectó grupos repetidos que crucen ajuste y validación, por lo que esa observación no justifica moverlos. Los huecos se conservan explícitos. Responsable y revisión: equipo, pendientes. [Conteos y criterio](phases/01_data_audit.md#cortes-reproducibles).

### D011 — Cierre técnico de fase 01 e inicio de fase 02

**2026-12-01 · ACCEPTED.** Autorización del usuario para cerrar estructura y reproducibilidad de A01 e iniciar EDA con el holdout final reservado. Quedan abiertos el cotejo de procedencia y reglas, 5 vs 10 envíos diarios y la verificación del pareado físico y geográfico. Responsable de revisar estos puntos: equipo. [A01](phases/01_data_audit.md#procedencia-discrepancias-y-revisión-pendiente).

### D012 — Datos intactos y alternativas reproducibles

**2026-12-01 · PROPOSED.** D0 como control; D1–D3 como máscaras de targets candidatos, independientes de GFS. Mantener los extremos y los huecos, y probar máscaras temporales con edad contra el relleno del starter. D004 queda pendiente como eventual tratamiento de predicciones en E02. A02 confirma el bloque WRF y el rango RH de desarrollo, pero no determina la causa ni compara aprendizaje. Responsable y aprobación: equipo, pendientes. [Evidencia y riesgos](phases/02_eda_cleaning.md#decisiones-de-limpieza-para-revisión).

### D013 — Aprobación descriptiva de A02 e inicio de fase 03

**2026-12-01 · ACCEPTED.** El usuario aprobó los resultados descriptivos de fase 02 tras cotejar reproducibilidad y autorizó la fase 03. Formaliza el uso de los cortes D010 para el pipeline y adopta D012 como conjunto de alternativas: originales y extremos intactos, D0 control, D1–D3 en supervisión, GFS íntegro y ventanas con disponibilidad y edad. El relleno del starter conserva su papel de control frente al anterior limitado y los lags exactos. La elección predictiva queda pendiente. Responsable de revisar el pipeline: equipo. [Cotejo de A02](phases/02_eda_cleaning.md#cotejo-para-la-aprobación-técnica) · [A03](phases/03_data_pipeline.md).

### D014 — Aprobación técnica de A03 e inicio de fase 04

**2026-12-01 · ACCEPTED.** A03 reproducido. La climatología WRF más anomalía interpolada GFS con peso 1 es el candidato estadístico prioritario. Superó a climatología y a interpolación directa en F1–F3 con D0 y cobertura idéntica. Evidencia predictiva preliminar dentro del desarrollo. La comparación con redes se evalúa en fase 04. El equipo revisará los resultados y conserva la decisión de abrir fase 05. [Cotejo y tabla](phases/03_data_pipeline.md#ejecución-y-resultados).

### D015 — Aprobación de fase 04 y política de épocas de S00

**2026-12-01 · ACCEPTED.** Las recargas repitieron las métricas de F1–F3. El usuario autorizó 04B. Se congela la mediana de las épocas elegidas por E00, 20 de los valores 20, 18 y 21. Se completa el presupuesto de 25 épocas con OneCycleLR de 25 y se guarda la época 20. El ajuste se limita a las 2.599 horas de desarrollo. Se mantienen MSE, D0 y el relleno original. El CSV aplica clipping RH y el tensor crudo se conserva para comparar. [Protocolo S00](phases/04b_reference_submission.md)

### D016 — Apertura de fase 05

**2026-12-01 · ACCEPTED.** El usuario ratificó el alcance técnico de E00 y autorizó exclusivamente la fase 05. Pasaron 16 pruebas y los SHA-256 locales coinciden con el inventario de E00. Los tres informes de recarga de 04B registran paridad. El control común y E04 conservan CNN, MSE, D0, ventana starter, semilla 0 y 25 épocas por fold. El equipo revisará los resultados antes de decidir la siguiente fase. [Protocolo y limitaciones](phases/05_physics_residual.md)

### D017 — Revisión de E04

**2026-12-01 · PROPOSED.** E04 frente a E00 común obtuvo ΔSkill +0.007944, +0.016239, +0.019373 en F1–F3. La mejora es consistente en los folds de desarrollo. El equipo puede revisar E04 como candidato. [Resultados](phases/05_physics_residual.md).

### D018 — Aprobación técnica de fase 05 y apertura de fase 06

**2026-12-01 · ACCEPTED.** El usuario aprobó las comparaciones de fase 05 sujeto al cotejo de artefactos y pruebas. La recarga reprodujo las métricas oficiales y all-hours de los tres folds. Se conserva E00 común como control y E04 con anomalías de peso 1 como candidato principal de desarrollo. La evidencia respalda aprendizaje residual estadístico. La física y la neurosimbólica conservan hipótesis separadas. El usuario autorizó exclusivamente esta fase. La selección usa solo desarrollo y deberá revisarse con el equipo. [Cotejo y protocolo](phases/06_neural_models.md)

### D019 — Candidatura tras optimización neuronal

**2026-12-01 · PROPOSED.** Conservar E04 con anomalías de peso 1, MSE normalizada y selección local histórica. La calibración ganó en F1 y perdió en F2. E05 y E07 también dieron resultados mixtos entre F1 y F2. Las arquitecturas alternativas quedaron en exploración QUICK. E04 superó al control histórico E00 común con ambas semillas de F1. La estabilidad de entrenamiento en F2/F3 queda por medir. Saturación RH y viento fuerte siguen como limitaciones. Responsable de revisión y de una eventual apertura de fase 07: equipo. [Informe y métricas](phases/06_neural_models.md)

### D020 — Aprobación técnica de 06 y apertura de 06B

**2026-12-01 · ACCEPTED.** El usuario aprueba técnicamente la fase 06 sujeto al cotejo. Los 69 hashes de 23 bundles coinciden con los diagnósticos archivados y las trazas reproducen las épocas elegidas con cobertura completa. Las predicciones archivadas de fase 05 y de su recarga en fase 06 coinciden exactamente en F1–F3. Se conserva E04 peso 1 con MSE normalizada, D0, ventana original y selección histórica. E00 común queda como control histórico. Se autoriza la extensión selectiva 06B y el equipo conserva la decisión sobre la fase 07. [Conclusiones de fase 06](phases/06_neural_models.md#aprobación-técnica) · [Extensión 06B](phases/06b_neural_extension.md)

### D021 — Candidatura de 06B para revisión

**2026-12-01 · PROPOSED.** E16 50/50 superó a E04 peso 1 en F1–F3 y obtuvo mayor Skill que la mezcla aprendida en F2/F3. El costo local justifica revisarlo junto a E04 como opción individual. CNN dilatada y U-Net quedaron con resultados mixtos a 25 épocas. Los controles de RH respaldan seguir la probabilidad de saturación durante inferencia y documentan el deterioro de sesgo de los ajustes residuales simples. Candidatura y apertura de fase 07 sujetas a revisión del equipo. [Evidencia de 06B](phases/06b_neural_extension.md)
