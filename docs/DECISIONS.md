# Registro de decisiones

F05.1 adopta almacenamiento explícito en el navegador y mantiene SQLite como fuente de verdad del dominio. [Decisión F05.1](product/frontend/phases/F05_1_offline.md)

F05.2 registra la intención confirmada en IndexedDB antes de escribir. El operador decide cuándo volver a enviar y el cliente usa el recibo idempotente para conciliar. El estado vigente se consulta mediante GET. [Decisión F05.2](product/frontend/phases/F05_2_sync.md)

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

### D022 — Aprobación de 06B y apertura de 07

**2026-12-01 · ACCEPTED.** El usuario aprueba 06B tras cotejar archivos, métricas y cobertura, y autoriza exclusivamente fase 07. E16 50/50 mejora el Skill y disminuye el RMSE de RH/T/U/V respecto a E04 en los tres folds. Se adopta para desarrollo. E04 peso 1 queda como referencia individual eficiente y E00 común como control histórico. La evidencia de mejora corresponde al ensemble de redes residuales. [Cotejo](phases/07_symbolic_support.md)

### D023 — Selección de fase 07 para revisión

**2026-12-01 · PROPOSED.** Conservar E16 50/50 sin correcciones. Calibrado + U-Net gana marginalmente en Skill puntual en F1–F3, con IC que incluye cero en F2/F3 y costo mayor. La detección probabilística mejora Brier frente a prevalencia y queda como diagnóstico. Los ajustes RH agravan el sesgo saturado y el control térmico no transfiere una mejora estable. E11 queda condicionado al diagnóstico meteorológico de los NPZ. PySR y destilación quedan aplazados. Responsable de revisión: equipo. [Resultados](phases/07_symbolic_support.md#lectura-de-resultados-y-decisión)

### D024 — Aprobación técnica de fase 07 y apertura exclusiva de fase 08

**2026-12-01 · ACCEPTED.** El usuario ratifica E16 50/50 sin correcciones como candidato de desarrollo, E04 peso 1 como referencia individual eficiente y E00 común como control histórico. La mejora demostrada corresponde al aprendizaje residual estadístico-neuronal y al ensemble. Calibrado + U-Net muestra una mejora descriptiva pequeña y queda descartado para el candidato por incertidumbre y mayor costo. Las correcciones RH no aportan mejora sólida. La detección probabilística de saturación conserva interés diagnóstico. Ridge térmica no mejora consistentemente E16. E11 queda sin evaluar por falta de metadatos. PySR y destilación simbólica no se ejecutaron. No se ha demostrado una contribución predictiva neurosimbólica. [Evidencia de fase 07](phases/07_symbolic_support.md)

### D025 — Protocolo de evaluación independiente

**2026-12-01 · ACCEPTED.** Congelados E00/E04/E16, semilla 0, D0, MSE, ventana starter, medianas de época 20/16/16 y criterios de promoción. E16 conserva la prioridad anterior al holdout. Si falla el criterio, cualquier decisión posterior requiere revisión y los resultados de este holdout quedan informados para selección. La fase 09 permanece aplazada. [Protocolo](phases/08_final_evaluation.md#protocolo-congelado)

### D026 — Resultado de la evaluación independiente

**2026-12-01 · PROPOSED.** E16 cumple el criterio predictivo congelado. El equipo conserva la revisión. Cualquier selección posterior informada por junio requiere registrar la pérdida de independencia para esa decisión. [Resultados](phases/08_final_evaluation.md#resultados-de-fase-08)

### D027 — Aprobación predictiva y congelación de E16

**2026-12-02 · ACCEPTED.** El usuario aprueba el criterio predictivo de fase 08 y congela E16 50/50 como modelo definitivo, con E04 peso 1 y E00 común como referencias. Esta decisión resuelve D026. Skill fijo E00 0.436204, E04 0.440697 y E16 0.447737. Ganancias de E16 de +0.011533 y +0.007040, respectivamente. El holdout queda cerrado para selección o cambios de hiperparámetros. El holdout de junio evaluó pesos ajustados con 2.599 horas y semilla 0. Los bundles definitivos usan 2.935 horas y carecen de una evaluación independiente propia. El resultado proviene del ensemble residual estadístico-neuronal. E11 condicionado a metadatos, PySR y destilación simbólica quedan como líneas futuras sin evidencia predictiva. El equipo conserva la revisión técnica y administrativa. Fase 09 aplazada. [Resultados y checklist](phases/08_final_evaluation.md)

### D028 — Aprobación técnica de la primera sesión 08B y respaldo E16

**2026-12-02 · ACCEPTED.** Se aprueban los controles de la primera sesión y se autoriza la segunda sesión de 08B. Se conserva E16 50/50 con Skill público comunicado de 0.45773. La media de los cuatro bundles gana en F1–F3 (+0.00408 en promedio), con IC de tres días positivos y magnitud insuficiente para cerrar la brecha. Se mantienen Ridge EOF64 y Kernel Ridge residual como controles globales. La segunda sesión queda en revisión del equipo. [Resultados y protocolo](phases/08b/02_heterogeneous_ensembles.md#segunda-sesión)

### D029 — Evidencia de la segunda sesión 08B

**2026-12-02 · PROPOSED.** Mantener el promedio fijo U/V como candidato complementario de desarrollo (+0.00536 medio, tres IC positivos) y E16 como respaldo congelado. El MLP EOF64 con pérdida de campo gana a su control de coeficientes en F1–F3 e I1. La extensión de 50 épocas pierde Skill exterior en F3. La CNN de viento aporta menos que los controles estadísticos al mezclar con E16. El piloto global-local F3 tiene un IC que cruza cero frente al local y queda por debajo del global con igual subconjunto efectivo. Priorizar especialización de viento y confirmación temporal con los controles existentes. La revisión técnica sigue en 08B. [Resultados y criterios](phases/08b/02_heterogeneous_ensembles.md#segunda-sesión)

### D030 — Aprobación técnica de la segunda sesión y reajuste cronológico

**2026-12-02 · ACCEPTED.** El equipo aprueba técnicamente la segunda sesión, con evidencia cotejada localmente. Conservar E16 50/50 y su envío comunicado de 0.45773. Mantener A, B y C con pesos expandidos y miembros únicos. Las mejoras históricas de +0.00742 completa y +0.00536 U/V apoyan continuar la comparación, por debajo de las metas competitivas. Mantener 25 épocas de búsqueda como presupuesto inicial. La evidencia a 50 épocas y los resultados mixtos de DeepESD y global-local no justifican ampliar esas líneas.

Adoptar selección interna y reajuste cronológico de prefijo completo para candidatos nuevos. Preservar resultados reducidos e históricos. Priorizar W00–W03 y CNN temporal antes de ampliar capacidad o activar el ajuste de 2.935 horas. [Evidencia y configuraciones](phases/08b/03_vector_specialization.md#tercera-sesión--reajuste-cronológico-viento-y-ventanas-causales)

### D031 — Controles globales de prefijo completo

**2026-12-02 · PROPOSED.** Incorporar como control Ridge EOF64 con regularización elegida en el tramo interno. El valor 0.30 ganó en F1–F3 y los intervalos pareados frente al Ridge fijo 0.10 fueron positivos en los tres cortes. Las mezclas A–C conservan la definición anterior. El MLP de campo mejora al pasar del prefijo reducido pareado al completo en los tres cortes. En F1 queda por debajo de E04 reajustado en Skill agregado. Los resultados justifican avanzar con los controles de viento y mantienen abierta la selección competitiva. [Resultados de desarrollo](phases/08b/03_vector_specialization.md#resultados-de-desarrollo-disponibles)

### D032 — Confirmación pendiente de W02

**2026-12-02 · PROPOSED.** Mantener la mezcla de W02 al 50 % en U/V como hipótesis de confirmación. En F1 aporta +0.00376 frente a E16 reajustado con RH/T fijos, por debajo del primer objetivo competitivo. Confirmar en F2/F3 y con semillas adicionales antes de considerar candidatura. E16 sigue como respaldo congelado. [Comparación F1](phases/08b/03_vector_specialization.md#w02-en-f1-con-rht-de-e16)

### D033 — Ajuste definitivo autorizado para B y C

**2026-12-03 · ACCEPTED.** Preparar ambos candidatos con las 2.935 horas y mantener E16 congelado. Usar las medianas históricas de desarrollo 16/17 para dilatada/U-Net, con horizonte OneCycle de 25. Mantener las mezclas fijas y Ridge EOF64 0.10. Quedan fuera del ajuste de la mezcla las etiquetas de test, el leaderboard y los candidatos de investigación neuronal. Exportación privada autorizada. El envío automático queda fuera del alcance. [Producción B/C](phases/08b/03_vector_specialization.md#producción-privada-de-b-y-c)

### D034 — B y C preparados para envío

**2026-12-03 · VERIFIED.** Se generaron los dos CSV en un proceso de inferencia con el notebook autónomo y se verificaron el contrato de plantilla, los hashes y la igualdad de RH/T de C con el E16 congelado. B queda seleccionado en la copia de trabajo. La confirmación autenticada del cupo y los permisos de distribución continúa pendiente. No hubo envíos. [Validación de producción](phases/08b/03_vector_specialization.md#validación-de-producción-local)

### D035 — Aprobación técnica de la tercera sesión 08B

**2026-12-03 · ACCEPTED.** El reajuste de prefijo completo mejora el MLP EOF64 de campo frente a su control reducido pareado en los tres cortes. Su superioridad sobre E16 histórico sigue sin demostrarse. Ridge seleccionó 0.30 × n en los tres tramos internos y mejoró frente a 0.10 × n con IC95 % pareado positivo en cada fold. Se aprueba confirmar W02 en F2/F3 y completar los controles W01/W03, TC y ConvLSTM. La evidencia de W02 al abrir la sesión se limita a F1 y queda por debajo del umbral competitivo. Se conservan E16 y los CSV B/C independientes. [Evidencia y prioridades](phases/08b/04_temporal_models.md#cuarta-sesión--confirmación-vectorial-y-optimización-competitiva)

### D036 — Orden preliminar de candidatos en la cuarta sesión

**2026-12-03 · PROPOSED.** Mantener B como primer CSV preparado y C como segundo. B-Ridge30 gana +0.000062 sobre B y C-Ridge30 gana +0.000043 sobre C en F1, con IC95 % que cruzan cero. TC06 al 50 % es el mejor complemento de C en F1 y queda por debajo de B. W02 al 50 % aporta +0.003763 y +0.007181 sobre E16 reajustado en F1 y F2. Mantener las extensiones sujetas a completar la comparación exterior y el contraste con el mejor ensemble congelado. [Métricas y costos](phases/08b/04_temporal_models.md#cuarta-sesión--confirmación-vectorial-y-optimización-competitiva)

### D037 — Aprobación de cuarta sesión y protocolo competitivo de quinta sesión

**2026-12-03 · ACCEPTED.** B y C validados localmente y notebook probado en inferencia limpia. Kaggle integral pendiente de acreditar. B es la referencia local provisional (0.530765 en F1, +0.009408 sobre E16 comparable), C obtuvo 0.527205 y E16 sigue congelado como respaldo. Ridge30 añade solo +0.000062 sobre B con IC que incluye cero. Conservar las tres candidaturas separadas y acreditar los resultados del leaderboard por candidato y hash cuando se comuniquen. [Revisión y envío](phases/08b/05_ensemble_optimization.md#revisión-aprobada-y-envío-manual)

### D038 — Priorizar mezclas fijas con B y transferencia de pesos

**2026-12-03 · IN_REVIEW.** W01 gana contra el control E04 con RH/T fijos en F1–F3. W02 complementa E16 en los tres folds y su ventaja directa contra W01 sigue sin confirmar. D01–D03 quedan pendientes de confirmación sobre B en F2/F3. Los incrementos observados quedan por debajo de +0.015. Los análogos se mantienen como control. Evaluar pesos por variable con ajuste anterior al fold de destino. Gating condicionado al beneficio de los pesos constantes. Junio reservado, test y leaderboard quedan fuera de selección. [Evidencia de quinta sesión](phases/08b/05_ensemble_optimization.md#quinta-sesión--selección-competitiva-y-ensembles)

### D039 — Aprobación técnica de la quinta sesión y apertura de la sexta

**2026-12-03 · ACCEPTED.** Se aprueba la evidencia de la quinta sesión. E16 reajustado promedia 0.467054 y E16 con W02 al 50 % en U/V, 0.472805. El incremento medio de +0.005751 tiene IC95 % positivos en los tres folds. W01 mejora E04 con RH/T fijos en los tres cortes. W02 carece de superioridad concluyente frente a W01 y W03 presenta evidencia desfavorable en F1/F2. D03 obtuvo 0.532452 en F1 (+0.001687 sobre B). Al aprobarse la quinta sesión faltaban F2/F3 para D01–D03 y la transferencia de los pesos ajustados en F1. Los análogos carecen de superioridad y complementariedad suficientes. Ventanas extendidas y ConvLSTM carecen de ventajas consistentes. La ganancia queda lejos de la meta competitiva. Se prioriza cerrar el núcleo comparable, medir transferencia y abrir boosting. La fase 08B sigue abierta. [Informe](phases/08b/06_adaptive_weights.md#sexta-sesión)


### D040 — Matriz comparable y prioridad de candidatos de sexta sesión

**2026-12-03 · IN_REVIEW.** D03 lidera las mezclas fijas con Skill medio 0.479953, +0.002228 sobre B. Su IC95 % de tres días en F3 cruza marginalmente cero. Ridge30 reduce Skill en B en F2/F3. La mezcla convexa con W01/W02 en U/V gana +0.004799 y +0.005053 en F2/F3 frente a B, con IC95 % positivos también frente a D03 y a la mezcla de seis miembros. Se conserva esta complementariedad para desarrollo. Las bandas UTC aportan menos de +0.001 adicional en F2/F3 y quedan como evidencia exploratoria. Ninguna de estas ganancias alcanza +0.015 sobre B. B sigue como primer CSV preparado, C como segundo y E16 como respaldo. La climatología reciente justifica estudiar un reajuste residual. El piloto boosting y las correcciones lineales de relieve carecen de ventaja estable frente a sus controles. La fase 08B queda abierta para revisión. [Informe](phases/08b/06_adaptive_weights.md#sexta-sesión)

### D041 — Producción privada de UV8, UV8 UTC y D03

**2026-12-03 · ACCEPTED.** El equipo autoriza generar los tres candidatos, con prioridad UV8. Se prueban semillas 1 y 2 de W01/W02 en F3, con 14 épocas fijadas en la selección interna histórica, las demás predicciones constantes y pesos ajustados solo en F1/F2. La comprobación exige conservar la mejora sobre B con IC95 % pareado de tres días positivo. Producción reutiliza los seis miembros exactos de B y ajusta ambos especialistas a 17 épocas sobre 2.935 horas. Los pesos definitivos se congelan con F1–F3. El resultado público de tokenPanik queda registrado a nivel equipo. La fase permanece abierta y el envío queda bajo control del equipo. [Informe](phases/08b/06_adaptive_weights.md#producción-de-submissions-de-sexta-sesión)

### D042 — Validación local de los nuevos CSV

**2026-12-03 · IN_REVIEW.** UV8, UV8 UTC y D03 generados con bundles definitivos y recarga independiente idéntica. Se conserva la prioridad UV8. La evidencia multisemilla se restringe a F3 y el test carece de etiquetas disponibles. Los envíos históricos conservan su contenido. 08B sigue abierta. [Evidencia](phases/08b/06_adaptive_weights.md#producción-de-submissions-de-sexta-sesión)

### D043 — Referencia pública y adaptación estacional

**2026-12-03 · IN_REVIEW.** UV8-UTC pasa a ser referencia competitiva y respaldo (0.47867 público). D03 y UV8 quedan registrados con los archivos indicados por el equipo. El 0.47272 conserva identidad pendiente. El cambio de climatología amplía la ventaja del baseline en F2/F3 y aporta mejoras más pequeñas al Kernel y a su reemplazo en UV8-UTC. Se conserva UV8-UTC para el próximo envío hasta contar con una mejora de desarrollo de mayor magnitud. [Séptima sesión](phases/08b/07_seasonal_adaptation.md#séptima-sesión--adaptación-estacional)

### D044 — Confirmación de S02 en desarrollo

**2026-12-03 · IN_REVIEW.** S02 gana +0.01582 sobre E04 reajustado en F3 con IC95 % de tres días positivo. Las mezclas fijas con UV8-UTC mejoran al sustituir E04 y añadir 25 % de S02, con +0.00323 y +0.00446. Confirmar S02 en F2/F1, evaluar sus contrastes de pérdida y revisar sensibilidad a semillas antes de congelar otro candidato. Mantener UV8-UTC como referencia competitiva. [Séptima sesión](phases/08b/07_seasonal_adaptation.md#séptima-sesión--adaptación-estacional)

### D045 — Transferencia de la adaptación estacional

**2026-12-03 · IN_REVIEW.** S01 y S02 mejoran E04 en F3, con evidencia mixta en F1/F2. Las dos adiciones al 25 % mejoran UV8-UTC en F3 y degradan F2 con IC de tres días negativos. La ponderación half15 no aporta mejora exterior demostrada en F3. Se mantiene UV8-UTC como recomendación de envío. Los resultados no justifican abrir especializaciones, nuevas semillas de finalistas ni optimización ampliada en esta sesión. La fase sigue abierta. [Evidencia](phases/08b/07_seasonal_adaptation.md#séptima-sesión--adaptación-estacional)

### D046 — Aprobación técnica de la séptima sesión 08B

**2026-12-04 · ACCEPTED.** UV8-UTC conserva el mejor resultado público confirmado, 0.47867. Days30 y half15 mejoran sustancialmente el baseline, especialmente en F3. RH/T explican aproximadamente 69 % y 65 % de la ganancia de days30 en F2 y F3. S02 obtiene 0.518569, 0.412142 y 0.455502 en F1–F3. Supera E04 en F1 y F3 (+0.015817 en F3). F2 es inconcluyente. S01 mejora F3 y empeora significativamente F2. Las mezclas neuronales adaptativas con UV8-UTC invierten el signo entre F2 y F3. La pérdida ponderada half15 carece de ventaja demostrada y S03 empeora significativamente frente a S02 en F3. El reemplazo Kernel por SK02 mejora marginalmente UV8-UTC en F2 y F3 con IC95 % positivos. La climatología causal estadística mejora F3 y empeora F1. La ventaja de S02 cae con la antigüedad del corte en F3. La atribución física permanece abierta. Las comparaciones corresponden a desarrollo. [Evidencia de séptima sesión](phases/08b/07_seasonal_adaptation.md#séptima-sesión--adaptación-estacional)

### D047 — Reemplazo estadístico y alcance del diagnóstico temporal

**2026-12-04 · IN_REVIEW.** Se prepara UV8-UTC-SK02 como próximo candidato manual. La mejora local pareada sobre UV8-UTC alcanza +0.000535 y +0.001371 en F2/F3. UV8-UTC conserva el mejor resultado público de 0.47867. S02 pierde ventaja sucesivamente en F3 y presenta un patrón distinto en F1/F2, por lo que se mantienen pesos de producción fijos. Las anomalías lentas y rápidas mejoran sobre una calibración estática en F2/F3 con la media de 3 días y ambos diseños de climatología. La inferencia multiescala requiere verificar las reglas y la disponibilidad de GFS histórico. [Octava sesión](phases/08b/08_multiscale_thermodynamics.md#octava-sesión--horizonte-especialización-rht-y-anomalías-gfs)

### D048 — Alcance de los resultados neuronales de la octava sesión

**2026-12-04 · IN_REVIEW.** Con U/V fijos, half15 mejora TH01 en F3 por +0.004827 y queda inconcluyente en F1. Ambos injertos RH/T empeoran al ensemble con viento idéntico. M02 pierde 0.009096 en F2 frente a E04 y S06 pierde 0.033815 en F1 frente a su control de igual subconjunto. A02 mantiene su mejora estadística pareada de F2/F3. No se promueve un candidato neuronal en esta sesión. El próximo candidato manual sigue siendo SK02 y 08B queda abierta. [Informe](phases/08b/08_multiscale_thermodynamics.md#octava-sesión--horizonte-especialización-rht-y-anomalías-gfs)

### D049 — Diagnóstico predictivo de la novena sesión

**2026-12-04 · IN_REVIEW.** El oracle por variable y UTC con S/SK gana +0.009782/+0.014753 en F2/F3 frente a UV8-UTC. La transferencia desde cortes anteriores obtiene −0.000081/+0.003454, con IC95 % positivo solo en F3. TH02 al 25 % conserva una contribución pequeña en F1 y F3, y queda bajo el umbral predefinido para abrir F2. Los errores comunes de U/V y la señal térmica por anomalía GFS justifican revisar calibración antes de ampliar arquitectura. UV8-UTC conserva 0.47867 público. SK02 sigue pendiente de envío manual. El GFS multidiario permanece condicionado a cotejo operativo y normativo. 08B sigue abierta. [Sesión 09](phases/08b/09_predictive_ceiling.md)

### D050 — A02 residual en F2 y continuidad de 08B

**2026-12-04 · IN_REVIEW.** Sustituir el baseline de E04 por A02 half15 da 0.404786 frente a 0.412142 de S02, Δ −0.007357 con IC95 % negativo. T mejora y U/V empeoran. Se aplaza la réplica de esta implementación en F1/F3. Se conserva la ventaja estadística A02 de sesión 08 y se mantiene la verificación pendiente del GFS histórico en producción. Se prioriza que el equipo revise una calibración térmica con ajuste cronológico antes de ampliar arquitectura. 08B sigue abierta. [Piloto y decisión](phases/08b/09_predictive_ceiling.md#piloto-residual-a02)

### D051 — Aprobación técnica de la novena sesión 08B

**2026-12-04 · ACCEPTED.** UV8-UTC conserva 0.47867 público. SK02 sigue pendiente de envío manual. Oracle retrospectivo máximo F3 0.492416. El oracle ampliado por variable y UTC gana +0.014753 en F3. La transferencia recupera cerca de 23 % y no mejora F2. Los errores U/V tienen correlación alta y MSE común de 90–93 % del individual. RH/T muestran mayor coherencia regional, mientras U/V conservan más error a escalas pequeñas. U tiene 77 celdas difíciles persistentes y su mapa de sesgo carece de estabilidad. 00 UTC tiene el menor RMSE de los cuatro canales en F1–F3. TH02 al 25 % queda por debajo del criterio de continuación. El A02 neuronal pierde −0.007357 en F2 frente a S02 pese a mejorar T. Sigue pendiente acreditar el GFS multidiario. [Evidencia aprobada](phases/08b/09_predictive_ceiling.md)

### D052 — Transferencia del error común y puerta espacial

**2026-12-04 · IN_REVIEW.** La calibración GFS no transfiere en T. La corrección espacial a 12/24 km mejora F2 y pierde en F3 con IC95 % que cruzan cero. Se aplazan MS01/MS02 y la arquitectura regional-local. GFS también presenta mínimos a 00 UTC. Solicitar metadatos WRF a la organización. 08B sigue abierta. [Informe](phases/08b/10_common_error_multiscale.md)

### D053 — Aprobación técnica de la décima sesión 08B

**2026-12-04 · ACCEPTED.** El equipo aprueba la evidencia descriptiva y experimental. UV8-UTC conserva 0.47867 confirmado y SK02 conserva el estado generado, validado y pendiente de envío manual del registro. C01–C03 carecen de mejora transferible. El error común U/V representa ≈90–93 % del MSE individual medio. Ni Ridge con rasgos físicos ni la reconstrucción regional-local de 12/24 km estabilizan la mejora entre F2 y F3. El R² local queda cerca de cero y la señal regional RH de F3 permanece exploratoria. A 00 UTC GFS interpolado y anomalías superan a la referencia en U/V en los tres folds. El salto WRF 23→00 supera al GFS y su causa queda abierta. MS01/MS02 siguen aplazados. [Evidencia aprobada](phases/08b/10_common_error_multiscale.md)

### D054 — Régimen 00 UTC y continuidad selectiva

**2026-12-04 · IN_REVIEW.** Z02 sobre UV8-UTC gana +0.000794/+0.001799 en F2/F3 con IC95 % de tres días positivos. Se prefiere como única configuración candidata a Z04 por su beneficio similar y su regla fija. El corrector RH de 24 km tiene IC de F3 que cruzan cero y queda aplazado. Los folds ya sirvieron para descubrir la señal y falta resolver metadatos de origen y disponibilidad temporal. Se propone consolidar la solución actual, conservar la propuesta atmósfera–terreno y reservar recursos para la otra mitad del reto tras la decisión del equipo. Se mantienen UV8-UTC y SK02 congelados. Sin generación, envío, matriz neuronal ni inicio de producto. 08B sigue abierta. [Sesión 11](phases/08b/11_hourly_regimes.md)


### D055 — Aprobación técnica de la sesión 11

**2026-12-04 · ACCEPTED.** Z02 supera Z00 en F1–F3 por +0.000974/+0.000794/+0.001799. Z04 aporta un incremento marginal. RH regional queda por debajo del criterio por incertidumbre de F3. La causa del salto WRF sigue abierta. El 0.47994 continúa sin identidad remota conciliada. SK02 conserva su estado independiente. [Sesión 11](phases/08b/11_hourly_regimes.md)

### D056 — Ridge a 00 UTC y piloto causal RFPL-Net

**2026-12-04 · IN_REVIEW.** Se reabre el contraste arquitectónico en desarrollo a partir de la auditoría de referencia. Z06 es el siguiente candidato de desarrollo según F1–F3. La rama lineal ayuda a la U-Net pareada, y FiLM pierde en los tres folds. El piloto de dos épocas queda por debajo del criterio de promoción. Se aplazan más semillas y salidas multihorizonte. La producción y el envío están sujetos a autorización específica. El holdout conserva su reserva. Pendientes reglas autenticadas y metadatos de emisión y validez. 08B continúa abierta. [Sesión 12](phases/08b/12_regional_film_pixel_linear.md)

### D057 — Evaluación de ancho completo y combinación horaria

**2026-12-05 · IN_REVIEW.** SK02 + Z06 mejora a Z06 en F1–F3. Se conserva la producción separada y se bloquea Z06 hasta autorización y cotejo autenticado. El runner fija selección interna y reajuste cronológico de 25–30 épocas. Se eligió ejecutar en CPU FP32 y comenzar con R10/R11 en F2. [Sesión 13](phases/08b/13_regional_cross_attention.md)

### D058 — Apertura de 08C y respaldo competitivo 08B

**2026-12-05 · IN_REVIEW.** La dirección solicitada separa producción 08B e investigación 08C. RAL-Net recupera el aprendizaje residual de 05 y la U-Net con GFS nativo de 06. C02/C03 comienzan con T00, L01, supervisión central y formulación B inicializada para reproducir la anomalía interpolada. La sonda CPU permite dimensionar el ajuste, con CUDA y métricas exteriores pendientes. Priorizar F2/F3 antes de revisar C04, ablaciones y nuevas semillas. Se conserva UV8-UTC como respaldo y la autorización de Z06 como puerta independiente. [Sesión 01](phases/08c/01_architecture_redesign.md)

**Continuación.** El equipo indica entrenamiento en CPU. Se inicia la cola de C02 y C03 en F2 y F3 con FP32, cuatro hilos y el presupuesto completo. [Ejecución](phases/08c/01_architecture_redesign.md#entrenamientos-completos-en-cpu)

**Contraste posterior · IN_REVIEW.** Las mezclas del 25 % ganan frente a SK02 + Z06 en F2 y quedan inconcluyentes en F3. Los máximos de Skill interno caen en épocas 13–15. Se propone revisar un control de selección de época antes de ampliar la matriz. Se conserva el respaldo competitivo. [Evidencia](phases/08c/01_architecture_redesign.md#contraste-con-las-correcciones-de-08b)

### D059 — Prioridad de referencia integrada en 08C

**2026-12-05 · IN_REVIEW.** La reproducción prioriza REF01 causal a ancho 64 y 50 épocas nominales. C03-S mantiene el OneCycle de 30 y amplía elegibilidad a épocas 1–30. M03 gana en ambos folds exploratorios al mezclar desde SK02 y aplicar Z06 al final. UV8-UTC sigue de respaldo público y SK02 + Z06 de candidato validado en desarrollo. REF02 queda bloqueado por procedencia y disponibilidad temporal pendientes. HYB01 y las contribuciones propias dependen de establecer primero la referencia. Se mantienen reservados test y el holdout. [Sesión 02](phases/08c/02_reference_reproduction.md)

**Evidencia.** C03-S mejora +0.009481 frente a C03 en F3 y queda inconcluyente en F2. Las mezclas con C03-S mejoran frente a M00 y M03 conserva el mayor Skill observado en F2 y F3. REF01 valida la ruta de entrenamiento en CPU a batch 32. Falta medir CUDA y ejecutar el contraste integrado. [Resultados y recursos](phases/08c/02_reference_reproduction.md)

### D060 — Apertura de RAL-Lite dentro de 08C

**2026-12-05 · IN_REVIEW.** Se abre la línea compacta con E04 de control y C03-S como corrección de entrenamiento documentada. Priorizar EF01 y EF02 tras revisión. REF01 conserva su papel de referencia de alta fidelidad y posible profesor. La decisión sobre arquitectura usará evidencia pareada de precisión y costo. [Hipótesis y protocolo](phases/08c/03_ral_lite.md)

### D061 — Consolidación y operadores eficientes

**2026-12-05 · IN_REVIEW.** SK02 lidera entre los resultados públicos confirmados del equipo (0.47994). UV8-UTC queda de respaldo (0.47867). El cotejo criptográfico remoto y la procedencia temporal para Z06 siguen pendientes. M03 conserva C03 y pesos 75/12,5/12,5. La exposición alineada no supera de forma consistente los controles y ningún brazo de rango supervisado mejora la mezcla competitiva. El diagnóstico privilegiado delimita una diferencia de representación gruesa bajo el operador ensayado. Se conserva RAL-Lite para contraste exterior con EF01/EF02 y REF01 como referencia independiente. [Sesión 04](phases/08c/04_operators_and_consolidation.md)

### D062 — Reconstrucción regional-local

**2026-12-05 · IN_REVIEW.** Se repitieron M01–M03 con clipping y se preservó la ventaja puntual de M03 en F2/F3. El estado público sigue respaldado por SK02 y UV8-UTC. El cotejo normativo y operativo de SK02 + Z06 sigue abierto. EF01/EF02 comparten pérdida, presupuesto y política de selección con E04. RG00 usa únicamente GFS contemporáneo como entrada y WRF agregado como supervisión en el prefijo. Condicionar ampliación regional a la evidencia del piloto. [Sesión 05](phases/08c/05_regional_local_reconstruction.md)

### D063 — Predictibilidad regional y selección competitiva

**2026-12-06 · IN_REVIEW.** M03 supera M00 en F2/F3 con dos semillas y en F1 frente al control histórico B + Z06. MS2 no mejora el agregado frente a MS0. M03 se conserva por precisión y M02 por latencia total. Las eliminaciones seleccionadas en F2 no alcanzan confirmación en F3. EF01/EF02 quedan descartados para promoción. RG00-C se conserva como referencia de V regional. Ridge mejora viento intenso, con transferencia parcial y sin puerta para ampliar a RG01–RG03. SK02 + Z06 sigue condicionado al cotejo autenticado y operativo y a revisión del equipo. SK02 0.47994 público, UV8-UTC 0.47867 de respaldo. [Sesión 06](phases/08c/06_regional_predictability_and_selection.md)

### D064 — Referencias públicas y optimización de costo en 08C

**2026-12-06 · IN_REVIEW.** Congelar M00, M02 y M03 con pesos históricos y Z06 al final. M03 se conserva como referencia competitiva y M02 como eficiente. La evidencia pública acredita nombres y puntuaciones y la auditoría acredita hashes locales. D057 y D063 mantienen el cotejo autenticado y la revisión del equipo. Priorizar sustituciones de igual costo, empezando por C03 con L03 y EMA. [Sesión 08](phases/08c/08_low_cost_predictive_optimization.md)

### D065 — Sprint competitivo y cabeza local anclada

**2026-12-06 · IN_REVIEW.** Pesos fijos y MS2 quedan bajo la puerta competitiva. M03 para entrega, M02 por costo. H01 conserva un ancla de interpolación y aprende una corrección desde cero. REF01 es el contraste de capacidad. [Sprint](phases/08c/09_final_competitive_sprint.md)

### D066 — REF01 F3 en GPU y continuidad local

**2026-12-06 · IN_REVIEW.** REF01 gana individualmente y en las sustituciones F3. Δ M03 +0.001430, por debajo de la puerta predeclarada para abrir F2. Se conserva como exploratorio. L03 queda fuera de promoción en F2/F3. M03 sigue como respaldo. [Evidencia](phases/08c/09_final_competitive_sprint.md#ref01-f3--kaggle)

### D067 — REF01 no confirma transferencia en F2

**2026-12-06 · IN_REVIEW.** La confirmación exploratoria invierte el signo de F3 tanto en M02 como en M03. Δ agregado M03 +0.000005, IC95 % de tres días [−0.000845, +0.000889]. Conservar pesos REF01 y M03 para entrega. EMA F2 quedó bajo el criterio para F3. [Resultados](phases/08c/09_final_competitive_sprint.md#ref01--confirmación-exploratoria-f2)


### D068 — M03 para la entrega provisional

**2026-12-06 · IN_REVIEW.** M03 primero y M02 segundo si Kaggle confirma dos selecciones y respalda su identidad. Se archivan traslación rígida y búsquedas restantes para esta competencia. El producto privado carga M03. El nombre oficial del notebook apunta al entrenamiento M03 y se preservan el exportador por bundles y el entrenamiento histórico E16. La entrega requiere revisión del equipo y resolución de los bloqueos. [Consolidación](phases/08c/10_delivery_consolidation.md)

### D069 — Diagnóstico vectorial y reserva de entrega

**2026-12-06 · IN_REVIEW.** La traslación retrospectiva rígida recupera 0.13/0.31 % del MSE vectorial interior de M03 en F2/F3. M03 conserva menor RMSE de rapidez y MAE de dirección que sus miembros en ambos folds. Se difieren los nuevos entrenamientos, incluido el contraste aislado de ancho de C03. Las hipótesis quedan registradas y el plan reserva las últimas 12 h para verificación y entrega. [Resultados y plan](phases/08c/10_delivery_consolidation.md#diagnósticos-y-plan-de-entrega) · [Hipótesis](research/HYPOTHESES.md#08c--hipótesis-independientes-para-después-de-la-entrega)

### D070 — Consolidación técnica de entrega

**2026-12-07 · IN_REVIEW.** Centralizar la política de mezcla y compartir el replay de bundles entre CLI, notebook y producto. Conservar M03 y M02 tras reproducir sus CSV congelados. Mantener el índice histórico y los artefactos privados respaldados. La revisión de entrega y las puertas operativas siguen abiertas. [Informe](DELIVERY.md)

### F04 — Evaluación histórica y elección explícita

F04 usa P03 en `cec8717` con ventanas UTC, etiquetas America/Lima y elección humana previa al guardado. El borrador y la identidad de un guardado incierto se conservan en memoria. Las preferencias y los límites expresan entradas de la persona. Se mantienen separados el soporte geométrico, la disponibilidad por instante y la comparación multicriterio. [Informe](product/frontend/phases/F04_planning_workspace.md)

I03 reutiliz? el NPZ autorizado de M03@1 con huella id?ntica antes y despu?s de las pruebas. El cambio de transporte no altera el c?lculo ni los artefactos cient?ficos. [Informe I03](product/phases/I03_planning_integration.md)


F05.3 adopta Web Geolocation en primer plano, confirmación local e IndexedDB v3. El 2D sin teselas protege coordenadas y opera sin meteorología. Una entidad propia y recepción idempotente requieren revisión del contrato remoto. [Decisión y evidencia](product/frontend/phases/F05_3_gps.md)

F05.5 consolida localmente la infraestructura de idiomas de Pastoreo Andino. La evidencia usa el replay materializado M03@1. La traducción validada de Cusco-Collao y la ejecución de F06 quedan pendientes. [Cierre de fase](product/frontend/phases/F05_5_internationalization.md)
