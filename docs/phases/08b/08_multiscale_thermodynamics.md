# Fase 08B ? Octava sesión — Horizonte, especialización RH/T y anomalías GFS

## Octava sesión — Horizonte, especialización RH/T y anomalías GFS

La séptima sesión queda aprobada en [D046](../../DECISIONS.md#d046--aprobación-técnica-de-la-séptima-sesión-08b). Los contrastes usan predicciones exteriores archivadas y los denominadores oficiales. F1–F3 son cortes reutilizados de desarrollo. B sustituye explícitamente a la referencia UV8-UTC en F1, donde aún falta una política de transferencia. PyTorch 2.15.0+cpu sin CUDA, ocho procesadores lógicos.

### Horizonte desde el corte

| Fold | 0–5 d | 5–10 d | 10–15 d | 15–20 d | 20–30 d |
| --- | ---: | ---: | ---: | ---: | ---: |
| F1 horas oficiales / programadas | 40/40 | 40/40 | 40/40 | 40/40 | 47/80 |
| F2 horas oficiales / programadas | 40/40 | 40/40 | 40/40 | 39/40 | 80/80 |
| F3 horas oficiales / programadas | 40/40 | 40/40 | 40/40 | 0/0 | 0/0 |
| F1 Δ S02 frente a E04 | −0.00158 | +0.00597 | +0.00174 | +0.00600 | +0.00441 |
| F2 Δ S02 frente a E04 | −0.00026 | +0.00362 | −0.00732 | −0.00640 | +0.00305 |
| F3 Δ S02 frente a E04 | +0.02720 | +0.01419 | +0.00477 | — | — |

F1 tiene 33 huecos oficiales entre 20 y 30 días y F2 uno entre 15 y 20 días. F3 termina al día 15. El descenso monótono de F3 carece de réplica en F1 y F2. En F2, los intervalos de tres días de 10–15 y 15–20 días son negativos y la diferencia vuelve a ser positiva entre 20 y 30 días, con IC que cruza cero. F1 conserva IC95 % positivo en 15–20 y 20–30 días. La matriz conserva RMSE y Skill de los baselines, E04, S01/S02, SK00–SK02 y mezclas en cada banda, fechas faltantes relativas al corte e IC95 % pareados de uno y tres días. Tiempo total 116.62 s. [Matriz y huecos](../../../.local-runs/phase08b-session8/diagnostics.json) · [Gráfico por horizonte](../../../.local-runs/phase08b-session8/horizonte-s02.png)

### Sustituciones fijas dentro del ensemble

| Sustitución | Δ F1 frente a B | Δ F2 frente a UV8-UTC | Δ F3 frente a UV8-UTC |
| --- | ---: | ---: | ---: |
| S02 solo RH | −0.000031 | +0.000026 | +0.001255 |
| S02 solo T | +0.000019 | −0.000382 | +0.000793 |
| S02 RH/T | −0.000012 | −0.000356 | +0.002048 |
| S02 U/V | +0.000341 | +0.000185 | +0.001180 |
| S02 completo | +0.000329 | −0.000171 | +0.003228 |
| Mezcla 25 % S02 en RH/T | +0.000568 | −0.001077 | +0.003542 |
| SK02 por Kernel | +0.000256 | +0.000535 | +0.001371 |

En F3 RH/T representa aproximadamente 63 % de la ganancia al sustituir E04 por S02. U/V aporta en F1 y F3, con IC95 % positivos, y es inconcluyente en F2. Por eso se mantienen los pesos de viento de UV8-UTC para producción. RH/T cambia de signo entre F2 y F3 con IC de tres días que excluyen cero. SK02 da IC95 % [+0.000344,+0.000683] en F2 y [+0.001086,+0.001533] en F3. UV8-UTC local obtiene 0.436154 y 0.477264; su sustitución SK02 obtiene 0.436688 y 0.478635. Para el próximo envío manual, SK02 es el único candidato nuevo preparado y UV8-UTC de 0.47867 sigue como respaldo público confirmado. La matriz completa incluye S01 y las mezclas fijas al 25 % y 50 %. [Ablaciones y ranking de desarrollo](../../../.local-runs/phase08b-session8/diagnostics.json)

### Producción privada UV8-UTC-SK02

Bases v1.3 archivadas y SHA-256 verificado. Se ajustó solo Kernel residual half15 con 2.935 horas oficiales, RBF con gamma inverso de la dimensión y regularización 0.01 por fila. El reloj de la vida media usa como ancla la hora siguiente al último entrenamiento. Se conservaron los siete miembros, bandas UTC, pesos congelados, interpolación y clipping. El control UV8-UTC conservó su SHA-256. Ajuste 6.09 s, ejecución 61.71 s en CPU. CSV validado con 646.800 IDs, 264 UTC, 2.450 celdas por UTC, orientación WRF, columnas oficiales, finitud, rangos y orden de plantilla. La recarga independiente reprodujo el hash del candidato. El candidato queda pendiente de envío manual y sin score público.

[CSV](../../../.local-runs/phase08b-production-sk02/submission_phase08b_UV8_UTC_SK02.csv) · [Configuración](../../../.local-runs/phase08b-production-sk02/policy.json) · [Validación](../../../.local-runs/phase08b-production-sk02/validation.json) · [Recarga](../../../.local-runs/phase08b-production-sk02-reload/validation.json) · [Notebook](../../../train/kaggle_submission_phase08b_sk02.ipynb)

La disponibilidad operativa y el permiso de usar GFS histórico en inferencia multiescala siguen pendientes. La consulta pública de Rules/Data no mostró contenido verificable. Los experimentos de anomalías quedan en desarrollo.

El CSV se reprodujo también ejecutando el código incrustado del notebook en un proceso Python limpio, con un nuevo ajuste de SK02. Los tres CSV comparten SHA-256 `9abac62500cb114f76f3f4c960e5d75fe2c6535c425fc4c3fc12a96188da10cc`. Rangos exportados: RH 0–100 %, T 263.459–299.647 K, U −15.956–10.598 m/s y V −15.841–10.577 m/s. [Validación del notebook](../../../.local-runs/phase08b-production-sk02-notebook/validation.json)

Los huecos oficiales abarcan del 24 al 27 de abril completos y el 28 de abril a las 15 UTC en F1, y el 17 de mayo a las 06 UTC en F2. Las ocho horas del 31 de mayo también faltan en F2 y caen fuera de los tramos solicitados.

| Candidato | F2 | F3 | Media F2/F3 |
| --- | ---: | ---: | ---: |
| UV8-UTC + 25 % S01 solo en RH/T | 0.435023 | 0.481456 | 0.458240 |
| UV8-UTC con E04 sustituido por S02 | 0.435983 | 0.480492 | 0.458238 |
| UV8-UTC con E04 sustituido por S01 | 0.435588 | 0.480821 | 0.458204 |
| UV8-UTC + 25 % S02 completo | 0.434587 | 0.481727 | 0.458157 |
| UV8-UTC + 25 % S01 completo | 0.433487 | 0.482498 | 0.457992 |
| UV8-UTC-SK02 | 0.436688 | 0.478635 | 0.457662 |
| UV8-UTC | 0.436154 | 0.477264 | 0.456709 |

La media usa los dos folds con transferencia válida de UV8-UTC. Las cinco primeras variantes de la tabla empeoran F2. SK02 es el candidato preparado por su ganancia en ambos folds.

### Anomalías lentas y rápidas en desarrollo

La climatología horaria queda congelada por prefijo. La media lenta usa GFS estrictamente anterior de la misma hora UTC, con ventanas de 3, 7 y 14 días reales. Se exige calentamiento de ventana completa, al menos 2/4/7 observaciones respectivamente y una observación de hasta 48 h de edad. Con cobertura insuficiente se usa componente lenta cero. El detalle reporta cobertura por UTC, conteos, edades y RMS normalizado de cada componente. El control de coeficientes unitarios reprodujo A00 tras interpolar con tolerancia absoluta de 4e-5. La prueba sintética confirmó exclusión de la observación actual y fallback con huecos.

| Control | F1 | F2 | F3 |
| --- | ---: | ---: | ---: |
| A00 original | 0.478502 | 0.344642 | 0.315717 |
| A00 calibrado, un coeficiente por variable | 0.487242 | 0.350622 | 0.327744 |
| A01 · 3 d | 0.482905 | 0.349268 | 0.317332 |
| A01 · 7 d | 0.480918 | 0.348915 | 0.315353 |
| A01 · 14 d | 0.478285 | 0.348768 | 0.312803 |
| A02 · 3 d | 0.487557 | 0.352385 | 0.339309 |
| A02 · 7 d | 0.486229 | 0.351266 | 0.340953 |
| A02 · 14 d | 0.484762 | 0.351085 | 0.338787 |

Frente a A00 calibrado, A02 de 3 días gana +0.000315, +0.001763 y +0.011565. Sus IC95 % de tres días son [−0.002115,+0.001761], [+0.000614,+0.002833] y [+0.009542,+0.015100]. A02 de 7 y 14 días empeora F1 con IC negativos. A01 de 7 y 14 días cae en F3 frente a A00. A02 de 3 días supera days30 y half15 en F1 y queda por debajo de ambos en F2/F3. La separación añade información más allá del reescalado por variable en F2/F3. El diagnóstico tomó 119.68 s. [Coeficientes, cobertura, costos, RMSE e intervalos](../../../.local-runs/phase08b-session8/multiscale-calibrated.json)

La réplica de tres días sobre half15 conserva el patrón. A02 obtiene 0.491315/0.372869/0.417072 en F1–F3. Frente a half15 calibrado con un coeficiente por variable gana +0.000394/+0.001565/+0.005496. IC95 % de tres días [−0.002321,+0.002037], [+0.000523,+0.002577] y [+0.003133,+0.009382], respectivamente. Persiste la señal incremental en F2/F3 y F1 sigue inconcluyente. Un piloto M02 de tres días es la siguiente comparación neuronal multiescala en desarrollo. A03 queda pendiente. La réplica tomó 75.10 s. [Réplica pareada con half15](../../../.local-runs/phase08b-session8/multiscale-half15.json)

El soporte exterior de 3/7/14 días es 191/184/199 de 207 horas oficiales en F1, 239/230/239 de 239 en F2 y 120/120/120 en F3. En half15 a tres días, la reducción de RMSE RH frente a escala única es 0.02748/0.13487/0.40575 puntos porcentuales en F1–F3. En T es −0.00188/+0.00244/+0.01357 K. La señal termodinámica se concentra en RH.

### Especialización RH/T

TH00 es E04 archivado. TH01 conserva la ventana y el encoder E04 y ajusta una cabeza RH/T. TH02 conserva la misma red con baseline half15. Se ajustan escalas en el prefijo, se selecciona por Skill RH/T en el tramo interno y se reajusta desde la semilla inicial con pérdida uniforme y el mismo horizonte OneCycle. El contraste exterior usa U/V de TH00.

TH01 F1 registra Skill 0.515507, Δ +0.000177 frente a TH00, IC95 % de tres días [−0.001349,+0.001401]. RMSE RH/T de 7.89550 puntos porcentuales y 0.86204 K. Sesgos −0.31320 puntos porcentuales y −0.03301 K. Se seleccionó época 14. Selección 384.85 s, reajuste 295.23 s, 143,826 parámetros. [Métricas y costo](../../../.local-runs/phase08b-session8-thermo/F1/TH01/refit.json) · [Selección](../../../.local-runs/phase08b-session8-thermo/F1/TH01/selection.jsonl) · [Reajuste](../../../.local-runs/phase08b-session8-thermo/F1/TH01/refit.jsonl)

TH02 F1 registra Skill 0.515511 y Δ +0.000005 frente a TH01. IC95 % de un día [−0.001771,+0.001784] y de tres días [−0.000989,+0.002042]. RMSE RH/T de 7.89115 puntos porcentuales y 0.86236 K. Sesgos −0.21158 puntos porcentuales y −0.05695 K. La frecuencia de RH ≥95 % es 10.65 % en TH01 y 12.11 % en TH02. Con viento de B, TH01 y TH02 obtienen 0.524090 y 0.524095 frente a B 0.530765. Ambos IC95 % de tres días quedan bajo cero. El cambio de baseline carece de ganancia demostrada en este fold. TH02 seleccionó época 18. Selección 429.51 s y reajuste 360.53 s, con 143,826 parámetros. [RMSE, sesgos, saturación, UTC, elevación, horizonte, correlación y costos](../../../.local-runs/phase08b-session8/thermo-F1-members.json) · [Curvas F1](../../../.local-runs/phase08b-session8-thermo/F1/curvas.png)

TH01 F3 alcanza 0.444713, Δ +0.005028 frente a TH00 con U/V fijos. IC95 % de un día [−0.000919,+0.010964] y de tres días [−0.002531,+0.010412]. RMSE RH/T de 10.26081 puntos y 0.96551 K. Sesgo de +0.49147 puntos y +0.00874 K. RH ≥95 % en 1.98 % de las celdas oficiales. Con el viento de UV8-UTC, TH01 puntúa 0.463647 frente a 0.477264 del ensemble completo, Δ −0.013617 (IC95 % de tres días [−0.016627,−0.011053]). Selección a época 18 en 1153.31 s y reajuste en 824.58 s. [Métricas, cobertura y costos](../../../.local-runs/phase08b-session8/thermo-F3-TH01.json) · [Curvas F3](../../../.local-runs/phase08b-session8-thermo/F3/curvas.png)

TH02 F3 obtiene 0.449540, Δ +0.004827 frente a TH01 con U/V fijos. IC95 % de un día [+0.002578,+0.006966] y de tres días [+0.002024,+0.006855]. Frente a TH01, el RMSE RH baja de 10.26081 a 9.73038 puntos y T pasa de 0.96551 a 0.96883 K. Sesgos +0.42924 puntos y +0.03365 K. La saturación RH ≥95 % permanece en 1.98 %. TH02 con U/V de UV8-UTC alcanza 0.468474, Δ −0.008790 frente al ensemble completo con IC95 % de tres días [−0.013257,−0.005640]. TH02 seleccionó época 18 en 1077.96 s y reajustó en 572.26 s. El cambio de baseline ayuda a RH en F3 y resulta inconcluyente en F1. Las dos cabezas especializadas quedan por debajo del ensemble al conservar su viento. [Métricas, horizonte y correlaciones con los miembros](../../../.local-runs/phase08b-session8/thermo-F3.json) · [Curvas F3](../../../.local-runs/phase08b-session8-thermo/F3/curvas.png)

### Piloto neuronal M02

El control M00 reutiliza E04. M02 conserva la ventana starter, incorpora al primer convolucional cuatro mapas de anomalía lenta de tres días y estima su escala con el prefijo. Los pesos nuevos arrancan en cero. El resto de la inicialización coincide con E04. Aumenta 2.304 parámetros (143.956 → 146.260). El autocontrol reprodujo la salida inicial de E04 y verificó gradientes en los canales adicionales. Una época sintética comprobó también el runner de M02 y TH. Estas pruebas son funcionales y no producen Skill de desarrollo.

M02 terminó F2 con Skill 0.403747 frente a 0.412843 de M00, Δ −0.009096. IC95 % de un día [−0.014348,−0.003573] y de tres días [−0.016491,−0.001337]. Frente a M00, el RMSE cambió +0.0562 puntos en RH y +0.0302 K en T. La selección usó 25 épocas y eligió la 13 en 700.12 s. El reajuste tomó 418.29 s. Los costos son tiempos de pared en CPU con ejecuciones concurrentes. El incremento estadístico de A02 queda documentado y M02 no justifica ampliar a M01 ni M03. [Métricas y costos](../../../.local-runs/phase08b-session8/m02-F2.json) · [Curvas F2](../../../.local-runs/phase08b-session8/curvas-m02-F2.png)

### S06 · Pareado causal en F1

El control comparte los mismos ejemplos, clima congelado, encoder, OneCycle y semilla. Solo cambia la referencia para calcular los residuos de ajuste. El calentamiento de 14 días y la eliminación de 48 horas duplicadas dejan 258/519 horas de selección/reajuste en F1 y 1.496/1.855 en F3. Ambos controles mantienen las horas exteriores completas. El RMS entre la referencia causal y la congelada de reajuste es 3.30 puntos de RH y 0.248 K en F1, frente a 7.61 puntos de RH y 0.770 K en F3. El sesgo de referencia RH causal menos congelada es +1.40/+3.41 puntos, respectivamente. Este desajuste existe en el preprocesamiento. Se contrasta su efecto neuronal en F1. El autocontrol sintético verificó la exclusión de etiquetas presentes y futuras, la selección interna y el reajuste pareado. [Preflight F1 y F3](../../../.local-runs/phase08b-session8/s06-preflight.json) · [Runner](../../../experiments/phase08b_s06.py)

F1 S06 obtiene 0.479682 frente al control congelado 0.513497 con 207 horas oficiales idénticas. Δ −0.033815, IC95 % de un día [−0.045075,−0.022948] y de tres días [−0.040089,−0.023427]. Sube el RMSE en las cuatro variables. RH pasa de 7.83595 a 8.33469 puntos y T de 0.87457 a 0.96848 K. El control elige 22 épocas y S06 elige 1. Selección y reajuste toman 195.61/268.03 s para el control y 182.19/16.38 s para S06. El resultado se interpreta dentro del subconjunto pareado. F3 queda pendiente en la matriz reducida y el piloto estadístico de la séptima sesión conserva su resultado. [Métricas F1](../../../.local-runs/phase08b-session8-s06-run/F1/results.json) · [Curvas](../../../.local-runs/phase08b-session8-s06-run/F1/curvas.png)

### Reproducción local

```powershell
.venv/Scripts/python.exe experiments/phase08b_session8.py --out .local-runs/phase08b-session8-repro/diagnostics.json
.venv/Scripts/python.exe experiments/phase08b_sk02.py --out .local-runs/phase08b-production-sk02-repro
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session8-thermo-repro --neural TH01 TH02 --fold F1
.venv/Scripts/python.exe experiments/phase08b_multiscale.py --out .local-runs/phase08b-session8-repro/multiscale.json
.venv/Scripts/python.exe experiments/phase08b_multiscale.py --confirm-half15 --out .local-runs/phase08b-session8-repro/multiscale-half15.json
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session8-m02-repro --neural M02 --fold F2
.venv/Scripts/python.exe experiments/phase08b_s06.py --out .local-runs/phase08b-session8-s06 --fold F1
.venv/Scripts/python.exe -m unittest discover -s tests
```

### Pendientes de revisión

Se completó la matriz reducida con TH01/TH02 en F1/F3, M02 en F2 y el pareado S06 en F1. Quedan pendientes TH en F2, S06 en F3 y la confirmación con semillas adicionales si un candidato neuronal muestra complementariedad. La diferencia entre climatologías causal y congelada merece contraste en F3 cuando haya cómputo. A03, M01/M03, los especialistas exclusivos de RH o T, el viento half15 y los selectores nuevos quedan aplazados. El riesgo operativo de GFS histórico sigue abierto. Las 20 pruebas y los autocontroles sintéticos de causalidad, redes y recarga pasaron. Se actualizó el grafo. La fase 08B sigue abierta.
