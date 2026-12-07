# Novena sesión — Diagnóstico del potencial predictivo

08B abierta. Se separaron las ocho sesiones históricas. La copia original conserva 1.114 líneas y 20.995 palabras, SHA-256 9fec68c995416964ab705f59ea079e5cae074e945b01a4222f9f5f88a5491391. El cotejo recompuso los bytes originales de las ocho secciones tras revertir portadas y reubicación de enlaces. [Índice](../08b_competitive_optimization.md) · [Copia íntegra](../08b_competitive_optimization_archive.md)


## Alcance y revisión de la octava sesión

UV8-UTC conserva **0.47867** como mejor Skill público confirmado. UV8-UTC-SK02 está generado, validado y pendiente de envío manual. Ganó +0.000535/+0.001371 frente a UV8-UTC en F2/F3 con IC95 % positivos. La variación de la ventaja de S02 con el horizonte en F3 carece de réplica monótona en F1/F2. Las sustituciones adaptativas de RH/T dan señales mixtas. A02 de tres días supera la calibración estática en F2/F3, también sobre half15, principalmente por RH. M02 pierde −0.009096 frente a E04 en F2. TH01/TH02 pierden con sustitución completa RH/T y U/V fijo. S06 pierde −0.033815 en su subconjunto pareado F1. La disponibilidad operativa y autorización de GFS histórico multidiario siguen pendientes. [Informe de sesión 08](08_multiscale_thermodynamics.md)

Se usan las mismas horas y las mismas 2.450 celdas de WRF en cada comparación. F1/F2/F3 cubren 207/239/120 horas oficiales. Las fuentes son predicciones exteriores verificadas, GFS/DEM oficiales y etiquetas de desarrollo. Se cotejaron los hashes de train/static contra la configuración local, los 24 NPZ del núcleo contra los hashes congelados de producción y las predicciones S, SK, TH y sus referencias contra fechas y métricas archivadas. Test y etiquetas del holdout final desde el 16 de junio quedan excluidos. F1–F3 han sido reutilizados para desarrollo, incluida la interpretación de estos diagnósticos.

## Ranking comparable

Media aritmética por fold. El orden en la segunda tabla usa únicamente F2/F3. UV8 y UV8-UTC ahí representan políticas ajustadas solo en folds anteriores. El resultado público proviene de la política definitiva, con pesos congelados usando los tres folds.

| Mezclas fijas | F1 | F2 | F3 | Media F1–F3 |
| --- | ---: | ---: | ---: | ---: |
| D03 | 0.532452 | 0.433733 | 0.473675 | 0.479953 |
| B | 0.530765 | 0.430883 | 0.471527 | 0.477725 |
| C | 0.527205 | 0.430608 | 0.465647 | 0.474487 |
| A | 0.526437 | 0.426313 | 0.461068 | 0.471273 |
| E16 | 0.521357 | 0.423204 | 0.456602 | 0.467054 |

| Candidato | F2 | F3 | Media F2/F3 |
| --- | ---: | ---: | ---: |
| UV8-UTC-SK02 | 0.436688 | 0.478635 | 0.457662 |
| UV8-UTC | 0.436154 | 0.477264 | 0.456709 |
| UV8 | 0.435682 | 0.476580 | 0.456131 |
| D03 | 0.433733 | 0.473675 | 0.453704 |
| B | 0.430883 | 0.471527 | 0.451205 |
| E16 | 0.423204 | 0.456602 | 0.439903 |

En F1, el reemplazo SK02 sobre B da 0.531020 frente a 0.530765. Su control y su composición de viento difieren del candidato UV8-UTC-SK02 de producción. El reporte local guarda el ranking individual y RMSE/sesgo. Los scores completos de W01/W02 incluyen los RH/T heredados de E04, y los scores de TH01/TH02 incluyen U/V heredados. [Matriz histórica](../../../.local-runs/phase08b-s3/session6-regimes.json)

## Oracle retrospectivo y transferencia

El oracle ajusta y evalúa pesos en las mismas etiquetas de desarrollo. Para cada variable minimiza el MSE con pesos no negativos que suman uno. Como el Skill suma RMSE normalizados y las variables tienen pesos independientes, se maximiza el Skill de esa familia. En UTC se resuelve para 00–05, 06–11, 12–17 y 18–23. El diagnóstico usa las predicciones archivadas en su escala original y comprueba las condiciones de optimalidad del simplex. Este resultado estima una cota empírica de la familia y su cobertura. Los pesos son retrospectivos, quedan fuera de producción y carecen de interpretación causal.

El núcleo admite los seis miembros de B en RH/T y añade W01/W02 en U/V. La familia ampliada añade S01/S02 y SK01/SK02 en los cuatro canales. La familia con TH añade TH01/TH02 exclusivamente en RH/T cuando existe cobertura. Las columnas son diferencias en Skill frente a B en F1 y UV8-UTC cronológico en F2/F3. F1 carece de margen transferible válido frente a UV8-UTC.

| Oracle | F1 vs B | F2 vs UV8-UTC | F3 vs UV8-UTC |
| --- | ---: | ---: | ---: |
| Núcleo · variable | +0.005576 | +0.006593 | +0.003148 |
| Núcleo · variable y UTC | +0.006913 | +0.009133 | +0.006460 |
| Ampliado · variable | +0.006214 | +0.006806 | +0.010323 |
| Ampliado · variable y UTC | +0.007780 | +0.009782 | +0.014753 |
| Con TH · variable | +0.006288 | — | +0.010634 |
| Con TH · variable y UTC | +0.007990 | — | +0.015152 |

La transferencia ajusta pesos exclusivamente con predicciones etiquetadas de folds anteriores. Se promedian los segundos momentos por fold, normalizados por MSE de E04 para esa variable/banda. El diseño directo usa penalización cero. La política UV8-UTC histórica sí usa contracción hacia los pesos constantes. El transferible nuevo es un contraste exploratorio. F2 se ajusta en F1 y F3 en F1/F2. En la familia TH, F3 usa solo F1 por ausencia de TH en F2. El IC95 % es bootstrap pareado de bloques de tres días con 2.000 réplicas.

| Transferible | F2 Δ e IC95 % | F3 Δ e IC95 % |
| --- | --- | --- |
| Núcleo · variable | -0.000249 [-0.000829, +0.000335] | -0.000210 [-0.001409, +0.000547] |
| Núcleo · variable y UTC | -0.000374 [-0.001006, +0.000297] | +0.000008 [-0.001836, +0.001420] |
| Ampliado · variable | -0.000519 [-0.001086, -0.000070] | +0.001544 [+0.000759, +0.001922] |
| Ampliado · variable y UTC | -0.000081 [-0.000926, +0.000631] | +0.003454 [+0.001463, +0.004665] |
| Con TH · variable | — | -0.000472 [-0.002617, +0.002171] |
| Con TH · variable y UTC | — | -0.000885 [-0.003302, +0.001633] |

El mejor margen del núcleo por UTC es +0.009133 en F2. Agregar S/SK cambia poco el oracle de F2 y eleva el de F3 en +0.008293 sobre el núcleo UTC. Agregar TH sobre la familia ampliada suma +0.000210 en F1 y +0.000399 en F3 por UTC. En F3 el mejor oracle llega a 0.492416, pero el mejor transferible de sesión llega a 0.480718 y no mejora F2. El oracle ampliado por UTC con la misma cobertura de miembros supera en F3 a UV8-UTC en +0.014753 y la transferencia recupera aproximadamente el 23 % de ese margen. La receta transferible con TH es inconcluyente en F3. La política definitiva de producción permanece UV8-UTC, con pesos congelados de F1–F3 y Skill público 0.47867. El candidato preparado sigue siendo SK02.

## Componente compartida

Para el error firmado e = predicción − WRF, el informe local guarda E[eeᵀ], covarianzas centradas, correlaciones y sus órdenes por variable, con todos los miembros disponibles. El segundo momento incluye el sesgo. El error común se aproxima con la media simple de los ocho miembros del núcleo en cada celda y fecha. Esta medida descriptiva pondera implícitamente tres veces RH/T de E04 porque W01/W02 heredan esos canales. Las correlaciones de 1.00 correspondientes son identidades de arquitectura. PC1 se calcula sobre la matriz de covarianza y puede reflejar tanto varianza de escala como error compartido.

| Fold | MSE del error medio / MSE medio individual RH/T/U/V | Fracción PC1 del núcleo RH/T/U/V |
| --- | --- | --- |
| F1 | 84/89/92/93 % | 84/90/92/93 % |
| F2 | 85/87/92/93 % | 87/89/92/93 % |
| F3 | 78/80/90/90 % | 82/82/90/90 % |

La correlación mediana por par en U se encuentra entre 0.911 y 0.942 y en V entre 0.897 y 0.941. Las medianas de RH/T son 0.771–0.814 / 0.810–0.856 incluso con duplicación de miembros. La menor fracción común de RH/T en F3 coincide con más margen de combinación para esa época, sin demostrar que una cause la otra.

| Fold y referencia | RMSE RH/T/U/V | Sesgo RH/T/U/V | Sesgo común RH/T/U/V |
| --- | --- | --- | --- |
| F1 · B | 7.365 / 0.850 / 1.477 / 1.301 | +0.240 / -0.022 / -0.054 / -0.021 | +0.263 / -0.042 / -0.063 / -0.026 |
| F2 · UV8-UTC | 9.759 / 0.978 / 1.723 / 1.573 | +1.382 / -0.010 / -0.186 / -0.037 | +1.906 / -0.089 / -0.197 / -0.039 |
| F3 · UV8-UTC | 9.637 / 0.904 / 1.586 / 1.421 | +1.512 / +0.054 / -0.072 / -0.096 | +3.595 / -0.026 / -0.072 / -0.103 |

Unidades por canal: puntos porcentuales, K, m/s y m/s. El archivo NPZ de cada fold guarda RMSE y sesgo por celda para el núcleo, su media y su referencia. Las correlaciones espaciales de RMSE común entre F1–F2, F1–F3 y F2–F3 son respectivamente 0.59/0.43/0.49 para RH, 0.07/0.14/0.83 para T, 0.65/0.61/0.90 para U y 0.21/0.26/0.86 para V. En el peor decil de RMSE se repiten en los tres folds 17, 21, 77 y 38 celdas para RH/T/U/V. La persistencia del mapa de U es la más clara. Los mapas de sesgo de U casi no se correlacionan entre periodos (−0.170 a +0.080). Un hotspot de RMSE por sí solo no sustenta una corrección espacial con signo fijo.

### UTC, elevación y regímenes GFS

- A 00 UTC aparece el menor RMSE de los cuatro canales para B/UV8-UTC en F1–F3 y para casi todos los miembros. En el error común, RH a 00 UTC da 3.52/4.65/6.54 puntos frente a máximos por hora de 8.71/12.31/13.55. U/V tienden a su mayor RMSE a 21 UTC. Las diferencias entre horas pueden obedecer a la construcción del dataset, al ciclo meteorológico o a ambos. [Diagnóstico previo de medianoche](../02_eda_cleaning.md)
- El tercil de mayor elevación tiene RMSE RH común de 7.79/10.24/12.12. El inferior tiene 6.77/11.09/8.90. El gradiente se invierte en F2. Tampoco se mantiene una sola relación elevación–error para U/V. Esto debilita una corrección por altitud única.
- Con viento GFS de 2–5 m/s el RMSE común V es 1.36/1.73/1.52 frente a 1.26/1.48/1.35 bajo 2 m/s. Los grupos GFS ≥5 m/s reúnen solo 1.377/1.505/1.719 pares celda–hora. Los sectores de mayor error cambian entre folds. Las bandas direccionales usan el ángulo hacia el cual apunta (U,V), 0° este, 90° norte, con calma separada debajo de 0.5 m/s. En WRF ≥5 m/s, con 81.214/98.399/54.891 pares, el RMSE común de U es 2.29/2.84/2.53 y el de V 1.96/2.63/1.91. En WRF <2 m/s, U es 1.01/1.11/1.06 y V 0.90/1.02/1.09. El este (0°–45°) está entre los sectores de mayor RMSE U en los tres cortes. La escasa cobertura de viento GFS fuerte limita la estimación de un predictor operativo de esos errores.
- El tercil seco de anomalía RH GFS tiene RMSE RH mayor que el húmedo en los seis miembros independientes y en las referencias de los tres folds. B/UV8-UTC da 8.70/10.44/10.01 puntos en el seco frente a 6.66/8.30/7.65 en el húmedo. El sesgo RH no conserva signo en esos estratos. Conviene usar la diferencia como diagnóstico de dificultad, sin aplicar una corrección RH fija.
- En terciles frío/cálido de anomalía T GFS, el sesgo T de B/UV8-UTC cambia de −0.216 a +0.215 K en F1, de −0.059 a +0.094 K en F2 y de −0.010 a +0.166 K en F3. E04, dilatada, U-Net y Kernel también muestran subida en los tres cortes. La amplitud cambia mucho. Para el siguiente contraste, estimar en folds anteriores una sola pendiente de corrección de T contra su anomalía GFS horaria, con y sin ajustar por UTC. Exigir reducción pareada de RMSE T en F2 y F3 sin degradación de Skill total, comparar contra corrección de intercepto y congelar RH/U/V. Este contraste probaría si la señal transfiere y si persiste al controlar UTC.
- Mayor dispersión espacial de RH GFS coincide con más error RH en comparación alta vs. media en los tres folds. El estrato bajo en F3 contiene una sola hora. La dispersión espacial de T y viento muestra asociaciones mixtas. Los terciles de anomalía y dispersión se estiman en el prefijo. Anomalías respecto a climatología horaria GFS, interpoladas al destino para el diagnóstico.

### Escala espacial

Descomposición descriptiva mediante medias de bloques contiguos de 1/2/4/8/16 celdas y media de dominio por hora, ponderando por área discreta del bloque. La cuadrícula WRF tiene resolución nominal de 3 km. El MSE de medias de bloques de 8 celdas relativo al MSE de celda es 50/56/68 % para RH en F1/F2/F3, 55/49/48 % para T, 35/35/31 % para U y 35/36/35 % para V. Al promediar todo el dominio queda 11/14/32 % del MSE RH frente a 2–4 % en viento. RH gana coherencia a escala grande en F3 y U/V conservan gran parte de su energía en escalas más pequeñas. La desviación espacial del error común por hora, promediada, es 6.71/8.91/8.40 puntos para RH y 0.75/0.95/0.84 K para T. El análisis de bloques depende del alineamiento de la cuadrícula. Las asociaciones estratificadas son descriptivas y las celdas vecinas no son observaciones independientes.

## Complementariedad de TH01/TH02

Cada mezcla usa únicamente la fracción indicada de RH/T. U/V coincide exactamente con el control B en F1 y UV8-UTC cronológico en F3. Se fijó antes de calcular los resultados un umbral de continuación de +0.001 en ambos cortes para la misma mezcla y ambos IC95 % positivos.

| Mezcla | F1 vs B Δ e IC95 % | F3 vs UV8-UTC Δ e IC95 % |
| --- | --- | --- |
| TH01-0.10 | +0.000395 [+0.000071, +0.000615] | +0.000394 [-0.000028, +0.000659] |
| TH01-0.25 | +0.000537 [-0.000253, +0.001081] | +0.000234 [-0.000753, +0.000891] |
| TH01-0.50 | -0.000423 [-0.001970, +0.000677] | -0.002022 [-0.003762, -0.000752] |
| TH02-0.10 | +0.000553 [+0.000248, +0.000806] | +0.000940 [+0.000333, +0.001321] |
| TH02-0.25 | +0.000868 [+0.000104, +0.001515] | +0.001591 [+0.000153, +0.002490] |
| TH02-0.50 | +0.000016 [-0.001522, +0.001418] | +0.000629 [-0.001988, +0.002297] |

TH02 al 25 % muestra complementariedad pequeña con IC positivos en ambos cortes. F1 queda por debajo del umbral de continuación. El efecto de TH01 al 50 % cambia de inconcluyente en F1 a negativo en F3. Se aplaza F2 termodinámico, incluidos especialistas exclusivos. Los resultados acotan estas mezclas y los controles usados. Sigue abierta la complementariedad de enfoques termodinámicos.

## Piloto residual A02

Las bases oficiales v1.3, §7d, limitan el uso en Kaggle a los datos oficiales publicados. El PDF local cotejó el hash registrado. Kaggle Rules/Data sigue sin acceso normativo verificable en esta sesión. En desarrollo, A02 se calcula únicamente con GFS de train estrictamente anterior, a igual UTC y dentro de tres días. Se conservan calentamiento de 72 h, mínimo dos observaciones, última observación hasta 48 h y fallback de componente lenta cero. La fecha válida permite simular disponibilidad cronológica, pero por sí sola no acredita hora de emisión y disponibilidad multidiaria operativa en la competencia. La autorización para producción sigue pendiente. [Bases oficiales](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view) · [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules)

El diseño sustituye solo el baseline por A02 half15. Se preservan E04, ventana original de tres horas, 143.956 parámetros, semilla 0, pérdida uniforme, AdamW, OneCycle y la selección interna seguida de reajuste. No se añaden canales M02. La climatología, coeficientes A02 y escalas del residual se recalculan en cada prefijo. El autocontrol exige paridad numérica con A02 estadístico archivado, cierre de componentes de coeficientes unitarios y fallback sin cobertura. S02 archivado es el control pareado de F2. F1 y F3 quedan condicionados a una mejora F2 de al menos +0.001 con IC95 % positivo.

La selección F2 completó las 25 épocas en 602.16 s y eligió la época 19 con Skill interno 0.541470. El primer guardado del resumen falló al serializar el tamaño del prefijo de tipo NumPy. Se corrigió el tipo y se recuperó la época desde las 25 filas intactas del log. Se volvieron a cotejar la configuración, la secuencia de épocas, el máximo interno y los coeficientes del prefijo antes de iniciar el reajuste desde la semilla original. Se conservaron todos los archivos del primer intento. [Selección recuperada](../../../.local-runs/phase08b-session9-a02-F2-verified/selection.json) · [Log inicial](../../../.local-runs/phase08b-session9-a02-F2/selection.jsonl)

El reajuste F2 terminó en 516.83 s, con 143.956 parámetros y un pico aproximado de 1.57 GB en CPU. La recarga independiente del NPZ reprodujo el Skill, los conteos y el IC95 %. Ambos modelos tuvieron 19 épocas seleccionadas y 239 horas exteriores oficiales.

| Modelo | Skill | RMSE RH | RMSE T | RMSE U | RMSE V |
| --- | ---: | ---: | ---: | ---: | ---: |
| S02 archivado | 0.412142 | 10.15646 | 1.05065 | 1.77082 | 1.63011 |
| E04 con baseline A02 half15 | 0.404786 | 10.15235 | 1.01777 | 1.85646 | 1.65834 |

Δ Skill -0.007357, IC95 % de tres días [-0.011603, -0.003296]. La ventaja en T (−0.03288 K de RMSE) y la diferencia pequeña en RH (−0.00411 puntos) no compensan el aumento de error en U/V (+0.08564/+0.02823 m/s). El baseline solo cotejó 0.372869 en F2 contra su versión A02 archivada. Selección y reajuste suman 1.118,98 s, sin contar carga y cotejos. Se aplazan F1/F3 porque la variante completa queda por debajo de S02. El resultado sigue dejando abierta la hipótesis de usar escalas distintas en otros contextos y conserva la ganancia estadística medida. [Resultados y costos](../../../.local-runs/phase08b-session9-a02-F2-verified/results.json) · [Log de reajuste](../../../.local-runs/phase08b-session9-a02-F2-verified/refit.jsonl)

## Reproducción, costos y decisión

El primer diagnóstico tomó 115.55 s. La repetición, que añadió estratos WRF y persistencia por celda, tomó 203.32 s con pico de memoria de 2.75 GB, concurrente con A02. Reprodujo exactamente el ranking, matrices, pesos y efectos pareados del primer diagnóstico. Pasaron las 20 pruebas existentes. La reorganización cotejó los 138.583 bytes históricos y los 192 enlaces reubicados, sin rutas históricas faltantes.

Desde la raíz del repositorio.

~~~powershell
.venv/Scripts/python.exe experiments/phase08b_session9.py --out .local-runs/phase08b-session9-repro
.venv/Scripts/python.exe experiments/phase08b_a02_residual.py --fold F2 --out .local-runs/phase08b-session9-a02-F2-repro
.venv/Scripts/python.exe -m unittest discover -s tests
~~~

[Diagnósticos, matrices, pesos y costos](../../../.local-runs/phase08b-session9-verified/results.json) · [Artefactos por celda](../../../.local-runs/phase08b-session9-verified/) · [Registro experimental](../../../experiments/registry.csv)

La sesión confirma margen retrospectivo y transferencia insuficiente para promover otro ensemble. El siguiente contraste propuesto es la calibración T pareada acotada descrita arriba. La evidencia de menor error a 00 UTC y los hotspots de U sirven para comprobar estabilidad del error por estrato. M01/M03, más S06, especialistas exclusivos RH/T, viento half15, ConvLSTM, boosting, PySR, análogos y ventanas concatenadas largas quedan aplazados hasta contar con una hipótesis específica. UV8-UTC y SK02 conservan su estado de producción y el envío es manual. La fase 08B queda abierta para revisión del equipo.
