# Undécima sesión — Regímenes horarios, corrección selectiva y decisión estratégica

**08B abierta · Evidencia de desarrollo para revisión del equipo.** UV8-UTC conserva el mejor Skill público confirmado (0.47867). SK02 está generado, validado y pendiente de envío manual. El holdout final de junio y test quedan fuera de los contrastes y decisiones. [Índice](../08b_competitive_optimization.md) · [Envíos](../../../experiments/submissions.json)

## Revisión técnica de la sesión 10

El equipo aprueba los resultados descriptivos y experimentales. C01–C03 carecen de beneficio térmico transferible. El MSE común equivale aproximadamente al 90–93 % del MSE individual medio en U/V. Las características termodinámicas, cinemáticas y topográficas con Ridge no mejoran consistentemente F2/F3. Las reconstrucciones regional-local de 12 y 24 km mejoran F2 y deterioran F3. El R² local queda cerca de cero. RH regional presenta una señal exploratoria en F3. MS01/MS02 siguen aplazados. A 00 UTC el GFS interpolado y el baseline de anomalías superan a la referencia en U/V en los tres folds. En los tríos 23–00–01 emparejados el salto WRF 23→00 supera al GFS. La causa queda indeterminada. [Sesión 10](10_common_error_multiscale.md)

## Protocolo fijado antes de puntuar

- **Diagnóstico.** D0, etiquetas de desarrollo y predicciones exteriores archivadas. Hora UTC de validez. Se cotejan fechas exactas, ausencia de timestamps duplicados, orientación de ambos ejes, orden de variables, rangos compatibles con las unidades y reconstrucción bilineal mediante campos sintéticos. Se cotejan SHA-256 de train/static y de los miembros del núcleo, y se comprueban Skill, RMSE y sesgo históricos de las referencias y miembros de la sesión 09. La alineación tiempo a tiempo dentro del NPZ se apoya en el vector compartido. Las unidades y la orientación de las etiquetas se apoyan en el contrato, los ejes oficiales y su paridad con los archivos archivados. [Contrato](../../DATA_CONTRACT.md) · [Validación](../../VALIDATION.md)
- **Contrastes Z.** Z00 referencia; Z01 reemplazo de U/V por GFS bilineal; Z02 reemplazo por climatología WRF más anomalía GFS con coeficiente 1; Z03 mezcla fija 50/50 con Z02; Z04 pesos convexos separados para U y V, mínimos cuadrados de todas las celdas a 00 UTC del corte anterior y proyección a [0,1]. Los candidatos conservan exactamente RH/T y las demás horas. F1 usa B como control auxiliar y solo puntúa Z00–Z03. Z04 usa B de F1 para ajustar en F2 y UV8-UTC de F2 para ajustar en F3, siempre con evaluación posterior al ajuste. F2 incorpora una diferencia de predictor entre ajuste y evaluación. F3 usa únicamente ajuste con UV8-UTC exterior de F2. UV8-UTC usa los pesos históricos cronológicos en F2/F3.
- **Adjudicación Z.** Una configuración candidata requiere ΔSkill positivo con IC95 % de tres días por encima de cero en ambos cortes UV8-UTC, revisión de ambos componentes y viento intenso, y cobertura íntegra. Ante varios candidatos con ese respaldo se priorizará el impacto exterior que se sostenga en ambos cortes, con preferencia por la regla más simple cuando carezca de separación práctica. F1 sirve de comprobación auxiliar. La señal se identificó inspeccionando F1–F3. Estas comparaciones siguen siendo exploratorias.
- **RH regional.** Una variante. Media del error firmado de los seis miembros RH de la sesión 10, filtrada con promedio centrado reflejado de tamaño 8 (≈24 km). Se filtran también los predictores de base y su grupo termodinámico: niveles y anomalías GFS, indicadores UTC, DEM, gradientes y advección aproximada de RH/T. Ridge estandarizado con intercepto libre y penalización 0.10. Se usan horas oficiales con 00 UTC excluida del ajuste, F1 → F2 y F1/F2 → F3. La corrección firmada se resta de RH del ensemble y vale cero a 00 UTC. Se conservan T/U/V exactamente. Para continuar se requiere reducción de MSE RH de la referencia y del objetivo regional, y aumento del Skill reconstruido en ambos cortes, con respaldo pareado. Esta hipótesis se eligió exploratoriamente por la señal RH regional de la sesión 10.
- **Métricas.** RMSE global y Skill oficial en 00, 03, 06, 09, 12, 15, 18 y 21 UTC. Sesgo = predicción menos WRF. Viento intenso = rapidez WRF ≥ percentil 90 del prefijo del fold. Fracción SSE = suma de cuadrados a 00 UTC dividida por la suma en todas las horas oficiales del mismo canal. Bootstrap pareado de ΔSkill con 2.000 réplicas en bloques de uno y tres días UTC, truncados por huecos o final de muestra, con todas las celdas de cada hora observada. El bootstrap omite incertidumbre de selección de hipótesis y reajuste de modelos.

## Diagnóstico reproducido a 00 UTC

Se puntuó el 100 % de los pares disponibles según la máscara oficial. El JSON conserva los 24 conteos horarios y los índices de cada hueco de calendario.

| Fold | Horas observadas / posibles | Horas oficiales observadas / posibles | 00 UTC observadas / posibles | Pares oficiales por canal | Pares 00 UTC por canal |
| --- | --- | --- | --- | --- | --- |
| F1 | 617/720 | 207/240 | 26/30 | 507150 | 63700 |
| F2 | 719/744 | 239/248 | 30/31 | 585550 | 73500 |
| F3 | 360/360 | 120/120 | 15/15 | 294000 | 36750 |

RMSE a 00 UTC en orden RH/T/U/V (puntos porcentuales, K, m/s, m/s). La fila calibrated corresponde a E04 calibrado archivado. El baseline de anomalías calibradas usa coeficientes estimados en el prefijo. El JSON guarda sesgo, dispersión espacial y saltos horarios por campo. Los miembros disponibles varían por fold.

| Campo a 00 UTC | F1 | F2 | F3 |
| --- | --- | --- | --- |
| GFS bilineal | 7.622 / 2.336 / 0.322 / 0.287 | 8.639 / 2.425 / 0.363 / 0.306 | 10.167 / 2.443 / 0.366 / 0.316 |
| Climatología WRF | 5.735 / 0.857 / 0.877 / 0.536 | 10.761 / 1.145 / 1.049 / 0.597 | 23.761 / 1.618 / 1.400 / 0.753 |
| Anomalías originales | 3.626 / 0.263 / 0.243 / 0.185 | 5.776 / 0.449 / 0.283 / 0.208 | 8.145 / 0.412 / 0.294 / 0.238 |
| Anomalías calibradas | 3.661 / 0.288 / 0.316 / 0.188 | 5.850 / 0.467 / 0.327 / 0.228 | 7.544 / 0.581 / 0.311 / 0.275 |
| Days30 | 3.464 / 0.238 / 0.251 / 0.182 | 5.223 / 0.376 / 0.267 / 0.201 | 6.374 / 0.268 / 0.271 / 0.220 |
| half15 | 3.463 / 0.243 / 0.240 / 0.183 | 5.302 / 0.382 / 0.269 / 0.203 | 6.548 / 0.279 / 0.277 / 0.224 |
| E04 | 4.099 / 0.344 / 0.488 / 0.401 | 5.530 / 0.406 / 0.485 / 0.439 | 7.582 / 0.528 / 0.678 / 0.593 |
| calibrated | 4.058 / 0.386 / 0.476 / 0.372 | 5.414 / 0.502 / 0.492 / 0.430 | 7.953 / 0.660 / 0.709 / 0.574 |
| dilated | 3.754 / 0.281 / 0.482 / 0.394 | 6.091 / 0.406 / 0.524 / 0.523 | 7.271 / 0.550 / 0.673 / 0.562 |
| unet | 3.808 / 0.294 / 0.442 / 0.366 | 6.901 / 0.432 / 0.546 / 0.451 | 7.996 / 0.537 / 0.602 / 0.582 |
| ridge_eof | 5.601 / 0.476 / 0.870 / 0.717 | 6.691 / 0.642 / 1.048 / 0.893 | 9.627 / 0.673 / 1.118 / 0.981 |
| kernel_residual | 4.004 / 0.268 / 0.422 / 0.296 | 5.268 / 0.388 / 0.462 / 0.343 | 6.737 / 0.425 / 0.526 / 0.514 |
| W01 | 3.626 / 0.263 / 0.421 / 0.368 | 5.776 / 0.449 / 0.385 / 0.341 | 8.145 / 0.412 / 0.647 / 0.476 |
| W02 | 3.626 / 0.263 / 0.415 / 0.376 | 5.776 / 0.449 / 0.404 / 0.378 | 8.145 / 0.412 / 0.667 / 0.469 |
| S01 | 3.657 / 0.274 / 0.365 / 0.330 | 4.980 / 0.323 / 0.472 / 0.329 | 6.388 / 0.359 / 0.535 / 0.380 |
| S02 | 3.864 / 0.315 / 0.455 / 0.348 | 4.923 / 0.347 / 0.391 / 0.335 | 6.352 / 0.387 / 0.508 / 0.416 |
| SK01 | 3.846 / 0.262 / 0.450 / 0.302 | 5.159 / 0.390 / 0.407 / 0.301 | 6.594 / 0.339 / 0.421 / 0.326 |
| SK02 | 4.006 / 0.265 / 0.414 / 0.291 | 5.170 / 0.380 / 0.399 / 0.293 | 6.507 / 0.323 / 0.410 / 0.314 |
| SK02-replace | 3.728 / 0.275 / 0.441 / 0.327 | 4.944 / 0.371 / 0.413 / 0.349 | 7.184 / 0.524 / 0.514 / 0.454 |
| B | 3.768 / 0.276 / 0.442 / 0.329 | — | — |
| TH01 | 3.985 / 0.356 / 0.488 / 0.401 | — | 7.596 / 0.557 / 0.678 / 0.593 |
| TH02 | 3.655 / 0.306 / 0.488 / 0.401 | — | 6.011 / 0.384 / 0.678 / 0.593 |
| CL03 | 3.626 / 0.263 / 0.477 / 0.434 | 5.776 / 0.449 / 0.326 / 0.305 | — |
| CL06 | 3.626 / 0.263 / 0.441 / 0.351 | 5.776 / 0.449 / 0.443 / 0.411 | — |
| MLP64 | 3.870 / 0.265 / 0.391 / 0.285 | 5.803 / 0.521 / 0.556 / 0.451 | 7.418 / 0.456 / 0.847 / 0.596 |
| ridge_selected | 5.107 / 0.404 / 0.750 / 0.600 | 6.366 / 0.596 / 0.965 / 0.805 | 9.544 / 0.656 / 1.123 / 0.982 |
| TC03 | 3.626 / 0.263 / 0.382 / 0.329 | 5.776 / 0.449 / 0.365 / 0.373 | 8.145 / 0.412 / 0.435 / 0.448 |
| TC06 | 3.626 / 0.263 / 0.384 / 0.360 | 5.776 / 0.449 / 0.476 / 0.352 | — |
| TC12 | 3.626 / 0.263 / 0.479 / 0.426 | 5.776 / 0.449 / 0.515 / 0.394 | — |
| W03 | 3.626 / 0.263 / 0.407 / 0.333 | 5.776 / 0.449 / 0.378 / 0.359 | — |
| UV8-UTC | — | 5.047 / 0.374 / 0.433 / 0.365 | 7.366 / 0.526 / 0.549 / 0.497 |

GFS interpolado y las anomalías originales mejoran U/V frente al ensemble en los tres cortes. RH de anomalías originales mejora en F1 y pierde en F2/F3. T mejora en F1/F3 y pierde en F2. GFS sin corrección supera 2 K de RMSE de T en los tres cortes. Estas comparaciones son descriptivas y quedan fuera de la selección de cambios RH/T.

Saltos RMS U/V (m/s) sobre tríos completos y consecutivos. El salto WRF 23→00 supera al GFS incluso con cobertura completa en F3.

| Fold | Tríos | WRF 23→00 | WRF 00→01 | GFS 23→00 | GFS 00→01 |
| --- | --- | --- | --- | --- | --- |
| F1 | 22 | 2.649 / 2.594 | 1.641 / 1.320 | 0.574 / 0.421 | 0.413 / 0.319 |
| F2 | 29 | 2.569 / 2.753 | 1.754 / 1.503 | 0.650 / 0.493 | 0.437 / 0.350 |
| F3 | 14 | 2.728 / 2.662 | 2.120 / 1.656 | 0.707 / 0.533 | 0.439 / 0.374 |

## Resultados Z00–Z04 y comparaciones pareadas

ΔSkill e intervalos respecto de Z00 del mismo fold. RMSE y sesgos en orden RH/T/U/V.

| Fold | Variante | Skill | ΔSkill | IC95 % 1 día | IC95 % 3 días | RMSE global | RMSE 00 UTC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | Z00 | 0.530765 | +0.000000 | [+0.000000, +0.000000] | [+0.000000, +0.000000] | 7.3647 / 0.8501 / 1.4766 / 1.3014 | 3.7684 / 0.2764 / 0.4424 / 0.3290 |
| F1 | Z01 | 0.531281 | +0.000516 | [+0.000339, +0.000708] | [+0.000333, +0.000774] | 7.3647 / 0.8501 / 1.4727 / 1.3002 | 3.7684 / 0.2764 / 0.3221 / 0.2867 |
| F1 | Z02 | 0.531738 | +0.000974 | [+0.000806, +0.001162] | [+0.000799, +0.001222] | 7.3647 / 0.8501 / 1.4708 / 1.2979 | 3.7684 / 0.2764 / 0.2428 / 0.1845 |
| F1 | Z03 | 0.531549 | +0.000784 | [+0.000659, +0.000926] | [+0.000654, +0.000970] | 7.3647 / 0.8501 / 1.4718 / 1.2986 | 3.7684 / 0.2764 / 0.2890 / 0.2232 |
| F2 | Z00 | 0.436154 | +0.000000 | [+0.000000, +0.000000] | [+0.000000, +0.000000] | 9.7592 / 0.9782 / 1.7234 / 1.5725 | 5.0465 / 0.3740 / 0.4326 / 0.3648 |
| F2 | Z01 | 0.436531 | +0.000377 | [+0.000242, +0.000511] | [+0.000261, +0.000519] | 9.7592 / 0.9782 / 1.7214 / 1.5710 | 5.0465 / 0.3740 / 0.3633 / 0.3056 |
| F2 | Z02 | 0.436948 | +0.000794 | [+0.000699, +0.000887] | [+0.000709, +0.000879] | 9.7592 / 0.9782 / 1.7195 / 1.5690 | 5.0465 / 0.3740 / 0.2826 / 0.2082 |
| F2 | Z03 | 0.436799 | +0.000645 | [+0.000565, +0.000730] | [+0.000577, +0.000720] | 9.7592 / 0.9782 / 1.7200 / 1.5698 | 5.0465 / 0.3740 / 0.3058 / 0.2545 |
| F2 | Z04 | 0.436960 | +0.000807 | [+0.000710, +0.000904] | [+0.000721, +0.000894] | 9.7592 / 0.9782 / 1.7194 / 1.5690 | 5.0465 / 0.3740 / 0.2757 / 0.2085 |
| F3 | Z00 | 0.477264 | +0.000000 | [+0.000000, +0.000000] | [+0.000000, +0.000000] | 9.6367 / 0.9038 / 1.5863 / 1.4214 | 7.3660 / 0.5257 / 0.5491 / 0.4973 |
| F3 | Z01 | 0.478657 | +0.001393 | [+0.001007, +0.001793] | [+0.000896, +0.001741] | 9.6367 / 0.9038 / 1.5797 / 1.4149 | 7.3660 / 0.5257 / 0.3665 / 0.3165 |
| F3 | Z02 | 0.479064 | +0.001799 | [+0.001429, +0.002196] | [+0.001324, +0.002146] | 9.6367 / 0.9038 / 1.5778 / 1.4130 | 7.3660 / 0.5257 / 0.2941 / 0.2383 |
| F3 | Z03 | 0.478699 | +0.001435 | [+0.001134, +0.001748] | [+0.001045, +0.001725] | 9.6367 / 0.9038 / 1.5791 / 1.4150 | 7.3660 / 0.5257 / 0.3460 / 0.3200 |
| F3 | Z04 | 0.479084 | +0.001820 | [+0.001442, +0.002220] | [+0.001335, +0.002167] | 9.6367 / 0.9038 / 1.5775 / 1.4130 | 7.3660 / 0.5257 / 0.2846 / 0.2381 |

F1 carece de un ajuste Z04 anterior. Los pesos U/V de anomalías de Z04 son 0.8905/0.9352 en F2 y 0.8355/0.9785 en F3. Viento a medianoche aporta una fracción pequeña de la SSE global de U/V.

Se observaron cero pares intensos a 00 UTC en los tres cortes bajo el P90 absoluto de su prefijo. El RMSE de viento intenso global queda idéntico y el efecto de Z durante eventos intensos a medianoche permanece sin evaluar.

| Fold | P90 WRF m/s | Pares intensos globales | RMSE intenso U/V | Pares intensos 00 UTC |
| --- | --- | --- | --- | --- |
| F1 | 6.416 | 33637 | 2.7854 / 2.2511 | 0 |
| F2 | 6.187 | 53986 | 3.3383 / 3.1033 | 0 |
| F3 | 6.165 | 32802 | 2.9145 / 2.0754 | 0 |

| Fold | Variante | Sesgo global | Sesgo 00 UTC | Fracción SSE 00 UTC (%) | CPU adicional por bloque (ms) |
| --- | --- | --- | --- | --- | --- |
| F1 | Z00 | 0.2399 / -0.0217 / -0.0539 / -0.0211 | 0.6725 / 0.0104 / 0.0189 / -0.0087 | 3.29 / 1.33 / 1.13 / 0.80 | 0.00 |
| F1 | Z01 | 0.2399 / -0.0217 / -0.0613 / -0.0163 | 0.6725 / 0.0104 / -0.0405 / 0.0290 | 3.29 / 1.33 / 0.60 / 0.61 | 32.86 |
| F1 | Z02 | 0.2399 / -0.0217 / -0.0518 / -0.0198 | 0.6725 / 0.0104 / 0.0352 / 0.0017 | 3.29 / 1.33 / 0.34 / 0.25 | 19.56 |
| F1 | Z03 | 0.2399 / -0.0217 / -0.0528 / -0.0204 | 0.6725 / 0.0104 / 0.0271 / -0.0035 | 3.29 / 1.33 / 0.48 / 0.37 | 26.33 |
| F2 | Z00 | 1.3818 / -0.0097 / -0.1857 / -0.0368 | -0.3798 / 0.0972 / -0.0317 / -0.0632 | 3.36 / 1.84 / 0.79 / 0.68 | 0.00 |
| F2 | Z01 | 1.3818 / -0.0097 / -0.1827 / -0.0266 | -0.3798 / 0.0972 / -0.0075 / 0.0182 | 3.36 / 1.84 / 0.56 / 0.47 | 15.32 |
| F2 | Z02 | 1.3818 / -0.0097 / -0.1750 / -0.0301 | -0.3798 / 0.0972 / 0.0540 / -0.0098 | 3.36 / 1.84 / 0.34 / 0.22 | 28.59 |
| F2 | Z03 | 1.3818 / -0.0097 / -0.1803 / -0.0335 | -0.3798 / 0.0972 / 0.0111 / -0.0365 | 3.36 / 1.84 / 0.40 / 0.33 | 16.89 |
| F2 | Z04 | 1.3818 / -0.0097 / -0.1761 / -0.0305 | -0.3798 / 0.0972 / 0.0446 / -0.0132 | 3.36 / 1.84 / 0.32 / 0.22 | 19.58 |
| F3 | Z00 | 1.5119 / 0.0536 / -0.0717 / -0.0961 | -1.4583 / 0.1940 / 0.0766 / -0.1357 | 7.30 / 4.23 / 1.50 / 1.53 | 0.00 |
| F3 | Z01 | 1.5119 / 0.0536 / -0.0778 / -0.0769 | -1.4583 / 0.1940 / 0.0279 / 0.0185 | 7.30 / 4.23 / 0.67 / 0.63 | 10.72 |
| F3 | Z02 | 1.5119 / 0.0536 / -0.0723 / -0.0800 | -1.4583 / 0.1940 / 0.0721 / -0.0064 | 7.30 / 4.23 / 0.43 / 0.36 | 15.79 |
| F3 | Z03 | 1.5119 / 0.0536 / -0.0720 / -0.0880 | -1.4583 / 0.1940 / 0.0743 / -0.0710 | 7.30 / 4.23 / 0.60 / 0.64 | 16.11 |
| F3 | Z04 | 1.5119 / 0.0536 / -0.0722 / -0.0803 | -1.4583 / 0.1940 / 0.0729 / -0.0091 | 7.30 / 4.23 / 0.41 / 0.36 | 18.45 |

## Corrector regional exclusivo de RH

Reducción de MSE en puntos porcentuales al cuadrado. Regional activo mide el objetivo filtrado fuera de 00 UTC. El MSE RH del ensemble cubre todas las horas oficiales, con corrección cero a 00 UTC. Los IC de MSE usan tres días. El JSON conserva también el IC95 % de un día para ΔSkill.

| Fold | Ajuste | MSE regional activo cero → Ridge | Reducción regional e IC95 % | MSE RH ensemble cero → Ridge | Reducción RH e IC95 % | Skill reconstruido | ΔSkill e IC95 % 3 días |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F2 | F1 | 54.5502 → 53.2898 | +1.2604 [+0.2931, +2.4028] | 95.2415 → 94.0159 | +1.2256 [+0.3566, +2.2596] | 0.436775 | +0.000621 [+0.000192, +0.001084] |
| F3 | F1/F2 | 66.8896 → 54.5585 | +12.3311 [-6.1239, +26.7748] | 92.8660 → 86.1619 | +6.7040 [-7.5585, +17.6661] | 0.480757 | +0.003493 [-0.004152, +0.008802] |

El contraste favorece al Ridge en F2. En F3 el efecto puntual es mayor y el intervalo admite deterioro. La reconstrucción conserva exactamente T/U/V.

## Costos y comprobaciones

La corrida final tomó 151.92 s de pared en CPU y 2.61 GB de RAM de pico. Incluye carga, cotejos y bootstrap. Cero épocas neuronales y cero GPU. Los tiempos de Z incluyen interpolación a 00 UTC y sustitución en memoria, con climatologías ya ajustadas. Excluyen el costo del ensemble y el ajuste de climatologías. Z04 añade dos pesos y su ajuste usa sumas de productos. El tiempo del corrector RH para calcular rasgos, filtrarlos y aplicar Ridge fue 1826.8/1047.2 ms en F2/F3, con GFS y anomalías ya interpolados. Son mediciones de desarrollo.

Pasaron las 20 pruebas existentes y los autocontroles del runner. Se reprodujeron las métricas Z e intervalos en dos corridas. La última preserva las filas independientes del miembro neuronal calibrado y del baseline de anomalías calibradas. HEAD 697dcf8. Sin commit.

SHA-256 UV8-UTC 96b36333494290ddcbd8574bade0a6d732360b79bbc056e07fa76f822810019c. SHA-256 SK02 9abac62500cb114f76f3f4c960e5d75fe2c6535c425fc4c3fc12a96188da10cc.

## Consulta para los organizadores

> Hola. Al comparar los archivos oficiales de desarrollo observamos que la concordancia GFS–WRF en U/V aumenta a 00 UTC y que el salto WRF 23→00 supera al de GFS. ¿Pueden compartir cómo se construyeron las series? En particular, ¿cuándo se inicializa o reinicia WRF, qué horizontes y tiempos de emisión y validez se usaron, y qué regla empalma las simulaciones o selecciona entre salidas superpuestas? ¿Qué ciclos GFS y lead times corresponden a cada timestamp, y existe una tabla que relacione cada fila de los NPZ con emisión, validez, ciclo y origen WRF/GFS? ¿Qué contexto GFS previo de varios días estará disponible al emitir una predicción y qué uso permiten las reglas para calcular características causales con los timestamps de los archivos oficiales, incluidos los huecos y límites de train/test?

La consulta queda preparada para revisión y envío del equipo. Las bases archivadas v1.3 §7d restringen Kaggle a datos oficiales. Sigue pendiente cotejar versión autenticada de NPZ, parámetros vigentes de evaluación, cupo y alcance de publicación de derivados. Queda suspendido el contexto multidiario en producción hasta aclarar autorización y disponibilidad. El salto a medianoche motiva pedir metadatos sobre ciclo, reinicio, lead time y empalme. La evidencia disponible deja abierta su atribución. [Cotejo de bases y Kaggle](../08_final_evaluation.md#reglas-y-procedencia)

## Potencial predictivo restante

| Componente | Evidencia de las sesiones 09 y 10 |
| --- | --- |
| Combinación de modelos | En F3 el oracle ampliado por variable y UTC gana +0.014753. La transferencia desde cortes previos obtiene +0.003454 en F3 y −0.000081 en F2. El oracle se ajustó retrospectivamente y mide el margen de la familia probada. |
| Error común | La alta coincidencia U/V limita la diversificación con estos miembros. Ridge multivariable da señales inestables en F2/F3. |
| Error regional | RH conserva coherencia a escalas gruesas y señal exploratoria en F3. Las reconstrucciones multivariables de 12/24 km revierten su mejora en F3. |
| Error local | El R² queda cerca de cero con las características y el esquema lineal probados. U presenta 77 celdas difíciles persistentes y sesgos espaciales inestables. |
| Sesgo transferible | C01–C03 y los mapas de sesgo U aportan evidencia insuficiente para corregir con interceptos térmicos, anomalías T o mapas de signo fijo. |
| Predictibilidad pendiente | Quedan por separar información incompleta de GFS/WRF, representación de interacciones y sensibilidad al entrenamiento. Los contrastes limitan el desempeño demostrado de estas familias de modelos. |

Los datos limitan la identificación de regímenes por ciclos y lead time. La grilla GFS gruesa y la falta de orografía GFS nativa limitan la representación del relieve efectivo. Los rasgos DEM y las derivadas probadas con Ridge no resuelven por sí solos el error local. La pérdida del residual A02 en F2 frente a S02, pese a mejorar T, indica sensibilidad a cómo se combina el baseline con el entrenamiento. La reutilización de F1–F3 limita la evidencia de transferencia y la cobertura multisemilla sigue siendo parcial. [Sesión 09](09_predictive_ceiling.md) · [Sesión 10](10_common_error_multiscale.md)

## Propuesta experimental B · Interacción atmósfera–terreno

Si el equipo decide abrir esta línea posteriormente, contrastar un único brazo de viento condicionado por la dirección GFS, con proyecciones sobre pendientes este/norte del DEM oficial y una fusión local que represente exposición y canalización. Medir respecto de E04 reajustado y de una fusión de capacidad comparable con GFS y DEM sin condicionamiento direccional. Igualar datos oficiales, prefijos, semillas, épocas seleccionadas internamente, presupuesto y máscara. Mantener RH/T fijos al medir complementariedad con UV8-UTC. Reportar Skill y errores U/V por régimen, terreno y viento intenso, costo e intervalos pareados. Antes de ejecutarlo, confirmar con los organizadores los ciclos, horizontes, orientación física del viento y disponibilidad de entradas. Fijar un corte cronológico de revisión y requerir ganancia en ambos cortes posteriores y frente al control de capacidad. La orografía GFS nativa y los perfiles verticales quedan como preguntas de disponibilidad, fuera de los insumos propuestos.

Wind-Topo condiciona un modelo puntual con topografía y dirección atmosférica. Dupuy et al. estudian predictores de interacción viento–relieve en un downscaling WRF 9→1 km. Carhuancho et al. aportan un antecedente andino y el README indica que los datos del reto fueron reprocesados. Estos antecedentes justifican el contraste de representación con sus propios controles. [Dujardin y Lehning (2022)](https://doi.org/10.1002/qj.4265) · [Dupuy et al. (2023)](https://npg.copernicus.org/articles/30/553/2023/) · [Carhuancho et al. (2025)](https://doi.org/10.1016/j.aiig.2025.100143)

## Reproducción

```powershell
$env:OPENBLAS_NUM_THREADS='4'
.venv/Scripts/python.exe experiments/phase08b_session11.py --out .local-runs/phase08b-session11-repro
.venv/Scripts/python.exe -m unittest discover -s tests
```

[Runner y protocolo ejecutable](../../../experiments/phase08b_session11.py) · [Resultados privados](../../../.local-runs/phase08b-session11-final/results.json) · [Registro](../../../experiments/registry.csv)

## Recomendación de submission y continuidad

**Única configuración candidata: Z02 sobre UV8-UTC.** Sustituir U/V a 00 UTC por la climatología WRF más la anomalía GFS de la misma hora con coeficiente 1. Los IC95 % de tres días sobre UV8-UTC son positivos en F2 y F3. Z04 gana unas 0.000013 y 0.000021 unidades de Skill adicionales respectivamente en estimación puntual. Con una ventaja tan pequeña se prefiere la regla fija, que evita transferir pesos y conserva el beneficio en ambos canales. El respaldo para Z02 es exploratorio y autoriza recomendar su revisión, con generación y envío sujetos a decisión explícita del equipo.

**UV8-UTC y SK02 se conservan byte a byte.** UV8-UTC mantiene 0.47867 confirmado y SK02 sigue generado, validado y pendiente de envío manual en el registro. La revisión estratégica local anota 0.47994 con vínculo remoto pendiente. Esa discrepancia queda abierta hasta que el equipo comunique y concilie el resultado. No se produjeron CSV nuevos ni se ejecutaron envíos. [Registro oficial del equipo](../../../experiments/submissions.json) · [Anotación local](../../research/strategic_review/README.md)

| Opción | Decisión propuesta al equipo |
| --- | --- |
| A · Optimización selectiva | Conservar Z02 como el único candidato de desarrollo y resolver metadatos antes de ampliar la búsqueda. La ganancia es pequeña frente a la meta histórica de +0.015 sobre B. |
| B · Nueva arquitectura | Conservar la propuesta con controles. La inestabilidad espacial y el fallo de transferencia de Ridge no justifican abrir una matriz neuronal ahora. |
| C · Consolidar y reasignar | Priorizar la consolidación del modelo competitivo y reservar recursos para la otra mitad del reto una vez que el equipo defina y autorice su alcance. La fase 08B sigue abierta y el producto permanece aplazado. |

Siguen aplazados C01–C03, los correctores comunes multivariables, MS01/MS02, la arquitectura regional-local, ConvLSTM, ventanas largas, PySR, boosting, análogos, climatología causal neuronal y especialistas RH/T adicionales. El corrector exclusivo de RH tampoco avanza. Los IC de F3 admiten tanto beneficio como deterioro.
