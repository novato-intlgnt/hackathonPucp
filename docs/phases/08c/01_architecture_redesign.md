# 08C · Sesión 01 — RAL-Net

**Abierta · Revisión del equipo pendiente · Producto aplazado.** [Índice](../08c_regional_redesign.md)

## Evidencia y decisión

E16, UV8 y UV8-UTC conservan 0.45773, 0.47812 y 0.47867 públicos. SK02 conserva su CSV validado y pendiente de envío manual en el registro. La observación de 0.47994 sigue sin ID, nombre y hash remoto conciliados. Z06 y SK02 + Z06 tienen evidencia de desarrollo. La combinación obtiene 0.532324, 0.438530 y 0.483821 en F1–F3, con Δ +0.001560, +0.002376 y +0.006556 sobre B auxiliar en F1 y UV8-UTC en F2/F3. [Registro](../../../experiments/submissions.json) · [Comparaciones](../08b/13_regional_cross_attention.md#z06-y-combinación-predefinida)

R10/F2 obtuvo 0.409534 y R11 obtuvo 0.408136. El contraste reajustado R11 − R10 es −0.001398, IC95 % [−0.003579, +0.000917]. Quitar la rama lineal de R11 después del ajuste reduce el Skill en −0.004208. Mide dependencia dentro de R11. R12–R15 siguen pendientes. Los pilotos ancho 8 de RFPL y los contrastes a ancho 32 disponibles dejan abierta la hipótesis regional. El margen observado del ensemble justifica priorizar una nueva familia individual y reservar las mezclas para modelos que aporten diversidad. [Sesión 12](../08b/12_regional_film_pixel_linear.md#b--rfpl-net) · [Resultados completos R10/R11](../08b/13_regional_cross_attention.md#resultados-completos-en-cpu)

## Auditoría

| Clase | Componentes | Decisión |
| --- | --- | --- |
| A · Infraestructura estable | Carga NPZ, restricciones por SHA-256, orientación, interpolación por coordenadas, relieve, ventanas y máscaras, ajuste de clima y escalas en prefijo, Skill, RMSE/MAE/sesgo, bootstrap, validación de CSV | Reusar `pipeline`, `eda`, `phase08`, `phase08b_session11` y el validador de producción. Leer 2.599 etiquetas de desarrollo, con junio final reservado. |
| B · Arquitectura específica | E04 y U-Net E09, W01/W02, UV8-UTC, RFPL/R10–R15 | Reusar el bloque residual propio con GroupNorm. Mantener el ensamblado de 08B independiente. |
| C · Evidencia experimental | Ajustes estacionales, análogos, corrección RH, suavizado y calibración beta, atención R14 anterior, Z06 | Conservar archivos y resultados. Z06 queda opcional si el nuevo error a 00 UTC reproduce la hipótesis. Suavizado y beta perdieron sobre UV8-UTC. |
| D · Extensiones requeridas | Lags dispersos, anomalías nativas y objetivos auxiliares, selección/reajuste, bundle regional | Agregar lags causales opcionales a `windows` y `FittedFold.dataset`. Adaptar `Samples` en 08C y reutilizar el bucle de 08B con una tarea inyectada. Mantener las entradas y valores por defecto de los llamadores previos. |

El producto, el starter y los archivos oficiales quedan fuera de esta etapa. Se conservó el árbol de trabajo existente y se trabajó sobre HEAD `697dcf8`, sin crear una rama ni un commit. [Contrato](../../DATA_CONTRACT.md) · [Pipeline](../../../src/hackathonpucp/pipeline.py) · [Runner compartido](../../../experiments/phase08b_session13.py)

### Configuraciones históricas recuperadas

| Control | Entrada y arquitectura | Ajuste y uso en 08C |
| --- | --- | --- |
| E00 común | CNN starter ancho 64 con tres lags, DEM, seno/coseno UTC y climatología WRF horaria | D0, semilla 0, batch 32, MSE de residual normalizado, AdamW/OneCycle de 25 épocas. Referencia histórica de 05. |
| E04 / C00 | Misma CNN y política, baseline climatología + anomalía GFS interpolada con peso 1 | El C00 de referencia usa archivos del reajuste exterior de 08B, con época seleccionada en tramo interno y escalas recalculadas. |
| E09 / C01 | Encoder GFS E04, una reducción espacial WRF, padding a 70×36, skip y recorte a 70×35 | Fase 06 probó QUICK. C01 aprovecha `unet` reajustada de 08B a horizonte nominal de 25 épocas. |
| W01 | Encoder y decoder E04 ancho 64, proyección exclusiva U/V, baseline E04 | MSE residual normalizada. Selección oficial U/V y reajuste. |
| W02 | Arquitectura, inputs y baseline de W01 | MSE de error físico ponderada por denominadores oficiales de U/V al cuadrado. |

C00/C01 comparten fechas, celdas, métrica y protocolo cronológico de evaluación con 08C. El runner coteja SHA-256, orden de fechas y cobertura antes de comparar. Son referencias históricas con ventana starter, pérdidas y presupuestos diferentes. Para aislar factores se requieren controles RAL de igual política. [Fase 05](../05_physics_residual.md) · [Fase 06](../06_neural_models.md) · [Reajuste, W01/W02 y presupuestos](../08b/03_vector_specialization.md) · [Config histórica](../../../experiments/configs/phase08b_neural.json)

## Referencias y reglas

| Referencia consultada | Evidencia y diferencia frente a RAL-Net |
| --- | --- |
| Los Proyectados · `df3dec397a8a408d66d06c804e1ca571c38a611a` | CNN regional nativa con mapa proyectado y vector global para FiLM, embedding de 8 canales, decoders RH/T y U/V, coeficientes por píxel y tres horizontes. RMSE físico normalizado, recencia 1→3, doble peso oficial, AdamW/OneCycle, EMA y hasta 14 semillas. Declara 0.50501 público v12 y 0.51063 tras correcciones. RAL usa inicialmente validez ≤ t, un horizonte, una semilla y prefijos cronológicos propios. |
| BurrosMX · `c8609464336b8ffc8799db0f54e26719c1d11805` (main) y revisión 08B `d596f6aac9bde4d629a94a8b5d0d114d2adcacca` (app/fusion) | Encoder regional, U-Net multiescala, embeddings espaciales, atención cruzada WRF/GFS, atención temporal opcional, dropout y especialización por reponderación de variables. AdamW/OneCycle. Declara para 18 redes 0.3884 local, 0.3931 en horas oficiales y ~0.48–0.49 público estimado. RAL usa un bloque cross-attention post-norm y control MLP, con prueba individual antes de mezclar. |

Se consultaron las copias locales de ambos repositorios, la configuración de ensamble, la bitácora y las celdas de los notebooks. `notebook_final.ipynb` SHA-256 `741eab92bc2357e9e19e5303c239bea32aad96817d84eec1229cc6907543079e`. `notebook_v12_final.ipynb` SHA-256 `ddd573385316b458092fa6cf453000d0eb273769eb7d5e374e8227a1cf15a0aa`. Los splits y datos de selección externos difieren de F1–F3. [Los Proyectados](https://github.com/klownika/hackathon-ia-pucp-2026-Los-Proyectados/tree/df3dec397a8a408d66d06c804e1ca571c38a611a) · [BurrosMX](https://github.com/Jimbotz/BurrosMX-Hackathon-IA-PUCP-2026/tree/c8609464336b8ffc8799db0f54e26719c1d11805) · [Detalle de notebooks](../08b/12_regional_film_pixel_linear.md#auditoría-de-referencia)

Se cotejaron las bases v1.3 archivadas. §7c prohíbe compartir código y predicciones entre equipos y §7d restringe Kaggle a datos oficiales. El trabajo usa código propio y atribuye las ideas. Los árboles consultados carecen de LICENSE en la raíz. Quedan pendientes el acceso autenticado a Rules/Data y el alcance de redistribución de derivados del bundle. [Bases](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view) · [Reglas y procedencia](../08_final_evaluation.md#reglas-y-procedencia)

## Arquitectura

```text
GFS nativo: 3×4×17×13 + máscara/edad y coordenadas
    ├── encoder regional 16×17×13
    │   ├── pooling + UTC → vector de 16 → FiLM C02
    │   ├── 221 tokens × 16 → claves/valores C03
    │   └── proyección georreferenciada → 16×70×35
    └── anomalías proyectadas 3×4×70×35 → operador lineal por píxel

Anomalías + mapa regional + DEM/pendientes + coordenadas + embedding 8 + reloj/máscaras
    → WRF 32×70×35 → 64×35×18 → 128×18×9
    → C03: 162 consultas WRF × 128, 4 cabezas, residual + LayerNorm
    → dos subidas bilineales con skips → decoders RH/T y U/V
    → salida neuronal + operador local → 4×70×35 por horizonte
```

Los ejes quedan alineados con sus velocidades físicas y el orden oficial. El DEM se expresa en kilómetros y las pendientes en m/m. La elevación relativa se mantiene fuera de la configuración inicial para aislar su efecto. FiLM empieza en identidad con `gamma = 1 + delta`, `delta = beta = 0`. C03 añade posición geográfica a las consultas y claves. C03-mlp sustituye la atención por un MLP por token con residual y post-norm, de capacidad cercana. El embedding y los decoders especializados se pueden desactivar. Los mapas de atención se guardan como diagnóstico. [Implementación](../../../src/hackathonpucp/ral.py) · [Config](../../../experiments/configs/phase08c.json)

En A se reconstruye con `C_Y + I(A_X) + R_theta`. El control puro usa `linear: off`. En B se reconstruye con `C_Y + L_phi(A_X) + R_theta`. Las entradas son anomalías por hora del registro fuente, divididas por `σ_X` y con cero en lags ausentes. Sea `σ_R, μ_R` la escala ajustada al baseline elegido. El coeficiente normalizado del lag 0 es `σ_X/σ_R`, los otros empiezan en cero y el intercepto normalizado en `−μ_R/σ_R`. Al restaurar, el predictor inicial reproduce `C_Y + I(A_X)` en unidades físicas. La variante cero empieza en climatología. El intercepto y los coeficientes siguen entrenables. La inicialización por interpolación exige B. Las dos climatologías son original y half15. Cambiarlas requiere un contraste independiente. [Prueba](../../../tests/test_ral.py)

## Entrenamiento y controles

| ID | Política | Estado |
| --- | --- | --- |
| C00 / C01 | E04 y U-Net históricos reajustados | Archivos de referencia cotejables |
| C02 | Regional + embedding + FiLM + decoders + B lineal | Sonda CPU F2 |
| C03 | Regional + embedding + cross-attention + decoders + B lineal | Sonda CPU F2 |
| C03-mlp | Control token a igual política | Implementado, pendiente de evidencia para ejecutarlo |
| C04 | FiLM + cross-attention | Pendiente |

T00 usa −2, −1, 0. T01 usa −24, −12, −5, −4, −3, −2, −1, 0 con configuración separada. La ventana usa UTC real, vecino previo de hasta una hora, máscara de coincidencia exacta y edad del vecino respecto del lag solicitado. T02, con GFS hasta t+3, queda bloqueado hasta corroborar reglas y procedencia. Los NPZ identifican validez. La emisión y el plazo de publicación determinan disponibilidad y permiten derivar horizonte de pronóstico. Los folds usan GFS del prefijo y del corte solo hasta el instante de entrada.

Las corridas iniciales predicen el centro. Con `horizons: [-1, 0, 1]` las tres salidas parten de la misma entrada causal. El objetivo ausente, fuera del prefijo o enmascarado no pesa. La pérdida total usa 0.25/1/0.25; la evaluación usa solo la predicción central. Se evaluará la supervisión auxiliar antes de combinar estimaciones desde entradas vecinas.

L01 usa peso 1. L03 multiplica una rampa por horas transcurridas de 1 a 3 por peso 2 en horas oficiales. Para cada horizonte y variable se calcula MSE de error físico dividido por el denominador oficial al cuadrado, ponderada por máscara y peso. Se divide por la masa supervisada, se toma raíz y se promedian las variables con cobertura. El horizonte de masa cero aporta cero. El Skill exterior se calcula globalmente por variable con 25.360 / 2.0652 / 2.6776 / 2.0876. [Validación](../../VALIDATION.md)

Ancho 32, batch 16, AdamW, LR máximo 0.002, weight decay 0.01, dropout 0.05 y recorte 1. OneCycle de 30 épocas con selección interna entre 25 y 30. Reajuste desde cero con escalas del prefijo exterior y el mismo horizonte nominal. Semilla 0, EMA apagada por defecto y configurable con calentamiento. Usar bfloat16 si CUDA lo admite y FP32 en otro caso. Subir ancho o batch corresponde a un contraste presupuestado tras medir VRAM.

```bash
export PYTHONPATH=src
python experiments/phase08c.py --variant C02 --fold F2 --device cuda --data "$COMPETITION_DATA" --probe --out .local-runs/08c-c02-f2-cuda-probe
python experiments/phase08c.py --variant C02 --fold F2 --device cuda --data "$COMPETITION_DATA" --out .local-runs/08c-c02-f2-s0
python experiments/phase08c.py --variant C03 --fold F2 --device cuda --data "$COMPETITION_DATA" --out .local-runs/08c-c03-f2-s0 --against .local-runs/08c-c02-f2-s0
```

Perfilar C03 también antes del ajuste. En Kaggle privado, usar una copia autorizada del repo y una ruta nueva escribible. Pasar `--runs` al directorio con controles propios cotejados cuando estén disponibles. Sin archivos de 08B, el runner entrena y emite resultados individuales. `--config` acepta un JSON congelado con variantes nombradas para contrastes de un factor. `--against` exige coincidencia de fold, semilla, pérdida, batch, política de entrenamiento y dispositivo. Los resultados y curvas se guardan localmente.

## Pruebas y costo medido

| Sonda F2, batch 16, 4 hilos FP32 | Parámetros | Tiempo actualizado tras primer lote | RAM pico |
| --- | ---: | ---: | ---: |
| C02 | 617.040 | 0,405–0,425 s | 787 MiB |
| C03 | 643.776 | 0,411–0,435 s | 804 MiB |

Sondas de cuatro actualizaciones con train/static verificados y datos del tramo interno. Las dos primeras sondas fallaron al aplicar `channels_last` global a los coeficientes lineales de rango cinco. Se corrigió aplicándolo a pesos de convolución. PyTorch local 2.15.0+cpu, sin CUDA. Las sondas no estiman Skill, convergencia, VRAM o estabilidad AMP. [C02](../../../.local-runs/phase08c-C02-F2-profile/probe.json) · [C03](../../../.local-runs/phase08c-C03-F2-profile/probe.json)

Pasaron 23 pruebas, incluidas paridad física de inicialización con latitud descendente e irregular, forma de atención, gradientes y ventanas dispersas. Una integración sintética recorrió selección, reajuste, L03, half15, EMA, máscaras de bordes y generación de curvas sin interfaz gráfica. La recarga frente a la inferencia diagnóstica difirió como máximo 3,82×10⁻⁶ en unidades físicas, dentro de una tolerancia absoluta de 5×10⁻⁵. La integración sintética verifica el runner.

Las corridas completas guardarán curvas, predicciones externas, RMSE/MAE/sesgo por variable, viento P90 del prefijo, rapidez y ángulo, UTC, elevación, cobertura, finitud, clipping RH, errores regionales/locales, correlación, coeficientes físicos, ablación posterior, intervalos pareados de tres días, latencia diagnóstica y tamaño del bundle. La estabilidad de coeficientes exige múltiples corridas. Curvas de aprendizaje real, comparaciones pareadas, latencia, ablaciones reajustadas y costos completos de RAL siguen pendientes.

## Entrenamientos completos en CPU

El equipo indicó ejecutar en CPU. Se conservan ancho 32, FP32, cuatro hilos, batch 16, L01, T00 y semilla 0. La cola ejecuta C02/F2, C03/F2, C02/F3 y C03/F3 en ese orden. Cada corrida completa la selección interna y el reajuste, y guarda curvas incrementales en `.local-runs/phase08c-<variante>-<fold>-cpu-s0/`. C03 incluye el contraste pareado con C02 del mismo fold. C02/F2 completó su primera época de selección durante el arranque.

Un proceso local registra cada resultado en `experiments/registry.csv` cuando el JSON exterior, la cobertura y los artefactos están completos. Las entradas se incorporan como `IN_REVIEW`. [Curva activa C02/F2](../../../.local-runs/phase08c-C02-F2-cpu-s0/selection_curve.jsonl)

Los archivos de control cotejados contienen las mismas horas oficiales y celdas por fold. Los valores siguientes son referencias históricas recalculadas, previas al entrenamiento RAL.

| Fold | E04 | U-Net | UV8-UTC | Z06 |
| --- | ---: | ---: | ---: | ---: |
| F2 | 0.412843 | 0.410452 | 0.436154 | 0.438184 |
| F3 | 0.439685 | 0.446017 | 0.477264 | 0.482981 |

| Fold | Variante | Épocas de reajuste | Skill exterior | Δ mezcla fija 25 % frente a UV8-UTC e IC95 % | Tiempo total |
| --- | --- | ---: | ---: | --- | ---: |
| F2 | C02 | 29 | 0.410696 | +0.004746 [+0.003223, +0.006390] | 56,0 min |
| F2 | C03 | 25 | 0.412003 | +0.003972 [+0.002570, +0.005473] | 52,1 min |
| F3 | C02 | 25 | 0.435477 | +0.006415 [+0.003124, +0.008778] | 74,9 min |
| F3 | C03 | 26 | 0.442147 | +0.006641 [+0.003705, +0.009291] | 90,7 min |

Las cuatro corridas tienen curvas e informes completos y están registradas para revisión. Los dos modelos individuales pierden frente a UV8-UTC con IC95 % negativos en ambos cortes. C03 − C02 registra +0.001307 en F2 y +0.006670 en F3, con intervalos que incluyen cero. C02 pierde frente a la U-Net histórica en F3. La mezcla exploratoria mejora respecto a UV8-UTC en ambos cortes. Queda por revisar su comparación directa con Z06 y SK02 + Z06 antes de promoverla. Quitar el operador local de la formulación B entrenada reduce el Skill en los cuatro casos. Ese contraste elimina una contribución que empieza en la anomalía interpolada y mide dependencia posterior al ajuste. El control reajustado con la formulación A sigue pendiente. [C02/F2](../../../.local-runs/phase08c-C02-F2-cpu-s0/F2.json) · [C03/F2](../../../.local-runs/phase08c-C03-F2-cpu-s0/F2.json) · [C02/F3](../../../.local-runs/phase08c-C02-F3-cpu-s0/F3.json) · [C03/F3](../../../.local-runs/phase08c-C03-F3-cpu-s0/F3.json)

### Contraste con las correcciones de 08B

Se recalcularon las mezclas predefinidas (75 % UV8-UTC y 25 % RAL) con las predicciones archivadas. Se reprodujeron las métricas previas, se verificaron fechas y cobertura oficial y se usó bootstrap pareado de tres días UTC. [F2](../../../.local-runs/phase08c-cpu-mix-review/F2.json) · [F3](../../../.local-runs/phase08c-cpu-mix-review/F3.json)

| Fold | 25 % de | Δ frente a Z06 [IC95 %] | Δ frente a SK02 + Z06 [IC95 %] |
| --- | --- | --- | --- |
| F2 | C02 | +0.002715 [+0.001262, +0.004318] | +0.002369 [+0.000929, +0.004016] |
| F2 | C03 | +0.001941 [+0.000552, +0.003414] | +0.001595 [+0.000163, +0.003112] |
| F3 | C02 | +0.000698 [−0.003233, +0.003599] | −0.000141 [−0.003875, +0.002695] |
| F3 | C03 | +0.000924 [−0.002442, +0.004027] | +0.000085 [−0.003244, +0.003221] |

En viento intenso, ambas mezclas reducen RMSE U/V frente a SK02 + Z06 en F2. En F3 reducen U y empeoran V. El incremento de Skill frente a la combinación de 08B queda inconcluyente en F3.

Los máximos internos de ambas redes aparecen en épocas 13–15, antes de la ventana preespecificada de 25–30. Los máximos observados superan al checkpoint seleccionado por 0.010–0.016 de Skill interno, mientras la pérdida de ajuste sigue cayendo. Se propone aislar el efecto de la ventana de selección en CPU, conservando el horizonte OneCycle de 30 y congelando el criterio antes de reajustar. Estos folds ya se usaron para formular la hipótesis y cualquier reevaluación tiene carácter exploratorio.

La desviación de los coeficientes físicos respecto de la inicialización se correlaciona entre F2 y F3 en 0.85–0.93 según variable y variante. La desviación RMS es mayor en U (0.19–0.21) que en T (0.05–0.07). Los prefijos se solapan y solo hay una semilla. La correlación indica concordancia descriptiva de los ajustes y deja abierta su estabilidad fuera de esos prefijos.

Se conserva UV8-UTC como respaldo. Se propone discutir primero un control acotado de selección de época. F1, semillas, ablaciones reajustadas y promoción de la mezcla quedan sujetos a revisión.

## Producción 08B

Preparadas las rutas de exportación de UV8-UTC-Z06 y UV8-UTC-SK02-Z06. Se verificó SHA-256 de ambos CSV base. El runner ajusta Ridge solo a 00 UTC del train oficial, sustituye las 00 UTC y exige igualdad textual fuera de esa hora, IDs en orden, 646.800 filas, 264 horas, 2.450 celdas, unidades, finitud, rangos y huella del CSV recargado. Usa carpeta nueva y pesos de ensemble congelados. [Runner Z06](../../../experiments/phase08b_z06.py)

Tras autorización y cotejo autenticado, usar `--base .local-runs/phase08b-production-v2/output/submission_phase08b_UV8_UTC.csv`, `--out` nuevo y `--authorization` con la referencia del acuerdo. Para el segundo candidato añadir `--sk02 .local-runs/phase08b-production-sk02/submission_phase08b_UV8_UTC_SK02.csv` y otro directorio. La exportación y la validación de los nuevos CSV siguen pendientes. Mantener UV8-UTC como respaldo. [Puerta de producción](../08b/13_regional_cross_attention.md#z06-y-combinación-predefinida)

## Puerta de continuidad

Completar C02/C03 en F2 y F3, reportar Δ pareado e IC95 % sobre E04/U-Net, R10/R11 donde existan, B, UV8-UTC, Z06 y SK02 + Z06. Seleccionar por resultados individuales. Probar una mezcla fija de 25 % si hay complementariedad. Si hay mejora estable, confirmar en F1 y tres semillas y aislar operador lineal, encoder regional, FiLM, atención, embedding y especialización. Si no hay mejora, revisar curvas, escalas, baseline y presupuesto antes de ampliar la matriz. Mantener C04, otros postprocesamientos y nuevas decisiones competitivas sujetos a evidencia y revisión. Junio final queda reservado.
