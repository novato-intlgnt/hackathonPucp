# Fase 08 — Evaluación final

Estado: IN_REVIEW. Criterio predictivo aprobado por el usuario. E16 50/50 congelado como modelo definitivo. [D027](../DECISIONS.md#d027--aprobación-predictiva-y-congelación-de-e16)

## Protocolo congelado

La hipótesis es que E16 conserva su ventaja de desarrollo frente a E00 común y E04 peso 1. La configuración ejecutable queda en [phase08.json](../../experiments/configs/phase08.json). E00 usa climatología WRF horaria. E04 añade anomalías horarias GFS interpoladas con peso fijo 1. El miembro calibrado estima un peso por variable por mínimos cuadrados en ajuste. E16 promedia estas dos CNN residuales a 50/50 en unidades físicas, sin correcciones. Todas usan la CNN starter de ancho 64: dos convoluciones 3×3 en GFS, interpolación de activaciones a WRF, dos convoluciones 3×3 y salida 1×1 de cuatro canales. Incluye DEM y seno/coseno de hora UTC. Se mantienen semilla 0, MSE sobre residuos normalizados, D0 y ventana starter [t−2, t−1, t]. Ante un lag ausente se usa el campo actual, como en el starter.

Entrenar secuencialmente en CPU con cuatro hilos intraop y uno interop, AdamW, batch 32 y OneCycleLR programado a 25 épocas. Guardar y detener en la mediana de F1–F3 de cada miembro (20, 16, 16). El prefijo cronológico de 2.599 horas es el único dato de ajuste independiente. Climatologías, escalas y coeficientes se recalculan desde cero. Verificar hashes y paridad exacta de una sonda en un proceso distinto. Tras aprobar el criterio predictivo, repetir E04 y calibrado con 2.935 horas y la misma política.

Holdout único del 16 al 30 de junio UTC, 336 horas, con contexto GFS previo disponible. Métrica principal con predicciones crudas, horas UTC múltiplos de tres y denominadores fijos del starter. All-hours y Skill relativo a climatología de ajuste son complementarios. Medir RMSE, MAE, sesgo, cobertura, error por hora y elevación, velocidad y dirección, viento intenso según percentil 90 WRF de ajuste y saturación WRF ≥100 %. Contar RH fuera de [0,100] y T≤0 K. Clipping de RH solo en CSV, después del promedio, con serialización a tres decimales.

El criterio predictivo exige cobertura completa y finita, ventaja puntual de Skill oficial frente a ambos controles, límite inferior del IC95 % pareado de tres días frente a E04 ≥0 y ventaja all-hours frente a E04 ≥0. Reportar también IC de un día. Usar 2.000 réplicas y semilla 0. Quince días calendario constituyen una muestra limitada. Los diagnósticos no seleccionan miembros ni umbrales. Si falla, elevar a revisión y detener el ajuste definitivo.

Benchmark secuencial por modelo en procesos separados. Medir preprocesamiento, inferencia y total con lotes 1 y 32, cinco calentamientos y 30 repeticiones. Registrar RAM pico de proceso, tamaño, parámetros y ajuste. E16 suma costo de los dos miembros para entrenar. La publicación depende de confirmar permisos de distribución.

## Dependencias
05; 06/07 si se ejecutan

## Objetivo y alcance
Congelar configuración, evaluar holdout, medir eficiencia, reentrenar train completo, validar submission y paridad inferencia.

## Criterio de aceptación
Notebook reproducible, pesos y artefactos autorizados, CSV válido y métricas registradas.

## Guías
Consultar [contexto](../PROJECT_CONTEXT.md), [contrato](../DATA_CONTRACT.md) y [validación](../VALIDATION.md) según corresponda.


## Cotejo de fase 07

Coincidieron 36 SHA-256 de 12 bundles. Se compararon los tres informes primarios con los tres de recarga independiente, omitiendo únicamente las latencias. La cobertura oficial y all-hours fue completa. E16 ganó en Skill oficial y en los cuatro RMSE frente a E04 en F1–F3. El registro conserva 52 entradas únicas de fase 07. Se ratifican los resultados negativos y aplazamientos en [D024](../DECISIONS.md#d024--aprobación-técnica-de-fase-07-y-apertura-exclusiva-de-fase-08).

La fase conserva D0, incluido el bloque WRF repetido de marzo. A01 verificó que esas repeticiones no cruzan ajuste y validación. Las correcciones térmicas E08 y las ablaciones de topografía, pérdida y arquitectura dieron evidencia insuficiente para desplazar el protocolo seleccionado. [A01](01_data_audit.md) · [Fase 05](05_physics_residual.md) · [Fase 06](06_neural_models.md) · [Fase 06B](06b_neural_extension.md)

## Reglas y procedencia

Las bases oficiales v1.3 del 24 de noviembre (SHA-256 `d3f0dcd21e7815ff7fdb47a1cc59f98c0457ecbd6dd962e80e0f22de6a68886b`) exigen un notebook reproducible y los pesos en el repositorio público (§5, p. 4). La regla 7d limita el entrenamiento y la predicción de Kaggle a sus datos oficiales. La 7c prohíbe compartir código y predicciones entre equipos. Las bases establecen la entrega de los pesos y dejan sin detallar la redistribución de climatologías, estadísticas y otros derivados necesarios para reconstruir el bundle. Los artefactos permanecen locales. [Bases oficiales](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view)

La diapositiva 6 del PDF del reto (SHA-256 `d4af6a7ced088571b64ff903aca1108a0a09c649357b4ff3b1a044e47984e3ad`) indica diez envíos diarios y dos selecciones finales. El contrato previo registró cinco. Las bases v1.3 no fijan cupo diario. Kaggle Rules y Data devolvieron HTTP 200 con la interfaz vacía de contenido normativo o de archivos y el endpoint de listado devolvió HTTP 401 sin autenticación. Quedan por confirmar el cupo configurado en Kaggle, el cotejo de los denominadores del starter con la pestaña Evaluation y el alcance de redistribución del bundle. [Presentación del reto](https://drive.google.com/file/d/1LX3bBIFmfDmFRl2z5j-oRiPSow5CPHcx/view) · [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Data](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/data)

Los cuatro SHA-256, shapes y tamaños de la copia local coinciden con A01. El ajuste usa exclusivamente esos archivos. Falta un manifiesto o descarga oficial autenticada para confirmar identidad de versión. El contrato de IDs y la orientación son coherentes con el starter. [Cotejo A01](01_data_audit.md#procedencia-discrepancias-y-revisión-pendiente)

## Reproducción histórica del holdout

Comandos archivados como evidencia. El holdout está cerrado para selección y ajuste de hiperparámetros. Para reproducir la entrega usar el notebook actualizado.

```powershell
$env:PYTHONPATH = 'src'
$env:PYTHONUTF8 = '1'
$env:OMP_NUM_THREADS = '4'
$env:OPENBLAS_NUM_THREADS = '4'
$run = '.local-runs/phase08'
foreach ($model in 'E00', 'E04', 'calibrated') {
    .venv/Scripts/python.exe experiments/phase08.py train data "$run/dev/$model" --model $model
    if ($LASTEXITCODE -ne 0) { throw "Falló el ajuste de $model" }
}
.venv/Scripts/python.exe experiments/phase08_continue.py data $run
```

Usar una ruta nueva para cada repetición. La continuación ejecuta las pruebas, la apertura, la recarga exacta en otro proceso y los benchmarks. El entrenamiento con train completo y la regeneración del CSV se habilitan mediante el informe de aceptación y la recarga del holdout. Los bundles guardan config, pesos, normalización y una sonda fija. El manifiesto previo a las etiquetas vincula hashes de entradas, config, fuentes, bundles y predicciones. El exportador verifica alineación con los IDs de la plantilla y valores serializados. La reproducción final exige los mismos datos y código y registra el entorno. Al repetir se conserva el primer informe canónico y se guardan los nuevos resultados en la ruta elegida. No se ha autorizado un envío a Kaggle.

La ejecución histórica pasó 20 pruebas y controles sintéticos de evaluación (aceptación y rechazo esperados) y exportación (646.800 IDs, orden invertido por grilla, clipping y orientación). El [notebook de entrega](../../train/e16_training_archive.ipynb) reutiliza el ajuste completo y el exportador de fase 08 sin abrir el holdout. Parte de rutas relativas al repositorio, comprueba hashes y usa CPU, cuatro hilos intraop, uno interop, algoritmos deterministas y semilla 0 para NumPy y PyTorch en cada ajuste. La ruta por defecto prepara los datos de train completo, recalcula estadísticas, entrena ambos miembros hasta época 16, recarga los pesos con control de hash y sonda, promedia en unidades físicas y exporta. La ruta de recarga genera el CSV desde los bundles congelados.

HEAD de referencia `697dcf8`. La fase se ejecuta con cambios locales sin commit. El manifiesto previo a las etiquetas registra los hashes del código usado.

## Lectura científica y límites de la ejecución

En el holdout E16 reduce el RMSE de las cuatro variables frente a E04, tanto en horas oficiales como en todas las horas. En V, E00 conserva una ligera ventaja de RMSE oficial y menor RMSE bajo viento intenso en ambos conjuntos de horas. La RH saturada sigue subestimada por E16, con sesgo oficial de −10,69 puntos porcentuales, mayor en magnitud que en F1–F3. El resultado respalda la selección de E16 según el criterio congelado.

El CPU local es Intel Core i7-8650U a 1,90 GHz nominales. El registro de ajuste cronometró 3.593,85 s en la época 7 del calibrado de desarrollo durante una interrupción del equipo. El total bruto de E16 fue 5.198,47 s. Sustituir esa época por la mediana de las otras quince (61,74 s) da una estimación de 1.666,36 s para el ajuste de ambos miembros. Los benchmarks de inferencia se midieron posteriormente en procesos aislados y su latencia corresponde al segmento evaluado.

## Resultados de fase 08

E16 cumple el criterio predictivo congelado.

Apertura de 336 horas y 112 horas oficiales. La recarga desde un segundo proceso reprodujo exactamente todas las predicciones archivadas. Controles de la puerta: coverage=True, official_hours=112, skill_vs_controls=True, positive_lower_bound=True, all_hours_gain=True.

| Horas | Modelo | Skill fijo | Skill local | RMSE RH/T/U/V | MAE RH/T/U/V | Sesgo RH/T/U/V | Cobertura |
|---|---|---:|---:|---|---|---|---|
| official | E00 | 0.436204 | 0.332370 | 9.987 / 0.987 / 1.682 / 1.577 | 7.428 / 0.753 / 1.145 / 1.091 | -3.291 / 0.300 / -0.081 / -0.086 | 1.0 / 1.0 / 1.0 / 1.0 |
| official | E04 | 0.440697 | 0.336404 | 10.050 / 0.921 / 1.685 / 1.599 | 7.421 / 0.689 / 1.135 / 1.097 | -3.327 / 0.160 / -0.071 / -0.024 | 1.0 / 1.0 / 1.0 / 1.0 |
| official | E16 | 0.447737 | 0.344933 | 9.891 / 0.912 / 1.661 / 1.580 | 7.300 / 0.686 / 1.115 / 1.077 | -3.122 / 0.206 / -0.085 / -0.006 | 1.0 / 1.0 / 1.0 / 1.0 |
| all_hours | E00 | 0.426877 | 0.333085 | 9.992 / 0.999 / 1.719 / 1.614 | 7.445 / 0.759 / 1.187 / 1.134 | -3.113 / 0.263 / -0.065 / -0.071 | 1.0 / 1.0 / 1.0 / 1.0 |
| all_hours | E04 | 0.430078 | 0.335859 | 10.051 / 0.940 / 1.729 / 1.634 | 7.452 / 0.708 / 1.186 / 1.146 | -3.213 / 0.127 / -0.059 / -0.012 | 1.0 / 1.0 / 1.0 / 1.0 |
| all_hours | E16 | 0.437642 | 0.344919 | 9.854 / 0.928 / 1.706 / 1.617 | 7.293 / 0.701 / 1.168 / 1.130 | -2.953 / 0.173 / -0.074 / 0.011 | 1.0 / 1.0 / 1.0 / 1.0 |

| Horas | Comparación | ΔSkill | IC95 % 1 día | IC95 % 3 días |
|---|---|---:|---|---|
| official | E16 − E00 | +0.011533 | 0.004490 / 0.019065 | 0.005753 / 0.019434 |
| official | E16 − E04 | +0.007040 | 0.005346 / 0.008763 | 0.005436 / 0.008697 |
| all_hours | E16 − E00 | +0.010764 | 0.003640 / 0.018575 | 0.004901 / 0.018713 |
| all_hours | E16 − E04 | +0.007564 | 0.006141 / 0.009176 | 0.006261 / 0.009065 |

Los IC condicionan la comparación a los checkpoints y a este tramo de junio. Con semilla única no estiman la varianza de reentrenamiento. El JSON local incluye RMSE, MAE, sesgo y conteos por hora UTC, estrato de elevación y extremos de ajuste. [Evaluación detallada](../../.local-runs/phase08/holdout/evaluation.json)

### Viento, saturación y rangos

| Horas | Modelo | RMSE velocidad m/s | RMSE dirección ° | RMSE U/V viento intenso | Sesgo RH saturada | TP / FP / FN | RH <0 / >100 | T≤0 K |
|---|---|---:|---:|---|---:|---|---|---:|
| official | E00 | 1.648 | 36.86 | 3.097 / 2.631 | -10.779 | 1346 / 778 / 10605 | 0 / 2124 | 0 |
| official | E04 | 1.640 | 37.52 | 3.050 / 2.675 | -11.109 | 798 / 554 / 11153 | 1 / 1351 | 0 |
| official | E16 | 1.635 | 36.83 | 3.039 / 2.669 | -10.687 | 990 / 644 / 10961 | 0 / 1634 | 0 |
| all_hours | E00 | 1.689 | 36.86 | 3.091 / 2.608 | -10.615 | 4189 / 2465 / 32967 | 0 / 6654 | 0 |
| all_hours | E04 | 1.679 | 37.58 | 3.055 / 2.627 | -11.095 | 2391 / 1892 / 34765 | 2 / 4282 | 0 |
| all_hours | E16 | 1.676 | 36.89 | 3.040 / 2.621 | -10.593 | 3076 / 2341 / 34080 | 0 / 5417 | 0 |

Umbrales de desarrollo p50/p90 de velocidad en m/s, 2.797 / 6.206. La dirección usa diferencia circular y se mide a partir de p50 con ambos vectores de magnitud positiva.

### Desarrollo frente al holdout

| Fold | Modelo | Skill oficial | Skill all-hours | RMSE oficial RH/T/U/V |
|---|---|---:|---:|---|
| F1 | E00 | 0.509430 | 0.494258 | 7.746 / 0.941 / 1.510 / 1.330 |
| F1 | E04 | 0.517374 | 0.501003 | 7.641 / 0.858 / 1.527 / 1.344 |
| F1 | E16 | 0.525182 | 0.508371 | 7.602 / 0.833 / 1.503 / 1.325 |
| F2 | E00 | 0.408232 | 0.389927 | 10.374 / 1.064 / 1.759 / 1.640 |
| F2 | E04 | 0.424472 | 0.403794 | 9.865 / 1.007 / 1.746 / 1.615 |
| F2 | E16 | 0.430870 | 0.410164 | 9.710 / 0.995 / 1.732 / 1.596 |
| F3 | E00 | 0.430695 | 0.421660 | 10.496 / 1.028 / 1.699 / 1.526 |
| F3 | E04 | 0.450068 | 0.436785 | 10.227 / 0.952 / 1.672 / 1.484 |
| F3 | E16 | 0.462553 | 0.449559 | 9.767 / 0.932 / 1.645 / 1.459 |

F1–F3 seleccionaron checkpoints en su validación y difieren en estación y tamaño de ajuste. La evaluación final usa la mediana histórica por miembro.

### Eficiencia

Resultados CPU secuenciales. Cada columna de tiempo de inferencia muestra p50/p95 en ms.

| Modelo | Parámetros | Pesos MB | Bundle MB | RAM pico ajuste/inferencia MB | Preproceso/ajuste s | Preproceso B1 | Inferencia B1 | Total B1 | Preproceso B32 | Inferencia B32 | Total B32 |
|---|---:|---:|---:|---|---|---|---|---|---|---|---|
| E00 | 143956 | 0.580 | 1.534 | 877.1 / 462.4 | 5.13 / 867.41 | 0.77 / 0.87 | 13.13 / 14.10 | 13.81 / 14.96 | 3.97 / 4.38 | 241.15 / 258.87 | 244.89 / 262.80 |
| E04 | 143956 | 0.580 | 1.534 | 1003.9 / 466.7 | 7.99 / 794.46 | 2.69 / 3.00 | 12.88 / 13.72 | 15.42 / 16.64 | 28.73 / 33.07 | 242.64 / 275.13 | 271.26 / 301.18 |
| E16 | 287912 | 1.160 | 3.068 | 1203.4 / 471.6 | 14.45 / 5198.47 | 4.84 / 5.67 | 26.93 / 27.90 | 31.41 / 33.23 | 57.87 / 66.04 | 521.38 / 535.57 | 577.17 / 594.76 |

Entorno registrado: Intel64 Family 6 Model 142 Stepping 10, GenuineIntel, Windows-11-10.0.26200-SP0, Python 3.15.2, NumPy 2.5.5, PyTorch 2.15.0+cpu, 4 hilos intraop y 1 interop. Cinco calentamientos y 30 mediciones en un segmento fijo de desarrollo desde 2024061308. RAM pico incluye intérprete, carga y sondas. Los bundles excluyen los archivos de diagnóstico. La latencia excluye I/O, carga de pesos, escritura CSV y servicios del producto.

| Miembro | Épocas | Mediana s/época | Máximo s/época |
|---|---:|---:|---:|
| E00 | 20 | 37.73 | 64.44 |
| E04 | 16 | 52.07 | 66.82 |
| calibrated | 16 | 63.08 | 3593.85 |

### Reajuste definitivo y CSV

E04 y calibrado se reajustaron con 2.935 horas. Recargas independientes generaron un CSV idéntico byte a byte, con 646,800 IDs en orden de plantilla, 264 horas oficiales, orientación WRF, unidades originales y cobertura completa. Valores finitos e IDs únicos. SHA-256: `2f6ed73eeba2932707ddd9d3dbcc8ea95af3e243cdd5f9b92f424a85f581829e`. CSV y bundles locales.

- E04 ajustó 2,935 horas del 2024021800 al 2024063023 UTC en 1215.42 s de reloj.
- calibrated ajustó 2,935 horas del 2024021800 al 2024063023 UTC en 1121.49 s de reloj.

Evidencia local en `.local-runs/phase08`. Fase 08 en revisión del equipo.

### Cierre científico

La ganancia de E16 frente a ambos controles respalda la selección con los denominadores fijos del starter, pendientes de cotejo en Kaggle Evaluation. El holdout mide un solo tramo de junio con semilla 0 y checkpoints entrenados con 2.599 horas. Los pesos de entrega incorporan ese tramo en las 2.935 horas de entrenamiento completo. Su control es la reproducibilidad de la inferencia, sin Skill independiente propio.

Se conserva la ventaja de E00 en V oficial y V bajo viento intenso, y el sesgo negativo en RH saturada. Las ablaciones de arquitectura y correcciones selectivas quedaron con resultados mixtos o insuficientes. La detección probabilística de saturación queda como diagnóstico. E11 requirió metadatos pendientes. PySR y destilación simbólica quedan como líneas futuras sin resultados atribuidos. [Evidencia de fase 07](07_symbolic_support.md)

### Artefactos congelados

Rutas desde la raíz del repositorio.

| Artefacto | Ruta |
|---|---|
| Bundle E04 peso 1, 2.935 h | `.local-runs/phase08/full/E04/` |
| Bundle calibrado, 2.935 h | `.local-runs/phase08/full/calibrated/` |
| CSV canónico | `.local-runs/phase08/submission/submission.csv` |
| Notebook | `train/e16_training_archive.ipynb` |
| Protocolo congelado | `experiments/configs/phase08.json` |
| Informe científico y registro | `docs/phases/08_final_evaluation.md`, `experiments/registry.csv` |
| Informes de ajuste y manifiestos de bundle | `.local-runs/phase08/full/E04/training.json`, `.local-runs/phase08/full/calibrated/training.json` |
| Evaluación, manifiesto previo y comprobación histórica | `.local-runs/phase08/holdout/evaluation.json`, `.local-runs/phase08/holdout/before_labels.json`, `.local-runs/phase08/holdout/reload.json` |
| Informe de exportación y repetición histórica | `.local-runs/phase08/submission/submission.json`, `.local-runs/phase08/submission-repeat/submission.json` |
| Benchmarks | `.local-runs/phase08/benchmark/E00.json`, `.local-runs/phase08/benchmark/E04.json`, `.local-runs/phase08/benchmark/E16.json` |
| Regeneración desde kernel Jupyter | `.local-runs/phase08-nb-a31du3gu/submission/submission.json` |
| Inventario SHA-256 de cierre | `.local-runs/phase08/freeze.sha256` |

Cada bundle incluye `config.json`, `weights.pt`, `processing.npz`, `probe.npy`, `training.json` y `epochs.jsonl`. SHA-256 de los pesos E04 `24e68dc0dbe0a4b08cc0217588a4b2fbb58534d016e17e3d8a88ddd12f1195a9` y calibrado `a87922e38fa732080d1482d53d1ac5eaf6e999990dacb0ff1088c2d7b387d8ff`. SHA-256 del protocolo `5d0fda69f2c7b1c62bf44176ed8f4cf46c8fa5270f083b4b3dfb1263281ae7fd`.

Los archivos canónicos locales inventariados tienen atributo de solo lectura para evitar sobrescritura accidental. El notebook y el exportador crean rutas nuevas. Los hashes permiten detectar cambios posteriores, incluidos los del código y documentación inventariados. Los datos originales permanecen intactos.

### Verificación local de la entrega

Se ejecutó el notebook en modo recarga en un kernel Jupyter nuevo desde `train/`, con el entorno local existente. NumPy 2.5.5, pandas 3.1.1 y PyTorch 2.15.0+cpu sobre Python 3.15.2 en Windows. Se reprodujeron 29.250.455 bytes y el SHA-256 canónico `2f6ed73eeba2932707ddd9d3dbcc8ea95af3e243cdd5f9b92f424a85f581829e`. Los cuatro archivos locales pasan sus hashes congelados y la lectura de train completo verifica 2.935 horas y etiquetas finitas. La recarga comprueba pesos, configuración, estadísticas y sondas. El ajuste completo ya se ejecutó históricamente en local con las mismas funciones. Queda pendiente una ejecución integral del notebook desde una instalación nueva, incluida la rama de reentrenamiento, en Kaggle o Colab. La prueba local acredita únicamente el entorno descrito. En esta revisión volvieron a pasar las 20 pruebas de `unittest` y se compararon directamente los bytes de ambos CSV.

### Checklist de envío

- [x] E16 50/50 congelado, con E04 peso 1 y E00 común documentados como referencias.
- [x] SHA-256 del CSV coincide con el informe y la regeneración desde los bundles definitivos.
- [x] Exactamente 646.800 IDs únicos en orden de plantilla. La grilla cubre 264 horas UTC de envío × 70 filas × 35 columnas. Orientación WRF sur a norte y oeste a este, mapeada por ID.
- [x] Columnas `id,RH,T,U,V`, valores finitos y unidades RH en %, T en K y U/V en m/s. Clipping de RH tras el promedio, solo en la exportación.
- [x] Cotejo de las bases v1.3 archivado y SHA-256 del PDF local confirmado.
- [ ] Confirmar cupo diario activo en Kaggle, dada la discrepancia 5 frente a 10, y cotejar los denominadores de Evaluation con el starter.
- [ ] Cotejar los cuatro archivos locales con una descarga o manifiesto autenticado de Kaggle. Rules, Data y Evaluation quedaron inaccesibles para el navegador de consulta en esta revisión.
- [ ] Confirmar por escrito permisos de publicación de climatologías, estadísticas y demás derivados. Preparar los pesos exigidos por las bases y el material autorizado sujeto a revisión.
- [ ] Ejecutar el notebook integral en un entorno de destino limpio y archivar dependencias, salidas y hashes. Mantener como entrega el CSV congelado.
- [ ] Verificar que el nombre del equipo en Kaggle coincide exactamente con el registrado. Obtener revisión técnica del equipo y autorización expresa de envío. Enviar únicamente el CSV canónico y registrar el resultado administrativo. El leaderboard queda fuera de la selección.
- [ ] Completar el formulario con los cuatro entregables de las bases: participación en Kaggle, URL del repositorio público, producto ejecutable y URL del video pitch de máximo cinco minutos. El producto, su reporte y el video quedan pendientes.
- [ ] Para iniciar fase 09, cerrar la revisión técnica de fase 08, obtener aprobación explícita y acordar usuario, problema, alcance y criterios de aceptación con el mismo E16 congelado.
