# 08C · Sesión 04 — Operadores meteorológicos y consolidación competitiva

**08C abierta · Desarrollo F1–F3 · Revisión del equipo pendiente.**

Se recuperaron los informes 00, 01, 02, 04, 05, 06 y 07 de la revisión estratégica y las sesiones 02 y 03 de 08C. Las dos copias indicadas de RQ se trataron como un solo documento. Se reutilizaron las predicciones alineadas y el control Z06 archivado. La sesión conserva SK02, UV8-UTC y los candidatos anteriores.

## Estado público y producción

La captura aportada por el equipo confirma **0.47994** para `submission_phase08b_UV8_UTC_SK02.csv`, mejor resultado público confirmado del equipo. UV8-UTC **0.47867** queda como respaldo. **0.53397** es una referencia histórica. La brecha es **0.05403**, el **10.39 %** del error normalizado de SK02. El hash local comprobado es `9abac62500cb114f76f3f4c960e5d75fe2c6535c425fc4c3fc12a96188da10cc`. ID del envío, fecha de carga y hash remoto pendientes de acceso autenticado. [Registro](../../../experiments/submissions.json)

**SK02 + Z06 sigue primero para producción.** La receta existente conserva SK02 fuera de 00 UTC y reemplaza las cuatro variables a 00 UTC con Ridge por celda, 20 predictores GFS contemporáneos (cuatro esquinas e interpolado), intercepto y penalización 1, entrenado sobre 00 UTC. La reproducción de las métricas de Z06 en F2/F3 pasó con tolerancia absoluta 1e−7. El exportador fija SHA-256 de los insumos y de ambos CSV base, coteja orientación, completa la malla de 264 horas × 2.450 celdas y comprueba en la recarga igualdad textual fuera de 00 UTC. El CSV local SK02 existente pasó orden, IDs únicos, finitud, RH 0–100 %, T 263.459–299.647 K, U −15.956–10.598 m/s y V −15.841–10.577 m/s. [Exportador](../../../experiments/phase08b_z06.py) · [Cotejo local](../../../.local-runs/phase08c-session4-production-audit.json)

La instrucción autoriza la generación local de forma condicional. Las bases archivadas v1.3 §7c/d limitan distribución entre equipos y exigen insumos oficiales y reproducibilidad. El cotejo de la versión autenticada sigue pendiente. Los NPZ registran hora de validez y carecen de emisión y disponibilidad. Falta acreditar la procedencia operativa de 00 UTC y la paridad de recarga del nuevo candidato. Por estas puertas, la sesión no generó CSV Z06 ni envió a Kaggle. M03 requiere revisión de evidencia, entrenamientos definitivos y autorización para producción. [Bases archivadas](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view) · [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules)

## M03 y costo marginal

La comparación mantiene 75 % de la referencia y 25 % de RAL, con pesos congelados y Z06 aplicado al final. En F1 la referencia disponible es **B histórico**. Se verificó la paridad de B + Z06 contra el informe archivado. La cola CPU usa C02/C03 originales con L01, batch 16, semilla 0 y búsqueda interna en épocas 25–30. C02 seleccionó la época 30 e inició su reajuste. C03 y el contraste de la mezcla siguen pendientes de finalización. La validación exacta de M03 sobre SK02 en F1 requeriría además reconstruir el ensemble de producción con origen cronológico equivalente. [Selección C02](../../../.local-runs/phase08c-C02-F1-cpu-s0/selection.json) · [Runner](../../../experiments/phase08c_session2.py) · [Configuración](../../../experiments/configs/phase08c.json)

| Variante | F2 | F3 |
| --- | ---: | ---: |
| M00 · SK02 + Z06 | 0.438530 | 0.483821 |
| M01 · 25 % C02 | 0.442988 | 0.488999 |
| M02 · 25 % C03 | 0.442808 | 0.490253 |
| M03 · 12.5 % C02 + 12.5 % C03 | **0.443790** | **0.491014** |
| M03 con C03-S | 0.442630 | 0.490943 |

M03 ganó **+0.005260/+0.007194** frente a M00, IC95 % de tres días **[+0.004055, +0.006573] / [+0.003942, +0.009760]**. Mejoró las cuatro variables en ambos folds (RMSE RH/T/U/V de 9.5086/0.9581/1.7119/1.5586 y 9.2240/0.8738/1.5520/1.3976). Frente a M01/M02, solo el IC de tres días frente a M01 en F3 quedó enteramente por encima de cero. M02 queda a +0.000982/+0.000761 de la ganancia adicional de M03, con un miembro menos. M03 conserva el mejor Skill observado. [F2](../../../.local-runs/phase08c-session4-m03-paired/F2.json) · [F3](../../../.local-runs/phase08c-session4-m03-paired/F3.json)

Al sumar SSE y conteos de los dos folds, M03 obtiene **0.459074**, Δ **+0.005866**, IC95 % de tres días **[+0.004514, +0.007172]**. El análisis conserva el tratamiento histórico de RH fuera de 00 UTC. Una eventual exportación requerirá verificar el efecto del clipping sobre la paridad. [Contraste agregado](../../../.local-runs/phase08c-session4-m03-paired/F2-F3.json)

En viento intenso, el RMSE U/V pasa de 3.297/3.062 a 3.265/3.046 m/s en F2, y de 2.875/2.059 a 2.840/2.066 m/s en F3. El deterioro puntual de V intenso en F3 queda para confirmación. [Estratos F2](../../../.local-runs/phase08c-session4-m03-regimes/F2.json) · [Estratos F3](../../../.local-runs/phase08c-session4-m03-regimes/F3.json)

C02/C03 costaron en conjunto **108.1/165.7 min CPU** entre selección y reajuste F2/F3. Suman **1.260.816 parámetros** y las inferencias archivadas por batch suman **23.17/32.17 ms por hora**. Frente a M02, el costo marginal es el de C02, **56.0/74.9 min** de ajuste y **11.47/10.76 ms por hora** en el perfil archivado. La latencia conjunta de extremo a extremo queda pendiente.

La frontera preliminar de Skill y latencia marginal archivada contiene M00, M01 y M03 en F2. M01 supera puntualmente a M02 y su costo marginal medido es menor. En F3 contiene M00, M01, M02 y M03. La frontera describe esos costos de componentes. El orden con latencia de extremo a extremo sigue pendiente.

**C03-S** es el mejor RAL individual observado (0.413785/0.451628). Reajustó hasta 13/15 épocas en 21.84/35.95 min. Ganó +0.001781 en F2 (inconcluyente) y +0.009481 en F3 (IC positivo). La mezcla con ambos RAL y la sustitución al 25 % por C03-S carecen de ventaja consistente sobre sus contrapartes con C03. **REF01** conserva 4.552.116 parámetros y sonda CPU completada, con Skill exterior pendiente. [Sesión 02](02_reference_reproduction.md)

## RQ-01/04 · Exposición direccional

Hipótesis geométrica. La elevación aguas arriba a 6/12 km, normalizada por distancia y modulada por rapidez, mejora la corrección del error U/V fuera de 00 UTC. D0 conserva la referencia. D1 ajusta el intercepto en la base de flujo. D2 añade GFS local, rapidez, DEM y proyecciones de pendiente. D3 incorpora exposición y D4 usa los mismos cuatro términos de exposición rotados 90°. D2 tiene cuatro términos menos por diseño. D3/D4 tienen igual dimensión, máscara y penalización. Ridge estandariza por estadísticas cronológicas. La penalización común por linaje se elige por MSE de D3 en dos tramos de F1 y se congela. F2 aprende con F1 y F3 con F1/F2.

La dirección usada es hacia donde se mueve el flujo, con U este y V norte. El DEM se consulta en el sentido contrario. Los grados de latitud y longitud se convierten a distancias locales, con coseno de latitud para el eje zonal. El predictor cae a D0 en calma GFS (<0.5 m/s), en celdas sin cobertura simultánea alineada y placebo, o ante predictores no finitos. Cobertura efectiva **66.35/68.45 %** F2/F3 fuera de 00 UTC. Los informes guardan ocho sectores direccionales. Se convierte el error a paralelo/transversal y se restaura U/V. RH/T y 00 UTC quedan idénticos. Las bandas de 12/24 km usan suavizado centrado y su complemento, con término cruzado explícito. El contraste primario es la ganancia MSE en 24 km frente a D2 y D4. Se estiman por separado E04 y el promedio deduplicado de los ocho miembros, y se prueba transferencia secundaria de ambas correcciones a SK02 + Z06.

| Linaje | Fold | ΔSkill D3 vs D0 | ΔSkill en SK02 + Z06 | Ganancia regional U/V D3 vs D2 | Ganancia regional U/V D3 vs D4 |
| --- | --- | ---: | ---: | --- | --- |
| E04 | F2 | +0.001145 | +0.001300 | −0.000086 / +0.000196 | +0.000091 / −0.000220 |
| E04 | F3 | −0.001012 | −0.000557 | −0.000832 / −0.002023 | −0.000595 / −0.000716 |
| Error común | F2 | +0.001448 | +0.001509 | −0.000005 / −0.000235 | +0.000290 / −0.000682 |
| Error común | F3 | −0.000470 | −0.000384 | −0.000260 / −0.001654 | −0.000281 / −0.000914 |

En E04, el IC regional D3 vs D4 de tres días excluye cero en perjuicio de D3 para V en F2 y U en F3. V en F3 queda inconcluyente para E04, con IC negativo para error común. D3 sube el RMSE de U intenso de 3.308 a 3.321 m/s en F2 y de 2.948 a 3.010 m/s en F3 sobre E04. La prueba falla la puerta direccional y la de transferencia. CPU exterior 46.1/31.5 s y pico acumulado ≈2.48 GB. Los JSON incluyen D0–D4, RMSE vectorial, rapidez, dirección sin calma, R², MSE, bandas e IC de uno, tres y cinco días. [F2](../../../.local-runs/phase08c-session4-exposure-paired/F2.json) · [F3](../../../.local-runs/phase08c-session4-exposure-paired/F3.json) · [Runner](../../../experiments/phase08c_exposure.py)

## RQ-06/07 · Regresión de campo

Piloto U/V. GFS nativo contemporáneo (lag 0, cuatro canales, 884 entradas), horas oficiales D0, misma estandarización e intercepto horario de prefijo. A usa objetivo directo y B resta el baseline de anomalías ajustado en el prefijo. Se usa el mismo Ridge, seleccionado internamente con A/R0 y compartido en los brazos. Las salidas se ponderan por los denominadores U/V. R1 usa EOF de los objetivos centrados. R2 proyecta Ridge a los vectores derechos dominantes de `[X; sqrt(λ) I] B_ridge`, que resuelve el problema regularizado de rango restringido. El brazo de truncamiento usa solo `X B_ridge`. Un autocontrol compara R2 con SVD explícita del sistema aumentado. El ensayo congela rango **64** antes de consultar el exterior.

| A · método | Skill F2/F3 con RH/T fijos | Skill mezcla 25 % F2/F3 | RMSE U/V F2 | RMSE U/V F3 |
| --- | --- | --- | --- | --- |
| R0 · completo | 0.259029 / 0.302593 | 0.428427 / 0.475317 | 2.634 / 2.352 | 2.478 / 2.215 |
| R1 · EOF | 0.319064 / 0.364195 | 0.433187 / 0.480228 | 2.346 / 2.075 | 2.180 / 1.934 |
| R2 · aumentado | 0.321014 / 0.365971 | 0.433288 / 0.480460 | 2.336 / 2.066 | 2.171 / 1.926 |
| Truncamiento ajustado | 0.322797 / 0.367445 | 0.433454 / 0.480601 | 2.328 / 2.058 | 2.164 / 1.919 |

R2 supera a R1 con presupuesto igual. En A, los IC95 % de tres días son **[+0.001691, +0.002219] / [+0.001173, +0.002338]**. El truncamiento mejora las métricas puntuales de A y su resultado numérico difiere de R2. Ninguna mezcla alcanza a M00. Para A/R2, IC95 % de tres días frente a M00 **[−0.007148, −0.003385] / [−0.005757, −0.000915]**. El brazo residual B/R2 tiene 0.320189/0.365886 y mezcla 0.432433/0.479676. Correlaciones de error A/R2 con SK02 + Z06 de ≈0.715/0.718 y 0.661/0.663. RMSE intenso A/R2 de 3.856/3.277 y 3.422/2.415 m/s. El error de reconstrucción de prefijo describe la base. La utilidad predictiva se decide por el contraste exterior. [Pares F2](../../../.local-runs/phase08c-session4-field-paired/F2.json) · [Pares F3](../../../.local-runs/phase08c-session4-field-paired/F3.json)

Parámetros efectivos de pendientes **4.331.600** para R0 y **366.080** a rango 64, más **39.200** interceptos horarios. La multiplicación en batch costó **0.394/0.360 ms por hora** en A/R0 y **0.045/0.047 ms** en A/R2. El tiempo total de análisis 48.0/32.7 s y pico acumulado 1.80/2.20 GB incluyen evaluación. Los tiempos matriciales excluyen preparación y otros miembros. No se promueve ni se amplía rango con esta evidencia. [F2](../../../.local-runs/phase08c-session4-field-final/F2.json) · [F3](../../../.local-runs/phase08c-session4-field-final/F3.json) · [Runner](../../../experiments/phase08c_field.py)

## RQ-02 · Suficiencia del campo grueso

Runner separado. Usa U/V de GFS interpolado y WRF del instante objetivo, ambos agregados con el mismo operador por grupos de celdas WRF asignados al centro GFS más cercano. Mismo Ridge, partición, escala, dominio e intercepto horario. Solo métricas de desarrollo.

| Fuente | RMSE U/V F2 | RMSE U/V F3 | RMSE intenso U/V F2 | RMSE intenso U/V F3 |
| --- | --- | --- | --- | --- |
| GFS | 1.817 / 1.688 | 1.681 / 1.493 | 3.415 / 3.290 | 3.006 / 2.367 |
| WRF agregado privilegiado | 1.414 / 1.328 | 1.172 / 1.039 | 2.483 / 2.239 | 1.932 / 1.507 |

WRF agregado reduce el MSE regional de 24 km de ambos canales en ambos folds. En el complemento local favorece ambos canales en F3. En F2, ambos IC locales de tres días cruzan cero. V local empeora puntualmente en ≈0.0205 (m/s)². El contraste mide coherencia entre escalas bajo ese operador. Las causas atmosféricas y el error irreducible siguen indeterminados. 4.68/3.25 s CPU y 0.52 GB pico acumulado en la primera ejecución. [Pares F2](../../../.local-runs/phase08c-session4-privileged-paired/F2.json) · [Pares F3](../../../.local-runs/phase08c-session4-privileged-paired/F3.json) · [Runner solo diagnóstico](../../../experiments/phase08c_privileged.py)

## RAL-Lite, RQ-10 y frontera de costo

Sondas de una época F2 con CPU, FP32, batch 32 y semilla 0. EF01 preserva reconstrucción y ruta de E04 e incorpora los ocho lags congelados. La prueba de paridad verifica que las tres entradas compartidas sean idénticas. EF02 conserva el trabajo nativo en 17×13 y la proyección por coordenadas, reduce la representación proyectada y el decoder WRF de 64 a 48 canales, y mantiene DEM y reconstrucción de E04. E04 ya utiliza un encoder nativo. El contraste de EF02 estima el efecto de reducir esas dos partes. Cobertura exacta −24/−12 h de **94.67/96.64 %** y 100 % a t, con relleno del starter por el GFS actual donde falta la hora solicitada.

| Modelo | Parámetros | Millones de MAC convolucionales/hora | Sonda CPU s | Inferencia batch ms/hora |
| --- | ---: | ---: | ---: | ---: |
| E04 | 143.956 | 203.89 | 35.46 | 6.80 |
| EF01 | 155.476 | 206.44 | 29.50 | 7.61 |
| EF02 | 112.596 | 122.04 | 25.90 | 6.74 |

RAM pico del proceso de ≈0.99 GB. Los MAC estimados cubren convoluciones y excluyen proyección, preprocesado y reconstrucción, con dos FLOP por MAC. Tiempos con otra tarea CPU activa, inferencia por lotes y sin comparaciones repetidas de latencia batch 1. La frontera Skill–latencia de EF01/EF02 requiere selección y refit completos, paridad y medición extremo a extremo. Para ese contraste queda congelado un margen absoluto de **0.002 Skill** en no inferioridad, sujeto a revisión, con límite inferior del IC de ΔSkill por encima de −0.002 y sin deterioro relevante en viento intenso. [Sondas](../../../.local-runs/phase08c-session4-ral-lite-probes/F2) · [Protocolo](03_ral_lite.md)

RQ-10, Ridge sobre momentos espaciales GFS y media U/V WRF. El placebo usa lags de un donante previo al menos 48 h, misma UTC y tercil de rapidez GFS ajustado dentro del prefijo, con t real y máscara idéntica. En 232/112 horas, RMSE U/V instantáneo **0.434/0.350 y 0.482/0.262**, lags reales **0.579/0.487 y 0.457/0.253**, placebo **0.541/0.373 y 0.569/0.248**. F3 muestra señal U en este diagnóstico. La ventaja no transfiere a ambos folds ni a ambos componentes. El piloto no anticipa el resultado de EF01.

## Decisión y reproducibilidad

Mantener SK02 como referencia pública, UV8-UTC como respaldo, y SK02 + Z06 como prioridad condicionada. M03 ofrece el mayor Skill observado y M02 queda como alternativa de menor costo pendiente de paridad y perfil conjunto. Conservar el resultado negativo de la exposición y de las mezclas de campo. El diagnóstico privilegiado justifica estudiar representación gruesa con controles estrictos. EF01/EF02 siguen como contraste compacto y REF01 como referencia independiente. Las relaciones explícitas son hipótesis o transformaciones verificables. PySR, divergencia nula y conservación por agregación quedan fuera de esta sesión.

Los análisis usaron desarrollo hasta el 15 de junio, con conteo oficial y RMSE desde SSE por variable. F1–F3 son ventanas conocidas. F3 contiene pocos episodios y sus intervalos varían con el tamaño de bloque. La puerta competitiva exige ΔSkill agregado ≥ +0.002, mejora en ambos bloques e IC agregado de tres días con límite inferior positivo. Se conservan holdout final y test reservados. El test solo se cotejó por huella de archivo para el control de producción.

Pruebas unitarias **24/24** y autocontroles de rotación U/V, suavizado, proyección de grupos, paridad de lags y álgebra Ridge. Se verificaron enlaces y las 57 filas del registro de esta sesión. Grafo AST actualizado. HEAD `697dcf8`, sin commit nuevo. [Validación](../../VALIDATION.md) · [Registro](../../../experiments/registry.csv)
