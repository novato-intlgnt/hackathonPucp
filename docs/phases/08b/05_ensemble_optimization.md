# Fase 08B ? Quinta sesión — Selección competitiva y ensembles

## Quinta sesión — Selección competitiva y ensembles

### Revisión aprobada y envío manual

Se aprueba la cuarta sesión. B y C se generaron y validaron localmente con 646.800 filas cada uno. El notebook autónomo pasó inferencia local limpia. La ejecución integral en Kaggle sigue pendiente de acreditación. E16, B y C conservan CSV, bundles, configuraciones y hashes independientes. B y C tienen campos de Kaggle vacíos hasta recibir evidencia real del usuario. E16 conserva el 0.45773 comunicado, con identidad remota pendiente de cotejo.

| Candidato | CSV local | SHA-256 |
|---|---|---|
| B | `.local-runs/phase08b-production/output/submission_phase08b_B.csv` | `a10ef842d234f038b7936f3417a09fcc21cf64f0a1b17e6a6dbc6504583a9def` |
| C | `.local-runs/phase08b-production/output/submission_phase08b_C.csv` | `7684d284cc5721382661469bd20b220a209dad45721896ec1b083066855e4d7a` |
| E16 | `.local-runs/phase08/submission/submission.csv` | `2f6ed73eeba2932707ddd9d3dbcc8ea95af3e243cdd5f9b92f424a85f581829e` |

Antes del envío manual, cotejar cada CSV mediante `Get-FileHash -Algorithm SHA256 <ruta-del-CSV>` y contrastar la cobertura, plantilla y finitud de B/C con `.local-runs/phase08b-production/output/validation.json`. Confirmar cupo y reglas en la sesión autenticada de la competencia. Enviar B primero por su ventaja F1 y reservar C como segundo candidato. Registrar en `experiments/submissions.json` el candidato, hash, fecha UTC, ID y cualquier puntuación efectivamente comunicada. Mantener E16 de respaldo. El leaderboard se reserva para acreditar resultados de candidatos fijados.

### Evidencia exterior pareada

Se cotejaron las corridas completas de la raíz `.local-runs/phase08b-s3` mediante configuración, semilla 0, particiones exactas, hashes A01, forma, finitud y reproducción de RMSE archivados. Los JSON de esta sesión guardan SHA-256 de cada configuración, reporte y predicción cotejados. Algunos artefactos antiguos carecen del hash del código de entrenamiento en origen. Los hashes de los NPZ exteriores calculados ahora fijan la versión evaluada.

| Control o variante | F1 | F2 | F3 |
|---|---:|---:|---:|
| E16 reajustado | 0.521357 | 0.423204 | 0.456602 |
| A reajustado | 0.526437 | Pendiente | Pendiente |
| B reajustado / D00 | 0.530765 | Pendiente | Pendiente |
| C reajustado | 0.527205 | Pendiente | Pendiente |
| E16 con W02 al 50 % en U/V | 0.525120 | 0.430385 | 0.462911 |
| D01 | 0.532263 | Pendiente | Pendiente |
| D02 | 0.532373 | Pendiente | Pendiente |
| D03 | 0.532452 | Pendiente | Pendiente |

F1 tiene 207 horas oficiales, F2 239 y F3 120. Cada hora cubre 2.450 celdas. B gana +0.009408 sobre E16 comparable en F1, IC95 % de tres días [+0.005960, +0.013380]. Ridge30 solo añade +0.000062 sobre B [−0.000264, +0.000638]. En F1, el orden de los CSV preparados es B, C, E16. El promedio F1–F3 de E16 reajustado es 0.467054 y el de E16 con W02 al 50 % es 0.472805. La comparación de los CSV preparados en los tres folds requiere dilatada y U-Net de F2/F3. El contraste de W02 contra E16 en F3 queda medido. Contra B queda pendiente.

| Diferencia de Skill (RH/T fijos en comparaciones de viento) | F1 | F2 | F3 |
|---|---|---|---|
| W01 − E04 | +0.003847 [+0.002361, +0.005513] | +0.009225 [+0.005048, +0.013826] | +0.007663 [+0.004339, +0.008985] |
| W02 − W01 | −0.000049 [−0.000381, +0.000490] | +0.001063 [−0.000045, +0.002138] | +0.000121 [−0.000831, +0.000929] |
| W03 − W01 | −0.001376 [−0.001959, −0.000413] | −0.003275 [−0.004233, −0.002284] | Pendiente |
| E16 con W02 al 50 % − E16 | +0.003763 [+0.002725, +0.004703] | +0.007181 [+0.004939, +0.009665] | +0.006309 [+0.004358, +0.007698] |

IC95 % por bloques pareados de tres días. W01 aporta evidencia favorable de especialización U/V. W02 sigue sin ventaja concluyente frente a W01, aunque complementa a E16 en los tres folds. TC06 − TC03 es −0.001419 en F1 y −0.005120 en F2. TC12 − TC06 es −0.003681 y −0.006779. TC03 − W02 es −0.003027 en F3 [−0.005343, +0.001740]. CL03 − TC03 y CL06 − TC06 tienen IC que incluyen cero en F1/F2. Las ventanas extendidas carecen de mejora consistente y ConvLSTM no demuestra superioridad frente a la CNN temporal en F1. Faltan los controles temporales y recurrentes indicados en el JSON de F3.

### Mezclas con B y pesos por variable

D01 mezcla B/W02 al 50 % solo en U/V, D02 B/W01 al 50 %, y D03 fija B/W01/W02 en 50/25/25. RH/T provienen de B. Los incrementos de F1 frente a B son +0.001498 [+0.000062, +0.002940], +0.001608 [+0.000112, +0.003025] y +0.001687 [+0.000230, +0.003114]. El cribado de TC03 y TC06 al 50 % en U/V de B da +0.001202 y +0.001974 en F1. D04 solo se considera si el mismo brazo muestra IC95 % pareado de tres días por encima de cero en F1–F3. Los incrementos observados siguen por debajo de +0.015. Se preservan B y los pesos de producción.

El ajuste convexo estima un vector de pesos no negativos y de suma uno para cada variable sobre los seis miembros de B. Minimiza MSE en horas oficiales, normalizado por el MSE de B por variable y promediado por igual entre folds de ajuste, con penalización cuadrática de 0.10 hacia B. Protocolo F1 → F2 y F1/F2 → F3, con Skill oficial, RMSE e intervalos pareados sobre exactamente las mismas horas y celdas de B. Son cortes históricos de desarrollo reutilizados. Junio reservado y test quedan fuera. La optimización pasó dos casos sintéticos.

| Pesos ajustados en F1 para evaluar F2 | E04 | Calibrado | Dilatada | U-Net | Ridge EOF | Kernel residual |
|---|---:|---:|---:|---:|---:|---:|
| RH | 0.116286 | 0.115356 | 0.108296 | 0.200014 | 0.168821 | 0.291227 |
| T | 0.160583 | 0.361530 | 0.156031 | 0.128938 | 0.156899 | 0.036019 |
| U | 0.156139 | 0.188860 | 0.107030 | 0.112450 | 0.221193 | 0.214328 |
| V | 0.187181 | 0.181389 | 0.115452 | 0.124880 | 0.175891 | 0.215207 |

El ajuste F1 está disponible con precisión completa. Transferencia a F2, ajuste F1/F2 y evaluación F3 siguen pendientes de los miembros espaciales. El gating por régimen espera evidencia de transferencia. [Pesos y procedencia](../../../.local-runs/phase08b-s3/session5-weights-f1.json)

### Piloto de análogos y presupuesto

Ocho vecinos predefinidos sobre GFS estandarizado con el prefijo. Comparar media uniforme, pesos inversos a distancia, PCA de 16 componentes ajustada en el prefijo y distancia restringida a la misma hora UTC. Se predice el campo WRF de los vecinos sobre la malla completa y se puntúan las horas oficiales. Los ajustes de cada biblioteca preceden al bloque exterior.

| Skill | F1 | F2 | F3 |
|---|---:|---:|---:|
| Climatología | 0.439569 | 0.242239 | 0.063001 |
| Climatología + anomalías | 0.478502 | 0.344642 | 0.315717 |
| Análogos uniformes | 0.430660 | 0.298203 | 0.314626 |
| Análogos por distancia | 0.430919 | 0.298421 | 0.316526 |
| Análogos PCA | 0.428547 | 0.290808 | 0.308327 |
| Análogos a la misma hora | 0.472946 | 0.312663 | 0.299009 |

La única diferencia puntual positiva sobre anomalías es +0.000809 en F3 para distancia, IC95 % [−0.017981, +0.020993]. En F1, la mejor mezcla de análogos con B da 0.529238 y pierde −0.001526 [−0.008174, +0.003436]. El piloto queda como control estadístico. No acredita complementariedad ni justifica una CNN residual.

El primer reporte completo de controles disponibles y análogos tomó 80,8 s en CPU. El ajuste de dilatada F2 inició a aproximadamente 20–26 s por época de selección. Aún requiere el reajuste y después U-Net F2 y ambos modelos F3. Los miembros TC06 y W03 de F3 tienen artefactos parciales. Las nuevas ablaciones topográficas y boosting quedan pendientes por prioridad de cómputo. El entorno activo carece de CUDA, LightGBM y CatBoost. Primera ablación prevista con elevación relativa en dos escalas, seguida por pendientes físicas E–O/N–S y proyecciones longitudinal/transversal con calma neutralizada. Estas proyecciones son covariables geométricas. El piloto boosting sigue previsto para residuales RH y U/V con datos oficiales y muestreo de ajuste reproducible. Las semillas adicionales se reservan para finalistas. Fase 09 sigue aplazada.

[Runner](../../../experiments/phase08b_session5.py) · [Evidencia local inicial](../../../.local-runs/phase08b-s3/session5-pilot.json) · [Submissions](../../../experiments/submissions.json)

La matriz espacial quedó iniciada en CPU. Al completar los cuatro miembros, el evaluador en cola escribe `.local-runs/phase08b-s3/session5-comparable.json`. Se cotejaron en lectura los 43 hashes de la copia congelada de E16 y los 31 del manifiesto de producción B/C.

