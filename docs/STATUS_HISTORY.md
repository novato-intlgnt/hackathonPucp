# Estado operativo

**Línea paralela de producto:** [Pastoreo Andino · replay privado](product/STATUS.md). La liberación operativa requiere cotejar GFS y revisar permisos.

**08C en revisión de entrega · M03 0.49238 público · Pastoreo Andino pasa replay privado.**

Se archivó warping con F2/F3 y no se abrió otro entrenamiento. M03 se reconstruyó desde pesos con el SHA-256 congelado. Pasaron 24 pruebas, paridad del CSV y lectura de caché/mapa. Pendientes entrenamiento completo, compatibilidad GFS vivo, redistribución, GitHub público, Kaggle autenticado, video y formulario. HEAD de referencia 697dcf8. [Informe y checklist](phases/08c/10_delivery_consolidation.md)

Actualización estratégica. M03 sigue como candidato provisional. El diagnóstico ampliado usa predicciones archivadas de M03, SK02, C02 y C03, reproduce el contraste de desplazamiento y añade rapidez, dirección y viento intenso al registro. Se verificaron las bases locales y quedaron registradas cinco hipótesis independientes. La próxima revisión del equipo prioriza procedencia GFS operativa, guía autenticada y permisos de los auxiliares para el producto. Sin entrenamiento ni commit nuevos. [Resultados y plan](phases/08c/10_delivery_consolidation.md#diagnósticos-y-plan-de-entrega)

C03-MLP completó F2 y F3 en Kaggle. Los pareados confirman ganancia puntual al sustituir C03 en M03 en ambos folds, con Δ agregado +0.001131 e IC95 % de tres días [+0.000346, +0.001773]. La ganancia queda bajo la puerta vigente. M02 con MLP gana +0.002337 frente a M02 y conserva carácter exploratorio. M03 se conserva para entrega. [Notebook y resultados](phases/08c/09_final_competitive_sprint.md#notebook-de-desarrollo-c03-mlp)

M02 con C03-MLP gana +0.001421 agregado frente a M03 en el contraste directo (IC95 % de tres días [+0.000057, +0.002385]). Resultado exploratorio. El control C03 en T4/BF16 está pendiente y el notebook existente admite esa ejecución. [Evidencia](phases/08c/09_final_competitive_sprint.md#notebook-de-desarrollo-c03-mlp)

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
| 06b_neural_extension | TECHNICAL_COMPLETE |
| 07_symbolic_support | TECHNICAL_COMPLETE |
| 08_final_evaluation | IN_REVIEW |
| 08b_competitive_optimization | IN_REVIEW |
| 08c_regional_redesign | IN_REVIEW |
| 09_product | PRIVATE_REPLAY_IN_REVIEW |

## Fase activa 08C

M03 y M02 superaron auditoría local de hashes y CSV. L03 y EMA quedaron interrumpidos sin checkpoint. MS2 reproduce el promedio de semillas archivado. El mejor peso fijo gana +0.000913 en F2/F3 y queda bajo la puerta. Diagnóstico espectral y 24 pruebas completos. H01 F3 completado, sustitución M03 −0.000110 y sin confirmación en F2. REF01 F2/F3 completó en Kaggle y se reprodujo en CPU. Sustitución M03 −0.000652/+0.001430, agregado +0.000005. L03 y EMA quedan fuera de promoción. El notebook M03 reprodujo el SHA-256 congelado desde bundles en un proceso limpio; la reconstrucción desde datos oficiales se detuvo por indicación del equipo. Cierre documentado 8 de diciembre a las 23:59 Lima. Cotejo autenticado, notebook final y distribución pendientes. HEAD 697dcf8. [Sprint y costos](phases/08c/09_final_competitive_sprint.md)

M03 (B) 0.49238 es el mejor resultado público confirmado del equipo. M02 (C) 0.49212 es la referencia eficiente y M00 (A) obtiene 0.48539. Los tres CSV definitivos, 32 hashes del manifiesto y recetas se cotejaron. ID y huella remotos y revisión autenticada siguen pendientes. C03 L01/L03 en F2/F3 y EMA en F2 se iniciaron por separado. El operador adaptativo de V mejora el RMSE regional, pero pierde Skill fino al transferirse a M03. C03-S mejora el agregado individual y pierde en las dos sustituciones. Pasaron 24 pruebas y la paridad del perfil de producción RAL. HEAD `697dcf8`, sin commit de sesión. [Sesión 08](phases/08c/08_low_cost_predictive_optimization.md) · [Cierre de producción](phases/08c/07_competitive_production.md#cierre-verificado-de-producción)

Sesión 06. RG00, C03/F1, EF01/EF02 y las mezclas de sesión 05 cotejados. RG00-C apoya V regional y Ridge mejora viento intenso con transferencia multicanal insuficiente. M03 conserva ventaja en desarrollo con dos semillas. MS2 no justifica duplicar inferencia RAL y las eliminaciones elegidas en F2 quedan inconcluyentes en F3. Conservar M03 y M02, con SK02 + Z06 pendiente del cotejo autenticado, procedencia operativa y autorización. Siguiente tarea del equipo: revisar resultados y cerrar esas puertas de producción. RG01–RG03 condicionados. Pasaron 24 pruebas y las comprobaciones de paridad de predicciones archivadas. Cambios en el informe e índice 08C, STATUS, ROADMAP, DECISIONS, HYPOTHESES, registro, evaluador, perfil y grafo. HEAD `697dcf8`. Sin commit nuevo. [Sesión 06](phases/08c/06_regional_predictability_and_selection.md)

Sesión 05. Mezclas F1–F3, EF01/EF02 y RG00 completados. M03 confirmó ventaja en F2/F3 con semilla 1. Perfil conjunto batch 1 completado con 96 mediciones por fold y régimen. M02 reduce 13,7–17,8 % la mediana total frente a M03 fuera de 00 UTC. Pasaron 24 pruebas. Pendientes cotejo autenticado y operativo de producción y revisión del equipo. [Evidencia y alcance](phases/08c/05_regional_local_reconstruction.md)

Sesión 04. Exposición y rango supervisado ejecutados en F2/F3 sin evidencia para promoverlos al ensemble. El diagnóstico privilegiado redujo error regional y local. M03/F1 usa B histórico como control y requiere terminar C02/C03. EF01/EF02 tienen sondas CPU en F2 y requieren selección y reajuste completos para medir Skill y construir la frontera de Pareto. REF01 puede avanzar por separado si hay GPU. [Informe, pruebas y artefactos](phases/08c/04_operators_and_consolidation.md)

M03 con Z06 al final obtiene +0.005260 en F2 y +0.007194 en F3 frente a SK02 + Z06. C03-S completó los reajustes desde cero hasta las épocas 13/15 con OneCycle nominal de 30. Frente a C03 ganó +0.001781 en F2 (inconcluyente) y +0.009481 en F3. REF01 completó la sonda CPU a ancho 64 y batch 32, con 4.552.116 parámetros. Prioridad siguiente: medir CUDA y ejecutar 50 épocas en GPU autorizada. REF02 espera reglas autenticadas y metadatos de emisión y disponibilidad. Pasaron 24 pruebas y una integración sintética. HEAD `697dcf8`, sin commit nuevo. [Sesión 02, archivos y evidencia](phases/08c/02_reference_reproduction.md)

## Línea competitiva 08B

**SK02 0.47994** conserva su resultado público histórico confirmado por captura de Kaggle. El archivo visible es `submission_phase08b_UV8_UTC_SK02.csv`. Su ID y SHA-256 remoto siguen pendientes de cotejo autenticado. UV8-UTC **0.47867** sigue como respaldo. La generación de SK02 + Z06 espera cotejo de reglas y procedencia temporal de 00 UTC. [Registro](../experiments/submissions.json) · [Revisión de producción](phases/08c/04_operators_and_consolidation.md)

Sesión 13 · SK02 + Z06 gana frente a Z06 en F1–F3. El comando de exportación de Z06 queda pendiente de autorización y cotejo autenticado. R10 y R11 completaron 27 épocas de reajuste en CPU para F2. Skill exterior 0.409534 y 0.408136, ambos por debajo de UV8-UTC. Pasaron 21 pruebas. Sin commit nuevo. [Sesión 13](phases/08b/13_regional_cross_attention.md)

En la sexta sesión, tokenPanik comunicó Skill público 0.47272 y puesto 58 (+0.01499 desde E16). La identidad de ese envío sigue pendiente de nombre, ID y hash. Se congelaron pesos UV8 y UV8 UTC de F1–F3 y la fórmula D03. Los tres CSV están listos y verificados mediante recarga independiente. La confirmación se limita a W01/W02 en F3. Pendientes el cotejo autenticado del cupo y la revisión del equipo. [Producción de sexta sesión](phases/08b/06_adaptive_weights.md#producción-de-submissions-de-sexta-sesión)

B y C autorizados para producción privada. Ajuste de 2.935 horas completado y CSV validados con 646.800 filas cada uno. Reajuste F1 separado: E16 0.521357, B 0.530765, C 0.527205. Sigue pendiente el cotejo autenticado de reglas, cupo y distribución de derivados. [CSV, bundles y cotejo](phases/08b/03_vector_specialization.md#validación-de-producción-local)

Primera sesión aprobada técnicamente. E16 conserva el Skill público comunicado de 0.45773 y su respaldo local pasó el cotejo de 43 entradas SHA-256. En la segunda sesión, el promedio fijo especializado en U/V mejoró +0.00536 en promedio con IC de tres días positivos en F1–F3. El promedio completo mejoró +0.00742, con IC que cruza cero en F2. El MLP EOF64 con pérdida de campo ganó a su control de coeficientes en los cuatro cortes y su extensión a 50 épocas perdió Skill en F3. El piloto global-local F3 carece de ventaja concluyente sobre el control local y queda por debajo del global pareado. La reejecución histórica de E04 cotejó exactamente los cuatro RMSE de todas las horas de la época 25 en F1. Pasaron 20 pruebas y los autocontroles sintéticos. [Fase 08B](phases/08b/02_heterogeneous_ensembles.md#segunda-sesión)

La tercera sesión autorizó confirmar la mezcla fija U/V y comparar el cabezal de viento con controles reajustados. CUDA está ausente del entorno local. Continúan pendientes el cotejo autenticado de la versión oficial y del envío remoto y la verificación de GFS futuro. [Protocolo de reajuste y ejecución GPU](phases/08b/03_vector_specialization.md#tercera-sesión--reajuste-cronológico-viento-y-ventanas-causales)

En E04 F1, las dos políticas de 50 épocas terminan con Skill exterior inferior al de su propia época 25. OneCycle 50 cambia el resultado del checkpoint elegido internamente y empeora viento intenso frente al checkpoint de la cola fija. Se verificaron los cuatro estados de época 25/50. El registro incorpora 113 entradas de la segunda sesión con referencias locales. [Curvas y estados E04](phases/08b/02_heterogeneous_ensembles.md#reproducción-e04-de-25-épocas)

Sesión 12 · Z06 gana +0.001350/+0.002030/+0.005717 sobre Z00 en F1/F2/F3. Los controles de suavizado y escala pierden estabilidad competitiva. El piloto RFPL-Net causal de dos épocas quedó por debajo de los controles históricos y su mezcla perdió en los tres folds. Quedaron registrados 23 contrastes de posproceso y 20 corridas neuronales. Pasaron 20 pruebas, el cotejo de recarga y la repetición de la línea A. Pendientes de revisión Z06 y arquitectura, reglas autenticadas, metadatos y cotejo remoto. [Informe y artefactos](phases/08b/12_regional_film_pixel_linear.md)

## Última sesión

El cotejo de [A03](phases/03_data_pipeline.md#cotejo-de-aprobación-técnica) reprodujo las 12 pruebas y el informe byte a byte. La climatología WRF más anomalías GFS con peso 1 superó a ambos controles estadísticos en los tres folds. [Fase 04](phases/04_starter_baseline.md) completó 25 épocas por fold con adaptación temporal y verificó la paridad de las predicciones del notebook en QUICK. Las 15 pruebas pasan y los bundles de F1–F3 reproducen las métricas en un proceso limpio. El holdout final se reservó durante esta etapa.

Fase 05 repitió 16 pruebas y verificó los hashes de E00. E03/E08 sin red y el diagnóstico de referencia terminaron en F1–F3. E07 QUICK y los seis entrenamientos completos E00 común/E04 quedaron registrados. Las recargas reprodujeron sus métricas y quedaron guardadas las predicciones crudas. [Informe de fase 05](phases/05_physics_residual.md)

Fase 06 cotejó los seis bundles comunes y amplió a 19 pruebas. Se completaron ocho corridas QUICK y nueve a 25 épocas. E04 peso 1 superó a E00 común en dos semillas en F1. Las mejoras de las ablaciones en F1 no se sostuvieron en Skill y viento entre folds. [Informe de fase 06](phases/06_neural_models.md)

En 06B pasaron 19 pruebas y dos autocontroles sintéticos. Se cotejaron 69 hashes de 23 bundles históricos. Recargas independientes reprodujeron las métricas y los intervalos de E16. La mezcla 50/50 superó a E04 en F1–F3, con mediana CPU de 12,02–18,95 ms y dos bundles de 3,06–3,07 MB en conjunto. Las seis corridas completas de CNN dilatada y U-Net reprodujeron sus métricas y mostraron resultados mixtos. [Informe de 06B](phases/06b_neural_extension.md)

Fase 07 verificó métricas y hashes de los 12 bundles, reprodujo detección y Brier de 06B y comparó mezclas fijas y correcciones selectivas. Pasaron las 19 pruebas. E04 peso 1 sigue como referencia individual y E00 común como control histórico. [Informe, resultados y decisiones](phases/07_symbolic_support.md)

La auditoría independiente de fase 07 repitió los resultados de F1–F3 salvo latencia. El registro contiene 49 entradas con resultados cotejados y tres aplazadas, con identificadores únicos para esta fase. [Recarga y decisión](phases/07_symbolic_support.md#lectura-de-resultados-y-decisión)

## Pendientes

Procedencia y cotejo oficial de NPZ, reglas completas de Kaggle, cupo vigente (5 vs 10), alcance de publicación de derivados, origen del bloque WRF y verificación independiente del pareado físico y geográfico. Las semillas adicionales cubren F1. Las bases v1.3 y la discrepancia de cupo están documentadas. [Reglas y procedencia](phases/08_final_evaluation.md#reglas-y-procedencia)

## Próxima acción

Completar H01 F3 y medir sustitución. REF01 es el contraste de capacidad bajo presupuesto. L03 y EMA requieren reinicio completo. [Sprint](phases/08c/09_final_competitive_sprint.md)

La [revisión estratégica](research/strategic_review/README.md) está lista para revisión del equipo. Recalculó E04 y los Gram U/V con 24 predicciones exteriores cotejadas, integró Z06 y C03-S y consultó el texto completo autoral del estudio andino. Próximo ensayo científico propuesto, corrección U/V por exposición fuera de 00 UTC con placebo direccional y referencia congelada. Continúan pendientes el leaderboard autenticado y los manifiestos GFS/WRF. Se actualizaron los 12 entregables de la revisión; 08B y 08C siguen abiertas. No hubo entrenamiento, envío ni commit nuevo.

Resolver autorización y cotejo de Z06. Revisar el contraste R10/R11 de F2 antes de ampliar a R12/R14. Solicitar metadatos WRF/GFS de emisión, horizonte y empalme antes de ampliar contexto. [Sesión 13](phases/08b/13_regional_cross_attention.md) · [Checklist de entrega](phases/08_final_evaluation.md#checklist-de-envío)

## Handoff

- En 04B pasaron 16 pruebas. Se recargó S00 y se regeneró el CSV byte a byte en otro proceso. [Registro de submissions](../experiments/submissions.json) · [Registro experimental](../experiments/registry.csv)
- CSV local en `.local-runs/phase04b-S00-export/submission.csv`. Entrenamiento y exportación en `src/hackathonpucp/train_s00.py` y `src/hackathonpucp/submission.py`.
- [Informe de fase 04](phases/04_starter_baseline.md) con comandos, entorno y métricas. Los bundles quedan en `.local-runs/`.
- En fase 05 se añadió `src/hackathonpucp/residual_eval.py`, la opción topográfica del runner y `experiments/phase05_report.py`. Los artefactos de entrenamiento e inferencia permanecen locales.
- Fase 06 añade modelos en `src/hackathonpucp/neural_models.py`, calibración y pérdidas en el runner común, controles sintéticos y scripts de configuración, diagnóstico y registro en `experiments/`. Los bundles y diagnósticos están en `.local-runs/`. [Registro experimental](../experiments/registry.csv)
- Fase 06B añade `experiments/phase06b.py` y `experiments/phase06b_report.py` para reproducir, evaluar y registrar ensemble, controles RH y arquitecturas espaciales. [Comandos y resultados](phases/06b_neural_extension.md)
- Fase 07 añade `experiments/phase07.py` y reutiliza la recarga de `experiments/phase06b.py`. Los resultados están en `.local-runs/phase07-verified/`. HEAD inicial `697dcf8`. Sin commit de fase 07.
- Fase 08 registra `A08` y el protocolo congelado en `experiments/configs/phase08.json`. El ajuste y las salidas locales quedan en `.local-runs/phase08/`. Pasaron 20 pruebas y controles sintéticos de evaluación y exportación. [Informe y comandos](phases/08_final_evaluation.md)

- Cierre de fase 08 · E00 común y E04 peso 1 permanecen como referencias. Regeneración desde bundles en kernel Jupyter nuevo con el entorno local existente. SHA-256 idéntico al canónico. Reajuste integral del notebook y ejecución en Kaggle/Colab pendientes. Cambios de esta sesión en STATUS, DECISIONS, VALIDATION, el informe 08 y el notebook. Sin commit. [Inventario y pruebas](phases/08_final_evaluation.md#artefactos-congelados)

## Tercera sesión de 08B

Segunda sesión aprobada técnicamente tras verificar sus 113 entradas y los 43 hashes de la copia E16. Sigue abierta la fase 08B. Se incorporaron el runner de selección y reajuste y la extensión de los modelos temporales. Pasaron las 20 pruebas existentes y los autocontroles sintéticos de huecos, pérdidas y pesos. Se mantienen el notebook y el respaldo competitivo E16 de 0.45773. El entorno local es CPU, y la validación CUDA queda pendiente. [Runner](../experiments/phase08b_refit.py) · [Modelos](../src/hackathonpucp/neural_models.py)

MLP EOF64 de campo, Ridge EOF64 y Kernel residual completaron F1–F3. El Ridge con regularización elegida internamente mejora al Ridge fijo en los tres cortes con IC95 % pareados positivos. Se reprodujeron bit a bit sus 617 predicciones de F1. E04, calibrado y W02 completaron F1 con reajuste. La mezcla W02 al 50 % en U/V elevó el Skill de E16 reajustado de 0.52136 a 0.52512. Pasaron las pruebas de propagación directa e inversa para las cinco configuraciones temporales. [Resultados y curvas](phases/08b/03_vector_specialization.md#resultados-de-desarrollo-disponibles)

Siguiente tarea para 08B. Completar W01 y W03, replicar W02 y E16 reajustado en F2–F3, terminar la comparación temporal y evaluar A–C con sus miembros compartidos. TC03 de F1 terminó la selección de 25 épocas e inició el reajuste. Escalar solo con evidencia de desarrollo y revisión del equipo. Sin commit nuevo. [Informe, costos y comandos](phases/08b/03_vector_specialization.md#tercera-sesión--reajuste-cronológico-viento-y-ventanas-causales)

## Cuarta sesión de 08B

Tercera sesión aprobada en D035. Se cotejaron las predicciones exteriores F1 de A–C, W01/W02, TC03 y CL03, se completó W03 y se evaluaron Ridge30 y los reemplazos de viento contra E16 y C. Se verificaron los SHA-256 de los tres CSV congelados. En F1 B mejora +0.009408 sobre E16 reajustado. El aporte incremental de Ridge30 es menor de +0.0001 en B/C con IC95 % que cruzan cero. W02 al 50 % mejora C +0.001498 en F1. W03 cae −0.001376 frente a W01 con RH/T fijos. B sigue como primer CSV preparado. [Resultados y costos](phases/08b/04_temporal_models.md#cuarta-sesión--confirmación-vectorial-y-optimización-competitiva)

W02 completó el reajuste exterior en F1–F3. En F2 al 50 % gana +0.010501 sobre E04 y +0.007181 sobre E16 reajustados. La comparación F3 espera sus controles reajustados. TC03/06/12 y CL03/06 tienen resultados exteriores en F1. La mejor mezcla temporal al 50 % usa TC06 y aporta +0.001974 sobre C. TC03 y TC06 completaron F2. E04 F3 y TC12 F2 están en ejecución en CPU. CUDA no está disponible en PyTorch local. Quedan pendientes la evidencia exterior de los miembros faltantes, las semillas de finalistas y las extensiones condicionadas. Pasaron 20 pruebas. Cambios en el runner de reajuste, registro, documentos de fase y grafo. Sin commit nuevo. [Orden de ejecución](phases/08b/04_temporal_models.md#ejecución-restante-y-criterio-de-envío)

## Quinta sesión de 08B

B y C constan por separado en el registro de submissions. Se volvieron a cotejar los hashes de los tres CSV. B/C esperan envío manual y resultados reales. El notebook acredita inferencia local limpia. Sigue pendiente la ejecución integral en Kaggle. [Rutas y comprobaciones](phases/08b/05_ensemble_optimization.md#revisión-aprobada-y-envío-manual)

Se verificaron los nuevos controles exteriores. W01 mejora a E04 en U/V en F1–F3. W02 al 50 % complementa a E16 en los tres folds. La ventaja directa de W02 frente a W01 sigue sin confirmar. D01–D03 mejoran B en F1 por menos de +0.002. El piloto de análogos no muestra ventaja estable frente a anomalías. Pasaron 20 pruebas y dos autocontroles sintéticos de la optimización convexa. Ya están ajustados los cuatro vectores de pesos de F1. Su evaluación en F2 quedó en cola tras los reajustes espaciales. [Resultados, cobertura y costos](phases/08b/05_ensemble_optimization.md#quinta-sesión--selección-competitiva-y-ensembles)

Siguiente tarea de 08B. Completar dilatada y U-Net F2/F3, recalcular A/B/C y D00–D03 con los tres cortes, y medir pesos por variable F1 → F2 y F1/F2 → F3. Completar después los temporales/recurrentes ya iniciados. Reactivar topografía y boosting según presupuesto, y gating solo con evidencia favorable de los pesos constantes por variable. Fase 09 aplazada. Archivos de sesión: informe 08B, STATUS, DECISIONS, VALIDATION, HYPOTHESES, submissions, registry, runner `experiments/phase08b_session5.py` y grafo. HEAD `697dcf8`. Sin commit nuevo.

## Sexta sesión de 08B

Quinta sesión aprobada en D039. Los cuatro miembros espaciales F2/F3 y la matriz A/B/C, Ridge30 y D01–D03 están verificados. Dilatada y U-Net F2 se reutilizaron. U-Net F3 recuperó el reajuste con la selección original de 16 épocas y reprodujo exactamente las pérdidas de las diez épocas interrumpidas. La comparación oficial abarca 207/239/120 horas y 2.450 celdas por hora. D03 lidera las mezclas fijas. Los pesos constantes con W01/W02 en U/V mejoran B en F2/F3 con IC95 % positivos. Las bandas UTC añaden +0.000472/+0.000685 sobre esos pesos constantes. [Informe y costos](phases/08b/06_adaptive_weights.md#sexta-sesión)

LightGBM se instaló con autorización en un destino aislado. Boosting completo, con resultados desfavorables al transferir la mezcla de F1. Las correcciones topográficas lineales no mejoran W01 de forma sostenida. La vida media de 15 días mejora el baseline de anomalías en F1–F3. Siguiente tarea: revisar evidencia, confirmar finalistas con semillas y estudiar el reajuste residual con climatología adaptativa. Especialización RH/T aplazada por presupuesto. B sigue como primer CSV preparado. Se cotejaron los hashes de E16/B/C y pasaron 20 pruebas. Sin score nuevo de Kaggle. Cambios en el informe 08B, STATUS, DECISIONS, HYPOTHESES, VALIDATION, ROADMAP, registro, evaluador, pilotos y grafo. HEAD `697dcf8`. Sin commit nuevo. 08B sigue abierta.

## Octava sesión de 08B

Séptima sesión aprobada en D046. UV8-UTC mantiene 0.47867 público. La caída de ventaja de S02 con el horizonte aparece en F3 y no se reproduce de forma monótona en F1/F2. La ablación SK02 gana +0.000535/+0.001371 en F2/F3. Se ajustó únicamente su Kernel sobre las 2.935 horas, se exportó el CSV privado con 646.800 filas y se reprodujo el SHA-256 con la recarga y con el notebook desde un nuevo ajuste. Pendiente envío manual.

El control GFS lento/rápido de 3 días supera una calibración estática por variable en F2/F3 con ambos diseños de climatología. F1 es inconcluyente. El GFS histórico para inferencia multiescala sigue sin verificar. Pasaron 20 pruebas y el autocontrol temporal sintético. CPU sin CUDA. TH01/TH02 completaron F1/F3. half15 mejora TH01 en F3 por +0.004827 y resulta inconcluyente en F1. Los injertos RH/T empeoran los ensembles con viento fijo. M02 pierde 0.009096 frente a E04 en F2 y S06 pierde 0.033815 frente al control congelado pareado en F1. Ambos IC95 % son negativos. F2 termodinámico y F3 causal quedan pendientes. Próxima acción para el equipo: revisar SK02 para envío manual y conservar UV8-UTC como respaldo. 08B sigue abierta. Sin commit nuevo. [Informe, archivos y evidencia](phases/08b/08_multiscale_thermodynamics.md#octava-sesión--horizonte-especialización-rht-y-anomalías-gfs)

## Novena sesión de 08B

Historial separado y cotejado byte a byte. Comparaciones retrospectivas y transferibles, matrices de error, diagnósticos espaciales y mezclas TH registrados. El residual A02 half15 obtiene 0.404786 frente a 0.412142 de S02 en F2, Δ −0.007357 con IC95 % [−0.011603, −0.003296]. F1/F3 quedan aplazados. Sigue pendiente acreditar disponibilidad y autorización de GFS multidiario para producción. Próxima tarea del equipo: revisar el diagnóstico y decidir si procede la prueba acotada de calibración T. Pasaron 20 pruebas, el cotejo independiente de NPZ, Skill e intervalos y la validación de enlaces. Se actualizaron índice e informes 08B, STATUS, DECISIONS, HYPOTHESES, ROADMAP, VALIDATION, AGENTS, registry, dos runners y el grafo. HEAD consultado 697dcf8. Sin commit nuevo. Holdout final y test excluidos del diagnóstico. Fase 08B abierta, con sesión 09 en revisión. [Informe activo](phases/08b/09_predictive_ceiling.md)

## Décima sesión de 08B

Novena sesión aprobada técnicamente en D051. C02/C03 empeoran F2 frente al intercepto y quedan inconcluyentes en F3. La corrección espacial mejora F2 y pierde en estimación puntual en F3. MS01, MS02 y la arquitectura regional-local quedan aplazadas. GFS interpolado también registra su mínimo de error a 00 UTC. Se cotejaron los hashes de los CSV congelados UV8-UTC y SK02. Pasaron 20 pruebas y los autocontroles de orientación, reconstrucción y ajuste. Cambios en informe, índice, STATUS, DECISIONS, VALIDATION, HYPOTHESES, ROADMAP, AGENTS, registro, runner y grafo. HEAD 697dcf8, sin commit. Pendientes la revisión de 08B, los metadatos WRF y el cotejo operativo y normativo de GFS multidiario. [Informe y costos](phases/08b/10_common_error_multiscale.md)

## Revisión estratégica de 08B

La revisión estratégica registró inicialmente 0.47994 para UV8_UTC_SK02. El equipo confirmó posteriormente nombre y score por captura. El SHA-256 local está cotejado y sigue pendiente su conciliación remota. La revisión cotejó hashes train/static, predicciones exteriores F3, oracle y trayectorias. [Entregables y comprobaciones](research/strategic_review/README.md)

## Undécima sesión de 08B

Décima sesión aprobada en D053. Se completaron auditoría horaria, Z00–Z04 y el contraste RH cronológico de 24 km. Z02 gana +0.000794/+0.001799 en F2/F3 con IC95 % de tres días positivos y queda como único candidato recomendado para revisión. El corrector RH conserva incertidumbre en F3. Se propone consolidación y se deja una consulta para los organizadores. Pendientes revisión del equipo, metadatos WRF/GFS, cotejo de reglas operativas y conciliación de SK02. Pasaron 20 pruebas y los autocontroles de fechas, coordenadas, interpolación, métricas, cobertura y preservación de campos. Se actualizaron informe, índice, STATUS, DECISIONS, HYPOTHESES, registro, runner y grafo. HEAD `697dcf8`, sin commit nuevo. El holdout de junio, test y producto permanecen reservados. [Informe y artefactos](phases/08b/11_hourly_regimes.md)

## Prueba local de GPU Intel

DirectML detectó Intel UHD Graphics 620 y completó tres pasos AdamW con la CNN del starter, insumos sintéticos y grilla estática oficial. En lote 32 la pérdida inicial coincidió con CPU (1.0034734). Los dos pasos posteriores al primero tardaron 1.192/0.733 s en DirectML y 0.770/0.734 s en CPU con cuatro hilos. El primer paso DirectML tardó 20.92 s. `grid_sample` usa CPU por compatibilidad. La prueba confirma ejecución híbrida y deja sin demostrar una ventaja sostenida. Configuración aislada en `.local-runs/directml-venv` con Python 3.12.16, PyTorch 2.4.1 y torch-directml 0.2.5.dev240914. La sonda local se ejecuta desde la raíz con `PYTHONPATH=src` mediante el Python de ese entorno. Queda pendiente un benchmark sostenido si se evalúa cambiar el remuestreo; 08B sigue abierta. [Sonda local](../.local-runs/directml-probe.py)
