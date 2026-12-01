# Fase 05 — Aprendizaje residual físico-estadístico

Estado: TECHNICAL_COMPLETE · comparaciones aprobadas tras cotejo de artefactos y pruebas. [Verificación de fase 05](06_neural_models.md#verificación-de-fase-05)

## Dependencias
04

## Objetivo y alcance
Comparar climatología/anomalías/Ridge, loss, ventanas y topografía; corrección térmica según EDA. Ablaciones E02–E08.

## Criterio de aceptación
Comparaciones justas con control y candidato reproducible; documentar negativos.

## Guías
Consultar [contexto](../PROJECT_CONTEXT.md), [contrato](../DATA_CONTRACT.md) y [validación](../VALIDATION.md) según corresponda.


## Protocolo y límites

La aprobación técnica de E00 cubre reproducción adaptada, trazabilidad, conservación e inferencia. Pasaron 16 pruebas. Se cotejaron los SHA-256 locales y los tres informes de recarga de 04B. El score histórico del starter sigue sin reproducirse porque su corte coincide con el holdout. QUICK solo cubre F1, dos épocas y semilla 0. La procedencia oficial y las reglas completas de Kaggle siguen pendientes. Los checkpoints se seleccionan en los mismos folds de desarrollo reportados. Las mediciones de latencia pueden verse afectadas por concurrencia.

La comparación principal usa la CNN original con el procesamiento común en ambos brazos. E00 común aprende respecto a climatología horaria WRF. E04 aprende respecto a esa climatología más la anomalía GFS interpolada con peso 1. Cada ajuste recalcula las estadísticas del residual solo con las horas de entrenamiento del fold. D0, semilla 0, 25 épocas, MSE normalizada, batch 32, AdamW, OneCycleLR y ventana original permanecen fijos. Los presupuestos son 725, 1200 y 1750 pasos por brazo para F1, F2 y F3. Se selecciona como en E00 por Skill local all-hours. Se compara principalmente con RMSE global normalizado por los denominadores fijos en horas oficiales. Los informes también conservan Skill local y métricas all-hours.

E03 compara climatología, interpolación directa, anomalías de peso 1 y pesos por variable ajustados por mínimos cuadrados en train. E08 prueba sobre el baseline de peso 1 una corrección de T fija y otra calibrada en train. La corrección multiplica la elevación relativa a un promedio 9×9 por la anomalía térmica GFS dividida por 2,0652 K. Esto permite evaluar una respuesta topográfica a las anomalías conservando el promedio horario local de ajuste de WRF. El coeficiente fijo de −0,004 K/m escala esta interacción. Su valor no estima el gradiente WRF observado. E02 prueba clipping como transformación de una copia de la predicción con targets intactos.

## Reproducción

```powershell
$env:PYTHONPATH = 'src'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
.venv/Scripts/python.exe -m unittest discover -s tests -v
.venv/Scripts/python.exe -m hackathonpucp.starter_eval data .local-runs/phase05-quick-terrain-F1 F1 --processing common --terrain --epochs 2
foreach ($baseline in 'climatology','anomaly') {
  foreach ($fold in 'F1','F2','F3') {
    .venv/Scripts/python.exe -m hackathonpucp.starter_eval data ".local-runs/phase05-$baseline-$fold" $fold --processing common --baseline $baseline
    if ($LASTEXITCODE) { throw "$baseline $fold" }
  }
}
foreach ($fold in 'F1','F2','F3') {
  .venv/Scripts/python.exe -m hackathonpucp.residual_eval data .local-runs ".local-runs/phase05-stats-$fold" $fold statistical
  .venv/Scripts/python.exe -m hackathonpucp.residual_eval data .local-runs ".local-runs/phase05-diagnostics-$fold" $fold cnn
}
.venv/Scripts/python.exe experiments/phase05_report.py --finalize
```

Usar un directorio nuevo por ejecución. Los JSON registran hashes, configuración y resultados. Los bundles de CNN incluyen pesos seleccionados, escalas, climatologías y log por época. El diagnóstico verifica métricas al recargar y guarda mapas locales de RMSE y sesgo, diferencias de error entre vecinos y estratos por elevación, hora UTC, velocidad WRF, saturación RH y anomalía térmica GFS. Las métricas usan error predicción menos WRF. El residual de aprendizaje del baseline es WRF menos baseline.

Los diagnósticos CNN conservan predicciones crudas en `predictions_raw.npz`. Durante el control F1 se añadió la opción E07 al archivo del runner. El reporte de esa corrida mide el hash del archivo al cierre, después de la adición. Se conserva en la misma carpeta una reconstrucción del runner sin el cambio E07, con SHA-256 `1c4aaf103ca17458c68469c6940131f7b3571ea2aa80a1509df68dca3ca09473`. La rama E07 se activa mediante `--terrain`, ausente del control.

## Criterios de decisión

Proponer una variante si mejora de forma consistente en F1–F3 con idéntica cobertura y un costo medido aceptable. Conservar el control si la evidencia es mixta. Buscar confirmación con semillas adicionales antes de declarar estabilidad. E07, E05, climatologías recientes y la interacción viento-terreno permanecen como experimentos separados. MAE, D1–D3 y ventanas alternativas continúan abiertas. Las fases 06 y 07 requieren revisión y autorización. El holdout permanece reservado.

## Resultados estadísticos E03 y E08

Skill con denominadores fijos y horas oficiales. El registro incluye RMSE por canal y fold. Los informes locales `.local-runs/phase05-stats-F*/report.json` conservan métricas locales y all-hours, coeficientes, estratos y hashes.

| Baseline | F1 | F2 | F3 |
|---|---:|---:|---:|
| Climatología WRF | 0,439569 | 0,242239 | 0,063001 |
| Interpolación GFS | 0,018746 | −0,069152 | −0,123200 |
| Climatología más anomalía, peso 1 | 0,478502 | 0,344642 | 0,315717 |
| Pesos calibrados por variable | 0,487242 | 0,350622 | 0,327744 |
| Peso 1 más corrección térmica fija | 0,437702 | 0,292928 | 0,225337 |
| Peso 1 más corrección térmica calibrada | 0,478503 | 0,344643 | 0,315710 |

El ajuste por variable obtiene mayor Skill en F1–F3 y reduce RMSE de T y V. El RMSE de U sube de 1,665 a 1,682 m/s en F1, de 1,871 a 1,891 en F2 y de 1,913 a 1,920 en F3. Mantener peso 1 para E04 y considerar la calibración como candidato posterior con control idéntico. La corrección térmica fija eleva el RMSE de T en 0,337–0,747 K. La calibrada cambia el Skill en menos de 0,00001 y pierde en F3. Esta formulación carece de señal suficiente para repetirla con CNN. E08 tampoco resuelve la hipótesis general de H2 sobre información topográfica útil.

## Referencia histórica de desarrollo

| Fold | E00 oficial / all-hours | RMSE oficial RH / T / U / V | Época seleccionada | Tiempo (s) |
|---|---:|---:|---:|---:|
| F1 | 0,509364 / 0,494195 | 7,747 / 0,942 / 1,510 / 1,330 | 20 | 778,3 |
| F2 | 0,408186 / 0,389835 | 10,357 / 1,065 / 1,759 / 1,641 | 18 | 1098,4 |
| F3 | 0,430699 / 0,421681 | 10,492 / 1,028 / 1,699 / 1,526 | 21 | 1030,4 |

[Métricas, costo y paridad de fase 04](04_starter_baseline.md#control-de-25-épocas).

## Ablación topográfica E07

Se añadieron al DEM las pendientes este/norte y su magnitud, estandarizadas sobre la grilla oficial local. En la entrada del decodificador se conservaron los pesos iniciales del control y se inicializaron en cero los pesos de las tres entradas nuevas. Una comprobación directa verificó paridad de predicciones iniciales. QUICK obtuvo Skill 0,483775 frente a 0,482977 del control común previo sobre F1 y RMSE RH/T/U/V de 7,886/1,029/1,597/1,376. La diferencia de 0,000798 en dos épocas es exploratoria y queda pendiente verificar persistencia a presupuesto completo, en otros folds y con otras semillas. El costo adicional de convolución es de 1728 pesos. [Registro experimental](../../experiments/registry.csv)

## Diagnóstico de los residuos de referencia

En horas oficiales de F1–F3, U+V representan 61,2 %, 61,0 % y 60,0 % de la suma de RMSE normalizados de E00. El mayor RMSE de V cae a las 21 UTC en los tres folds. Para U ocurre a las 21 UTC en F1/F2 y a las 12 UTC en F3. La banda con peor RMSE de ambas componentes es ≥5000 m en F1 y 2000–3000 m en F2/F3.

En el estrato de velocidad WRF ≥p90 del ajuste, el RMSE U/V del baseline de anomalías es 3,49/2,48, 3,79/3,48 y 3,83/3,10 m/s. E00 alcanza 2,82/2,30, 3,40/3,25 y 3,00/2,33 m/s para ese mismo estrato. Por debajo de p50 los errores son más bajos y la diferencia entre procedimientos menor. El cociente de la diferencia cuadrática entre vecinos sobre la energía del error de U/V de E00 es 0,27–0,33 hacia el norte y 0,34–0,39 hacia el este. Los mapas de RMSE y sesgo por celda permiten localizar la señal sin asumir que la rugosidad demuestra un mecanismo físico.

En saturación WRF, el sesgo RH de E00 es −5,33, −7,86 y −5,90 puntos porcentuales. El clipping elimina valores fuera de rango y el sesgo en saturación queda en −5,59, −8,00 y −6,29. La asociación lineal de WRF menos baseline con elevación relativa cambia por régimen y fold. En anomalías GFS frías es −0,11, −0,45 y −0,06 K/km para el baseline, y pasa a +0,26, +0,23 y +0,06 K/km en E00. Estos estratos evalúan asociaciones descriptivas. Los JSON y mapas están en `.local-runs/phase05-starter-diagnostics-F*/`.

Para una eventual fase 06, partir del mejor control reproducible y pedir mejora por componente U/V y en las horas ventosas con el mismo protocolo y costo comparable. Para una eventual fase 07, requerir señal de residuo estable entre folds y mejora sobre un modelo paramétrico simple. La corrección térmica ensayada aporta evidencia insuficiente para justificar una búsqueda simbólica en T.

En la primera pareja completa, F1, E04 subió 0,007944 de Skill sobre E00 común y 0,038872 sobre su baseline de anomalías. RH y T mejoraron globalmente. El RMSE global U/V subió de 1,510/1,330 a 1,527/1,344 m/s, mientras que en el estrato de viento ≥p90 pasó de 2,817/2,304 a 2,811/2,262 m/s. La mejora global de Skill en F1 convive con un deterioro global en los dos canales de viento. [Registro experimental](../../experiments/registry.csv)

## Comparación completa E00 común frente a E04

El bootstrap pareado por días UTC dio intervalos percentiles 95 % de ΔSkill oficial de [0,00368; 0,01231] en F1, [0,01115; 0,02152] en F2 y [0,00925; 0,02919] en F3. Se remuestrearon 26, 30 y 15 días completos con reemplazo durante 2000 réplicas por fold, usando `numpy.random.default_rng(0)` y los mismos índices para los dos modelos. Para cada réplica se sumaron errores al cuadrado y celdas por canal sobre las horas oficiales, y se recalculó el RMSE global y el Skill. Estos intervalos condicionan el resultado a los checkpoints y periodos observados.

RH y T mejoran en los tres folds. U y V mejoran globalmente en F2 y F3 y empeoran ligeramente en F1. En viento ≥p90, V mejora en los tres y U queda casi igual en F1/F2 y empeora en F3. La evidencia apoya E04 como candidato de desarrollo. E05 alineada a denominadores fijos, semillas adicionales y una confirmación de E07 a presupuesto completo siguen pendientes. Se mantienen E00 común como control, peso 1 para el candidato evaluado y E02 como postprocesamiento propuesto para revisión.

| Fold | Modelo | Skill oficial / all-hours | Skill local oficial / all-hours | RMSE oficial RH / T / U / V | Época | Tiempo (s) |
|---|---|---:|---:|---|---:|---:|
| F1 | starter | 0.509364 / 0.494195 | 0.125990 / 0.123064 | 7.747 / 0.942 / 1.510 / 1.330 | 20 | 778.3 |
| F1 | cnn_climatology | 0.509430 / 0.494258 | 0.126125 / 0.123189 | 7.746 / 0.941 / 1.510 / 1.330 | 20 | 635.2 |
| F1 | cnn_anomaly | 0.517374 / 0.501003 | 0.143864 / 0.138407 | 7.641 / 0.858 / 1.527 / 1.344 | 16 | 661.3 |
| F2 | starter | 0.408186 / 0.389835 | 0.227120 / 0.226077 | 10.357 / 1.065 / 1.759 / 1.641 | 18 | 1098.4 |
| F2 | cnn_climatology | 0.408232 / 0.389927 | 0.227142 / 0.226161 | 10.374 / 1.064 / 1.759 / 1.640 | 18 | 1045.2 |
| F2 | cnn_anomaly | 0.424472 / 0.403794 | 0.248864 / 0.244389 | 9.865 / 1.007 / 1.746 / 1.615 | 16 | 1070.3 |
| F3 | starter | 0.430699 / 0.421681 | 0.366667 / 0.368493 | 10.492 / 1.028 / 1.699 / 1.526 | 21 | 1030.4 |
| F3 | cnn_climatology | 0.430695 / 0.421660 | 0.366683 / 0.368486 | 10.496 / 1.028 / 1.699 / 1.526 | 21 | 1432.7 |
| F3 | cnn_anomaly | 0.450068 / 0.436785 | 0.387721 / 0.384445 | 10.227 / 0.952 / 1.672 / 1.484 | 14 | 1069.3 |

E04 frente al control común en F1–F3 obtuvo ΔSkill +0.007944, +0.016239, +0.019373. La mejora es consistente en los folds de desarrollo. El equipo puede revisar E04 como candidato.

Los bundles reproducen las métricas en otro proceso. La latencia incluye preparación, baseline, CNN y reconstrucción con contexto disponible. La concurrencia puede afectar estos tiempos.

- F1 starter. RMSE U/V en velocidad ≥p90 2.82/2.30 m/s. Clipping RH 10295 a 0 violaciones con ΔSkill +0.000185. CPU batch 1 mediana/p95 34.83/74.22 ms, bundle 1455540 bytes.
- F1 cnn_climatology. RMSE U/V en velocidad ≥p90 2.82/2.30 m/s. Clipping RH 10313 a 0 violaciones con ΔSkill +0.000186. CPU batch 1 mediana/p95 31.63/45.96 ms, bundle 1529860 bytes.
- F1 cnn_anomaly. RMSE U/V en velocidad ≥p90 2.81/2.26 m/s. Clipping RH 12968 a 0 violaciones con ΔSkill +0.000231. CPU batch 1 mediana/p95 23.07/39.44 ms, bundle 1529857 bytes.
- F1 E04 frente al baseline de anomalías +0.038872 y frente a E00 original +0.008010.
- F2 starter. RMSE U/V en velocidad ≥p90 3.40/3.25 m/s. Clipping RH 3453 a 0 violaciones con ΔSkill +0.000023. CPU batch 1 mediana/p95 45.13/97.80 ms, bundle 1456037 bytes.
- F2 cnn_climatology. RMSE U/V en velocidad ≥p90 3.40/3.24 m/s. Clipping RH 3524 a 0 violaciones con ΔSkill +0.000023. CPU batch 1 mediana/p95 29.42/97.39 ms, bundle 1530220 bytes.
- F2 cnn_anomaly. RMSE U/V en velocidad ≥p90 3.40/3.11 m/s. Clipping RH 4875 a 0 violaciones con ΔSkill +0.000042. CPU batch 1 mediana/p95 37.88/73.97 ms, bundle 1530216 bytes.
- F2 E04 frente al baseline de anomalías +0.079829 y frente a E00 original +0.016285.
- F3 starter. RMSE U/V en velocidad ≥p90 3.00/2.33 m/s. Clipping RH 1876 a 0 violaciones con ΔSkill +0.000030. CPU batch 1 mediana/p95 4.94/5.86 ms, bundle 1455632 bytes.
- F3 cnn_climatology. RMSE U/V en velocidad ≥p90 3.00/2.33 m/s. Clipping RH 1890 a 0 violaciones con ΔSkill +0.000030. CPU batch 1 mediana/p95 4.75/5.88 ms, bundle 1533091 bytes.
- F3 cnn_anomaly. RMSE U/V en velocidad ≥p90 3.09/2.21 m/s. Clipping RH 1676 a 0 violaciones con ΔSkill +0.000035. CPU batch 1 mediana/p95 6.11/7.37 ms, bundle 1533085 bytes.
- F3 E04 frente al baseline de anomalías +0.134351 y frente a E00 original +0.019369.
