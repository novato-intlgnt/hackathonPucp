# Contexto científico y técnico

## 1. Reto y objetivo

Organizan DSC PUCP y Grupo de Inteligencia Artificial PUCP (IA-PUCP). En la Cordillera Blanca, el relieve genera grandes diferencias meteorológicas a escala local. GFS (Global Forecast System, NOAA) produce pronósticos globales de aproximadamente 27 km; WRF (Weather Research and Forecasting) produce simulaciones regionales de 3 km con un costo computacional mucho mayor.

El reto es aprender una transformación supervisada de **downscaling espacial multivariable, para la misma hora de validez**:

```text
GFS(t y contexto disponible), DEM, coordenadas, tiempo
                       ↓
               Predictor de IA
                       ↓
WRF estimado(t): 70 × 35 × 4
```

No es una tarea de predicción autónoma de la atmósfera futura ni un simple resize de imágenes. El objetivo es aproximar WRF, no observaciones meteorológicas reales. La salida no incluye precipitación, presión atmosférica, viento vertical ni variables agrícolas. La competencia consta de un componente Kaggle y un componente de producto que utiliza pronósticos reales; por ahora centrar el trabajo en el primero, sin perder la compatibilidad futura con el segundo.

### Objetivos de ingeniería e investigación

1. Maximizar el Skill Score oficial en periodos no vistos.
2. Medir errores por variable, región, altitud y hora; reducir inconsistencias físicas cuando sea compatible con los targets.
3. Conseguir un pipeline reproducible, con costo de entrenamiento e inferencia medido.
4. Evaluar si el conocimiento físico-estadístico facilita el aprendizaje residual.
5. Explorar soporte neurosimbólico selectivo únicamente cuando los resultados indiquen una oportunidad concreta (gradientes térmicos, coherencia termodinámica, regresión de residuos, destilación).


## 3. Entregables y alcance actual

Según README del repositorio consultado (bases oficiales prevalecen):

- Repositorio público del equipo, URL como entregable B, README final con producto, usuario, instalación/ejecución, integrantes y enlace a video pitch.
- `train/submission_notebook.ipynb`: ejecución completa reproducible en Kaggle o Colab usando solo data oficial; entrenamiento y generación del CSV final; semillas, rutas relativas y salidas guardadas.
- Pesos finales en `models/` sin estado del optimizador para entrega; si superan 100 MB, enlace público a Drive/Hugging Face según README. Empaquetar o reconstruir legalmente las estadísticas necesarias para inferencia; no publicar derivados restringidos sin confirmación.
- Código de producto en `app/`, usando los mismos pesos/modelo de Kaggle, con pronósticos GFS reales. `app/gfs_forecast.py` es solo para producto, no entrenamiento ni submission.
- `requirements.txt` con versiones efectivamente utilizadas, sin claves API en código; variables de entorno.
- `REPORTE_PRODUCTO.md`: arquitectura, usuario/problema, propuesta de valor, diferenciación, uso de las salidas, limitaciones y siguientes pasos. Usuario y producto pendientes; no inventarlos ahora.
- Video pitch y demás requisitos exactos a confirmar en bases/guía oficial; no asumir duración, rúbrica o entregables adicionales no revisados.

Fechas del README, hora Lima: inscripción 7 dic 2026 23:59; cierre Kaggle/entregables 8 dic 2026 23:59; finalistas 10 dic; final presencial 12 dic 14:00–17:00 en FACI PUCP. Confirmar vigencia con organización. Priorizar entrega reproducible frente a investigación avanzada.


## 4. Estado inicial: starter y hallazgos a verificar

Se revisó el notebook adjunto y el README; los NPZ originales no estaban disponibles en el entorno de revisión. El starter describe un score aproximado de 0.4, no un resultado medido aquí. La copia revisada no conserva logs de entrenamiento. El CSV adjunto contiene 646800 filas, 264 timestamps, sin IDs duplicados, sin nulos ni infinitos; RH tiene 881 valores negativos y 6149 mayores a 100 (7030, ~1.087%, min −22.383, max 110.806). Esto demuestra una cuestión en las predicciones, **no** que los datos de entrenamiento estén corruptos ni que el CSV corresponda de forma demostrada a un checkpoint concreto.

Starter `Net(w=64)`:

- Ventana `(B,3,17,13,4)` con t−2,t−1,t; concatenación de 12 canales y seno/coseno de hora UTC (14 canales).
- Encoder GFS: Conv2d 14→64→64, GELU; conserva dominio completo.
- `grid_sample(..., align_corners=True)` para interpolar features a WRF; concatena DEM estandarizado y mapa espacial entrenable de 8 canales.
- Decoder 73→64→64→4; devuelve NHWC `(B,70,35,4)`.
- Predice anomalías normalizadas respecto de climatología WRF por píxel/hora: `Y_hat = CLIM[h] + ASD * Net(x,h)`. Ya es aprendizaje residual estadístico.
- AdamW, OneCycleLR, 25 épocas (2 QUICK), batch 32, semilla 0, selección de checkpoint por métrica local, corte `2024061600`. Aproximadamente 144 mil parámetros; calcular cifra exacta en ejecución.
- `sample_submission.csv` se usa para indexar predicciones, guarda pesos con `state_dict()`.

### 4.1. Cinco observaciones, NO cambios obligatorios

| Observación | Qué verificar | Acción candidata / criterio |
|---|---|---|
| 5.1 Métrica local | `clim_rmse_val` se calcula con targets de validación; es métrica relativa local, no denominadores fijos Kaggle. No implica fuga al entrenamiento por sí misma. | Registrar ambas métricas con nombres distintos; usar score oficial para comparabilidad y selección si se confirma contrato. |
| 5.2 Horas evaluadas | `val` incluye todas las horas; Kaggle usa cada 3 h. | Calcular score de horas oficiales y all-hours como diagnóstico; entrenar con todas inicialmente. Comparar selección de checkpoint. |
| 5.3 Loss | MSE de anomalías normalizadas pondera implícitamente por `1/ASD²`. | Mantener control original; comparar MSE ponderada y RMSE normalizado por constantes oficiales, Huber solo si hay razón. No asumir superioridad. |
| 5.4 Ventanas | `windows` busca timestamps exactos; si no hay lag, usa X[t], no necesariamente vecino más cercano. | Medir huecos y frecuencia; comparar fallback original, reemplazo causal cercano, máscaras de disponibilidad/edad. Revisar función de ventanas del app antes de unificar. |
| 5.5 Pesos | GRID, DEM, mu_x, sd_x, CLIM y ASD viven fuera de `state_dict` en el starter. | Verificar dependencia de inferencia; definir bundle versionado o reconstrucción determinista, prueba de carga en proceso limpio. No confundir pesos con estado del optimizador ni distribuir climatología/DEM restringidos sin permiso. |

Otras cuestiones a investigar: seguridad numérica ante std=0, orden y regularidad de coordenadas, padding y límites de interpolación, exactitud de la pérdida según layout, trazabilidad de checkpoints, rutas ambiguas del helper `find`, distribución train/test y costo del mapa estático aprendido. El ejemplo de producto usa una corrección térmica de 6.5 K/km con DEM suavizado (según revisión previa; verificar código actual), no es un benchmark competitivo.


## 5. Arquitectura y estrategia de experimentación

Nombre de trabajo: **Adaptive Physics-Guided Spatiotemporal Residual Learning**. No es una arquitectura publicada ni una promesa de superioridad. El tronco es el aprendizaje residual espacio-temporal; la física y estadística mejoran el baseline/representación; la IA neurosimbólica es soporte selectivo.

```mermaid
flowchart TD
    D[Datos oficiales] --> Q[Auditoría EDA y calidad]
    Q --> P[Pipeline común y folds temporales]
    P --> A[Linea A: modelos neuronales]
    P --> B[Linea B: estadística y física]
    A --> H[Modelo residual físico-neuronal]
    B --> H
    H --> C[Linea C: soporte simbólico opcional]
    H --> E[Evaluación común]
    C --> E
    E --> F[Selección y entrenamiento final]
    F --> I[Inference bundle y submission]
    I --> J[Producto futuro sin definir]
```

Formulación general en unidades físicas:

`Y_hat(t) = B_phi(X,D,h) + S_psi(X,D,h) + R_theta(X[t-L+1:t],D,h,B_phi,S_psi)`.

- `B_phi`: climatología, anomalías calibradas, interpolación, modelo físico o combinación validada.
- `R_theta`: corrección neuronal CNN/U-Net/ConvLSTM. Puede trabajar en espacio normalizado y reconstruirse luego.
- `S_psi`: expresión simbólica opcional, cero por defecto; puede modificar B en lugar de sumarse. Evitar doble contabilización de efectos topográficos ya presentes en climatología o baseline.
- Restricciones de salida solo si son válidas para la definición de WRF y aportan utilidad; no imponer conservación GFS=WRF, divergencia horizontal nula, gradiente siempre negativo ni PDE completas sin variables necesarias.

La arquitectura inicial será la CNN del starter, no una reimplementación grande. Conservar encoder en dominio GFS completo y fusionar información de alta resolución después de la interpolación. Las líneas A y B pueden desarrollarse en paralelo sobre contratos comunes. C se activa cuando A/B aportan un control validado o cuando EDA identifica un problema interpretable.


## 8. Línea A — Aprendizaje neuronal (troncal)

1. **A0: reproducir starter intacto.** Ejecutar con datos oficiales y guardar logs, checkpoint, configuración y predicciones locales. QUICK solo para smoke test, no para conclusiones. Calcular métricas originales y oficiales sobre las mismas predicciones. Verificar reproducibilidad y tiempos antes de optimizar.
2. **A1: CNN residual optimizada.** Usar misma red inicialmente, comparar baseline climatológico, interpolado y estadístico/físico. Explorar loss, ventana y capacidad de forma controlada. Mantener encoder GFS completo, probar decoder con features topográficas. Cambiar un factor por experimento o documentar claramente interacciones. Considerar convoluciones dilatadas si EDA revela necesidad de mayor contexto.
3. **A2: U-Net residual ligera.** Evaluar procesamiento multiescala con pocas reducciones espaciales y skip connections. Gestionar padding/crop para 70×35; conservar coordenadas y dominio GFS. Comparar con CNN usando mismo baseline, inputs y presupuesto razonable.
4. **A3: ConvLSTM residual.** Comparar estado recurrente espacial con concatenación temporal; empezar en grilla gruesa para limitar cómputo. Respetar lags y máscaras. No asumir reproducción exacta del paper PUCP ni extrapolar su rendimiento al dataset reprocesado.
5. **A4: modelos no neuronales opcionales.** Ridge primero; LightGBM/CatBoost residual si tiempo y memoria permiten. Usar muestreo temporal/espacial representativo sin mezclar folds. Sirven de control y potencial complemento del ensemble.
6. **A5: ensemble opcional.** Solo si los errores de modelos validados son complementarios. Ajustar pesos no negativos que sumen 1, por variable si aporta, con predicciones fuera de muestra de desarrollo. Medir costo de todos sus componentes; si gana, el mismo ensemble deberá poder ejecutarse en el producto.

Loss candidata en unidades físicas, para layout NCHW:

```python
ref = pred.new_tensor([25.360, 2.0652, 2.6776, 2.0876])
mse = (pred - target).square().mean(dim=(0, 2, 3))
loss = (torch.sqrt(mse + 1e-8) / ref).mean()
```

Para NHWC, reducir dimensiones `(0,1,2)`. Reconstruir unidades físicas antes de aplicar constantes. La loss por minibatch aproxima, pero no equivale exactamente al RMSE global. Comparar con MSE original normalizada y MSE ponderada; no cambiar loss sin control. Cualquier término de gradientes espaciales o regularización física necesita ablación.


## 9. Línea B — Física y estadística (troncal complementaria)

| Etapa | Hipótesis | Acción y control |
|---|---|---|
| B0 | Climatología captura estructura fija | Medir climatología sola por fold |
| B1 | GFS aporta anomalías útiles | Comparar interpolación, climatología y anomalías calibradas, sin y con red |
| B2 | Relieve mejora representación | Añadir elevación relativa, luego derivadas y escalas por grupos; comparar contra DEM original |
| B3 | Gradiente térmico efectivo explica residuos | Comparar gradientes fijos/calibrados, con y sin red, contra baseline estadístico |
| B4 | Viento responde a topografía | Probar U/V conjuntos, velocidad, proyección sobre pendiente, mayor contexto espacial; evaluar RMSE U y V |
| B5 | RH y T se benefician de representación conjunta | Probar head compartido o representación de vapor y temperatura; comparar con predicción directa |
| B6 | Restricciones físicas verificables mejoran salida | Clipping condicionado de RH, penalizaciones suaves solo con justificación y evaluación |

Para B3 estimar la relación de los residuos de interpolación con ΔD, controlando condiciones meteorológicas, hora y localización. Evitar estimar gamma por división directa por ΔD cerca de cero. Ajustar modelos en train y evaluar en periodos posteriores. No fijar gradiente siempre positivo: pueden existir inversiones. Comparar reemplazar el baseline térmico frente a usarlo como feature del modelo climatológico. No sumar climatología y corrección de elevación sin verificar doble contabilización.

Para B5, `RH = 100*e/es(T)`, donde e es presión parcial de vapor y es presión de saturación. Una aproximación de Magnus sobre agua líquida es `es(T_C)=6.112*exp(17.62*T_C/(243.12+T_C))` en hPa; verificar convención sobre hielo/agua y unidades del WRF antes de usarla. Puede derivarse e de T/RH, pero no razón de mezcla exacta sin presión atmosférica. No asumir e constante con altura. Evaluar predicción de T y e positiva (p.ej. log-e con tratamiento de ceros), reconstrucción diferenciable de RH, contra heads directos. Esta transformación por sí sola no garantiza coherencia con observaciones independientes ni mejor score. Considerar riesgos de propagación del error térmico a RH.


## 10. Línea C — Soporte neurosimbólico (no troncal, opcional)

Separar conocimiento físico explícito (physics-guided ML) de regresión simbólica aprendida y razonamiento lógico; no etiquetar cualquier uso del DEM o clipping como neurosimbólico. Esta línea busca ventajas demostrables en módulos concretos, no sustituir el predictor principal.

### C1. Gradiente adaptativo — primera prioridad simbólica

- Prerrequisito: B3 evaluado y evidencia de variación sistemática de la relación térmica.
- Comparar gamma constante, regresión paramétrica (por ejemplo, `a+b*sin(h)+c*cos(h)+d*W` con h angular y unidades explícitas), regresión simbólica (PySR) y pequeño estimador neuronal si hay presupuesto.
- Ajustar sobre discrepancias térmicas con `B_T=I(T_GFS)-gamma(features)*ΔD` o formulación equivalente; no usar Y como input en inferencia. Los coeficientes y estructuras son hipótesis aprendidas, no leyes físicas establecidas.
- PySR: restringir operadores/complexity y tiempo de búsqueda, controlar singularidades, escalas, extrapolación y valores no finitos. Usar muestras representativas por tiempo/altitud/regímenes y semilla. Evaluar expresiones candidatas en folds, no en holdout final.
- Comparar primero sin red, luego con la misma CNN residual. Si PySR no supera la regresión paramétrica en precisión, estabilidad, costo o interpretabilidad relevante, descartarlo.

### C2. Coherencia termodinámica — soporte físico explícito

Implementar únicamente tras B5 y confirmar convenciones WRF. Una capa algebraica T/e→RH puede integrar relaciones conocidas de forma diferenciable; comparar contra salidas directas y clipping condicionado. Medir RH y T por separado, límites, propagación de errores y score global. No es obligatorio usar un motor lógico ni buscar nuevas ecuaciones para esta etapa.

### C3. Regresión simbólica de residuos

Si `E=Y-B_phys` muestra estructura compacta, ajustar `S(features)` en train y entrenar la red sobre `Y-B_phys-S`. Comparar con Ridge/polinomios y la misma red sin S. Usar predicciones cruzadas para módulos flexibles cuando sea necesario. Evitar añadir dos correcciones que expliquen el mismo efecto. Si las expresiones son complejas o inestables, preferir el predictor neuronal.

### C4. Destilación simbólica — prioridad posterior

Solo después de tener un teacher competitivo y reproducible. Congelar teacher, generar correcciones/predicciones sobre datos de desarrollo, preferentemente out-of-fold para estudiar generalización. Seleccionar un componente interpretable y aproximarlo con una expresión pequeña; entrenar estudiante residual sobre `Y-B-S`. Comparar teacher original, estudiante reducido sin simbólico y estudiante reducido con simbólico. Medir score, RMSE, parámetros, tamaño total incluyendo mapas y expresiones, latencia end-to-end, memoria y tiempo de búsqueda simbólica. Una reducción de parámetros no prueba una aceleración real. La expresión que imita una red no es automáticamente una ley física. No ejecutar esta etapa si pone en riesgo la entrega.

### C5. Expertos adaptativos — investigación opcional

Combinación `B=sum(w_k*B_k)`, pesos no negativos normalizados, condicionados por GFS, DEM y tiempo. Comparar contra una mezcla fija/simple; no atribuir regímenes físicos a los expertos sin evidencia. Evitar complejidad si el gradiente paramétrico ya funciona. El razonamiento simbólico sobre alertas pertenece al futuro producto, no al alcance actual.


## 12. Repositorio y organización sugerida

Adaptar al árbol real; no crear carpetas vacías ni imponer una reestructuración completa. Mantener paths requeridos por README y compatibilidad con Kaggle/Colab.

```text
AGENTS.md
README.md
REPORTE_PRODUCTO.md
requirements.txt
.gitignore
data/                     # locales, no versionar los datos
train/
  starter_notebook.ipynb  # referencia intacta
  01_data_audit.ipynb
  02_eda.ipynb
  03_baselines.ipynb
  submission_notebook.ipynb
src/
  data.py                 # carga, validación y contrato
  quality.py              # limpieza trazable
  spatial.py              # grilla e interpolación
  temporal.py             # ventanas/máscaras
  terrain.py              # features estáticas
  preprocessing.py        # fit/transform y serialización
  baselines.py
  physics.py
  models/                 # starter, CNN, U-Net, ConvLSTM según avance
  symbolic/               # solo al justificarlo
  training.py
  metrics.py
  inference.py
  submission.py
experiments/
  configs/
  results/                # métricas agregadas y logs permitidos
models/                   # pesos finales y artefactos autorizados
app/                      # existente, producto futuro
tests/
```

Tecnologías iniciales: NumPy, pandas, SciPy, Matplotlib, PyTorch, scikit-learn y pytest. PySR/LightGBM/CatBoost solo cuando se activen sus experimentos; evitar introducir dependencias de gran costo sin necesidad. Registrar versiones reales. Usar scripts/módulos compartidos y notebooks para exploración y reproducción; garantizar que el notebook de entrega pueda resolver sus dependencias sin descargar datos externos no autorizados.

Registro por corrida: ID, commit/hash, config, seed, fold, hashes de datos, políticas de limpieza, layout, features, baseline, modelo, loss, epochs/checkpoint, score oficial/local, RMSE RH/T/U/V, tiempos, memoria, observaciones y decisión. Guardar resultados negativos. No almacenar secretos ni raw data en logs. Preferir una tabla CSV/JSON simple al principio.

Trabajo paralelo sugerido sin asumir número de integrantes: responsable de datos y métricas; responsable de red y entrenamiento; responsable de física/estadística y soporte simbólico. Todos comparten contratos y folds; las ramas de investigación no bloquean la versión competitiva. Producto se pospone a definición explícita, pero se conserva interfaz de inferencia.
