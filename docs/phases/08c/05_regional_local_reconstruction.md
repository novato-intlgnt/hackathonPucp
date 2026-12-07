# 08C · Sesión 05 — RAL-Lite y reconstrucción meteorológica regional-local

**08C abierta · F2/F3 reproducidos · F1 y RAL-Lite en ejecución secuencial.**

## Producción

| Puerta | Evidencia y estado |
| --- | --- |
| Elegibilidad competitiva | Z06 usa GFS oficial contemporáneo y la hora UTC para aplicar Ridge ajustado con WRF de entrenamiento. La receta es compatible en principio con la restricción de insumos oficiales de las bases v1.3 archivadas. El acceso web a Rules siguió sin devolver el texto autenticado. |
| Procedencia operativa | Se cotejaron las huellas locales de train, static, test, plantilla y CSV SK02 con el registro. El cotejo de test se limitó al hash. Los NPZ registran validez, con emisión, horizonte y disponibilidad de 00 UTC pendientes. La explicación causal del régimen queda abierta como pregunta independiente. |
| Generación | Autorizada de forma condicional. Falta cerrar el cotejo normativo y operativo documentado. |
| Recarga | El exportador coteja orden, malla, finitud, RH, redondeo y preservación textual fuera de 00 UTC. La recarga del nuevo candidato queda pendiente de su generación. |
| Submission | SK02 **0.47994** es el mejor público confirmado del equipo. UV8-UTC **0.47867** queda como respaldo. **0.53397** es una referencia histórica. ID y hash remoto de SK02 siguen pendientes. |

Se conservaron los CSV existentes. No se generó un candidato de producción ni se envió a Kaggle. [Bases archivadas](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view) · [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Registro](../../../experiments/submissions.json)

## Mezclas congeladas

### Perfil de SK02 y Z06 por bloque

En CPU con cuatro hilos, SK02 obtuvo **3.960/4.175 s p50/p95** y SK02 + Z06 **4.200/4.398 s p50/p95** por bloque de 24 entradas GFS. Se descartó una pasada de calentamiento y se midieron cuatro bloques de desarrollo con calendario desplazado para reproducir el orden de entrada tras el prefijo del bundle. Los tiempos incluyen preparación y combinación, recargas y comprobaciones de miembros en los runners actuales, y ajuste de Z06 por bloque. Se midió después de leer GFS y el bundle SK02 en RAM. El p95 es descriptivo con cuatro bloques. Se verificó igualdad exacta fuera de 00 UTC tras clipping y finitud. Falta perfilar batch 1 con la pila residente y medir conjuntamente los miembros RAL. [Runner](../../../experiments/phase08c_stack_profile.py) · [Resultado](../../../.local-runs/phase08c-session5-stack-profile.json)

Se repitió la lectura de predicciones con fechas exactas, paridad de los miembros, paridad de Z06 y preservación exacta de 00 UTC. Cada fila usa los pesos de sesión 04. Las dos últimas columnas añaden clipping de RH al final. La comparación histórica conserva su tratamiento original.

| Variante | F2 | F3 | F2 con clipping | F3 con clipping |
| --- | ---: | ---: | ---: | ---: |
| M00 · SK02 + Z06 | 0.438530 | 0.483821 | 0.438577 | 0.483838 |
| M01 · 25 % C02 | 0.442988 | 0.488999 | 0.443013 | 0.489009 |
| M02 · 25 % C03 | 0.442808 | 0.490253 | 0.442830 | 0.490261 |
| M03 · 12,5 % C02 y 12,5 % C03 | 0.443790 | 0.491014 | 0.443813 | 0.491022 |

M03 reproduce Skill agregado **0.459074**, Δ **+0.005866** e IC95 % de tres días **[+0.004514, +0.007172]**, con 879.550 celdas válidas por canal. El perfil archivado de costo de componentes mantiene M00/M01/M03 en la frontera de F2 y M00/M01/M02/M03 en F3. M02 recupera 81,3 %/89,4 % de la mejora de M03 contra M00 usando un solo miembro adicional. M03 es la opción de precisión, M02 la de eficiencia y M01 otra alternativa de Pareto. La latencia conjunta sigue pendiente. C03-S conserva su mérito individual y el C03 original continúa en M03. [F2](../../../.local-runs/phase08c-session5-mixes-F2F3/F2.json) · [F3](../../../.local-runs/phase08c-session5-mixes-F2F3/F3.json) · [Agregado](../../../.local-runs/phase08c-session5-mixes-F2F3/F2-F3.json)

C02/F1 terminó su reajuste a 30 épocas y archivó Skill individual **0.504891**. C03/F1 ejecuta selección 25–30 y reajuste con OneCycle nominal de 30, batch 16 y semilla 0. El contraste F1 depende de terminar C03. Su control es **B + Z06**. La receta exacta SK02 + Z06 en F1 depende de reconstruir el ensemble con un origen cronológico equivalente. [C02 F1](../../../.local-runs/phase08c-C02-F1-cpu-s0/F1.json) · [Runner de mezclas](../../../experiments/phase08c_session2.py)

## EF00–EF02

### Latencia marginal de las mezclas

CPU FP32, cuatro hilos, batch 1. Por fold se seleccionaron 24 horas oficiales, se calentó una pasada y se midieron tres pasadas. Los percentiles siguientes usan 63 consultas fuera de 00 UTC. Incluyen preparación del GFS en RAM, reconstrucción RAL, mezcla y clipping. SK02 y la sustitución Z06 se prepararon antes del cronómetro. Se cotejó cada salida con las predicciones archivadas a tolerancia absoluta 0.0001.

| Mezcla | F2 p50/p95 (ms) | F3 p50/p95 (ms) |
| --- | ---: | ---: |
| M01 | 23.92 / 31.50 | 24.55 / 29.83 |
| M02 | 22.01 / 28.19 | 25.29 / 29.95 |
| M03 | 46.60 / 64.47 | 43.64 / 49.98 |

M02 ahorra alrededor de 42–53 % de la mediana marginal de M03 con la penalización de Skill observada en semilla 0. El costo total incluye inferencia SK02 y Z06 y queda pendiente. Se inició semilla 1 de C02/C03 en F2/F3 con la política original y pesos de mezcla congelados. [Perfil F2](../../../.local-runs/phase08c-session5-blend-profile-verified/F2.json) · [Perfil F3](../../../.local-runs/phase08c-session5-blend-profile-verified/F3.json)

## EF00?EF02

| Modelo | Parámetros | MAC convolucionales por hora | Sonda archivada por batch |
| --- | ---: | ---: | ---: |
| EF00 · E04 | 143.956 | 203,89 M | 6,80 ms |
| EF01 | 155.476 | 206,44 M | 7,61 ms |
| EF02 | 112.596 | 122,04 M | 6,74 ms |

E04 ya codifica GFS nativo. EF01 amplía lags a −24, −12, −5, −4, −3, −2, −1 y 0. EF02 comparte los lags de EF01 y reduce de 64 a 48 los canales de la representación proyectada y el decoder WRF. Frente a E04 reduce 21,8 % los parámetros y 40,1 % los MAC convolucionales. El conteo excluye proyección, preprocesado y reconstrucción. Las sondas originales de EF01/EF02 recorrían la pérdida física normalizada del runner. El entrenamiento completo corrige el despacho a MSE residual normalizada de E04. Las sondas acreditan forma y costo indicativo.

Se conserva el relleno causal del starter, la reconstrucción estadística, AdamW .002 con WD .0001, FP32, batch 32, semilla 0 y OneCycle nominal de 25. La selección interna usa épocas 1–25. El reajuste se reinicia y termina en la época elegida. El evaluador contrasta E04 archivado con la recarga del control y mide batch 1 sobre 48 repeticiones, con 16 calentamientos, cuatro hilos y cronometraje separado de preparación y red. Registra p50/p95, bundle, tiempos de entrenamiento y RAM de proceso. El cronometraje empieza con GFS en RAM y la carga del bundle va por separado.

El margen de no inferioridad es **−0.002 Skill**. Antes de consultar resultados exteriores se confirmó un aumento máximo de **1 % relativo** del RMSE intenso frente a E04, por canal U/V y por fold, con el p90 de rapidez WRF del prefijo. La declaración requiere límite inferior del IC pareado agregado de tres días por encima de −0.002, cumplir el criterio de viento y demostrar reducción real de costo. REF01 mantiene 4.552.116 parámetros y Skill exterior pendiente. El entorno local dispone de PyTorch CPU sin CUDA. [Ajuste](../../../experiments/phase08b_refit.py) · [Recarga y perfil](../../../experiments/phase08c_compact.py)

EF01 complet? F2/F3 con Skill 0.410350/0.418005, frente a 0.412843/0.439685 de E04. EF02 obtuvo 0.414982/0.417192. La recarga reprodujo los resultados de los tres modelos y el E04 archivado. EF01 tuvo ?Skill agregado ?0.008768, IC95 % [?0.017298, ?0.000051]. EF02 tuvo ?0.005896 [?0.015996, +0.003066]. Ambos fallan no inferioridad y viento intenso. En F3, EF02 subi? el RMSE intenso U/V en 3.8 %/9.5 %. EF02 redujo 8.2 % los bytes del bundle. Su batch 1 p50/p95 fue 8.53/9.76 ms en F2 y 9.17/12.01 ms en F3, frente a 8.92/10.40 y 9.14/10.46 ms de E04. El ahorro de latencia no transfiere a F3. [Comparaci?n agregada](../../../.local-runs/phase08c-session5-compact-review/F2-F3.json)

## RQ-02 y RG00

### Perfil conjunto batch 1 con modelos residentes

CPU, cuatro hilos, 24 consultas representativas por régimen y fold. Una pasada de calentamiento y cuatro pasadas medidas, 96 observaciones por variante y régimen. La medición va desde el historial GFS en RAM hasta el campo WRF reconstruido y recortado. Usa bundles de SK02 y Ridge Z06 reajustados sobre train oficial y los RAL archivados de cada fold. Los GFS de F2/F3 se usan exclusivamente para medir tiempo. Estos bundles no constituyen un contraste exterior de Skill. La preparación residente, 1.51 s, excluye la lectura inicial de train y la verificación de hashes. A 00 UTC todos los candidatos comparten Z06 y pueden omitir los miembros reemplazados.

| Mezcla | F2 p50/p95 (ms) | F3 p50/p95 (ms) |
| --- | ---: | ---: |
| M00 · SK02 + Z06 | 107.93 / 126.01 | 151.33 / 166.11 |
| M01 | 128.08 / 150.73 | 185.26 / 204.70 |
| M02 | 128.59 / 152.93 | 185.03 / 203.11 |
| M03 | 149.07 / 171.43 | 225.08 / 240.86 |
| Sustitución compartida a 00 UTC | 1.31 / 1.42 | 1.35 / 1.41 |

Fuera de 00 UTC, M02 reduce la mediana total en 13.7 %/17.8 % frente a M03 (F2/F3). La diferencia entre M01 y M02 es menor a 1 ms de mediana en ambos folds. Se conserva M03 como candidato de precisión y M02 como opción de costo. El cotejo por muestra verificó Z06 con igualdad exacta y SK02 con diferencias máximas de 0.000104 y 0.000120 frente al runner por bloques. Pasaron 24 pruebas unitarias. [Perfil](../../../.local-runs/phase08c-session5-batch1.json) · [Cotejo](../../../.local-runs/phase08c-session5-batch1-parity.json) · [Runner](../../../experiments/phase08c_batch1_profile.py)

La nueva consulta web de Rules no devolvió el texto autenticado. La PUCP confirma el uso de GFS y WRF de 3 km en la investigación de Cordillera Blanca. La ficha no aporta ciclo, emisión, horizonte ni disponibilidad de los campos de 00 UTC del desafío. La generación sigue condicionada a esos cotejos. [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Ficha PUCP](https://encuentroici.pucp.edu.pe/event/geografia-y-medio-ambiente-aplicaciones-de-la-inteligencia-artificial/)

### Confirmación con semilla 1

M03 mantuvo el mayor Skill de las mezclas congeladas en F2 y F3 con **0.441669 / 0.492005**, frente a **0.440285 / 0.490948** de M02. El Skill agregado de M03 fue **0.457947**, con **+0.004740** frente a M00 e IC95 % pareado de tres días **[+0.002825, +0.006455]**. Cumple el criterio competitivo de desarrollo frente a M00 también en esta semilla. [F2](../../../.local-runs/phase08c-session5-mixes-seed1/F2.json) · [F3](../../../.local-runs/phase08c-session5-mixes-seed1/F3.json) · [Agregado](../../../.local-runs/phase08c-session5-mixes-seed1/F2-F3.json)

RQ-02 obtuvo RMSE fino U/V de **1.817/1.688** y **1.681/1.493** desde GFS en F2/F3. Desde WRF agregado privilegiado obtuvo **1.414/1.328** y **1.172/1.039**, una reducción de aproximadamente **21–30 %**. La ventaja de 24 km aparece en ambos canales y folds. La recuperación local en F2 queda inconcluyente. El contraste muestra utilidad de un estado grueso coherente con WRF. La recuperabilidad desde GFS, las causas físicas y el error irreducible requieren evidencia distinta. El predictor privilegiado permanece en su runner diagnóstico. [RQ-02](04_operators_and_consolidation.md#rq-02--suficiencia-del-campo-grueso)

RG00 pregunta si GFS contemporáneo oficial puede estimar U/V de WRF agregado de forma transferible. **P** asigna cada celda WRF al centro GFS más cercano por coordenada y promedia cada grupo con pesos uniformes. Las celdas sin cobertura no tienen objetivo y pueden aportar covariables GFS. **I** replica cada promedio en su grupo geográfico. Se verifica (P I = \mathrm{Id}) sobre grupos ocupados. La banda de 24 km usa además el suavizado centrado de ocho celdas con bordes reflejados para comparar errores en WRF.

RG00-A ajusta Ridge directo a (P(Y)). RG00-B ajusta la diferencia frente a (P(\operatorname{interp}(X))). RG00-C usa climatología regional horaria. Los brazos usan lag 0, horas oficiales, intercepto UTC y normalización de prefijo, denominadores oficiales U/V y selección interna de penalización entre 0.1, 1 y 10. El runner emite métricas e intervalos pareados, error por UTC, viento intenso regional, costo y una referencia privilegiada informativa (I(P(Y))) de grilla fina, separada del ajuste. La identidad de error fino incluye el término cruzado entre (I(\hat G-P(Y))) y (Y-I(P(Y))). Los promedios uniformes y la réplica por grupo hacen que ese término se anule para este producto interno sin pesos, salvo redondeo. Otras proyecciones, pesos o máscaras requieren medirlo. [Runner](../../../experiments/phase08c_rg00.py)

Se buscará reducción de MSE regional frente a GFS en ambos folds y canales, con intervalos de 1/3/5 días, contraste a 24 km y viento intenso. RG01 depende de señal o diagnóstico concreto. RG02 compara una cabeza auxiliar frente al mismo modelo compacto con la cabeza desactivada. RG03 depende de utilidad regional y reconstruye (\hat Y=I(\hat G)+\hat R), con (\hat G=f(X)) y (\hat R=g(X,D,\hat G)). Se prioriza entrenamiento conjunto y la cabeza fina recibe la estimación regional durante ajuste e inferencia. D corresponde al DEM autorizado. La hipótesis mantiene la agregación fija, sin imponer conservación ni agregación cero del residual.

## Negativos, alcance y ejecución

- RQ-01/04 conserva exposición de 6/12 km y placebo de 90°. La señal carece de transferencia, y U intenso empeora. Se descarta la formulación probada para promoción.
- RQ-06/07 conserva el rango 64. Supervisado supera EOF, el truncamiento de XB gana puntualmente y las mezclas quedan por debajo de M00.
- RQ-10 presenta transferencia temporal mixta. EF01 mide otra tarea y conserva prioridad.
- F1–F3 son bloques de desarrollo consultados repetidamente. Skill agregado parte de SSE y conteos. La puerta competitiva exige +0.002 agregado, mejora en ambos bloques e IC agregado positivo. Confirmar finalistas con semillas adicionales. Holdout final y test permanecen reservados para nuevas decisiones.

Cola CPU secuencial iniciada. Termina C03/F1, evalúa mezclas de F1, completa EF01/EF02 F2/F3, corre RG00 y prepara recarga y perfil con E04. Cada paso depende del éxito del anterior. RG01–RG03 quedan condicionados a revisión de los resultados. Pasaron **24 pruebas**, el control sintético de RG00 con corrección conocida en ambos cortes y la prueba sintética de ajuste y recarga de EF01/EF02 con batch 1 y 4. Grafo AST actualizado. HEAD `697dcf8`. [Registro experimental](../../../experiments/registry.csv)
