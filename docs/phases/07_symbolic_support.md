# Fase 07 — Soporte físico y neurosimbólico selectivo

**Aprobada técnicamente.** E16 50/50 sin correcciones es el candidato principal. E04 peso 1 es la referencia individual eficiente y E00 común es el control histórico. [D024](../DECISIONS.md#d024--aprobación-técnica-de-fase-07-y-apertura-exclusiva-de-fase-08)

## Protocolo y criterios

Se congelaron cuatro medias 50/50: E04 o E04 calibrado con CNN dilatada o U-Net. Se reutilizaron los 12 bundles completos de semilla 0 y 25 épocas. E16, la media de E04 y E04 calibrado, es el control principal. Todos los casos usan las mismas celdas y horas oficiales, denominadores de Skill y corte de desarrollo de 06B. El cotejo exige SHA-256 coincidentes, cobertura completa y reproducción de métricas oficiales y de todas las horas. Las alternativas deben mejorar de forma consistente con costo defendible. Una elección entre mezclas usando F1–F3 sigue siendo exploratoria. Los checkpoints se seleccionaron en su validación histórica.

Saturación significa RH WRF ≥100 %. WRF solo aporta etiquetas y residuos históricos. La prevalencia y los seis intervalos (cortes 60, 80, 90, 95 y 100 %) se estiman en horas oficiales de F1 para F2 y F1–F2 para F3. La logística L2 (0,001, intercepto libre) usa RH/T predichas e interpoladas de GFS, seno y coseno de hora UTC y DEM. La elevación es fija y está disponible en inferencia. Sirve como descriptor de régimen térmico local. El ajuste acotado suma un múltiplo de la probabilidad centrada en la prevalencia, eligiendo el entero de −5 a +5 por MSE histórico tras clipping. El modelo de dos partes estima 100 por la probabilidad de saturación más la media no saturada por intervalo ponderada por la probabilidad complementaria. Controles: RH cruda, clipping, desplazamiento constante y por intervalos. Se evalúan Brier, fiabilidad por deciles de probabilidad, precisión, recobrado y falsas alarmas. La decisión de incorporar depende también del RMSE RH global, del sesgo saturado y del Skill.

Para T se correlaciona el residuo de E16 con las mismas siete variables disponibles en inferencia. El control ajusta una regresión lineal ridge (0,01, intercepto libre) en folds anteriores y limita la corrección a ±1 K. El criterio para iniciar PySR exige señal transferible y ventaja reproducible frente a ese control. El experimento E08 permanece como antecedente negativo y la destilación sigue condicionada a una meta de compresión.

## Cotejo de datos y E11

Los cuatro hashes locales coinciden con A01. Kaggle Rules y Data no devolvieron contenido accesible. Sigue pendiente confirmar la versión oficial exacta, la procedencia completa y los permisos para distribuir pesos y estadísticas derivadas. El PDF registrado en A01 y el README restringen el entrenamiento a los datos oficiales. Test y plantilla se cotejaron solo por hash. El holdout no se usa para ajustar o puntuar. [A01](01_data_audit.md#procedencia-discrepancias-y-revisión-pendiente) · [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Data](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/data)

El contrato establece RH en % y T en K. El diagnóstico UCAR NCL wrf_rh usa saturación sobre agua líquida. NOAA distingue que GFS hasta v16 usa una definición con contribución del hielo a temperaturas suficientemente bajas. El código actual de Open-Meteo también contempla agua y hielo y aplica límites a RH. Ninguna de estas fuentes identifica la rutina ni su versión exacta para los NPZ reprocesados. Con RH/T solos, la identidad algebraica de 06B no distingue convenciones ni recupera vapor independiente. E11 queda sin entrenamiento hasta confirmar diagnóstico, nivel y tratamiento de saturación de la fuente. El hielo tiene menor presión de saturación que el agua a temperaturas bajo cero. Cambiar de convención modifica el vapor reconstruido y la interpretación del 100 %. Los ceros de RH deben mapear a cero vapor sin logaritmo. Un ensayo posterior debe validar T y e_s finitos, restringir T al dominio defendible del cálculo antes de dividir, usar e_s positivo estable y probar RH=0, transición de fase y clipping. Comparar cabezales directos con y sin clipping y (e,T) en la misma CNN, conservando capacidad, presupuesto, objetivo en RH/T original y controles de V/U antes de probar complementariedad con E16. [UCAR](https://www.ncl.ucar.edu/Document/Functions/Built-in/wrf_rh.shtml) · [NOAA GSL-76](https://repository.library.noaa.gov/view/noaa/72271/noaa_72271_DS1.pdf) · [Open-Meteo](https://github.com/open-meteo/open-meteo/blob/main/Sources/App/Helper/Meteorology.swift)

## Reproducción

```powershell
$env:PYTHONPATH = 'src'
$env:OMP_NUM_THREADS = '4'
$env:OPENBLAS_NUM_THREADS = '4'
.venv/Scripts/python.exe experiments/phase07.py data .local-runs .local-runs/phase07-verified
.venv/Scripts/python.exe -m unittest discover -s tests
```

Usar otra ruta para repetir. Cada JSON local contiene hashes, entorno, coeficientes ajustados, métricas oficiales y de todas las horas, RMSE/MAE/sesgo por variable, U/V en viento fuerte, conteos de detección, fiabilidad e IC95 % pareados con 2.000 remuestreos a uno y tres días. Los IC se condicionan a checkpoints y calibradores fijos. La latencia CPU de un caso por fold usa cuatro hilos, cinco calentamientos y treinta réplicas desde preprocesamiento hasta corrección. El costo de almacenamiento suma los bundles completos y el tamaño numérico estimado de los coeficientes de la variante.

## Mezclas fijas

| Fold | Variante | Skill | RMSE RH/T/U/V | ΔSkill vs E16 [IC95 % 3 d] | CPU p50/p95 ms | MB |
|---|---|---:|---|---|---|---:|
| F1 | E16 | 0.525182 | 7.602/0.833/1.503/1.325 | +0.000000 [+0.00000, +0.00000] | 30.81/32.75 | 3.06 |
| F1 | E04+dilated | 0.524613 | 7.521/0.846/1.501/1.325 | -0.000569 [-0.00143, +0.00057] | 30.47/34.05 | 3.06 |
| F1 | calibrated+dilated | 0.526680 | 7.589/0.833/1.493/1.322 | +0.001497 [+0.00020, +0.00296] | 28.31/32.05 | 3.06 |
| F1 | E04+unet | 0.524845 | 7.539/0.844/1.505/1.321 | -0.000337 [-0.00143, +0.00108] | 34.39/36.08 | 3.15 |
| F1 | calibrated+unet | 0.526890 | 7.611/0.830/1.497/1.318 | +0.001707 [+0.00010, +0.00342] | 36.73/84.26 | 3.15 |
| F2 | E16 | 0.430870 | 9.710/0.995/1.732/1.596 | +0.000000 [+0.00000, +0.00000] | 30.99/31.87 | 3.06 |
| F2 | E04+dilated | 0.427072 | 9.729/1.001/1.748/1.609 | -0.003798 [-0.00542, -0.00237] | 31.63/31.79 | 3.06 |
| F2 | calibrated+dilated | 0.427299 | 9.742/0.996/1.753/1.606 | -0.003571 [-0.00657, -0.00077] | 30.02/31.92 | 3.06 |
| F2 | E04+unet | 0.431336 | 9.649/0.989/1.734/1.603 | +0.000467 [-0.00087, +0.00196] | 31.50/36.10 | 3.15 |
| F2 | calibrated+unet | 0.432061 | 9.662/0.988/1.733/1.597 | +0.001191 [-0.00096, +0.00352] | 31.50/35.48 | 3.15 |
| F3 | E16 | 0.462553 | 9.767/0.932/1.645/1.459 | +0.000000 [+0.00000, +0.00000] | 31.10/32.05 | 3.07 |
| F3 | E04+dilated | 0.461140 | 9.858/0.931/1.642/1.467 | -0.001413 [-0.00319, +0.00115] | 30.85/39.25 | 3.07 |
| F3 | calibrated+dilated | 0.463572 | 9.630/0.926/1.646/1.467 | +0.001019 [-0.00223, +0.00461] | 30.69/33.47 | 3.07 |
| F3 | E04+unet | 0.462615 | 9.799/0.931/1.643/1.458 | +0.000062 [-0.00166, +0.00201] | 33.37/36.08 | 3.16 |
| F3 | calibrated+unet | 0.463042 | 9.640/0.927/1.658/1.461 | +0.000490 [-0.00418, +0.00467] | 35.81/41.42 | 3.16 |

### Correlación de errores

| Par | F1 RH/T/U/V | F2 RH/T/U/V | F3 RH/T/U/V |
|---|---|---|---|
| E04+dilated | 0.942/0.962/0.961/0.953 | 0.929/0.965/0.954/0.960 | 0.895/0.915/0.927/0.932 |
| E04+unet | 0.932/0.955/0.953/0.943 | 0.919/0.944/0.949/0.949 | 0.863/0.914/0.917/0.915 |
| E04+calibrated | 0.943/0.951/0.956/0.958 | 0.940/0.937/0.954/0.962 | 0.884/0.907/0.924/0.932 |
| dilated+unet | 0.938/0.963/0.957/0.950 | 0.925/0.948/0.942/0.947 | 0.891/0.920/0.930/0.920 |
| dilated+calibrated | 0.941/0.951/0.958/0.957 | 0.937/0.930/0.950/0.960 | 0.870/0.890/0.916/0.930 |
| unet+calibrated | 0.934/0.940/0.950/0.948 | 0.928/0.920/0.931/0.941 | 0.866/0.888/0.921/0.913 |

## Probabilidad de saturación

| Fold | Base | Método | Brier | Precisión / recobrado (p≥0,3) | FP / tasa FP (p≥0,3) |
|---|---|---|---:|---|---|
| F2 | E04 | prior | 0.050091 | — / 0.0% | 0 / 0.0% |
| F2 | E04 | binned | 0.037309 | 44.2% / 45.1% | 16808 / 3.0% |
| F2 | E04 | logistic | 0.037455 | 43.4% / 41.2% | 15831 / 2.8% |
| F2 | E16 | prior | 0.050091 | — / 0.0% | 0 / 0.0% |
| F2 | E16 | binned | 0.036956 | 45.1% / 45.5% | 16370 / 2.9% |
| F2 | E16 | logistic | 0.036908 | 44.8% / 41.7% | 15174 / 2.7% |
| F3 | E04 | prior | 0.025046 | — / 0.0% | 0 / 0.0% |
| F3 | E04 | binned | 0.015950 | 52.1% / 44.7% | 2804 / 1.0% |
| F3 | E04 | logistic | 0.015873 | 52.9% / 40.7% | 2470 / 0.9% |
| F3 | E16 | prior | 0.025046 | — / 0.0% | 0 / 0.0% |
| F3 | E16 | binned | 0.015737 | 53.0% / 46.4% | 2803 / 1.0% |
| F3 | E16 | logistic | 0.015593 | 54.6% / 42.2% | 2388 / 0.8% |

## Controles de RH y T

| Fold | Variante | Skill | ΔSkill vs E16 [IC95 % 3 d] | RMSE RH / T | Sesgo RH saturada | FP RH≥100 | CPU p50/p95 ms |
|---|---|---:|---|---|---:|---:|---|
| F1 | E16 | 0.525182 | +0.000000 [+0.00000, +0.00000] | 7.602/0.833 | -4.97 | 4023 | 30.81/32.75 |
| F2 | E16 | 0.430870 | +0.000000 [+0.00000, +0.00000] | 9.710/0.995 | -7.56 | 1411 | 30.99/31.87 |
| F2 | E04-clip | 0.424514 | -0.006356 [-0.00770, -0.00518] | 9.861/1.007 | -7.99 | 1633 | 16.00/19.38 |
| F2 | E04-constant | 0.424686 | -0.006183 [-0.00781, -0.00480] | 9.843/1.007 | -8.24 | 1350 | 14.97/16.36 |
| F2 | E04-binned | 0.424309 | -0.006560 [-0.00773, -0.00560] | 9.882/1.007 | -9.10 | 90 | 15.97/17.25 |
| F2 | E04-bounded | 0.424480 | -0.006389 [-0.00758, -0.00535] | 9.864/1.007 | -8.53 | 471 | 17.47/18.97 |
| F2 | E04-two_part | 0.408212 | -0.022658 [-0.03006, -0.01634] | 11.515/1.007 | -9.37 | 0 | 12.63/22.47 |
| F2 | E16-clip | 0.430912 | +0.000042 [+0.00003, +0.00006] | 9.705/0.995 | -7.78 | 1411 | 29.68/32.25 |
| F2 | E16-constant | 0.431117 | +0.000248 [-0.00011, +0.00054] | 9.684/0.995 | -8.03 | 1210 | 31.86/33.02 |
| F2 | E16-binned | 0.430400 | -0.000469 [-0.00134, +0.00046] | 9.757/0.995 | -8.82 | 124 | 31.82/32.26 |
| F2 | E16-bounded | 0.430812 | -0.000057 [-0.00036, +0.00032] | 9.715/0.995 | -8.33 | 408 | 35.96/39.54 |
| F2 | E16-two_part | 0.413747 | -0.017122 [-0.02457, -0.01011] | 11.446/0.995 | -9.13 | 0 | 32.14/34.82 |
| F2 | E16-thermal | 0.429710 | -0.001159 [-0.00141, -0.00091] | 9.710/1.005 | -7.56 | 1411 | 30.52/34.60 |
| F3 | E16 | 0.462553 | +0.000000 [+0.00000, +0.00000] | 9.767/0.932 | -6.72 | 437 | 31.10/32.05 |
| F3 | E04-clip | 0.450103 | -0.012450 [-0.01494, -0.00909] | 10.223/0.952 | -7.25 | 502 | 15.15/15.99 |
| F3 | E04-constant | 0.450143 | -0.012410 [-0.01434, -0.00964] | 10.219/0.952 | -7.71 | 383 | 14.66/15.98 |
| F3 | E04-binned | 0.450080 | -0.012473 [-0.01535, -0.00842] | 10.226/0.952 | -8.55 | 28 | 15.99/16.26 |
| F3 | E04-bounded | 0.449953 | -0.012600 [-0.01546, -0.00865] | 10.238/0.952 | -7.96 | 121 | 18.61/18.87 |
| F3 | E04-two_part | 0.406436 | -0.056117 [-0.07147, -0.03243] | 14.653/0.952 | -9.08 | 0 | 18.68/19.12 |
| F3 | E16-clip | 0.462580 | +0.000027 [+0.00002, +0.00005] | 9.764/0.932 | -7.07 | 437 | 25.31/31.82 |
| F3 | E16-constant | 0.462480 | -0.000072 [-0.00106, +0.00068] | 9.774/0.932 | -7.59 | 321 | 31.80/32.91 |
| F3 | E16-binned | 0.462622 | +0.000070 [-0.00036, +0.00061] | 9.760/0.932 | -8.32 | 23 | 31.28/31.97 |
| F3 | E16-bounded | 0.462499 | -0.000054 [-0.00041, +0.00043] | 9.772/0.932 | -7.65 | 144 | 32.97/40.35 |
| F3 | E16-two_part | 0.416551 | -0.046002 [-0.06089, -0.02376] | 14.433/0.932 | -8.85 | 0 | 31.86/34.68 |
| F3 | E16-thermal | 0.462656 | +0.000103 [-0.00033, +0.00047] | 9.767/0.931 | -6.72 | 437 | 33.56/34.77 |

## Lectura de resultados y decisión

**Recarga independiente.** Los tres JSON de `.local-runs/phase07-audit-20261201-182534/` coincidieron con los de `phase07-verified` en todos los campos salvo las mediciones de latencia. Se cotejaron las 49 filas con resultados del registro y las tres entradas de experimentos aplazados. Se corrigieron cuatro identificadores que coincidían entre calibración probabilística y corrección de RH por intervalos.

**Cotejo 06B.** Se verificaron 36 hashes de archivos de 12 bundles (configuración, normalización y pesos). Se reprodujeron métricas de los modelos individuales y de E16 en horas oficiales y en todas las horas, con cobertura completa. La salida E04 coincidió exactamente con las predicciones archivadas de fase 05. E16 aventaja a E04 en Skill por +0,007808, +0,006398 y +0,012485. Reduce el RMSE de RH, T, U y V en los tres folds. La ganancia observada corresponde al promedio de dos redes residuales con errores parcialmente complementarios. Pasaron 19 pruebas del repositorio, el autocontrol sintético de logística, bins y falsos positivos, y las comprobaciones en datos reales de paridad entre inferencia por lote y por caso.

**Ensembles.** E04 calibrado + U-Net logra ΔSkill de +0,001707, +0,001191 y +0,000490. Solo en F1 el IC excluye cero. Empeora el RMSE global de U y V en F2 y F3. En viento fuerte baja el RMSE de U en los tres folds, pero en F2 sube V de 3,106 a 3,127 m/s. Sus 311.182 parámetros superan a los 287.912 de E16 y la latencia mediana medida es mayor en los tres folds. La pareja calibrado + dilatada lidera en F3 y retrocede en F2. Los errores menos correlacionados suelen dar más margen para promediar, aunque la magnitud de los errores individuales determina el beneficio. Se conserva E16. Calibrado + U-Net queda como alternativa de investigación. El cotejo de latencia incluye un solo caso por fold y las medianas absolutas de esta sesión fueron mayores que en 06B, con concurrencia parcial al inicio. Las comparaciones se leen dentro de esta corrida.

**Detección.** Se reprodujeron exactamente los conteos, precisión y recobrado de E04 y GFS de 06B y los Brier archivados a partir del mismo protocolo. Para E16 con RH ≥95 %, precisión/recobrado fueron 45,2/57,5 %, 45,1/45,5 % y 53,0/46,4 %. Con RH ≥100 %, la precisión sube a 68,2/69,0/72,0 % y el recobrado cae a 17,5/10,6/16,5 %. La logística de E16 gana marginalmente en Brier frente a intervalos, pero con p≥0,3 reduce los falsos positivos a costa de recobrado. El error absoluto de calibración ponderado por deciles de probabilidad favorece intervalos para E16: 0,00236/0,00341 frente a 0,00428/0,00363 de logística en F2/F3. Se conservan intervalos y logística como diagnósticos opcionales. La comparación varía con el umbral y carece de una prueba independiente fuera de desarrollo.

**Correcciones de RH.** Clipping mejora muy poco el RMSE global de E16 (≈0,004 y 0,003 puntos RH) y agrava el sesgo de saturación. Los desplazamientos por intervalo y el acotado evitan muchas falsas alarmas al reducir la salida en los casos con alta probabilidad, y también agravan el sesgo saturado. El acotado selecciona −4 en ambos cortes de E16 y empeora el RMSE global en ambos. El modelo de dos partes elimina las alarmas con RH≥100 y también pierde todos los verdaderos positivos a ese umbral. El RMSE global sube a 11,446/14,433. Las correcciones RH dejan T, U y V intactos. Se descartan los ajustes ensayados para el candidato.

**Residuos térmicos.** Para E16, las correlaciones marginales del residuo T con los siete predictores disponibles tienen magnitud máxima 0,044/0,063/0,074 por fold. La correlación con elevación es −0,003/−0,019/−0,029 y la de seno de hora cambia de signo. El control paramétrico deteriora F2 (+0,010 K de RMSE T) y apenas mejora F3 (≈−0,001 K, IC de ΔSkill incluye cero). RH, U y V permanecen intactos. La señal medida no abre PySR. E11 requiere metadatos del reprocesado. La destilación y la repetición de E08 quedan fuera de la fase.

**Candidato de desarrollo aprobado.** E16 50/50 sin correcciones. El ensemble es neuronal con baseline estadístico. La detección de saturación y el control térmico son estadísticos. El análisis de vapor fue físico y algebraico. No hubo búsqueda simbólica. La selección de fase 07 se apoya en F1–F3, sus checkpoints históricos y semilla 0. La evaluación independiente corresponde a fase 08. [Registro experimental](../../experiments/registry.csv) · [Fase 08](08_final_evaluation.md)
