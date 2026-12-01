# Fase 06 — Optimización neuronal

Estado: TECHNICAL_COMPLETE. Extensión selectiva [06B](06b_neural_extension.md) autorizada para revisión del equipo.

## Aprobación técnica

- E04 peso 1 supera a E00 común en F1–F3. La mejora se reproduce con dos semillas en F1 y los IC bootstrap con bloques de hasta tres días permanecen positivos en los tres folds con la semilla original.
- La calibración de anomalías muestra resultados mixtos frente a E04. E05 y E07 también muestran resultados mixtos y quedaron sin evaluación completa en F3.
- En la fase 06, CNN dilatada, U-Net y ConvLSTM se evaluaron exclusivamente en QUICK. Dos épocas sirven para explorar y dejan abierta la comparación entre arquitecturas.
- U y V mantienen margen de mejora. La subestimación de RH en saturación persiste con E04.
- La señal térmica residual observada todavía carece de estabilidad para justificar una búsqueda simbólica extensa. El costo medido de E04 tampoco establece un cuello de botella para destilación.

Se cotejaron 69 huellas de configuración, preprocesamiento y pesos de 23 bundles, las trazas de selección, la cobertura y la igualdad exacta de los tensores archivados con la recarga independiente de F1–F3. [D020](../DECISIONS.md#d020--aprobación-técnica-de-06-y-apertura-de-06b)

Comprobación adicional con bloques de dos días y las predicciones de recarga. Los IC95 % de ΔSkill E04–E00 común son [+0,00294; +0,01246], [+0,01046; +0,02267] y [+0,00637; +0,03127] en F1–F3.

## Protocolo

E00 común es el control histórico. E04 con anomalías de peso 1 es el candidato de partida. Los dos usan D0, folds expansivos F1–F3, datos de ajuste para climatologías y escalas, y horas oficiales UTC para la decisión. Las métricas all-hours se reportan aparte. El pipeline excluye el periodo final antes de calcular estadísticas, preparar ventanas o evaluar. La estructura y huellas locales de los NPZ están documentadas en [A01](01_data_audit.md). El cotejo con la versión y reglas completas de Kaggle sigue pendiente. [Reglas de la competencia](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules)

| Prueba | Hipótesis y control |
|---|---|
| E04 calibrado | Los mínimos cuadrados por variable en train mejoran la referencia del residual. Misma arquitectura, semilla y optimizador que E04. Se reajusta la escala residual al cambiar el baseline. |
| E05 | La MSE física ponderada por los denominadores fijos reduce el error relevante para Kaggle. Comparar con E04 MSE normalizada, manteniendo el criterio local de selección. |
| E04 selección | Elegir por Skill fijo en horas oficiales cambia el checkpoint y potencialmente el score de desarrollo. Comparación de dos checkpoints sobre exactamente la misma trayectoria. |
| E07 | Pendientes este/norte y magnitud añaden señal al DEM. Misma configuración E04. Los pesos de las tres entradas adicionales parten de cero. |
| E04 dilatada | Sustituir la segunda convolución del decoder por una convolución residual de dilatación 2 amplía el campo receptivo sin aumentar parámetros. |
| E09 | Una U-Net de un nivel captura estructura multiescala local. Conserva el encoder GFS nativo de E04 y su proyección geográfica. En WRF replica una columna para 70 × 36, reduce a 35 × 18, interpola, concatena y recorta a 70 × 35. |
| E10 | ConvLSTM de 12 canales ocultos frente a CNN concatenada con los mismos tres lags exactos, UTC, DEM y máscara. Lags ausentes con cero normalizado y bit de disponibilidad. La recurrencia conserva su estado cuando falta un lag. Entradas GFS y datos estáticos, sin WRF histórico. |

Con error residual normalizado `e`, E05 minimiza la media de `(e * std_residual / REF)²` sobre elementos supervisados. Equivale a MSE en unidades físicas dividida por `REF²` por canal. Usa todas las horas D0 para optimizar. El Skill evalúa raíces de MSE **globales** por canal sobre las horas oficiales. La media de RMSE de minibatches no estima ese objetivo de forma equivalente. La MSE ponderada aproxima la escala de la métrica con una pérdida aditiva.

QUICK usa dos épocas y solo explora F1. Una promoción requiere confirmación a 25 épocas en varios folds con cobertura equivalente y mejora defendible en Skill y viento, más costo aceptable. Se comparan también RMSE, MAE y sesgo de RH/T/U/V, dispersión entre semillas y ΔSkill pareado por días y bloques de hasta tres días UTC consecutivos. E10 se juzga contra su CNN temporal además de E04. El diagnóstico de dirección usa el ángulo vectorial circular en puntos con velocidad WRF mayor o igual al p50 del ajuste y excluye vectores nulos. Los estratos con WRF son retrospectivos. Ninguna asociación residual se interpreta como causal.

## Reproducción

```powershell
$env:PYTHONPATH = 'src'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
.venv/Scripts/python.exe -m unittest discover -s tests -v
foreach ($fold in 'F1','F2','F3') {
    .venv/Scripts/python.exe -m hackathonpucp.residual_eval data .local-runs ".local-runs/phase06-verification-$fold" $fold cnn
}
.venv/Scripts/python.exe experiments/configs/phase06.py quick F1
.venv/Scripts/python.exe experiments/configs/phase06.py core F1
.venv/Scripts/python.exe experiments/configs/phase06.py reseed F1
foreach ($fold in 'F2','F3') {
    .venv/Scripts/python.exe -m hackathonpucp.starter_eval data ".local-runs/phase06-core-E04-calibrated-$fold" $fold --processing common --baseline anomaly_calibrated --compare-selection
}
.venv/Scripts/python.exe -m hackathonpucp.starter_eval data .local-runs/phase06-core-E05-weighted-F2 F2 --processing common --baseline anomaly --loss weighted_mse --compare-selection
.venv/Scripts/python.exe experiments/configs/phase06.py core F2 --trial E07-terrain
.venv/Scripts/python.exe experiments/phase06_diagnostics.py data .local-runs .local-runs/phase06-diagnostics-final
.venv/Scripts/python.exe experiments/phase06_report.py --diagnostics .local-runs/phase06-diagnostics-final
```

Rutas nuevas por corrida. El argumento `--runs` permite apuntar a otro directorio local y `--trial` ejecutar una sola comparación de la etapa. `core` cambia, por separado, calibración, pérdida o topografía respecto al E04 archivado de la misma semilla. `reseed` repite solo E00/E04 con semilla 1 y guarda la selección alterna de E04. La matriz permite repetir en F2/F3. Los reportes locales conservan configuración, hashes, época, costo, métricas y cobertura. Los mapas y pesos permanecen en `.local-runs/`. [Registro experimental](../../experiments/registry.csv)

## Verificación de fase 05

Pasaron las 16 pruebas previas y 19 con los controles nuevos. Se recargaron E00 original, E00 común y E04 en F1–F3 en procesos nuevos. Las métricas oficiales y all-hours reprodujeron los JSON archivados. Los tensores crudos coinciden exactamente con el archivo histórico. Para los seis bundles comunes, los SHA-256 de pesos y train coinciden con el registro y las cuatro entradas con los informes. Los diagnósticos nuevos contienen las huellas de config, escalas y pesos. [Comparaciones originales](05_physics_residual.md#comparación-completa-e00-común-frente-a-e04)

Se cotejaron las 25 épocas y la selección local de los seis checkpoints, con cobertura de 100 % en ambas métricas y 725, 1.200 y 1.750 pasos por brazo en F1, F2 y F3. Las configuraciones de cada pareja difieren en el baseline. Los hashes locales respaldan este cotejo.

## Resultados

Se completaron nueve corridas de 25 épocas y ocho QUICK. El cotejo final recargó 23 bundles, incluidos los seis comunes históricos. Comparó RMSE, MAE, sesgo y Skill en horas oficiales y all-hours, con 100 % de cobertura por canal. El resultado de fase 05 documenta una mejora estadística residual. Las hipótesis de superioridad física y neurosimbólica permanecen abiertas.

### QUICK F1, semilla 0

Respecto al control E04 (0,491178), la calibración ganó 0,006506 de Skill y redujo RMSE de T y V, con mayor error en U. E07 ganó 0,000719 y redujo ligeramente RMSE global de U y V, con un pequeño aumento de ambos RMSE en viento fuerte. E05 perdió 0,001783. La CNN dilatada perdió 0,000722 con los mismos 143.956 parámetros. E09 perdió 0,002180 con 167.226 parámetros y mayor latencia. E10 ConvLSTM perdió 0,004467 contra la CNN temporal con los mismos lags y máscaras. La recurrencia redujo los errores de velocidad y dirección en viento fuerte en esta corrida, con mayor costo y peor Skill. Ambas redes temporales quedaron por debajo de E04 y cambiaron además la política de ventanas frente a este último. Los dos criterios de checkpoint eligieron la época 2 en el control. Estas diferencias exploran variantes y su costo. Para una afirmación de superioridad se requieren entrenamientos completos.

QUICK corrió en CPU con cuatro hilos. El runner incorporó durante la matriz una validación que rechaza la combinación de U-Net y E07. Las siete huellas anteriores al cambio se reproducen al retirar esa validación, que ninguna corrida activa. Los costos históricos de entrenamiento pudieron verse afectados por concurrencia. Los bancos de latencia nuevos fueron secuenciales, sobre un anchor por fold y caso, batch 1, cinco calentamientos y 30 repeticiones. RAM es el pico de memoria residente del proceso. El entorno usa PyTorch CPU y deja VRAM sin medición.

### Presupuesto completo

En F1, E04 calibrado obtuvo Skill 0,521551 en la época 20, frente a 0,517374 de E04 peso 1. El RMSE U/V pasó de 1,527/1,344 a 1,512/1,335 m/s y T de 0,858 a 0,832 K. RH subió de 7,641 a 7,783 puntos. Los cuatro canales tienen cobertura idéntica. El IC 95 % del ΔSkill a tres días va de +0,00172 a +0,00614. En viento fuerte el RMSE de U subió de 2,811 a 2,861 m/s, por lo que el beneficio global convive con un costo en ese estrato. Esta combinación de resultados justifica confirmar la variante en F2 y F3.

En F2, E04 calibrado obtuvo 0,422725 en la época 16 frente a 0,424472 de E04 peso 1. El RMSE U/V global pasó de 1,746/1,615 a 1,760/1,610 m/s. La calibración pierde 0,001747 de Skill en este fold. El IC 95 % de ΔSkill a tres días va de −0,00567 a +0,00216.

En F3, E04 calibrado obtuvo 0,450204 en la época 14 frente a 0,450068 de E04 peso 1. El RMSE U/V global pasó de 1,672/1,484 a 1,690/1,486 m/s. La ganancia de Skill es 0,000136, con IC 95 % a tres días de −0,00539 a +0,00472. El beneficio claro de esta calibración quedó en F1.

E07 sobre E04 peso 1 obtuvo 0,518917 en la época 16 de F1, ΔSkill +0,001543 e IC 95 % a tres días de +0,00051 a +0,00267. El RMSE U/V global fue 1,523/1,339 m/s. En viento fuerte U bajó de 2,811 a 2,772 m/s, V subió de 2,262 a 2,271 m/s y el RMSE de velocidad bajó de 2,892 a 2,835 m/s. Las pendientes añaden 1.728 pesos. La ganancia es pequeña y la señal en U fuerte justifica otro fold.

En F2, E07 obtuvo 0,422639 en la época 16, ΔSkill −0,001833 con IC 95 % a tres días de −0,00399 a +0,00042. El RMSE U/V global fue 1,757/1,609 m/s. En viento fuerte U subió de 3,404 a 3,442 m/s y V bajó de 3,108 a 3,062 m/s. El RMSE de velocidad fuerte bajó a 3,708 m/s. La señal de U fuerte cambió de signo entre folds.

E05 ponderada obtuvo 0,519992 en la época 17 de F1, ΔSkill +0,002618 con IC 95 % a tres días de −0,00006 a +0,00570. El RMSE U/V global fue 1,510/1,336 m/s con los mismos 143.956 parámetros. En viento fuerte empeoraron ambas componentes y el RMSE de velocidad subió de 2,892 a 2,975 m/s. Mantener la selección local en ambos brazos identifica el efecto de cambiar la pérdida dentro de este protocolo. El resultado de presupuesto completo cambia la lectura exploratoria de QUICK sobre Skill.

En F2 E05 obtuvo 0,424077 en la época 16, ΔSkill −0,000395 con IC 95 % a tres días de −0,00202 a +0,00151. Bajó el RMSE U/V global a 1,728/1,605 m/s y el RMSE de velocidad fuerte de 3,750 a 3,648 m/s. La ganancia de Skill de F1 no se repitió y el efecto sobre viento fuerte cambió de signo. Queda como ablación a dos folds.

En E04 F1 semilla 1, ambos criterios escogieron la época 18 con Skill oficial 0,519922. Las predicciones de los dos checkpoints se reprodujeron al recargar. La coincidencia también se observó con E04 calibrado en F2/F3 y E05 ponderada en F2. En E07 F1, la traza oficial habría seleccionado la época 20, con 0,520844 en el mismo conjunto de desarrollo. Se conservó el checkpoint histórico de época 16 en esa corrida. Este cotejo de criterio no implica una ganancia de generalización.

E04 superó a E00 común en las dos semillas completas de F1. La mejora media fue +0,007382, con desviación estándar muestral de 0,000795. Esto mide estabilidad local de la diferencia. La dispersión de entrenamiento para F2 y F3 queda sin estimar con semilla 0.

### Viento, humedad y soporte neurosimbólico

U y V aportaron cerca del 60 % de la suma de RMSE normalizados de E00 común en fase 05. El Skill conserva sus denominadores por canal. La velocidad y la dirección complementan ese diagnóstico.

Los IC 95 % de ΔSkill oficial E04 menos E00 común, con 2.000 remuestreos pareados, se reproducen por día. Con bloques de hasta tres días calendario consecutivos son [0,00213, 0,01245] en F1, [0,01008, 0,02330] en F2 y [0,00422, 0,03276] en F3. Se truncan bloques al final de cada tramo sin forzar continuidad a través de huecos. Cada réplica agrega sumas de cuadrados y celdas antes de calcular RMSE global. Estos intervalos condicionan la inferencia a los checkpoints y periodos observados. La dispersión entre semillas requiere ajustes independientes.

El mayor RMSE de V ocurre a las 21 UTC en los tres folds para E04. U alcanza su mayor error a las 21 UTC en F1/F2 y a las 12 UTC en F3. En viento fuerte, E04 baja RMSE de V en los tres folds y presenta el mayor deterioro de U en F3, de 2,997 a 3,092 m/s. En ese fold el RMSE de velocidad fuerte aumenta de 3,011 a 3,047 m/s pese a reducirse el error de dirección. Las diferencias cuadráticas entre celdas vecinas divididas por la energía global del error de E04 se sitúan en 0,27–0,32 hacia el norte y 0,35–0,40 hacia el este para U/V. Los mapas de RMSE y sesgo se guardan por corrida. Estos diagnósticos localizan errores y orientan la prueba de topografía.

El sesgo de E04 en saturación WRF es −5,10, −7,79 y −6,87 puntos RH. Tras clipping es −5,46, −7,99 y −7,25. La saturación persiste como problema de calibración, con un control paramétrico de humedad como hipótesis futura. En los estratos de anomalía térmica GFS fría, central y cálida, la pendiente descriptiva del residuo T respecto a elevación relativa de E04 cambia entre folds. En régimen cálido va de −0,023 a −0,263 K/km. La magnitud es variable y E08 permanece como resultado negativo para la corrección térmica probada. Estos resultados dejan abierta la necesidad de un modelo no lineal. Faltaría establecer ganancia fuera del ajuste frente a una calibración sencilla y una meta de compresión medible. Con un bundle E04 de ≈1,53 MB y unos 6–7 ms medianos por caso en CPU, todavía no se ha identificado un cuello de botella que justifique destilación.

## Selección para revisión

Conservar **E04 con anomalías GFS de peso 1**, MSE normalizada y la selección histórica. E00 común sigue como control. Las pruebas a 25 épocas aportaron mejoras locales de U, V y Skill, con resultados mixtos entre folds. La exploración de arquitectura queda acotada a QUICK. El decoder especializado quedó como hipótesis opcional. La evaluación final queda reservada y el equipo mantiene la decisión sobre fase 07.

## Tablas por corrida

| Run | Semilla | Skill oficial / all-hours | RMSE RH/T/U/V | MAE | Sesgo | Parámetros | Tiempo s | RAM/VRAM MB |
|---|---:|---|---|---|---|---:|---:|---|
| phase05-anomaly-F1 | 0 | 0.517374 / 0.501003 | 7.641/0.858/1.527/1.344 | 5.682/0.642/1.041/0.948 | 0.278/0.099/-0.109/-0.065 | 143956 | 661.3 | — / — |
| phase05-anomaly-F2 | 0 | 0.424472 / 0.403794 | 9.865/1.007/1.746/1.615 | 7.202/0.716/1.167/1.082 | 0.784/0.005/-0.084/-0.094 | 143956 | 1070.3 | — / — |
| phase05-anomaly-F3 | 0 | 0.450068 / 0.436785 | 10.227/0.952/1.672/1.484 | 7.724/0.711/1.131/1.047 | 0.366/0.075/0.076/0.050 | 143956 | 1069.3 | — / — |
| phase05-climatology-F1 | 0 | 0.509430 / 0.494258 | 7.746/0.941/1.510/1.330 | 5.809/0.728/1.034/0.941 | 0.111/0.167/0.045/0.024 | 143956 | 635.2 | — / — |
| phase05-climatology-F2 | 0 | 0.408232 / 0.389927 | 10.374/1.064/1.759/1.640 | 7.598/0.787/1.197/1.105 | 0.837/0.057/-0.002/0.051 | 143956 | 1045.2 | — / — |
| phase05-climatology-F3 | 0 | 0.430695 / 0.421660 | 10.496/1.028/1.699/1.526 | 7.926/0.788/1.174/1.086 | 1.218/0.315/0.041/-0.057 | 143956 | 1432.7 | — / — |
| phase06-core-E04-calibrated-F1 | 0 | 0.521551 / 0.504640 | 7.783/0.832/1.512/1.335 | 5.789/0.623/1.029/0.934 | 0.285/0.010/-0.095/-0.049 | 143956 | 368.9 | 1389.150208 / — |
| phase06-core-E04-calibrated-F2 | 0 | 0.422725 / 0.402386 | 9.851/1.017/1.760/1.610 | 7.144/0.735/1.177/1.072 | 0.982/0.051/-0.171/-0.028 | 143956 | 593.1 | 1413.054464 / — |
| phase06-core-E04-calibrated-F3 | 0 | 0.450204 / 0.437841 | 9.902/0.962/1.690/1.486 | 7.529/0.735/1.155/1.049 | -0.066/0.221/-0.142/-0.042 | 143956 | 784.4 | 1441.968128 / — |
| phase06-core-E05-weighted-F1 | 0 | 0.519992 / 0.503449 | 7.689/0.853/1.510/1.336 | 5.754/0.639/1.021/0.934 | 0.119/0.000/0.014/-0.045 | 143956 | 383.5 | 1389.236224 / — |
| phase06-core-E05-weighted-F2 | 0 | 0.424077 / 0.402492 | 10.043/1.019/1.728/1.605 | 7.360/0.725/1.150/1.074 | 0.800/-0.004/-0.156/-0.113 | 143956 | 595.1 | 1414.32832 / — |
| phase06-core-E07-terrain-F1 | 0 | 0.518917 / 0.502416 | 7.580/0.857/1.523/1.339 | 5.636/0.642/1.039/0.943 | 0.123/0.104/-0.091/-0.075 | 145684 | 377.0 | 1405.218816 / — |
| phase06-core-E07-terrain-F2 | 0 | 0.422639 / 0.401834 | 9.966/1.011/1.757/1.609 | 7.261/0.717/1.170/1.080 | 1.142/-0.022/-0.090/-0.134 | 145684 | 567.1 | 1440.202752 / — |
| phase06-quick-E04-calibrated-F1 | 0 | 0.497683 / 0.479842 | 8.142/0.882/1.613/1.376 | 6.148/0.655/1.124/0.961 | 1.022/-0.009/-0.016/-0.010 | 143956 | 31.4 | 1389.088768 / — |
| phase06-quick-E04-control-F1 | 0 | 0.491178 / 0.472723 | 8.098/0.937/1.603/1.386 | 6.123/0.695/1.107/0.970 | 1.195/-0.091/-0.079/-0.019 | 143956 | 28.3 | 1389.457408 / — |
| phase06-quick-E04-dilated-F1 | 0 | 0.490456 / 0.471866 | 8.206/0.940/1.599/1.382 | 6.169/0.696/1.099/0.965 | 1.464/-0.069/0.013/-0.008 | 143956 | 35.5 | 1389.19936 / — |
| phase06-quick-E05-weighted-F1 | 0 | 0.489395 / 0.470870 | 8.107/0.944/1.618/1.381 | 6.112/0.696/1.117/0.966 | 0.709/-0.086/-0.104/-0.040 | 143956 | 33.0 | 1389.09696 / — |
| phase06-quick-E07-terrain-F1 | 0 | 0.491897 / 0.473562 | 8.091/0.938/1.597/1.384 | 6.112/0.695/1.104/0.969 | 1.194/-0.085/-0.067/-0.008 | 145684 | 32.7 | 1389.11744 / — |
| phase06-quick-E09-unet-F1 | 0 | 0.488998 / 0.470394 | 8.107/0.943/1.615/1.387 | 6.115/0.694/1.113/0.971 | 1.079/-0.086/-0.050/-0.005 | 167226 | 37.2 | 1446.035456 / — |
| phase06-quick-E10-cnn-F1 | 0 | 0.485388 / 0.466616 | 8.090/0.947/1.650/1.388 | 6.100/0.703/1.140/0.970 | 1.090/-0.117/-0.086/-0.008 | 145684 | 31.2 | 1407.397888 / — |
| phase06-quick-E10-lstm-F1 | 0 | 0.480921 / 0.462048 | 8.270/0.971/1.644/1.391 | 6.235/0.705/1.139/0.971 | 1.297/-0.084/-0.087/-0.018 | 151060 | 35.4 | 1458.556928 / — |
| phase06-reseed-E00-paired-s1-F1 | 1 | 0.513102 / 0.497684 | 7.766/0.906/1.517/1.327 | 5.813/0.701/1.039/0.935 | 0.279/0.139/0.035/-0.018 | 143956 | 377.6 | 1388.806144 / — |
| phase06-reseed-E04-paired-s1-F1 | 1 | 0.519922 / 0.503277 | 7.702/0.859/1.507/1.331 | 5.757/0.640/1.024/0.938 | -0.051/0.042/-0.079/-0.049 | 143956 | 379.1 | 1388.978176 / — |

ΔSkill E04 − E00 común por fold y semilla

- F1 E00 · s0 0.509430, s1 0.513102 · media 0.511266 · DE 0.002597
- F1 E04 · s0 0.517374, s1 0.519922 · media 0.518648 · DE 0.001802
- F1 Δ · s0 0.007944, s1 0.006819 · media 0.007382 · DE 0.000795
- F2 E00 · s0 0.408232 · media 0.408232 · DE —
- F2 E04 · s0 0.424472 · media 0.424472 · DE —
- F2 Δ · s0 0.016239 · media 0.016239 · DE —
- F3 E00 · s0 0.430695 · media 0.430695 · DE —
- F3 E04 · s0 0.450068 · media 0.450068 · DE —
- F3 Δ · s0 0.019373 · media 0.019373 · DE —

| Run | RMSE U/V fuerte | RMSE velocidad global/fuerte | RMSE dirección global/fuerte (°) | Sesgo RH saturada crudo/clipping | CPU mediana/p95 ms | Bundle bytes |
|---|---|---|---|---|---|---:|
| phase05-anomaly-F1 | 2.811/2.262 | 1.368/2.892 | 33.4/29.0 | -5.10/-5.46 | 7.00/7.86 | 1529857 |
| phase05-anomaly-F2 | 3.404/3.108 | 1.648/3.750 | 39.4/37.0 | -7.79/-7.99 | 9.78/12.45 | 1530216 |
| phase05-anomaly-F3 | 3.092/2.210 | 1.552/3.047 | 33.5/24.1 | -6.87/-7.25 | 6.18/7.68 | 1533085 |
| phase05-climatology-F1 | 2.817/2.304 | 1.371/2.929 | 33.1/28.7 | -5.33/-5.59 | 5.52/6.34 | 1529860 |
| phase05-climatology-F2 | 3.396/3.244 | 1.676/3.815 | 40.0/37.6 | -7.84/-7.99 | 6.77/8.17 | 1530220 |
| phase05-climatology-F3 | 2.997/2.331 | 1.580/3.011 | 34.4/24.3 | -5.89/-6.28 | 5.37/6.49 | 1533091 |
| phase06-core-E04-calibrated-F1 | 2.861/2.259 | 1.352/2.890 | 33.4/29.6 | -4.83/-5.25 | 6.28/7.65 | 1530089 |
| phase06-core-E04-calibrated-F2 | 3.329/3.129 | 1.628/3.678 | 40.2/37.3 | -7.34/-7.60 | 5.64/7.56 | 1530478 |
| phase06-core-E04-calibrated-F3 | 3.021/2.232 | 1.554/3.001 | 33.3/23.9 | -6.57/-6.94 | 6.06/7.99 | 1533349 |
| phase06-core-E05-weighted-F1 | 2.902/2.277 | 1.367/2.975 | 33.7/29.5 | -5.31/-5.66 | 6.19/7.82 | 1529866 |
| phase06-core-E05-weighted-F2 | 3.347/3.031 | 1.618/3.648 | 39.3/35.7 | -7.80/-8.06 | 5.81/7.34 | 1530255 |
| phase06-core-E07-terrain-F1 | 2.772/2.271 | 1.353/2.835 | 33.2/29.0 | -5.36/-5.66 | 7.23/8.25 | 1536789 |
| phase06-core-E07-terrain-F2 | 3.442/3.062 | 1.638/3.708 | 39.4/37.2 | -7.15/-7.45 | 6.58/8.12 | 1537148 |
| phase06-quick-E04-calibrated-F1 | 3.221/2.448 | 1.463/3.347 | 34.9/30.3 | -4.88/-5.62 | 5.93/9.06 | 1530088 |
| phase06-quick-E04-control-F1 | 3.149/2.459 | 1.451/3.286 | 35.0/30.1 | -4.76/-5.52 | 6.02/7.87 | 1529886 |
| phase06-quick-E04-dilated-F1 | 3.175/2.465 | 1.455/3.317 | 35.0/30.4 | -4.58/-5.39 | 6.33/8.15 | 1529886 |
| phase06-quick-E05-weighted-F1 | 3.146/2.445 | 1.449/3.265 | 35.1/30.3 | -5.68/-6.23 | 6.05/7.63 | 1529865 |
| phase06-quick-E07-terrain-F1 | 3.151/2.464 | 1.455/3.299 | 34.9/30.2 | -4.78/-5.51 | 6.46/8.70 | 1536788 |
| phase06-quick-E09-unet-F1 | 3.195/2.459 | 1.461/3.327 | 35.2/30.5 | -5.48/-6.03 | 7.41/9.55 | 1624143 |
| phase06-quick-E10-cnn-F1 | 3.315/2.468 | 1.485/3.438 | 35.6/31.4 | -4.97/-5.69 | 5.80/7.80 | 1536865 |
| phase06-quick-E10-lstm-F1 | 3.258/2.467 | 1.479/3.382 | 35.4/30.8 | -4.78/-5.66 | 8.29/9.21 | 1558999 |
| phase06-reseed-E00-paired-s1-F1 | 2.841/2.267 | 1.360/2.885 | 33.2/29.4 | -5.04/-5.31 | 5.19/6.58 | 1529860 |
| phase06-reseed-E04-paired-s1-F1 | 2.821/2.234 | 1.345/2.868 | 33.4/28.9 | -5.46/-5.77 | 5.57/6.33 | 1529887 |
