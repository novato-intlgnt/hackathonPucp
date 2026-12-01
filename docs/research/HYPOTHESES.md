# Hipótesis pendientes

| ID | Hipótesis | Control | Evidencia requerida |
|---|---|---|---|
| H1 | Anomalías GFS mejoran baseline | Climatología | RMSE/score temporal |
| H2 | Topografía/física mejora residual | Misma CNN sin feature/corrección | Ablación por grupos |
| H3 | Contexto recurrente mejora predicción | CNN concatenada | Folds y costo comparable |
| H4 | Gradiente adaptativo supera fijo | Fijo y Ridge/paramétrico | RMSE T y score global |
| H5 | PySR aporta mejora | Gradiente paramétrico y red pequeña | Generalización y costo de búsqueda |
| H6 | Coherencia RH-T mejora predicción | Cabezal directo | RMSE, consistencia, convenciones WRF |
| H7 | Destilación reduce costo sin pérdida relevante | Teacher y estudiante sin expresión | Tolerancia predefinida, latencia total, score |

Consultar VALIDATION.md para IDs E00–E16. H1 cuenta con evidencia predictiva preliminar de A03. Las demás hipótesis mantienen sus controles pendientes.

## Controles de fase 06

H1 se extiende a una CNN con pesos por variable ajustados en train. H2 se contrasta con E07 sobre E04. H3 exige comparar E10 con CNN que recibe los mismos lags y la misma máscara. Las variantes espaciales prueban si un campo receptivo mayor o una representación multiescala mejoran U/V con capacidad comparable. E05 cambia exclusivamente la pérdida, y el criterio de checkpoint se evalúa sobre la misma trayectoria. Las hipótesis térmicas y de saturación se revisan mediante residuos fuera del ajuste. El negativo E08 conserva su validez para la formulación probada. [Protocolo y resultados](../phases/06_neural_models.md)

La calibración neuronal de H1 mejoró F1, perdió Skill en F2 y quedó casi empatada en F3 con más error de U y V. E07 mostró mejora de U fuerte en F1 y pérdida de Skill en F2, evidencia mixta para H2. H3 queda abierta: ConvLSTM perdió Skill frente a la CNN temporal en QUICK y redujo el error de velocidad fuerte en esa exploración. Para H4–H7, la señal térmica varió entre folds y la saturación persistió después del clipping. El control paramétrico de humedad queda por evaluar y sigue sin demostrarse una ventaja de regresión simbólica o destilación. [Diagnósticos de fase 06](../phases/06_neural_models.md#viento-humedad-y-soporte-neurosimbólico)

## Evidencia de 06B

E16 muestra complementariedad entre E04 y E04 calibrado. La mezcla fija mejora los tres folds y supera la mezcla con pesos ajustados en periodos previos. Para H6, la RH predicha detecta una parte importante de la saturación WRF, con precisión limitada. Los desplazamientos constantes y por intervalos empeoran el sesgo saturado frente a clipping. Prioridad para revisión: probar calibración probabilística con características de inferencia y contrastar un cabezal de vapor solo tras verificar las convenciones de saturación. H4, H5 y H7 quedan sin respaldo nuevo para ampliar E08, buscar expresiones o destilar. [Resultados y limitaciones](../phases/06b_neural_extension.md#preparación-para-fase-07--humedad)

## Evidencia A02 y A03

| Hipótesis | Lectura preliminar | Prueba pendiente |
|---|---|---|
| H1 · Anomalías GFS | Persistencia y residuos estructurados justificaron los controles. A03 verificó mayor Skill Score con peso 1 en F1–F3 frente a climatología e interpolación directa. | Evaluar la CNN aprendiendo residuos respecto al baseline de anomalías. [A03](../phases/03_data_pipeline.md#ejecución-y-resultados) |
| H2 · Física y topografía en residuo | Residuo T cambia con elevación; asociaciones lineales viento–pendiente agregadas débiles. | E07/E08 por grupos de variables y elevación |
| H3 · Contexto | Persistencia de 1 h existe; el relleno importa cuando faltan lags. La superioridad de recurrencia sigue abierta. | E06 antes de E10 |
| H4 · Gradiente adaptativo | Se debilita la hipótesis de pendiente única universal: medianas térmicas y residuales varían por hora y elevación. En cota baja cambia al controlar geografía. | E08/E12 con controles fijos y estabilidad temporal |
| H5 · Regresión simbólica | No se ha medido una ventaja. Solo considerar cuando quede señal sistemática frente a un control paramétrico. | E13/E14 condicionados a resultados previos |
| H6 · RH–T | Covariación y saturación frecuentes motivan diagnóstico; la asociación con vapor derivado es en parte algebraica. | Verificar convención WRF y luego E11 |
| H7 · Destilación | Sin evidencia A02 pertinente. | E15 condicionado a un teacher validado |
| Bloque WRF de marzo | Confirmada repetición exacta de 24 horas. Contradicha la igualdad de GFS emparejado. No se conoce qué fecha WRF es correcta. | Cotejo de origen y comparación D0–D3 |
| Extremos RH | Se contradice la presencia de RH fuera del rango en targets de desarrollo. La interpretación de los ceros puntuales sigue abierta. | Convenciones WRF y E02 sobre predicciones |

[Resultados A02](../phases/02_eda_cleaning.md#ejecución-a02). Las asociaciones descriptivas no miden eficiencia ni mejora predictiva.

## Evidencia exploratoria de fase 04

H1 conserva el apoyo de los controles de A03. E01 obtuvo mayor Skill para la CNN en los tres folds de desarrollo y dejó abierta la evaluación futura de aprender residuos respecto al candidato estadístico. El experimento de ventana E06 no mejoró el control en F1 QUICK. H3 sobre contexto recurrente sigue pendiente. Las comparaciones de pérdida y máscaras se limitan a dos épocas y semilla 0. [Resultados de fase 04](../phases/04_starter_baseline.md#resultados)

## Evidencia de fase 05

H1 se refuerza en el baseline. Los coeficientes de anomalía por variable mejoran el Skill en F1–F3 y el RMSE de T y V, con deterioro en U. E04 evalúa por separado el beneficio de cambiar el baseline de la CNN. H2 y H4 se debilitan para la corrección térmica ensayada sobre anomalías. El coeficiente fijo empeora los tres folds y el calibrado cambia el Skill en menos de 0,00001. La utilidad de otros descriptores topográficos y su interacción con el viento sigue abierta. [Fase 05](../phases/05_physics_residual.md#resultados-estadísticos-e03-y-e08)

### Comparación neuronal E04

E04 frente a E00 común obtuvo ΔSkill +0.007944, +0.016239, +0.019373 en F1–F3. La mejora es consistente en los folds de desarrollo. El equipo puede revisar E04 como candidato. [Resultados](../phases/05_physics_residual.md).
