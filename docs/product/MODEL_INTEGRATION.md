# Integración M02/M03

[Registro versionado, matriz de validación y reversión](MODEL_EVOLUTION.md)

| Receta | Fuera de 00 UTC | Skill público comunicado |
|---|---|---:|
| M02 (C) | 0,75 SK02 + 0,25 C03 | 0.49212 |
| M03 (B) | 0,75 SK02 + 0,125 C02 + 0,125 C03 | 0.49238 |
| SK02 + Z06 (A/M00) | SK02 | 0.48539 |

Candidato para el replay y la entrega provisional: M03. En el perfil archivado batch 1, la mediana total fuera de 00 UTC se redujo 13,7–17,8 % frente a M03 en los escenarios medidos. M02 se conserva como respaldo de menor costo. Skill es la métrica competitiva respecto a WRF; el error frente a estaciones y la utilidad del plan se medirán aparte. [Perfil](../phases/08c/05_regional_local_reconstruction.md) · [Producción](../phases/08c/07_competitive_production.md)

## Dependencias locales y ruta física

- `.local-runs/phase08c-production/`: C02/C03 con `model.pt`, `model_config.json`, `processing.npz` e informes; `Z06.npz` y su informe; snapshots físicos de SK02/C02/C03; tres CSV, política y manifiesto. Son componentes de la receta, no un checkpoint único por candidato.
- SK02 depende de miembros y datos de referencia: `phase08b-production/bundles/` (dilated, unet, statistical), `phase08/full/` (E04 y calibrated), `phase08b-production-v2/bundles/` (W01/W02) y `phase08b-production-sk02/sk02.npz` con política e informe. El runner usa `stat_context(train,test,...)` para el kernel y realiza exportación después de calcular los campos. P01 debe inventariar y fijar las huellas transitivas y las referencias exactas de ajuste que la recarga requiere. P00 cotejó los siete conjuntos de huellas y el archivo kernel. La ruta estadística concatena las 2.935 horas de ajuste con la consulta y exige orden cronológico. El empaquetado autónomo y sus permisos quedan pendientes.
- C02/C03: recargar por `experiments/phase08c.py::load_bundle`; usar el dataset congelado y sus escalas de entrada, relieve y residual, sin recalcularlas con consultas. Reconstruir el horizonte central como baseline físico + media residual + desviación residual × residual normalizado. Usar T00 [t−2,t−1,t], usar la política congelada anterior con edad máxima de una hora. Registrar exactitud y edad de cada lag; los lags sin fuente se rellenan con cero en el tensor nativo normalizado. El producto valida los huecos antes de invocar al adaptador. Revisar los contratos temporales de cada miembro SK02 por separado.
- Z06 reemplaza el campo completo a la hora **válida** 00 UTC luego de mezclar. Recarga coeficientes Ridge y reproduce sus 20 predictores espaciales con `corners`. Después se aplica clipping de RH. Live con Z06 depende de probar procedencia y transferencia del régimen 00 UTC; suspender ese tramo si falla la puerta. Una variante sin Z06 tendría identidad propia y requeriría revisión para el reto.
- El runner RAL de producción agrega dos frames históricos, selecciona múltiplos de tres horas y comprueba shape fija. Adaptar la inferencia por bloques en P01, conservando runner y ventanas. Para replay privado, reconstruir desde arrays físicos y coeficientes y usar el CSV solo como referencia de regresión. El camino del notebook de reproducción desde cero incluye entrenamiento y queda fuera de P00.

Manifiesto de producto por versión: receta, pesos, orden de operaciones, política de hora y huecos, hash de código/config/pesos/estática/escalas/referencias, versión de esquema, entorno y procedencia/autorización. Fallar si cambia una huella. P01 debe verificar carga confiable, portabilidad y equivalencia fuera de las horas competitivas antes de anunciar salida horaria. [Runner congelado](../../experiments/phase08c_production.py) · [SK02](../../experiments/phase08b_sk02.py) · [Replay previo](../phases/08c/09_final_competitive_sprint.md)


El replay competitivo verifica el CSV completo. El núcleo P01 recarga los mismos bundles, reconstruye arrays físicos y entrega metadatos de manifiesto e insumo al mapa y a la caché. El control P01 coteja ambos CSV por separado. [Informe P01](phases/P01_weather_engine.md)
