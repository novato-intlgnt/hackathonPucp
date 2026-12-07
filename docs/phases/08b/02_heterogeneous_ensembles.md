# Fase 08B ? Segunda sesión

## Segunda sesión

El equipo aprobó técnicamente la primera sesión y autorizó las pruebas de desarrollo de 08B. E16 sigue como respaldo, con Skill público comunicado de 0.45773. Se verificaron de nuevo las 43 entradas del respaldo local. La media uniforme de los cuatro bundles mejora +0.00408 en promedio y sus IC95 % de bloques de tres días son positivos en F1–F3. La magnitud deja abierta la brecha competitiva. Las curvas históricas muestran deterioro tardío, con atribución aún indeterminada entre sobreajuste, scheduler y capacidad. Los 128 EOF conjuntos U/V explican más del 80 % en los tres prefijos históricos. Ridge EOF64 supera a Ridge residual completo en los cuatro cortes y destaca en viento intenso de F3. Kernel Ridge residual supera al baseline estadístico en los cuatro cortes. Ambos quedan debajo de E16 en F1–F3. La reconstrucción ideal usa las proyecciones de WRF real y mide solo la capacidad de representación.

### Controles cronológicos y configuraciones

En F1, F2 y F3 se reserva para seleccionar checkpoints el tramo cronológico que empieza el día 16 del mes anterior al corte exterior. I1 usa el tramo interno del 1 al 15 de marzo y sigue siendo retrospectivo. El ajuste de EOF, climatologías, escalas y residuos termina antes de la validación interna. Las métricas exteriores usan el checkpoint elegido por Skill oficial interno. Los controles Ridge pareados usan el mismo subconjunto que el modelo neuronal. Las referencias archivadas conservan su prefijo histórico completo. E04 histórico se reproduce por separado con prefijo completo y 25 épocas fijas, para cotejar la trayectoria antigua. Los extremos fijos de los E04 controlados permiten comparar las políticas a igual subconjunto, además de la selección interna.

Los modelos globales usan GFS nativo completo, tres horas causales exactas, máscaras y seno/coseno UTC. MLP usa una capa densa con GELU. CNN usa dos convoluciones de 24 y 16 canales con stride 2 y un cabezal denso que mezcla posiciones. La primera matriz usa latente 128, rangos 64 y 128, y evalúa EOF de RH/T/U/V y EOF conjunto U/V. El cabezal U/V completa RH/T con el baseline en su evaluación individual. La prueba de mezcla usa RH/T de E16. La pérdida de coeficientes divide cada modo por su desviación de ajuste, dando mayor peso relativo a modos de menor varianza. La pérdida de campo reconstruye el residuo en unidades físicas y normaliza cada variable por el denominador fijo de Skill. Sus gradientes ponderan el subespacio EOF de forma distinta. La proyección de etiquetas exteriores sirve para medir error ideal y error de coeficientes. La predicción solo recibe GFS, máscara y hora.

DeepESD original usa tres convoluciones de 50, 25 y 10 canales para temperatura, con un canal final para precipitación. La salida densa por punto terrestre parametriza distribuciones diarias gaussiana y Bernoulli–gamma, respectivamente. El piloto usa dos convoluciones, un decoder denso de rango 12 aprendido con MSE residual y salida horaria determinista RH/T/U/V. El control local comparte entradas, objetivos, regularización y rango de parámetros. Sus tres convoluciones nativas y la interpolación geográfica limitan el campo receptivo. E04 responde a una pregunta adicional y conserva su preprocesamiento histórico. [Baño-Medina et al.](https://gmd.copernicus.org/articles/15/6747/2022/index.html) · [Configuración](../../../experiments/configs/phase08b_neural.json)

### Entorno y reproducción

Intel Core i7-8650U, Intel UHD Graphics 620, PyTorch 2.15.0+cpu, Python 3.15.2, cuatro hilos de cómputo y uno de interoperabilidad. CUDA no está disponible y `nvidia-smi` no está instalado. La muestra de memoria del host fue 15.88 GiB físicos y 4.06 GiB disponibles. Se midió una época completa de perfil antes del cribado. El pico se refiere a RAM del proceso. [Perfiles locales](../../../.local-runs/)

| Arquitectura F1 | Parámetros | Ajuste de una época (s) | Con validación (s) | Pico RAM (GB) |
|---|---:|---:|---:|---:|
| MLP EOF64 | 348480 | 0.09 | 0.20 | 0.82 |
| CNN EOF64 | 56072 | 0.13 | 0.24 | 0.80 |
| DeepESD | 176764 | 0.16 | 0.28 | 0.82 |
| CNN local pareada | 174092 | 4.33 | 5.12 | 0.75 |
| E04 | 143956 | 9.94 | 11.75 | 0.85 |

Los perfiles local y E04 incluyen la carga concurrente observada. Los segundos por época en corridas completas se informan por separado y varían con la carga.

En una GPU compatible, incluido un notebook privado de Kaggle autorizado para esos datos, usar el PyTorch con CUDA del entorno y verificar `torch.cuda.is_available()`. Ejecutar desde la raíz con `PYTHONPATH=src` en Linux, `--device cuda`, `--data` apuntando solo a los NPZ oficiales y `--out` en un directorio nuevo de trabajo privado. Por ejemplo, en Kaggle usar `/kaggle/working/phase08b-f1-cnn64` como salida. Medir primero `--benchmark` en ese dispositivo. La matriz puede ejecutarse con el PyTorch y NumPy del entorno sin instalar el paquete del repositorio. Se registran dispositivo, versión CUDA, pico VRAM y tiempos. La paridad Windows/Kaggle queda pendiente de medición.

```bash
PYTHONPATH=src python experiments/phase08b_neural.py --model cnn --fold F1 --rank 64 --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/phase08b-f1-cnn64-profile --benchmark
PYTHONPATH=src python experiments/phase08b_neural.py --model cnn --fold F1 --rank 64 --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/phase08b-f1-cnn64
```

```powershell
.venv/Scripts/python.exe experiments/phase08b.py --blend-only --out .local-runs/phase08b-s2-blends
.venv/Scripts/python.exe experiments/phase08b_neural.py --model mlp --fold F1 --rank 64 --out .local-runs/repeat-f1-mlp
.venv/Scripts/python.exe experiments/phase08b_neural.py --model cnn --fold F1 --rank 128 --uv --out .local-runs/repeat-f1-uv
.venv/Scripts/python.exe experiments/phase08b_neural.py --model mlp --loss field --out .local-runs/repeat-f1-field
.venv/Scripts/python.exe experiments/phase08b_neural.py --model e04 --historical --out .local-runs/repeat-e04-historical
.venv/Scripts/python.exe experiments/phase08b_neural.py --model e04 --policy tail --epochs 50 --out .local-runs/repeat-e04-tail
.venv/Scripts/python.exe experiments/phase08b_neural.py --model e04 --policy cycle50 --epochs 50 --out .local-runs/repeat-e04-cycle50
```

La política de cola encadena 25 épocas OneCycleLR de E04 y continúa desde el mismo estado de AdamW con LR fijo de 0.0001. El tercer brazo planifica OneCycleLR para 50 desde la inicialización. La comparación controlada comparte semilla 0, batch 32, ancho 64, pérdida MSE, optimizador y datos. Se guardan pesos, optimizador y scheduler en épocas 25 y 50 cuando se alcanzan.

### Complementariedad fija de controles

El control `fixed_full` promedia E16, ensemble de cuatro, Ridge EOF64 y Kernel Ridge residual con 25 % cada uno. El mismo promedio aplicado solo a U/V conserva RH/T de E16. Los controles por pares usan 50 % por miembro en U/V. Los pesos se fijaron antes de ejecutar.

| Mezcla | Skill F1 | Skill F2 | Skill F3 | ΔSkill medio vs. E16 |
|---|---:|---:|---:|---:|
| E16 | 0.525182 | 0.430870 | 0.462553 | 0 |
| Cuatro bundles | 0.528633 | 0.433459 | 0.468752 | +0.00408 |
| Promedio fijo completo | 0.530740 | 0.433061 | 0.477067 | +0.00742 |
| Promedio fijo U/V | 0.530177 | 0.434137 | 0.470364 | +0.00536 |
| U/V E16 + cuatro bundles | 0.526918 | 0.431688 | 0.464784 | +0.00160 |
| U/V E16 + Ridge EOF64 | 0.525923 | 0.432251 | 0.468679 | +0.00275 |
| U/V E16 + Kernel residual | 0.527778 | 0.430674 | 0.463511 | +0.00112 |

El IC95 % de tres días para el promedio fijo U/V tiene límites inferiores de +0.00336/+0.00176/+0.00592. El del promedio completo cruza cero en F2. El RMSE U/V del promedio fijo baja a 1.475/1.305, 1.722/1.577 y 1.601/1.429 m/s en F1–F3, frente a 1.503/1.325, 1.732/1.596 y 1.645/1.459 de E16. En viento intenso, el mejor par U/V de F3 de esta matriz incluye a Ridge EOF64 y baja de 3.026/2.192 a 2.875/2.057 m/s. Su IC en Skill incluye cero en F1 y F2. Kernel residual empeora viento intenso de F2 y F3 cuando reemplaza la mitad del viento de E16. La correlación de errores U/V con E16 varía entre 0.817 y 0.871 para Ridge EOF, 0.893 y 0.948 para Kernel y 0.989 y 0.994 para el ensemble de cuatro. [F1](../../../.local-runs/phase08b-s2-blends/F1.json) · [F2](../../../.local-runs/phase08b-s2-blends/F2.json) · [F3](../../../.local-runs/phase08b-s2-blends/F3.json)

### Reproducción E04 de 25 épocas

En el prefijo histórico F1 se reprodujeron exactamente los cuatro RMSE de todas las horas de la época 25 tras recargar el checkpoint en otro proceso. Los RMSE RH/T/U/V son 8.002927, 0.881198, 1.590692 y 1.379091. El chequeo cubrió pesos, presencia del estado de AdamW y número de pasos del scheduler. El Skill oficial alcanzó 0.51924 en la época 20 y terminó en 0.51746 en la época 25 fijada de antemano. La curva se usa como diagnóstico de reproducción. [Cotejo](../../../.local-runs/phase08b-s2-e04-historical/verification.json) · [Trayectoria](../../../.local-runs/phase08b-s2-e04-historical/epochs.jsonl)

En el prefijo controlado F1, el brazo OneCycle 25 más cola fija conserva AdamW y cambia a LR 0.0001 en la época 26. La pérdida media de ajuste baja de 0.56549 a 0.54301 entre las épocas 25 y 50. En ese intervalo el Skill interno va de 0.44252 a 0.44165 y el exterior de 0.50347 a 0.50332. Su máximo interno ocurre en la época 14 (0.44509). El checkpoint seleccionado allí obtiene 0.49530 fuera del prefijo. Este control mide la prolongación bajo la política de cola fijada, con un cambio exterior de −0.00015. No se infiere una ventaja por más épocas. La corrida tardó 879 s y usó 1.03 GB de RAM. [Trayectoria y LR](../../../.local-runs/phase08b-s2-e04-tail/epochs.jsonl) · [Evaluación](../../../.local-runs/phase08b-s2-e04-tail/report.json)

OneCycle planificado para 50 alcanzó su máximo interno en la época 20 (0.44882), con Skill exterior de 0.50395 al recargar ese checkpoint. En las épocas fijas 25 y 50 obtuvo 0.50333 y 0.50079 en el exterior. Su Skill interno cayó de 0.44643 a 0.44052 mientras la pérdida media bajó de 0.59198 a 0.47272. Frente a OneCycle 25 más cola, el cambio de horizonte mejora el checkpoint elegido por validación interna en +0.00865, pero cambia el Skill exterior −0.00015 en la época 25 y −0.00253 en la época 50. En viento intenso, el checkpoint seleccionado de OneCycle 50 obtiene 3.062/2.342 m/s frente a 2.914/2.292 de la cola fija. El efecto depende de la política de selección y la variable. Las curvas apoyan deterioro tardío, con capacidad sin aislar y evidencia de optimización limitada a F1 semilla 0. OneCycle 50 tardó 533 s y usó 1.07 GB de RAM. La carga concurrente fue menor que durante la cola fija. Se recargaron los cuatro estados 25/50 y se cotejaron los pasos de scheduler y los estados de AdamW. [Curvas E04](../../../.local-runs/phase08b-s2-review/curvas-e04.png) · [Trayectoria OneCycle 50](../../../.local-runs/phase08b-s2-e04-cycle50/epochs.jsonl) · [Evaluación](../../../.local-runs/phase08b-s2-e04-cycle50/report.json)

### Cribado neuronal y controles pareados

Skill oficial exterior, semilla 0, latente 128 y presupuesto de 25 épocas. Los prefijos reducidos tienen 642, 1.262, 1.880 y 288 horas para F1, F2, F3 e I1. Las referencias archivadas de E04 y E16 (sección E) usan los prefijos completos. I1 se solapa con la validación interna de F1 y es un control retrospectivo. [Curvas internas](../../../.local-runs/phase08b-s2-review/curvas-neuronales.png) · [Registro y JSON por corrida](../../../experiments/registry.csv)

| Modelo | F1 | F2 | F3 | I1 |
|---|---:|---:|---:|---:|
| Baseline estadístico pareado | 0.46864 | 0.33211 | 0.27869 | 0.37602 |
| Ridge residual completo pareado | 0.41987 | 0.32969 | 0.34259 | 0.32149 |
| Ridge EOF64 RH/T/U/V pareado | 0.43945 | 0.35144 | 0.36157 | 0.33433 |
| Ridge EOF128 RH/T/U/V pareado | 0.42935 | 0.34155 | 0.35396 | 0.32471 |
| Ridge EOF64 U/V pareado | 0.44906 | 0.32382 | 0.29407 | 0.36691 |
| Ridge EOF128 U/V pareado | 0.44243 | 0.31820 | 0.28823 | 0.35964 |
| MLP EOF64, pérdida de coeficientes | 0.47419 | 0.34153 | 0.37085 | 0.40531 |
| MLP EOF128, pérdida de coeficientes | 0.47205 | 0.33422 | 0.28188 | 0.37673 |
| CNN EOF64 | 0.47911 | 0.36919 | 0.36713 | 0.41678 |
| CNN EOF128 | 0.47902 | 0.36329 | 0.37023 | 0.41232 |
| CNN EOF64 U/V | 0.48021 | 0.34005 | 0.31359 | 0.40051 |
| CNN EOF128 U/V | 0.48044 | 0.33999 | 0.31294 | 0.40083 |
| MLP EOF64, pérdida de campo | 0.48882 | 0.36724 | 0.40122 | 0.42062 |
| DeepESD piloto | 0.48085 | 0.34808 | 0.37798 | 0.40394 |
| CNN local pareada | 0.49213 | 0.37208 | 0.36700 | 0.41194 |

La pérdida de campo mejora al MLP de coeficientes con 64 modos en los cuatro cortes. En F3, pasa de 0.37085 a 0.40122 y reduce ambos RMSE de viento. El salto de 64 a 128 mejora la reconstrucción ideal, pero el MLP de coeficientes pierde en los cuatro cortes y cae a 0.28188 en F3. La CNN de 128 gana solo en F3 frente a la de 64. En F1 el latente 256 cambia el Skill de CNN EOF64 de 0.47911 a 0.48069 y el MLP con pérdida de campo de 0.48882 a 0.48974. El presupuesto extra aporta poco en ese corte. [CNN latente 256](../../../.local-runs/phase08b-s2-F1-cnn-64-w256/report.json) · [MLP latente 256](../../../.local-runs/phase08b-s2-F1-mlp-field-w256/report.json)

En la CNN EOF64 de semilla 0, la pérdida de ajuste cae entre la primera y la última época en todos los cortes. Los máximos internos están en épocas 7/5/7/8 y el Skill interno baja 0.03758/0.02117/0.03908/0.02807 desde esos máximos hasta 25. El patrón, bajo LR constante, es compatible con sobreajuste de esos modelos. La prueba de ancho y el comportamiento desigual del rango EOF dejan la atribución de límites de capacidad abierta.

| CNN EOF64 | Skill semilla 0 | Skill semilla 1 | Skill semilla 2 | Épocas seleccionadas 0/1/2 |
|---|---:|---:|---:|---|
| F1 | 0.47911 | 0.48022 | 0.48120 | 7/7/5 |
| F2 | 0.36919 | 0.36160 | 0.35917 | 5/4/4 |
| F3 | 0.36713 | 0.34695 | 0.36609 | 7/7/5 |
| I1 | 0.41678 | 0.40437 | 0.40137 | 8/9/10 |

El MLP EOF64 de coeficientes obtiene 0.47419/0.47629/0.47704 en F1 en épocas 24/18/20. F3 es el más sensible a la semilla en CNN EOF64 y contiene una corrida que queda por debajo de Ridge EOF64 pareado. Los resultados U/V, DeepESD y pérdida de campo usan semilla 0.

| Corte MLP EOF64 campo | Época | RMSE ideal U/V | RMSE real U/V | RMSE intenso U/V | RMSE coeficientes agregado |
|---|---:|---:|---:|---:|---:|
| F1 | 16 | 1.234/1.091 | 1.574/1.369 | 3.059/2.373 | 7.701 |
| F2 | 20 | 1.441/1.352 | 1.829/1.667 | 3.471/3.276 | 10.259 |
| F3 | 25 | 1.240/1.154 | 1.759/1.621 | 3.104/2.286 | 9.982 |
| I1 | 18 | 1.404/1.320 | 1.703/1.533 | 3.429/2.580 | 8.127 |

Los RMSE de campo están en m/s. Los errores de coeficientes se desestandarizan a la escala EOF del fold y se agregan como raíz de la media de sus cuadrados. Los informes conservan RMSE ideal y predictivo por variable, error por modo, sesgo, dirección, viento intenso, cobertura y tiempos. La separación entre ideal y real sigue siendo sustancial. La CNN U/V mezclada 50/50 con viento E16 baja el Skill en los tres cortes a 0.52471/0.42849/0.46128 con 64 modos. La variante de 128 obtiene 0.52486/0.42803/0.46004. En F2, el IC de tres días de 128 es negativo. [F1 MLP campo](../../../.local-runs/phase08b-s2-F1-mlp-field/report.json) · [F2 MLP campo](../../../.local-runs/phase08b-s2-F2-mlp-field/report.json) · [F3 MLP campo](../../../.local-runs/phase08b-s2-F3-mlp-field/report.json) · [I1 MLP campo](../../../.local-runs/phase08b-s2-I1-mlp-field/report.json) · [Mezclas neuronales](../../../.local-runs/phase08b-s2-uv-mix/)

DeepESD supera a Ridge residual completo en los cuatro cortes y a la CNN local pareada en F3. En F3 reduce el RMSE U/V intenso de 3.414/2.860 a 3.096/2.422 m/s frente a la CNN local, pero el MLP EOF64 con pérdida de campo tiene más Skill y menor error V intenso. En F1 y F2 DeepESD pierde Skill frente a la CNN local. En I1 ambos quedan por debajo de CNN EOF64 y MLP EOF64 con pérdida de campo. El efecto global sobre viento depende del corte. El contexto global permite una corrección competitiva dentro del prefijo reducido, mientras E04 y E16 históricos siguen por delante en F1–F3.

El MLP EOF64 con pérdida de campo alcanzó su máximo interno en la época 25 de F3. Se amplió a 50 con la misma política. La época seleccionada pasó a 26 y el Skill interno máximo de 0.47230 a 0.47278. El Skill exterior bajó de 0.40122 a 0.39929 a pesar del pequeño aumento interno. No se promueve la extensión. [Curva de 50 épocas](../../../.local-runs/phase08b-s2-F3-mlp-field-50/epochs.jsonl) · [Evaluación](../../../.local-runs/phase08b-s2-F3-mlp-field-50/report.json)

Los picos de RAM en el cribado fueron 0.71–1.28 GB para MLP, 0.71–1.25 GB para CNN EOF, 0.67–1.17 GB para DeepESD y 0.69–1.26 GB para el control local. Las medianas con validación variaron por tamaño de corte y carga concurrente. En F1 fueron 0.31 s para MLP EOF64, 0.42 s para CNN EOF64, 1.19 s para DeepESD y 5.16 s para la CNN local. En F3 fueron 2.24, 3.68, 6.82 y 13.89 s, respectivamente. Los tiempos y tamaños de cada corrida están en el registro y los JSON.

### Piloto global-local en F3

La mejora de Ridge EOF64 en viento intenso de F3 motivó un piloto retrospectivo de `Y_pred = B_stat + R_global + R_local`. Se añaden solo correcciones U/V. La rama global utiliza Ridge EOF64 de los cuatro residuos y conserva sus dos salidas de viento. La rama local de 23.490 parámetros recibe GFS causal, máscaras y hora. Se ajusta sobre `WRF − B_stat − R_global` con pronósticos de tres prefijos crecientes. El control local usa `WRF − B_stat` de esos mismos prefijos y comparte filas, arquitectura, escala, optimizador y semilla.

Los prefijos terminan el 15 de marzo, 15 de abril y 30 de abril, y producen 620, 258 y 360 horas fuera de ajuste. La rama local ajusta sobre esas 1.238 horas efectivas. Se compara una rama global reajustada con 1.880 horas previas al bloque interno y un control global con las 1.238 horas efectivas. Los checkpoints locales se eligen en la validación interna F3. [Configuración](../../../experiments/configs/phase08b_neural.json) · [Resultados, curvas y costo](../../../.local-runs/phase08b-s2-F3-hybrid/report.json)

| Control F3 | Skill oficial | RMSE U/V (m/s) | RMSE intenso U/V (m/s) |
|---|---:|---|---|
| Baseline | 0.27869 | 1.972/1.769 | 3.940/3.318 |
| Global con prefijo completo | 0.29517 | 1.887/1.698 | 3.111/2.319 |
| Global con subconjunto efectivo | 0.29901 | 1.986/1.720 | 3.350/2.393 |
| Local con errores de baseline | 0.29551 | 1.885/1.697 | 3.473/2.796 |
| Global-local | 0.29697 | 1.865/1.700 | 3.144/2.296 |

El híbrido mejora +0.00180 al global de prefijo completo, con IC95 % de tres días [0.00026, 0.00297]. El intervalo frente al local incluye cero [-0.01099, 0.01258] y el Skill queda por debajo del global ajustado al subconjunto efectivo. El viento U intenso empeora frente al global de prefijo completo mientras V intenso mejora. El máximo interno del híbrido fue en la época 1 de las 25 ejecutadas. El global reajustado difiere del global temporal en las mismas filas de ajuste con RMSE U/V de 0.976/0.865 m/s y sesgo de +0.084/−0.043 m/s. Esta diferencia cuantifica el desajuste que enfrenta la rama local entre entrenamiento y uso. La corrida duró 229 s con 1.52 GB RAM, incluidos 38 s de preparación. El perfil de una época midió 4.65 s para el control local y 4.53 s para el híbrido.

```powershell
.venv/Scripts/python.exe experiments/phase08b_neural_mix.py --out .local-runs/repeat-uv-mix
.venv/Scripts/python.exe experiments/phase08b_hybrid.py --benchmark --out .local-runs/repeat-hybrid-bench
.venv/Scripts/python.exe experiments/phase08b_hybrid.py --out .local-runs/repeat-f3-hybrid
```

La reproducción de las mezclas neuronales requiere las salidas U/V de ambas dimensiones en los directorios F1–F3 registrados. Los artefactos y las predicciones quedan en el espacio local.

### Revisión del equipo

1. Conservar E16 como respaldo y llevar el promedio fijo U/V a una confirmación temporal. Es la mezcla estadística con IC positivo en los tres cortes que preserva RH/T. Las ganancias actuales quedan por debajo de los objetivos competitivos +0.015 y +0.030.
2. Priorizar un cabezal de viento con pérdida sobre campo y usar Ridge EOF64 como control de viento intenso. El MLP de campo aporta evidencia a favor del objetivo físico. La CNN especializada en coeficientes pierde al mezclar con E16, por lo que el objetivo y el modo de entrenamiento son las siguientes variables que interesa aislar.
3. Mantener el híbrido como piloto. Para volver a probarlo, exigir mejora pareada frente a local y global bajo el mismo subconjunto efectivo y medir el cambio entre pronósticos temporales y reajustados. El primer piloto favorece exprimir el control global antes de aumentar capacidad local.
4. Evaluar ConvLSTM con una CNN temporal de ventanas causales, máscaras y horizonte idénticos si el perfil GPU permite un cribado comparable. Los modelos de esta sesión demuestran señal global y sensibilidad al corte, pero no identifican la contribución recurrente. La evaluación queda en 08B para revisión técnica.

Pasaron 20 pruebas unitarias, autocontroles sintéticos de EOF, Ridge y reconstrucción, y el cotejo de los 43 hashes del respaldo E16. El registro añade 113 entradas de corridas, métricas por control, endpoints y perfiles. Junio final y test quedaron fuera de estas mediciones. Sin envíos nuevos a Kaggle.
