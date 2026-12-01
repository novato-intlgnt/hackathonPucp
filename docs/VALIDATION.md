# Protocolo experimental

## 11. Evaluación común y criterios de selección

Propuesta de ventanas expansivas (ajustar si la auditoría revela problemas):

| Fold | Train | Validación |
|---|---|---|
| F1 | 18 feb–31 mar | abril |
| F2 | 18 feb–30 abr | mayo |
| F3 | 18 feb–31 may | 1–15 junio |
| Final | 18 feb–15 junio | 16–30 junio |

No split aleatorio por píxeles u horas. Shuffle de batches de train es válido. Usar validaciones de desarrollo para seleccionar epochs, hiperparámetros, features, expresiones y pesos de ensemble. Congelar selección antes de evaluar holdout. Evitar seleccionar un checkpoint mirando el holdout. Tras seleccionar configuración, reentrenar con todo train oficial y número de épocas/protocolo fijado en desarrollo, recalculando estadísticas solo sobre train oficial. Generar test sin Y. Si se emplea un ensemble, congelar pesos previamente.

Métricas: Skill Score oficial en las ocho horas UTC, RMSE por variable, score relativo a climatología local, MAE y sesgo por variable, error por elevación/hora/periodo, frecuencia de violaciones físicas, estabilidad entre folds y semillas. Reportar también all-hours como diagnóstico separado. Para eficiencia: parámetros, tamaño completo del artefacto, RAM/VRAM, tiempo de entrenamiento, búsqueda simbólica, latencia de preprocesamiento+modelo+postproceso (CPU/GPU, warmup, sincronización GPU, batch fijo, mediana y percentiles). Ejecutar pocas semillas inicialmente y al menos tres para finalistas si el presupuesto lo permite. Estimar incertidumbre con bootstrap por bloques de días/horas, no por píxeles independientes; reconocer tamaño temporal limitado.

Criterios: priorizar score y estabilidad temporal. Mantener el componente si mejora de forma consistente o conserva precisión dentro de una tolerancia previamente definida y reduce costo de manera útil; documentar tradeoffs. No confundir mejora de interpretabilidad con mejora de score. No aceptar mejoras exclusivas de train o leaderboard público. Si no supera control simple, conservar control. Mantener siempre un candidato reproducible listo para entrega.

### 11.1. Matriz mínima de experimentos y dependencias

| ID | Experimento | Control | Prioridad |
|---|---|---|---|
| E00 | Starter original, reproducción | Documentación | P0 |
| E01 | Métricas oficiales + all-hours | Mismas predicciones E00 | P0 |
| E02 | Clipping RH si rango objetivo lo permite | E00 sin clipping | P1 |
| E03 | Baselines climatología/interpolación/anomalías/Ridge | Comparación mutua | P0 |
| E04 | CNN con mejor baseline estadístico | CNN original | P1 |
| E05 | Loss alternativas | Misma CNN y baseline | P1 |
| E06 | Ventanas/máscaras según EDA | Ventana original | P1 |
| E07 | Features topográficas por grupos | DEM original | P1 |
| E08 | Baseline térmico fijo/calibrado + residual | Baseline estadístico | P1 |
| E09 | U-Net residual ligera | Mejor CNN comparable | P2 |
| E10 | ConvLSTM residual | Mejor CNN comparable | P2 |
| E11 | RH-T termodinámico | Heads directos | P2 |
| E12 | Gradiente paramétrico adaptativo | Gradiente fijo | P2 |
| E13 | Gradiente simbólico | E12 | P3 |
| E14 | Regresión simbólica de residuos | Mejor físico + control simple | P3 |
| E15 | Destilación y red reducida | Teacher y estudiante sin S | P3 |
| E16 | Ensemble | Mejor individual | P2 |

P0 imprescindible; P1 núcleo; P2 según tiempo/evidencia; P3 investigación. No ejecutar todo automáticamente. Si no hay mejora en B3, no avanzar con C1 por obligación; elegir otro problema respaldado por EDA. Si el starter optimizado ya es superior, conservarlo.

### 11.2. Extensión 06B

E16 y los calibradores residuales RH ajustan en F1 para evaluar F2 y en F1–F2 para evaluar F3. La mezcla fija 50/50 se evalúa desde F1. Los checkpoints históricos se eligieron en el fold de validación y los intervalos se interpretan condicionados a esa selección. Comparar con E04 peso 1 en las mismas horas y celdas y reportar costo completo. Las arquitecturas espaciales conservan la ventana original y 25 épocas. ConvLSTM requiere una CNN de control con la misma política temporal. El estrato de saturación WRF es retrospectivo. Los calibradores solo reciben características de inferencia. [Protocolo 06B](phases/06b_neural_extension.md)
