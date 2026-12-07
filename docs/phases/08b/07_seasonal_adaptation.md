# Fase 08B ? Séptima sesión — Adaptación estacional

## Séptima sesión — Adaptación estacional

| Candidato público | Archivo | Skill |
| --- | --- | ---: |
| UV8-UTC | submission_phase08b_UV8_UTC.csv | 0.47867 |
| UV8 | submission_phase08b_UV8.csv | 0.47812 |
| D03 | submission_phase08b_D03.csv | 0.47412 |
| Candidato pendiente de identificar | — | 0.47272 |
| E16 original | submission.csv de fase 08 | 0.45773 |

UV8-UTC es referencia y respaldo. Gana +0.02094 frente a E16 y queda a 0.05530 del líder histórico de 0.53397. Se conserva el orden de desarrollo D03 < UV8 < UV8-UTC. El incremento de UTC sobre UV8 fue +0.000578 local y +0.000550 público. La coincidencia apoya la transferencia cronológica en este contraste. Objetivos orientativos >0.50, >0.534 y ≥0.55. [Registro público](../../../experiments/submissions.json)

### Baselines y cambio de distribución

| Candidato | F1 | F2 | F3 |
| --- | ---: | ---: | ---: |
| Original | 0.478502 | 0.344642 | 0.315717 |
| days30 | 0.484950 | 0.367277 | 0.399272 |
| half15 | 0.482571 | 0.365569 | 0.396744 |
| SR00 | 0.477791 | 0.395059 | 0.432963 |
| SR01 | 0.477115 | 0.395426 | 0.434679 |
| SR02 | 0.477672 | 0.396365 | 0.435642 |
| SK00 | 0.502388 | 0.379659 | 0.414215 |
| SK01 | 0.501753 | 0.379238 | 0.422014 |
| SK02 | 0.502661 | 0.381019 | 0.422803 |

Paridad de RMSE oficial en los nueve resultados históricos de climatología. days30 aporta +0.006448/+0.022634/+0.083555. IC95 % de tres días [−0.00427,+0.01682], [+0.01729,+0.02722], [+0.06017,+0.10251]. half15 aporta +0.004069/+0.020927/+0.081027 y sus tres IC son positivos. N efectivo por UTC de half15 25.25–28.11, 32.14–35.03, 37.64–39.26. days30 cuenta 21–25, 24–26 y 28–29 muestras por hora. N efectivo mide concentración.

Aportes aditivos RH/T/U/V de days30 +0.007336/+0.008362/+0.002301/+0.004636 en F2 y +0.027952/+0.026162/+0.010776/+0.018665 en F3. RH/T explican 69 % y 65 % respectivamente. En F3 el sesgo RH baja de +8.19 a +5.23 puntos, y el térmico de −0.135 a −0.021 K. Cambia también la varianza residual. La amplitud horaria WRF de abril a junio de desarrollo sube de 17.67 a 23.31 puntos RH y de 6.11 a 8.03 K. La amplitud U baja de 1.21 a 1.08 m/s. La causa física queda abierta.

El diagnóstico estratifica por mes, UTC y terciles del DEM oficial. Incluye cuantiles, anomalías WRF respecto al prefijo F1, saturación diagnóstica RH ≥95, viento fuerte según p90 del ajuste, dirección por octantes excluyendo calma <0.5 m/s y dispersión espacial. Los informes por fold incluyen Skill oficial y all-hours, RMSE, MAE, sesgo, cobertura, RH fuera de rango, error por UTC/elevación y bootstrap. [Distribución](../../../.local-runs/phase08b-session7/distribution.json) · [F1](../../../.local-runs/phase08b-session7/F1.json) · [F2](../../../.local-runs/phase08b-session7/F2.json) · [F3](../../../.local-runs/phase08b-session7/F3.json) · [Referencias days60, half30 y half60](../../../.local-runs/phase08b-s3/session6-interim.json)

### Modelos estadísticos y ensembles

SR usa Ridge EOF64 con alpha 0.10n. SK usa Kernel Ridge 0.01n, gamma inverso de la dimensión. Sufijos 00, 01, 02 corresponden a original, days30 y half15. SK02 gana +0.008588 en F3 sobre SK00 (IC [+0.00591,+0.01105]). SR02 gana +0.002678 en F3 con IC que cruza cero. En F1 SR02 pierde −0.000113. SK02 F3 tiene RMSE RH/T/U/V 11.7245/1.0284/1.6937/1.4946 y sesgo +4.7978/−0.0928/−0.0566/−0.0455. Los controles originales se reutilizaron con paridad de fechas y RMSE. La ablación Ridge 0.30n se reporta abajo.

Sustituir Kernel por SK02 en UV8-UTC gana +0.000535 en F2 (IC [+0.000344,+0.000683]) y +0.001371 en F3 (IC [+0.001086,+0.001533]). SK01 aporta +0.000482 y +0.001607. Añadir 25 % de SR02 gana +0.001007 y +0.001320, con ambos IC cruzando cero. Las pruebas incluyen matrices Q, sesgos, correlaciones, adiciones 25/50 % y sustituciones controladas en B, UV8 y UV8-UTC. E04 sirve de control adicional. UV8 y UTC tienen evidencia transferida en F2/F3. Umbrales orientativos de ganancia +0.001 marginal, +0.005 pequeña, +0.010 relevante, +0.015 prioritaria, +0.030 competitiva y +0.050 de gran magnitud. Mantener UV8-UTC para el próximo envío y conservar SK02 como ablación. [Mezclas](../../../.local-runs/phase08b-session7-ensembles)

### Piloto causal y matriz neuronal

Piloto causal con calentamiento de 14 días, 48 instantes WRF duplicados excluidos y media residual ajustada sobre el mismo subconjunto en ambos brazos. La referencia exterior se congela y es común, para medir el efecto de cambiar los residuos de entrenamiento. days30 causal cambia el Skill en −0.002172/+0.001613/+0.017531. half15 cambia −0.001708/+0.002018/+0.016705. IC95 % de F3 [+0.008480,+0.023231] y [+0.008778,+0.021666], respectivamente. La caída en F1 tiene IC negativos en ambos brazos y limita la generalización. S05/S06 neuronales siguen condicionados a la evidencia principal. [Piloto](../../../.local-runs/phase08b-session7-causal)

S00 reutiliza E04 reajustado. Se prioriza F3 para S02/S03/S04/S01 por costo CPU y por la divergencia observada. Selección interna con E04 a 25 épocas, semilla 0, lote 32, AdamW y OneCycle. Cada brazo debe completar el reajuste antes de reportar resultados exteriores. Viento, RH/T, semillas y ampliación de pesos quedan condicionados. [Control S00](../../../.local-runs/phase08b-s3) · [Curvas nuevas](../../../.local-runs/phase08b-session7-neural/F3) · [Ejecutor](../../../experiments/phase08b_session7.py)

S00 conserva Skill exterior 0.515330/0.412843/0.439685 en F1–F3. En la selección interna de F3, S02 alcanza 0.484890 a la época 20 frente a 0.475472 de S00 a la época 16. Tiempo de selección medido de S02 940.6 s en CPU, 143.956 parámetros y pico RAM del proceso 1.13 GB. La diferencia de +0.009418 es interna. [Curvas internas](../../../.local-runs/phase08b-session7-neural/F3/curvas-internas-S00-S02.png) · [Selección S02](../../../.local-runs/phase08b-session7-neural/F3/S02/selection.json)

**S02 exterior F3: 0.455502, +0.015817 vs S00 (IC95 % de tres días [+0.007371,+0.020577]).** RMSE RH/T/U/V 9.8892/0.9512/1.6480/1.4862 y sesgo −0.9016/+0.0888/−0.0557/−0.0446. Cobertura 120 horas oficiales completas y 1.878 valores RH fuera de rango antes de clipping. El reajuste tomó 1.017,8 s en CPU y 1,20 GB de pico del proceso. La señal alcanza el umbral prioritario frente a E04 en F3. Se inició el contraste de S02 en F2/F1. [Reajuste S02](../../../.local-runs/phase08b-session7-neural/F3/S02/refit.json) · [Curva de reajuste](../../../.local-runs/phase08b-session7-neural/F3/S02/refit.jsonl)

El Skill all-hours de S02 F3 es 0.440083. Aportes oficiales RH/T/U/V de +0.006905/+0.003513/+0.002551/+0.002848. RH y T explican 66 % de la mejora total y ambas componentes de viento también aportan. En viento fuerte, S02 tiene RMSE de rapidez 2.835 m/s y de ángulo 23.21°. El resultado orienta la especialización termodinámica si se confirma en otro fold.

**S02 exterior F2: 0.412142, −0.000701 vs S00 (IC95 % [−0.004250,+0.002664]).** La ligera ventaja interna no se trasladó al reajuste. RMSE RH/T/U/V 10.1565/1.0507/1.7708/1.6301. Sesgo +0.6447/−0.0637/−0.1444/−0.0234. Reajuste a 19 épocas en 728.1 s de CPU. [Reajuste S02 F2](../../../.local-runs/phase08b-session7-neural/F2/S02/refit.json)

**S02 exterior F1: 0.518569, +0.003240 vs S00 (IC95 % [+0.001845,+0.005086]).** RMSE RH/T/U/V 7.9810/0.8525/1.5090/1.3250. Sesgo −0.1315/−0.0687/−0.0305/+0.0007. Reajuste a 18 épocas en 355.4 s CPU. S02 mejora dos de tres folds, con efecto prioritario solo en F3. [Reajuste S02 F1](../../../.local-runs/phase08b-session7-neural/F1/S02/refit.json)

En F3, UV8-UTC + 25 % de S02 obtiene 0.481727 (+0.004463, IC95 % [+0.001017,+0.007108]). Sustituir E04 por S02 con los mismos pesos UTC obtiene 0.480492 (+0.003228, IC [+0.001817,+0.004153]). Añadir 50 % obtiene +0.002252 con IC que cruza cero. Se verificó paridad de UV8-UTC con los pesos históricos de F1/F2. Conservar la adición de 25 % y la sustitución para el mismo contraste en F2. La ventaja competitiva sigue pendiente de transferencia y semillas adicionales. [Mezclas fijas con S02](../../../.local-runs/phase08b-session7-neural/F3/S02-UV8-UTC.json)

En F2, añadir S02 al 25 % cambia −0.001567 (IC95 % [−0.002315,−0.000889]). Al 50 % cambia −0.006146 (IC [−0.007788,−0.004642]). Sustituir E04 cambia −0.000171 (IC [−0.000590,+0.000195]). Mantener UV8-UTC sin reemplazo. Las pruebas de S02 muestran complementariedad dependiente del fold. [Mezclas F2 y matriz Q](../../../.local-runs/phase08b-session7-neural-mixes/F2.json)

La pérdida half15 concentra el 48.5 %, 44.8 % y 50.5 % del peso de reajuste en los últimos 15 días de F1–F3. El N efectivo de reajuste es 668.3/834.0/935.8 horas. En F3 la mediana del peso es 0.0905 y el mínimo 0.00818. Estas cifras describen el calendario de ponderación. La evidencia de efecto predictivo y estabilidad del gradiente queda en los contrastes S00/S04 y S02/S03. [Calendario](../../../.local-runs/phase08b-session7/weighted-loss-schedule.json)

En selección interna de F3, S03 seleccionó época 16 con Skill 0.484956, casi igual a S02 (0.484890). En época 25, MSE ponderada global 0.47833 y MSE uniforme 0.61283. El máximo de norma de gradiente durante las 25 épocas fue 3.437 y en la última fue 0.592. Selección en 1.209,4 s CPU. El contraste exterior figura abajo. S02 en F2 seleccionó época 19 (0.543995 vs 0.540446 de S00 interno). [Curvas S03](../../../.local-runs/phase08b-session7-neural/F3/S03/selection.jsonl) · [Selección S02 F2](../../../.local-runs/phase08b-session7-neural/F2/S02/selection.json)

**S03 exterior F3: 0.443772, −0.011730 vs S02** (IC95 % [−0.018951,−0.003144]). Frente a S00 suma +0.004087, con IC [−0.000962,+0.008087]. La ponderación half15 empeoró la generalización al añadirla al baseline half15. RMSE RH/T/U/V 10.3789/0.9789/1.6782/1.4925 y sesgo +1.9998/+0.0470/−0.0075/−0.1132. Reajuste de 16 épocas en 934.5 s CPU y pico RAM 1.20 GB. S04 mide la ponderación con baseline original y conserva su contraste pendiente. [Reajuste S03](../../../.local-runs/phase08b-session7-neural/F3/S03/refit.json) · [Contraste S03/S02](../../../.local-runs/phase08b-session7-neural/F3/S03-vs-S02.json)

[Curvas de pérdida y gradiente S03](../../../.local-runs/phase08b-session7-neural/F3/S03/curvas-ponderacion.png)

**S04 exterior F3: 0.438621, −0.001063 vs S00** (IC95 % [−0.012385,+0.009055]). S03 supera S04 por +0.005150 con IC [−0.007763,+0.016623]. RMSE RH/T/U/V de S04 9.7862/0.9935/1.7223/1.5351 y sesgo +0.9071/+0.0650/−0.0250/−0.0586. La selección interna de 16 épocas se recuperó tras el reinicio y se reutilizó sin repetirla. Reajuste medido de 866.7 s en CPU. En su última época, MSE ponderada global 0.54608, uniforme 0.68034, máximo de norma del gradiente 0.852. La prueba de ponderación half15 carece de ganancia exterior demostrada en ambos baselines. [Reajuste S04](../../../.local-runs/phase08b-session7-recovery/F3/S04/refit.json) · [Contraste S03/S04](../../../.local-runs/phase08b-session7-neural/F3/S03-vs-S04.json)

**S01 exterior F3: 0.452047, +0.012362 vs S00** (IC95 % [+0.002507,+0.018582]). RMSE RH/T/U/V 10.1327/0.9464/1.6746/1.4793 y sesgo −1.3312/+0.1440/−0.1181/−0.0639. Selección interna 0.479015, época 20. Selección y reajuste en 1.068,0 y 615,9 s, respectivamente, con pico de reajuste 1.20 GB. S02 mantiene el mejor Skill de la matriz F3. Se inició el contraste de S01 en F1/F2 por superar +0.010 en F3. [Reajuste S01](../../../.local-runs/phase08b-session7-neural/F3/S01/refit.json) · [Matriz de contrastes F3](../../../.local-runs/phase08b-session7-neural-comparisons/F3.json)

En F3, añadir S01 al 25 % a UV8-UTC gana +0.005234 (IC95 % [+0.001001,+0.008291]). Sustituir E04 aporta +0.003557 (IC [+0.001760,+0.004687]) y añadir S01 al 50 % da +0.002662 con IC que cruza cero. Se conserva el mismo contraste para F2. [Mezclas S01 y momentos de error](../../../.local-runs/phase08b-session7-neural-mixes-S01/F3.json) · [Curvas reales de la matriz F3](../../../.local-runs/phase08b-session7-neural/F3/curvas-matriz-F3.png)

Etapa estadística 18.4/28.0/27.1 s de pared por fold y pico de proceso hasta 1.47 GB. En CPU con entrenamiento concurrente, diez lotes de 32 horas de F3 tras calentamiento dan p50/p95 de 879/1.016 ms para SR02 y 907/989 ms para SK02. Incluyen preparación de características, solución y decodificación con la representación residual ya ajustada. El alcance excluye carga de bundles y latencia de ensemble. PyTorch 2.15.0+cpu, CUDA indisponible. Quedan pendientes latencia neuronal y tamaño de nuevos bundles definitivos. Se usaron solo los cortes de desarrollo. 08B permanece abierta y los ensayos estadísticos no demuestran una mejora de magnitud competitiva. [Latencia](../../../.local-runs/phase08b-session7-latency/F3.json) · [Hipótesis](../../research/HYPOTHESES.md#08b--hipótesis-estacionales)

### Ablaciones y descomposición adicionales

Ridge 0.30n mejora el control original SR00 en +0.016541/+0.011549/+0.006950. A igual alpha 0.30n, half15 cambia el Skill en −0.000104/+0.001501/+0.003325 y el IC excluye cero solo en F2. days30 cambia −0.000693/+0.000207/+0.002243, con IC que cruzan cero en los tres cortes. La mejora de regularización se mide aparte del efecto estacional. [Ridge 0.30n](../../../.local-runs/phase08b-session7-ridge30)

La primera ablación recalculó el control 0.30n que ya estaba archivado. Se verificó igualdad exacta de Skill en los tres folds y el ejecutor ahora carga el control histórico con verificación de alpha y timestamps.

En F2, el descenso del MSE de RH con days30 se descompone en 2.80 por reducción de sesgo cuadrático y 15.34 por reducción de varianza. En F3 son 39.63 y 38.81. En T la varianza explica 0.156 de 0.170 K² en F2 y 0.482 de 0.500 K² en F3.

En el tercil bajo de elevación, days30 reduce RMSE RH/T en 1.695 puntos/0.158 K en F2 y 6.139 puntos/0.453 K en F3. En F3 reduce RMSE de U/V fuerte de 3.834/3.102 a 3.560/2.473 m/s. El diagnóstico adicional desglosa rapidez, ángulo y periodo. [Rapidez, dirección y periodo](../../../.local-runs/phase08b-session7-diagnostics)

### Reproducción privada

Ejecutar con el Python de `.venv` desde la raíz. Usar un destino local nuevo en cada invocación. Los comparadores históricos requieren los archivos de la sexta sesión.

```powershell
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-mix --ensembles-from .local-runs/phase08b-session7-repro
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-causal --causal
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-ridge30 --ridge30
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-diag --diagnostics-from .local-runs/phase08b-session7-repro
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-latency --latency
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-neural --neural S02 S03 S04 S01 --fold F3
```

Verificación técnica: 20 pruebas de unittest, chequeo sintético de hueco, fallback y N efectivo, cotejo SHA-256 de los insumos de desarrollo y los tres CSV públicos. El protocolo conserva el horizonte OneCycle. Se interrumpe por pérdidas o gradientes no finitos, y la decisión de confirmar un brazo usa toda su trayectoria y reajuste, sin descartar arquitecturas con dos épocas.

Perfil de la arquitectura E04: p50/p95 de 488/635 ms para 32 horas, con entradas preparadas, decodificación half15 y entrenamiento concurrente en CPU. La prueba usó pesos sin ajustar para medir el costo computacional de la arquitectura. La estimación del costo de añadir S02 requiere sumar su ejecución al ensemble y cotejar de extremo a extremo. [Perfil de arquitectura](../../../.local-runs/phase08b-session7-latency/E04-architecture-F3.json)

En F1, B + 25 % de S02 gana +0.001357 (IC95 % [+0.000655,+0.001883]). Sustituir E04 en B gana +0.000329 (IC [+0.000097,+0.000617]). La mezcla al 50 % da −0.000263 y su IC cruza cero. UV8-UTC se compara solo en F2/F3 bajo transferencia cronológica. [Mezclas F1](../../../.local-runs/phase08b-session7-neural-mixes-F1/F1.json)

Inventario de UV8-UTC congelado: 129.49 MB sumando los siete directorios de bundles existentes, de los cuales 119.55 MB pertenecen al bundle estadístico y 3.57 MB a los seis archivos neuronales de pesos. Tamaños medidos en disco, con metadatos locales incluidos en el total. Los candidatos adaptativos de desarrollo aún carecen de bundle de producción.

Por antigüedad del corte de reajuste en F3, S02 frente a S00 gana +0.02720, +0.01419 y +0.00477 en los tramos de 0–5, 5–10 y 10–15 días. S03 frente a S02 pierde −0.02491, −0.00619 y −0.00133 en esos tramos. Las diferencias describen tres intervalos del mismo fold. [Skill y RMSE por tramo](../../../.local-runs/phase08b-session7-neural/F3/forecast-age.json)

### Confirmación y recomendación de séptima sesión

| Candidato | F1 | F2 | F3 |
| --- | ---: | ---: | ---: |
| S00 · E04 original | 0.515330 | 0.412843 | 0.439685 |
| S01 · days30 | 0.516073 | 0.404613 | 0.452047 |
| S02 · half15 | 0.518569 | 0.412142 | 0.455502 |
| S03 · half15 y pérdida ponderada | — | — | 0.443772 |
| S04 · original y pérdida ponderada | — | — | 0.438621 |

S01 quedó +0.000744 en F1 (IC95 % [−0.001570,+0.002936]) y −0.008230 en F2 (IC [−0.011371,−0.005663]). Reajustes a 18/19 épocas en 362.1/403.1 s de CPU. En F2, añadir S01 al 25 % resta −0.002666 a UV8-UTC (IC [−0.003692,−0.001789]), y sustituir E04 resta −0.000565 (IC [−0.000960,−0.000223]). La mezcla al 50 % pierde −0.008896. [Reajuste F1](../../../.local-runs/phase08b-session7-neural/F1/S01/refit.json) · [Reajuste F2](../../../.local-runs/phase08b-session7-neural/F2/S01/refit.json) · [Mezclas F2](../../../.local-runs/phase08b-session7-neural-mixes-S01-F2/F2.json)

La señal estacional es clara en el baseline y aprovechable por E04 en ciertos periodos. half15 es el mejor candidato individual de la matriz F3 y favorece también F1. Ambas mezclas neuronales invierten el signo entre F2 y F3. Kernel-half15 conserva una ganancia reproducida y marginal en el ensemble. La climatología causal estadística aporta una hipótesis prometedora para F3 y pierde en F1. Se mantienen pendientes las especializaciones vectorial y RH/T, S05/S06 neuronales, semillas adicionales y ampliación de pesos por falta de transferencia suficientemente estable. La matriz inicial se completó en CPU tras recuperar la selección de S04. F1–F3 son desarrollo reutilizado. El holdout final y test quedaron fuera. No se entrenaron variantes de producción ni se generaron envíos. **Recomendación: usar el UV8-UTC congelado.** La fase 08B sigue abierta para revisión.

