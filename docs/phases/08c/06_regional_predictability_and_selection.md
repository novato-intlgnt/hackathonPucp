# 08C · Sesión 06 — Predictibilidad regional y selección eficiente

**08C abierta · En revisión del equipo.**

## Resultado competitivo y conciliación

SK02 conserva **0.47994 público confirmado** y UV8-UTC **0.47867** como respaldo. Se encontraron completos RG00, EF01/EF02, C03/F1, mezclas F1 y los reajustes de semilla 1. Se reutilizaron los artefactos y registros de sesión 05.

| Mezcla histórica | F2 | F3 | Skill agregado | Δ frente a M00 | IC95 % de 3 días |
| --- | ---: | ---: | ---: | ---: | --- |
| M03 semilla 0 | 0.443790 | 0.491014 | 0.459074 | +0.005866 | [+0.004514, +0.007172] |
| M03 semilla 1 | 0.441669 | 0.492005 | 0.457947 | +0.004740 | [+0.002825, +0.006455] |

Ambas semillas cumplen la puerta de desarrollo (+0.002 agregado, ganancia en ambos folds e IC agregado positivo). F1–F3 son desarrollo reutilizado. Las semillas miden estabilidad de inicialización. El holdout de junio ya fue consultado históricamente y quedó excluido, igual que test y leaderboard para selección. [Semilla 0](../../../.local-runs/phase08c-session5-mixes-F2F3/F2-F3.json) · [Semilla 1](../../../.local-runs/phase08c-session5-mixes-seed1/F2-F3.json)

C02/F1 completó con Skill individual **0.504891** y C03/F1 con **0.506966**. Con clipping común, M00/M01/M02/M03 obtuvieron **0.532280/0.537783/0.537674/0.538700**. M03 gana **+0.006419**, IC95 % **[+0.005080, +0.007526]**, sobre **B + Z06**, control histórico de F1. Reconstruir solo los miembros faltantes con origen cronológico compatible si el equipo requiere un contraste exacto SK02 + Z06 en F1. La decisión actual conserva la evidencia de la receta en F2/F3. [C03/F1](../../../.local-runs/phase08c-C03-F1-cpu-s0/F1.json) · [F1](../../../.local-runs/phase08c-session5-mixes-F1/F1.json)

## Costo residente

| Variante | F2 p50 (ms) | F3 p50 (ms) |
| --- | ---: | ---: |
| M00 | 107.93 | 151.33 |
| M01 | 128.08 | 185.26 |
| M02 | 128.59 | 185.03 |
| M03 | 149.07 | 225.08 |
| Z06 compartido a 00 UTC | 1.31 | 1.35 |

CPU FP32, cuatro hilos, batch 1, 96 observaciones por variante y régimen. M02 reduce **13.7 %/17.8 %** la mediana total frente a M03. En el perfil marginal con SK02/Z06 precalculados, M02 cuesta 22.01/25.29 ms y M03 46.60/43.64 ms. Los bundles residentes del perfil se usaron para medir tiempo. La precisión exterior procede de los artefactos cronológicos. Conservar **M03** como candidato competitivo y **M02** como alternativa eficiente. [Perfil residente](../../../.local-runs/phase08c-session5-batch1.json) · [Protocolo y paridad](05_regional_local_reconstruction.md#perfil-conjunto-batch-1-con-modelos-residentes)

## RAL-Lite

| Modelo | Lags / canales | F2 | F3 | Δ agregado frente a E04 | IC95 % de 3 días |
| --- | --- | ---: | ---: | ---: | --- |
| E04 | 3 / 64 | 0.412843 | 0.439685 | — | — |
| EF01 | 8 / 64 | 0.410350 | 0.418005 | −0.008768 | [−0.017298, −0.000051] |
| EF02 | 8 / 48 | 0.414982 | 0.417192 | −0.005896 | [−0.015996, +0.003066] |

IC cotejados en el JSON original. Fallan ambos la puerta de −0.002 y el límite de +1 % de RMSE intenso por canal y fold. En F3 EF02 aumenta U/V intenso **3.8 %/9.5 %**. Reduce parámetros **21.8 %** y MAC convolucionales **40.1 %**. La p50 de E04 es 8.92/9.14 ms y la de EF02 8.53/9.17 ms. EF02 frente a EF01 gana **+0.004632** en F2 y pierde **−0.000813** en F3. Los lags y el ancho cambian en el contraste EF02–E04. Falta la celda de tres lags y 48 canales para aislar la interacción. Conservar E04. Reservar esa celda para un objetivo concreto de latencia basado en perfiles. REF01 mantiene su rol de referencia de alta capacidad, con Skill exterior pendiente y ejecución independiente condicionada a GPU autorizada y presupuesto. [IC y viento](../../../.local-runs/phase08c-session5-compact-review/F2-F3.json)

## RG00 · Cuánto aporta GFS contemporáneo

Criterio de aceptación de sesión 05. Reducir MSE frente al GFS proyectado en ambos folds y canales, con IC pareado y diagnóstico a 24 km e intenso. Los JSON verifican 40 grupos ocupados (181 celdas GFS sin objetivo), 509/748 horas de ajuste y 239/120 horas oficiales de evaluación. Ambos Ridge eligieron penalización 10 entre 0.1, 1 y 10. Se conservaron GFS contemporáneo completo, interceptos UTC, normalización y selección interna cronológicas y escalas oficiales U/V. El soporte cuenta grupos por igual. La métrica Skill de competición se reserva para la grilla fina de cuatro canales.

| Fold | Brazo | RMSE regional U/V | Reducción MSE regional U/V | MSE a 24 km U/V | RMSE intenso regional U/V |
| --- | --- | --- | --- | --- | --- |
| F2 | GFS proyectado | 1.482 / 1.566 | referencia | 1.336 / 1.671 | 2.933 / 2.598 |
| F2 | A · Ridge directo | 1.589 / 1.390 | −15.0 % / +21.2 % | 1.388 / 1.082 | 2.327 / 1.915 |
| F2 | B · corrección sobre GFS | 1.605 / 1.390 | −17.3 % / +21.2 % | 1.406 / 1.091 | 2.349 / 1.911 |
| F2 | C · climatología UTC | 1.355 / 1.089 | +16.4 % / +51.6 % | 1.291 / 0.750 | 2.424 / 1.675 |
| F3 | GFS proyectado | 1.561 / 1.551 | referencia | 1.521 / 1.654 | 2.880 / 2.384 |
| F3 | A · Ridge directo | 1.412 / 1.241 | +18.2 % / +36.0 % | 1.089 / 0.915 | 1.756 / 1.423 |
| F3 | B · corrección sobre GFS | 1.415 / 1.239 | +17.9 % / +36.1 % | 1.090 / 0.909 | 1.746 / 1.426 |
| F3 | C · climatología UTC | 1.536 / 1.153 | +3.3 % / +44.7 % | 1.892 / 0.812 | 3.078 / 1.935 |

Los IC95 % de 3 días miden MSE de GFS menos MSE del brazo. Los bloques de 1 y 5 días conservan el mismo patrón de signos.

| Fold | Brazo | IC regional U | IC regional V | IC a 24 km U | IC a 24 km V |
| --- | --- | --- | --- | --- | --- |
| F2 | A | [−0.561, +0.341] | [−0.091, +0.748] | [−0.173, +0.481] | [+0.070, +0.753] |
| F2 | B | [−0.633, +0.338] | [−0.119, +0.753] | [−0.203, +0.474] | [+0.060, +0.744] |
| F2 | C | [+0.150, +1.160] | [+0.554, +1.395] | [−0.178, +0.838] | [+0.255, +1.021] |
| F3 | A | [+0.202, +0.715] | [+0.745, +1.055] | [+0.241, +0.632] | [+0.678, +0.883] |
| F3 | B | [+0.198, +0.714] | [+0.733, +1.066] | [+0.243, +0.636] | [+0.674, +0.899] |
| F3 | C | [−0.435, +0.920] | [+0.540, +1.243] | [−0.935, +0.751] | [+0.173, +0.950] |

A y B mejoran viento intenso en ambos folds. C gana en V en ambos, pero pierde en U intenso de F3. A 00 UTC el GFS proyectado domina a los tres brazos en U/V en ambos cortes (MSE U/V 0.096/0.076 en F2 y 0.096/0.084 en F3). A las 21 UTC, A baja MSE regional frente a GFS de 4.628/4.240 a 3.495/2.932 en F2 y de 5.149/4.419 a 2.176/1.908 en F3. A las 03 UTC, U empeora con A en ambos cortes. La tabla completa de 8 UTC, umbrales de viento y bloques de 1/3/5 días está en los JSON. [F2](../../../.local-runs/phase08c-session5-rg00/F2.json) · [F3](../../../.local-runs/phase08c-session5-rg00/F3.json)

### Descomposición fina

Para cada grupo ocupado, P promedia con pesos uniformes e I replica el promedio. Por construcción PI = Id y cada grupo del residual local Y − I(P(Y)) suma cero. Con el producto interno no ponderado de la malla fina, el error I(Ĝ − P(Y)) es ortogonal al residual local. El término cruzado archivado en los ocho pares brazo–fold tiene magnitud menor de 1.5 × 10⁻¹⁶ (m/s)² por canal. El MSE total es suma del regional replicado y el local. La réplica pondera por número de celdas del grupo. La banda de 24 km aplica suavizado en la malla fina de ocho celdas con bordes reflejados. La agrupación por vecino GFS define un soporte geográfico. Una máscara o ponderación distinta requiere medir su propio término cruzado.

| Fold | Brazo | MSE regional replicado U/V | MSE local U/V | MSE total U/V |
| --- | --- | --- | --- | --- |
| F2 | GFS | 1.877 / 2.424 | 3.906 / 3.214 | 5.784 / 5.638 |
| F2 | A | 2.086 / 1.643 | 3.906 / 3.214 | 5.993 / 4.857 |
| F2 | B | 2.116 / 1.651 | 3.906 / 3.214 | 6.022 / 4.865 |
| F2 | C | 1.686 / 1.102 | 3.906 / 3.214 | 5.593 / 4.316 |
| F3 | GFS | 2.116 / 2.397 | 4.400 / 3.354 | 6.516 / 5.750 |
| F3 | A | 1.688 / 1.413 | 4.400 / 3.354 | 6.088 / 4.767 |
| F3 | B | 1.695 / 1.406 | 4.400 / 3.354 | 6.094 / 4.760 |
| F3 | C | 2.327 / 1.163 | 4.400 / 3.354 | 6.727 / 4.517 |

I(P(Y)) privilegiado tiene MSE regional cero y RMSE fino U/V **1.976/1.793** en F2 y **2.098/1.831** en F3. La primera columna numérica mide la brecha restante de MSE fino frente a ese diagnóstico, cuya representación requiere el WRF real. La brecha geométrica no cuantifica por sí sola señal recuperable desde GFS.

**Decisión regional.** Caso parcial. Conservar C como referencia estadística para **V regional** y A como referencia simple para diagnóstico de viento intenso y transferencia. El Ridge no alcanza la puerta multicanal y C supera a A/B en V regional en ambos cortes. Mantener la receta competitiva por ahora. Aplazar RG01 hasta localizar error estructurado reproducible frente a climatología y GFS con el mismo soporte. Examinar primero cambios de UTC/intensidad entre prefijos y el bloque, y cruce de procedencia GFS–WRF. RG02 queda condicionado a evidencia incremental en V frente a E04 con un único peso preespecificado. RG03 queda aplazado hasta acreditar utilidad fina del estado estimado. Si se activa, usar E04, ajuste conjunto y Ĝ tanto en entrenamiento como en inferencia. Exposición, PySR y restricciones generales permanecen aplazados.

## Producción SK02 + Z06

| Puerta | Estado y comprobación |
| --- | --- |
| Elegibilidad competitiva | Insumos de fuente oficial según hashes locales y diseño Z06. Falta que el equipo coteje Rules, Data y Evaluation autenticados con las bases v1.3, la versión de los cuatro archivos, la máscara, denominadores, cuotas y publicación de derivados. La consulta pública de esta sesión no recuperó texto autenticado. |
| Disponibilidad operacional | Confirmar ciclo, emisión, horizonte y disponibilidad a la hora de decisión de los campos con validez 00 UTC, y si el GFS operativo ofrece una entrada equivalente. El NPZ acredita validez. Se verificaron en esta sesión los hashes de train, static, test, plantilla y CSV SK02 congelado. El cotejo de test fue solo de hash. |
| Explicación científica | El mínimo de error GFS a 00 UTC está medido. La causa física exacta es una pregunta independiente. |
| Autorización | Generación local condicionada a cierre del cotejo y constancia de aprobación del equipo. Conciliar por separado nombre, ID y huella de SK02 remoto cuando estén disponibles. |
| Generación local | Pendiente. Usar el exportador Z06 y el SK02 definitivo con SHA-256 registrado. Ajustar con horas 00 UTC del train oficial y sustituir solo esas horas. Verificar exactamente 646800 IDs, 264 instantes y 2450 celdas por instante, unicidad, orden de plantilla, orientación sur–norte y oeste–este, RH en %, T en K, U/V en m/s, clipping RH, finitud y redondeo a tres decimales. |
| Paridad | Pendiente. Comparar texto de las filas fuera de 00 UTC contra SK02 y verificar recarga del CSV completo. Repetir exportación desde un ajuste limpio y comparar SHA-256 antes de congelar. |
| Envío | Pendiente de aprobación explícita y envío manual por el equipo. |

Consulta preparada para los organizadores. «¿Pueden confirmar la versión oficial de los archivos y la métrica de Evaluation, si se admite un Ridge entrenado solo con los datos oficiales y activado a las 00 UTC, y qué estadísticas o bundles derivados podemos publicar para reproducirlo? ¿Qué ciclo, emisión, horizonte y disponibilidad tienen GFS y WRF en ese régimen?» [Auditoría anterior](../../phases/08_final_evaluation.md#reglas-y-procedencia) · [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Exportador](../../../experiments/phase08b_z06.py) · [Registro](../../../experiments/submissions.json)

## Promedio de semillas

MS0 y MS1 son M03 con semillas 0 y 1. MS2 conserva 75 % SK02 y 12.5 % por arquitectura RAL, dividido en 6.25 % por semilla y arquitectura. Se aplicó Z06 al final con clipping común. Se verificaron fechas y métricas archivadas de los miembros y controles. Skill agregado calculado desde SSE de las 879550 celdas oficiales por canal. Los JSON incluyen IC pareados de 1/3/5 días.

| Variante | F2 con clipping | F3 con clipping | Agregado |
| --- | ---: | ---: | ---: |
| MS0 | 0.443813 | 0.491022 | 0.459092 |
| MS1 | 0.441690 | 0.492014 | 0.457965 |
| MS2 | 0.443176 | 0.492230 | 0.459043 |

| Δ MS2 | F2 | F3 | Agregado | IC95 % agregado, 3 días |
| --- | ---: | ---: | ---: | --- |
| vs. M00 | +0.004599 | +0.008392 | +0.005799 | [+0.004192, +0.007265] |
| vs. MS0 | −0.000637 | +0.001208 | −0.000048 | [−0.000661, +0.000659] |
| vs. MS1 | +0.001486 | +0.000216 | +0.001079 | [+0.000502, +0.001604] |

Correlación Pearson de errores por canal RH/T/U/V en horas oficiales fuera de 00 UTC.

| Par | F2 | F3 |
| --- | --- | --- |
| MS0–MS1 | .996/.997/.997/.997 | .993/.995/.995/.995 |
| C02, semillas 0–1 | .892/.927/.916/.915 | .817/.862/.857/.874 |
| C03, semillas 0–1 | .898/.918/.912/.922 | .826/.878/.852/.865 |

MS2 duplica los forwards RAL fuera de 00 UTC, de dos a cuatro. Los dos forwards adicionales costarían aproximadamente otro par C02/C03, del orden de **44–47 ms marginales** en el perfil archivado. El costo de MS2 es una estimación, con Z06 compartido a 00 UTC. La ganancia frente a MS1 no compensa el costo porque MS2 no mejora el agregado frente a la receta original. Mantener la semilla 0 preexistente como receta, con semilla 1 como comprobación de estabilidad. [Agregado](../../../.local-runs/phase08c-session6-selection/F2-F3.json)

## Eliminación individual y sustitución por canal

Se omitió un miembro a la vez, en los cuatro canales o por bloque RH/T y U/V. Para los constituyentes SK02, se renormalizó su submezcla por UTC y canal preservando el peso externo de SK02 en M03. Para C02/C03, se renormalizaron los dos pesos restantes de M03. Z06 y clipping fueron comunes. Cada variante conserva fechas y la misma malla, horas y denominadores oficiales. El análisis por canal mide sustitución por la combinación restante, cuyo costo solo cae si se puede omitir el modelo completo. F1 usa B y su Kernel histórico sin W01/W02. F2/F3 usan SK02 con su Kernel especializado y los especialistas de viento.

| Miembro omitido | M00 Δ F2 / F3 | M03 Δ F2 / F3 |
| --- | --- | --- |
| E04 | +0.000358 / +0.001129 | +0.000391 / +0.000787 |
| E04 calibrado | −0.001543 / −0.002471 | −0.000703 / −0.000920 |
| CNN dilatada | −0.000309 / +0.001617 | −0.000123 / +0.001182 |
| U-Net histórica | −0.002019 / +0.000215 | −0.001151 / +0.000262 |
| Ridge EOF | −0.005421 / −0.010521 | −0.003921 / −0.007149 |
| Kernel SK02 | +0.003051 / −0.000013 | +0.002310 / +0.000088 |
| W01 | −0.000517 / −0.000416 | −0.000323 / −0.000288 |
| W02 | −0.000752 / −0.000530 | −0.000508 / −0.000340 |
| C02 | — | −0.002043 / −0.002303 |
| C03 | — | −0.001815 / −0.002868 |

Ridge EOF es el miembro con mayor aporte marginal en ambos cortes y ambos bloques de variables. W01/W02 aportan en U/V. C02/C03 aportan ambos en M03 y muestran beneficios complementarios en RH/T y U/V. La calibración de E04 aporta principalmente RH/T. La U-Net y la dilatada ayudan en RH/T de F2. La dilatada podría omitirse para U/V, con Δ positivo pequeño y pareado en F2/F3, pero conservando su ejecución para RH/T. Quitar E04 de M03 gana retrospectivamente en F2 y F3, con IC95 % **[+0.000058, +0.000737]** y **[+0.000375, +0.001030]**. En F1, el mismo cambio perjudica la mezcla con B (−0.001215). Su aporte depende del contexto y E04 se conserva como núcleo compacto. La redundancia observada de E04, dilatada, U-Net o Kernel es específica de la mezcla y el periodo.

La regla de selección eligió en F2 la mayor mejora entre las variantes con límite inferior positivo del IC de 3 días. Aplicada en F3 con pesos cronológicos históricos congelados, eligió Kernel fuera de todos los canales en M00 (F3 **−0.000013**, IC [−0.002931, +0.002506]) y fuera de RH/T en M03 (**+0.000212**, IC [−0.000558, +0.000673]). Los dos IC cruzan cero con 1/3/5 días. La regla es cronológica, con pesos base ajustados en F1 para F2 y en F1/F2 para F3. Los tres bloques ya se usaron en desarrollo. Ninguna de las dos políticas supera la prueba de transferencia. Conservar miembros y pesos competitivos por ahora. [F1](../../../.local-runs/phase08c-session6-selection/F1.json) · [F2](../../../.local-runs/phase08c-session6-selection/F2.json) · [F3](../../../.local-runs/phase08c-session6-selection/F3.json) · [Transferencia](../../../.local-runs/phase08c-session6-selection/F2-F3.json)


### Costo de omitir una red

Se midió M03 sin E04 porque la ablación retrospectiva favoreció esa variante en F2/F3. El runner omite el forward de E04 por completo y renormaliza SK02 por UTC y canal. CPU residente de cuatro hilos, batch 1, 96 consultas medidas por fold y variante, con el control intercalado en la misma corrida. El cotejo numérico usó la mezcla equivalente y tolerancia absoluta de 0.0002.

| Fold | M03 p50 / p95 (ms) | M03 sin E04 p50 / p95 (ms) | Ahorro p50 |
| --- | ---: | ---: | ---: |
| F2 | 229.07 / 254.74 | 215.80 / 253.71 | 5.8 % |
| F3 | 237.75 / 285.11 | 222.53 / 263.15 | 6.4 % |

El ahorro mide latencia total fuera de 00 UTC en este replay. Las cifras absolutas se comparan con el control de la misma corrida. La ablación se conserva como opción de costo para revisión y su Skill sigue siendo retrospectivo. [Perfil](../../../.local-runs/phase08c-session6-profile.json) · [Runner](../../../experiments/phase08c_batch1_profile.py)

## Recomendación competitiva

Mantener M03 como candidato de desarrollo y M02 como alternativa eficiente. Conservar SK02 como resultado público principal y UV8-UTC de respaldo. SK02 + Z06 es el siguiente candidato de generación local cuando el equipo cierre las puertas indicadas. Conservar E04 y la combinación actual de especialistas. La señal de V regional justifica un diagnóstico acotado frente a climatología antes de invertir en RG01–RG03.

Pasaron 24 pruebas unitarias, comprobaciones del evaluador de omisión, paridad de métricas y fechas de predicciones archivadas, paridad del perfil y el cotejo de hashes y enlaces. Sin entrenamiento adicional, sin commit nuevo. HEAD `697dcf8`. Queda pendiente la revisión del equipo.
