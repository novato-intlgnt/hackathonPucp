# Fase 08B ? Tercera sesión — Reajuste cronológico, viento y ventanas causales

## Tercera sesión — Reajuste cronológico, viento y ventanas causales

La segunda sesión queda aprobada técnicamente. Se localizaron los archivos de configuración y de resultados de las 113 entradas registradas y se cotejaron las 43 entradas SHA-256 de la copia congelada. E16 50/50 conserva el envío con Skill público comunicado de **0.45773**. El cotejo autenticado de Kaggle sigue pendiente. [Respaldo local](../../../.local-runs/phase08b-03/e16-frozen/freeze.sha256)

La mezcla heterogénea completa ganó **+0.00742** de Skill medio frente al E16 histórico. La especializada en U/V ganó **+0.00536** y sus IC95 % pareados, con bloques de tres días, fueron positivos en F1, F2 y F3. Ridge EOF presentó errores menos correlacionados con E16. Estos incrementos quedan por debajo de +0.015 y +0.030. [Resultados por fold](02_heterogeneous_ensembles.md#complementariedad-fija-de-controles)

La trayectoria E04 a 50 épocas carece de ventaja consistente. Cambiar el horizonte de OneCycleLR cambia qué checkpoint se selecciona. La pérdida de campo benefició al MLP EOF64 en los cuatro cortes. Pasar a 128 modos dio resultados mixtos y perjudicó al MLP de coeficientes. DeepESD obtuvo resultados mixtos y el piloto global-local quedó por debajo de uno de sus controles globales. Las redes nuevas de sesión 2 usaron prefijos reducidos y las referencias históricas prefijos completos. El tamaño de ajuste impide atribuir las diferencias exteriores solo a la arquitectura. [Curvas, resultados negativos y tamaños](02_heterogeneous_ensembles.md#segunda-sesión)

### Protocolo de reajuste

El runner usa los tramos internos ya establecidos. Los tamaños reducido/completo son 642/903, 1262/1520 y 1880/2239 para F1–F3. E04/W00, calibrado, dilatado y U-Net mantienen configuración fija y seleccionan época por Skill oficial interno, con presupuesto OneCycle de 25 épocas. Los modelos de viento seleccionan por la contribución oficial normalizada de U/V, equivalente a maximizar Skill con RH/T fijos. En el reajuste se regeneran las escalas, climatologías, residuos y bases EOF con todo el prefijo exterior. Se reinician pesos y optimizador, conservando la semilla, la época elegida y el horizonte nominal de 25 épocas para recalcular OneCycleLR según los nuevos pasos por época. El MLP usa LR constante y pérdida de campo. Ridge EOF64 prueba 0.03, 0.10 y 0.30 por fila en el tramo interno. Ridge fijo 0.10 y Kernel residual fijo 0.01 preservan la definición de A–C. Se calculan métricas exteriores después de congelar decisiones. Las etiquetas exteriores quedan fuera de la API de reajuste.

| Combinación | E04 | Calibrado | Dilatada | U-Net | Ridge EOF64 | Kernel |
|---|---:|---:|---:|---:|---:|---:|
| E16 | 50 % | 50 % | 0 % | 0 % | 0 % | 0 % |
| A, cuatro redes | 25 % | 25 % | 25 % | 25 % | 0 % | 0 % |
| B, completa | 18.75 % | 18.75 % | 6.25 % | 6.25 % | 25 % | 25 % |
| C, RH/T | 50 % | 50 % | 0 % | 0 % | 0 % | 0 % |
| C, U/V | 18.75 % | 18.75 % | 6.25 % | 6.25 % | 25 % | 25 % |

Cada combinación reutiliza una predicción por red y corte. El runner coteja fechas, forma, hashes, fold y semilla antes de mezclar. Registra RMSE global U/V, velocidad, dirección, viento fuerte con P90 del prefijo, Skill agregado y bootstrap pareado de uno y tres días contra el E16 reajustado. Los candidatos especializados se puntúan con RH/T del baseline y, en el análisis de mezcla, con RH/T de E16 y reemplazo U/V de 50 % o 100 %.

### Viento y recurrencia

W01 usa el encoder E04, el mismo ancho del decoder y una última proyección exclusiva U/V. W02 pondera los residuos en campo físico por los denominadores oficiales. W03 usa MSE sobre el residuo centrado por componente con una escala cuadrática común U/V. W01–W03 tienen 143.826 parámetros, frente a 143.956 de W00. Las pérdidas alternativas prueban rapidez, ángulo ponderado por rapidez y RMSE normalizado con estabilizadores en calma. Su evaluación queda después del control W02.

TC03/06/12 y CL03/06 reciben campos GFS causales, diferencia entre lags contiguos disponibles, antigüedad en horas respecto al objetivo, máscara exacta y seno/coseno UTC. Las ventanas usan sellos horarios y conservan todas las horas objetivo. La CNN concatena lags. La ConvLSTM actualiza el estado solo con un registro disponible y dispone de 32 canales ocultos. La proyección espacial y el decoder de viento son comunes. La ausencia de un lag se codifica explícitamente, incluso tras huecos de varios días.

Carhuancho et al. usan una rama meteorológica con varias ConvLSTM2D, normalización por lotes y sobremuestreo progresivo, más una CNN de elevación. Fusionan ambas ramas, aplican recurrencia adicional y generan cuatro variables para tres instantes con Conv3D. Esta adaptación usa una celda recurrente en la grilla GFS, proyección geográfica E04 y una salida residual U/V en un solo instante. Sirve para aislar la recurrencia frente a la CNN temporal con las mismas entradas. [Artículo, sección 4 y figura 4](https://doi.org/10.1016/j.aiig.2025.100143)

### Ejecución en GPU

PyTorch local 2.15.0+cpu, CUDA no disponible. En Kaggle privado, ejecutar desde una copia del repositorio con la rama actual de experimentos y apuntar a los NPZ oficiales adjuntos. El runner soporta GPU y limita el desarrollo a 2.599 etiquetas previas al holdout. Usar una carpeta nueva por semilla. Los perfiles son de una época de ajuste y solo sirven para dimensionar recursos. El presupuesto completo de selección sigue siendo 25 épocas.

```bash
export PYTHONPATH=src
python experiments/phase08b_refit.py --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/08b-profile --benchmark --models E04 W02 TC03 TC06 CL03 CL06
python experiments/phase08b_refit.py --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/08b-s3 --models E04 calibrated W01 W02 W03 TC03 TC06 TC12 CL03 CL06 --folds F1 F2 F3
python experiments/phase08b_refit.py --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/08b-s3 --models dilated unet ridge_eof kernel_residual ridge_selected MLP64 --folds F1 F2 F3 --mix
```

Comparar primero W01–W03 y W00 a capacidad pareja. Confirmar en F1–F3 y con semillas adicionales cualquier candidato que supere el mejor control comparable. Evaluar luego el aporte temporal frente a W02 y la recurrencia frente a TC a igual ventana. Tras identificar el mejor predictor de viento, queda pendiente aislar DEM, elevación relativa por escala, pendientes físicas y proyecciones longitudinal/transversal. Las proyecciones describen la geometría del relieve respecto al viento GFS y se neutralizan cerca de calma. La evaluación de relieve corriente arriba y el piloto tabular quedan sujetos al presupuesto. E16 es el único candidato aprobado para el ajuste con 2.935 horas y conserva su notebook y configuración congelados. Junio final y test quedan fuera de la selección.

### Resultados de desarrollo disponibles

| Fold | MLP reducido sesión 2 | MLP reducido pareado | MLP reajustado | Ridge fijo | Ridge seleccionado | Kernel fijo |
|---|---:|---:|---:|---:|---:|---:|
| F1 | 0.48882 | 0.48806 | 0.50607 | 0.47779 | 0.49433 | 0.50239 |
| F2 | 0.36724 | 0.36784 | 0.39220 | 0.39506 | 0.40661 | 0.37966 |
| F3 | 0.40122 | 0.38655 | 0.44636 | 0.43296 | 0.43991 | 0.41422 |

El control reducido pareado usa el mismo runner, semilla y época congelada y recibe GFS previo al fold para armar ventanas, incluso en el tramo interno. La evaluación de la sesión 2 empleó otra secuencia de batches. [Control reproducible](../../../.local-runs/phase08b-s3/matched.py)

Ridge seleccionó 0.30 en los tres tramos internos. IC95 % de tres días para el cambio frente a Ridge fijo 0.10: F1 [+0.01414, +0.02015], F2 [+0.00916, +0.01424], F3 [+0.00419, +0.00988]. El resultado mide el efecto de regularización a igual prefijo. [Bootstrap](../../../.local-runs/phase08b-s3/ridge-paired.json)

| Perfil F1 | Parámetros | Ajuste por época (s) | Pico RAM del proceso (GB) |
|---|---:|---:|---:|
| CL03 | 205010 | 25.48 | 0.912 |
| CL06 | 205010 | 31.26 | 0.912 |
| E04 | 143956 | 21.76 | 0.800 |
| TC03 | 154194 | 16.86 | 0.810 |
| TC06 | 171474 | 16.52 | 0.841 |
| TC12 | 206034 | 17.36 | 0.912 |
| W01 | 143826 | 20.73 | 0.800 |
| W02 | 143826 | 18.40 | 0.800 |
| W03 | 143826 | 17.41 | 0.800 |

Estos perfiles incluyen carga concurrente y el pico de proceso puede arrastrar modelos previos. En F1, solo las 25 épocas de selección proyectan cerca de 7–13 minutos por modelo espacial a este ritmo. El reajuste añade trabajo sobre 903 horas y F2/F3 tienen prefijos mayores. El perfil de recurrencia mide costo, sin estimar su Skill exterior.

[Curvas MLP por fold](../../../.local-runs/phase08b-s3/curvas-mlp64.png) · [Selección y reajuste locales](../../../.local-runs/phase08b-s3/) · [Perfiles CPU](../../../.local-runs/phase08b-s3-profile/)

En F1, el MLP reajustado obtuvo RMSE U/V de 1.527/1.331 m/s frente a 1.528/1.333 m/s de E04 reajustado. El Skill agregado quedó por debajo de E04, con IC95 % de tres días [-0.01460, -0.00209]. [Comparación pareada](../../../.local-runs/phase08b-s3/F1/paired-vs-e04.json)

- F1 E04: época 18, Skill 0.51533, RMSE U/V 1.528/1.333 m/s. [Resultado](../../../.local-runs/phase08b-s3/F1/E04/report.json)
- F1 W02: época 22, Skill 0.50211, RMSE U/V 1.502/1.322 m/s. [Resultado](../../../.local-runs/phase08b-s3/F1/W02/report.json)
- F1 TC03 estaba en curso al redactar esta tabla. La cuarta sesión cotejó el reajuste y las predicciones exteriores guardados. [Resultados de la cuarta sesión](04_temporal_models.md#cuarta-sesión--confirmación-vectorial-y-optimización-competitiva)

#### W02 en F1 con RH/T de E04

| Combinación | Skill | RMSE U/V (m/s) | RMSE rapidez (m/s) | RMSE dirección (°) | RMSE U/V intenso (m/s) | IC95 % ΔSkill |
|---|---:|---|---:|---:|---|---|
| E04 | 0.51533 | 1.528/1.333 | 1.360 | 33.52 | 2.799/2.276 | Referencia |
| W02 peso 0.5 | 0.52108 | 1.496/1.310 | 1.336 | 32.72 | 2.743/2.242 | [+0.00480, +0.00673] |
| W02 peso 1.0 | 0.51913 | 1.502/1.322 | 1.331 | 32.75 | 2.722/2.241 | [+0.00242, +0.00557] |

Los IC95 % usan bloques de tres días y comparan con E04 reajustado. El diagnóstico angular restringe velocidad observada al menos a la mediana de ajuste y excluye calma. [Diagnósticos completos](../../../.local-runs/phase08b-s3/F1/wind-vs-e04.json) · [Curvas E04 y W02](../../../.local-runs/phase08b-s3/curvas-viento-f1.png)

#### W02 en F1 con RH/T de E16

| Combinación | Skill | RMSE U/V (m/s) | RMSE rapidez (m/s) | RMSE dirección (°) | RMSE U/V intenso (m/s) | IC95 % ΔSkill |
|---|---:|---|---:|---:|---|---|
| E16 | 0.52136 | 1.514/1.321 | 1.352 | 33.33 | 2.808/2.273 | Referencia |
| W02 peso 0.5 | 0.52512 | 1.492/1.307 | 1.333 | 32.65 | 2.750/2.243 | [+0.00272, +0.00470] |
| W02 peso 1.0 | 0.52242 | 1.502/1.322 | 1.331 | 32.75 | 2.722/2.241 | [-0.00055, +0.00283] |

Los IC95 % usan bloques de tres días y comparan con E16 reajustado. El diagnóstico angular restringe velocidad observada al menos a la mediana de ajuste y excluye calma. [Diagnósticos completos](../../../.local-runs/phase08b-s3/F1/wind-vs-e16.json) · [Curvas E04 y W02](../../../.local-runs/phase08b-s3/curvas-viento-f1.png)
## Producción privada de B y C

Política congelada antes del entrenamiento. Dilatada usa la mediana de las épocas históricas 20/16/16 (16). U-Net usa la mediana de 20/17/13 (17). Se conserva OneCycleLR con horizonte de 25 épocas calculado sobre los lotes de 2.935 horas y se detiene al guardar el checkpoint fijado. Ambas conservan D0, ventana starter, ancho 64, anomalía peso uno, MSE normalizada, AdamW, lote 32 y semilla 0. Desarrollo 06B aporta las épocas. Junio final se usa solo como parte del ajuste definitivo. Test aporta únicamente predictores para inferencia.

Los seis miembros tienen igual orden RH, T, U, V y reconstruyen NHWC en unidades físicas. B pondera 0.1875 / 0.1875 / 0.0625 / 0.0625 / 0.25 / 0.25 en el orden E04, calibrado, dilatada, U-Net, Ridge EOF64, Kernel residual. C conserva RH/T de E16 y U/V de B. Los estadísticos usan el dominio oficial 17 × 13, 2.657 predictores con tres lags causales exactos, tres máscaras y seno/coseno UTC. Ridge usa 64 EOF y 0.10 × n. Kernel usa 0.01 × n y RBF con gamma 1/2657. Se regeneraron residuos, climatologías y EOF sobre las 2.935 horas. [Configuración congelada](../../../experiments/configs/phase08b_production.json)

### Evidencia de desarrollo

| Protocolo | E16 | B | C |
|---|---:|---:|---:|
| Histórico F1 | 0.525182 | 0.530740 | 0.530177 |
| Histórico F2 | 0.430870 | 0.433061 | 0.434137 |
| Histórico F3 | 0.462553 | 0.477067 | 0.470364 |
| Reajuste cronológico F1 | 0.521357 | 0.530765 | 0.527205 |

En el protocolo histórico B gana +0.00742 de media y C +0.00536. En el reajuste comparable F1, B gana +0.009408 (IC95 % de tres días [+0.005960, +0.013380]) y C gana +0.005848 ([+0.003833, +0.007476]). Faltan los controles completos de F2–F3 para extender esa comparación. Los checkpoints de producción carecen de evaluación etiquetada. [Mezclas históricas](02_heterogeneous_ensembles.md#complementariedad-fija-de-controles) · [Reajuste F1](../../../.local-runs/phase08b-s3/F1/mixtures.json)

### Ejecución y entrega privada

1. Importar el notebook en Kaggle, adjuntar la competencia y seleccionar GPU si está disponible. Mantener la sesión privada. El notebook lleva el código y la configuración y no necesita Internet ni clonar el repositorio.
2. Fijar `MODE = "train"` y `CANDIDATE = "B"`. Si se dispone de los bundles E16 autorizados en una ruta accesible, fijar `FROZEN_E16` a su carpeta padre que contiene `E04/` y `calibrated/`. Sin esa ruta, train reproduce ambos miembros desde los datos oficiales y las diferencias de dispositivo pueden cambiar los pesos. Para recargar usar `MODE = "inference"` y `BUNDLES` con los artefactos ya ajustados. Usar una carpeta de salida nueva en cada ejecución.
3. Ejecutar todas las celdas. Ambos CSV, el informe y el manifiesto se guardan en `/kaggle/working/phase08b-output/`. `/kaggle/working/submission.csv` corresponde a `CANDIDATE`. Los bundles nuevos quedan en `/kaggle/working/phase08b-bundles/`.
4. Para repetir en local desde la raíz, con PowerShell:

```powershell
$env:PYTHONPATH = "src;experiments"
.venv/Scripts/python.exe experiments/phase08b_production.py --data data --bundles .local-runs/phase08b-production/bundles --frozen-e16 .local-runs/phase08/full --out .local-runs/phase08b-production/repeat --mode inference --candidate B
```

El modo train permite ajustar las redes si faltan. Tras un ajuste interrumpido, usar otra carpeta de bundles para el miembro sin informe de entrenamiento, conservando los completos. La tolerancia absoluta de recarga en el mismo entorno es 0.0005 unidades físicas en las sondas y 0.000501 en el CSV frente a la predicción completa. CPU/GPU y versiones de bibliotecas pueden cambiar pesos, bases EOF y redondeos.

Las bases v1.3 locales cotejadas exigen usar datos oficiales y una entrega reproducible. La consulta pública de Kaggle Rules y Data no devolvió contenido verificable. Sigue pendiente confirmar con acceso autenticado el cupo activo (cinco frente a diez), el cotejo externo de la versión de datos y el permiso para distribuir estadísticas derivadas. El material restringido se mantiene local. [Notebook](../../../train/kaggle_submission_phase08b.ipynb) · [Runner](../../../experiments/phase08b_production.py) · [Reglas y procedencia](../08_final_evaluation.md#reglas-y-procedencia)

### Validación de producción local

B y C quedan preparados para envío. La ejecución de inferencia del notebook embebido se verificó en un proceso local limpio, sin importar el repositorio. Pasaron 20 pruebas, la prueba sintética de orientación y cobertura, y la validación real de ambos CSV. Cada archivo tiene 646.800 filas en 264 instantes de 2.450 celdas y sigue los IDs de la plantilla. No hay NaN ni infinitos. C conserva RH/T de E16 congelado exactamente a tres decimales y B/C tienen U/V idénticos. Se cotejaron de forma independiente todos los hashes del manifiesto. No hubo envíos ni publicación de artefactos.

| Candidato | SHA-256 |
|---|---|
| B | `a10ef842d234f038b7936f3417a09fcc21cf64f0a1b17e6a6dbc6504583a9def` |
| C | `7684d284cc5721382661469bd20b220a209dad45721896ec1b083066855e4d7a` |

Costo de ajuste CPU. Dilatada 815.3 s, U-Net 901.8 s y estadísticos 12.4 s. La desviación máxima observada en las sondas de recarga fue 0.000336 unidades físicas. E16 se leyó de su respaldo definitivo y los cuatro archivos de entrada coinciden con A01.

El efecto de cada miembro es el RMS del cambio en las horas oficiales al sustituir solo su predicción por la mezcla, con su peso fijo. Mide contribución efectiva en test sin etiquetas.

| Miembro | B RH / T / U / V | C RH / T / U / V |
|---|---:|---:|
| E04 | 0.6813 / 0.0638 / 0.0982 / 0.0826 | 1.0070 / 0.0985 / 0.0982 / 0.0826 |
| calibrated | 0.6339 / 0.0708 / 0.0943 / 0.0932 | 1.0070 / 0.0985 / 0.0943 / 0.0932 |
| dilated | 0.2188 / 0.0210 / 0.0356 / 0.0327 | 0.0000 / 0.0000 / 0.0356 / 0.0327 |
| unet | 0.2649 / 0.0231 / 0.0451 / 0.0384 | 0.0000 / 0.0000 / 0.0451 / 0.0384 |
| ridge_eof | 1.0591 / 0.0971 / 0.1656 / 0.1496 | 0.0000 / 0.0000 / 0.1656 / 0.1496 |
| kernel_residual | 1.0848 / 0.1107 / 0.1558 / 0.1326 | 0.0000 / 0.0000 / 0.1558 / 0.1326 |

[Informe estructural](../../../.local-runs/phase08b-production/output/validation.json) · [Manifiesto](../../../.local-runs/phase08b-production/output/manifest.sha256) · [Cotejo independiente](../../../.local-runs/phase08b-production/independent_verification.json) · [CSV B](../../../.local-runs/phase08b-production/output/submission_phase08b_B.csv) · [CSV C](../../../.local-runs/phase08b-production/output/submission_phase08b_C.csv)

