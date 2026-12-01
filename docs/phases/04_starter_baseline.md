# Fase 04 — Reproducción del starter

Estado: TECHNICAL_COMPLETE

## Dependencias
03

## Objetivo y alcance
Ejecutar starter intacto, registrar E00/E01; revisar cinco observaciones como hipótesis, no cambios automáticos.

## Criterio de aceptación
Score local/oficial, RMSE, config, semillas, logs, checkpoint y límites registrados.

## Guías
Consultar [contexto](../PROJECT_CONTEXT.md), [contrato](../DATA_CONTRACT.md) y [validación](../VALIDATION.md) según corresponda.


## Protocolo de fase 04

El notebook selecciona el checkpoint por Skill Score relativo a la climatología del corte original desde 2024061600 UTC y usa todas sus horas. Ese corte es el holdout reservado. E00 reproduce su arquitectura, normalización, residuos sin centrado, ventanas, semilla 0, AdamW, OneCycleLR, batch 32 y 25 épocas dentro de F1–F3. La evaluación es una adaptación temporal del procedimiento. El score histórico queda sin reproducir.

E01 aplica la fórmula con denominadores fijos y la referencia de climatología ajustada por fold a las mismas predicciones, tanto en horas oficiales como en todas. Los RMSE, MAE y sesgos se calculan globalmente. El diagnóstico separa por hora UTC, cotas de DEM y colas por canal bajo p05 y sobre p95 de ajuste. Los umbrales incluyen valores iguales, relevante para RH saturada. E02 aplica clipping sobre las mismas predicciones. Los resultados usan idénticas horas de validación por fold.

La adaptación modular utiliza la misma CNN con los objetos y la convención residual del pipeline. El control QUICK de dos épocas compara procesamiento original y común. Sobre el común, E05 cambia MSE por MAE y E06 cambia la ventana del starter por la opción causal anterior de hasta 1 h. D1–D3 cambian la supervisión, el ajuste dependiente de WRF y la cantidad de pasos del optimizador cuando cambia el número de batches. Todos conservan el contexto GFS y la evaluación D0. La comparación QUICK está limitada a F1 y semilla 0.

La hipótesis de trabajo es que el procedimiento dará una referencia reproducible y que cada intervención aislada puede afectar precisión o reproducibilidad. Los controles reusan arquitectura, datos observados de desarrollo, split y semilla. El criterio de aceptación exige métricas, configuración, trazabilidad y paridad al cargar pesos y procesamiento. La adopción de cambios requiere revisión y evidencia temporal suficiente.

## Ejecución y controles

```powershell
$env:PYTHONPATH = 'src'
.venv/Scripts/python.exe -m unittest discover -s tests -v
.venv/Scripts/python.exe -m hackathonpucp.starter_eval data .local-runs/phase04-E00-F1 F1
```

Repetir el segundo comando con F2 y F3 y destinos nuevos. Para QUICK usar `--epochs 2` y F1. El control modular añade `--processing common`. Las alternativas cambian, una a la vez, `--loss mae`, `--window previous` o `--variant D1`, `D2` o `D3`. Cada salida guarda configuración, escalas, climatologías, grillas, pesos, logs por época y métricas. Artefactos en `.local-runs/`, excluidos de Git.

- A03 reproducido y 15 pruebas aprobadas. La prueba de pérdida excluye un NaN y una etiqueta finita inválida y verifica gradiente cero en ambas. En el adaptador común se coteja LCHW con la entrada LHWC, se verifica la reconstrucción y se admiten solo entradas finitas. Las edades se conservan en el pipeline como diagnóstico y se omiten de la entrada al CNN original.
- Se ejecutaron las celdas originales de ventanas, entrenamiento y selección en modo QUICK, sustituyendo en memoria el límite de validación por F1. Coincidieron exactamente las predicciones de las 617 horas con el evaluador. Evidencia en `.local-runs/phase04-quick-F1-original/notebook-parity.json`. La métrica local del notebook usa acumulación float32. Los informes comunes acumulan en float64 y conservan aparte el valor float32 de selección.
- Windows 11, Intel Core i7-8650U y cuatro hilos de PyTorch. GPU Intel UHD Graphics 620. PyTorch 2.15.0+cpu, sin runtime CUDA ni dispositivo CUDA disponible. Cada informe incluye plataforma y versiones.
- Los hashes de datos coinciden con A01. El starter coincide con HEAD y fase 00. Se guardaron copias verificadas de `train/submission.csv` y `models/modelo.pt` en `.local-runs/phase04-original-backup/`. La página de reglas y la procedencia oficial siguen pendientes de cotejo.
- El candidato estadístico prioritario sigue siendo el de A03. `--processing common --baseline anomaly` prepara el ajuste de escala y la reconstrucción respecto a él para uso posterior. Se verificaron la paridad del baseline, el layout y la reconstrucción en F1 sin entrenamiento neuronal. Evidencia en `.local-runs/phase04-anomaly-interface.json`. La climatología WRF incorpora efectos locales de topografía. Cualquier corrección futura debe medir su contribución incremental. E04 queda fuera de estas corridas.

## Resultados

### Ablaciones exploratorias con QUICK

Skill Score calculado sobre idénticas horas de validación F1. En la comparación de métricas locales de D1–D3, cada variante tiene su propia climatología de ajuste. La columna con denominadores fijos permite comparar la precisión entre máscaras.

| Variante | Horas oficiales | All-hours | RH fuera de rango, horas oficiales |
|---|---:|---:|---:|
| Procesamiento original | 0,482961 | 0,466936 | 6117 |
| Común, MSE, ventana starter, D0 | 0,482977 | 0,466948 | 6146 |
| MAE | 0,482005 | 0,465402 | 13957 |
| Ventana anterior ≤1 h | 0,482655 | 0,466797 | 5942 |
| D1 | 0,475626 | 0,459731 | 14059 |
| D2 | 0,477111 | 0,461144 | 12769 |
| D3 | 0,478887 | 0,462590 | 17410 |

Los resultados modulares y originales fueron cercanos con QUICK. MAE y la ventana anterior no mejoraron el score en F1. D1–D3 también quedaron por debajo del control con denominadores fijos. Estas corridas exploran sensibilidad a los tratamientos durante dos épocas. La evaluación de estabilidad por fold y semilla de estas variantes sigue pendiente.

### Control de 25 épocas

| Fold | Horas oficiales / todas | Época elegida | Skill oficial / all-hours | Skill local oficial / all-hours | A03 anomalías, oficial | Skill oficial con clipping |
|---|---:|---:|---:|---:|---:|---:|
| F1 | 207 / 617 | 20 | 0,509364 / 0,494195 | 0,125990 / 0,123064 | 0,478502 | 0,509550 |
| F2 | 239 / 719 | 18 | 0,408186 / 0,389835 | 0,227120 / 0,226077 | 0,344642 | 0,408209 |
| F3 | 120 / 360 | 21 | 0,430699 / 0,421681 | 0,366667 / 0,368493 | 0,315717 | 0,430729 |

Cobertura del 100 % por canal en ambos conjuntos. Los denominadores fijos son RH 25,360 %, T 2,0652 K, U 2,6776 m/s y V 2,0876 m/s. La referencia local se calcula sobre la climatología del ajuste y las horas de cada evaluación. Los informes `.local-runs/phase04-E00-F*/report.json` incluyen ambos vectores de referencia, RMSE, MAE, sesgo, cobertura y detalle por hora, elevación y extremos. El clipping eliminó 10.295, 3.453 y 1.876 violaciones RH en horas oficiales, respectivamente, con una mejora de Skill inferior a 0,0002 en cada fold. La decisión D004 queda pendiente.

La CNN superó al candidato estadístico A03 en los tres folds de desarrollo con el protocolo aplicado. La comparación abarca dos procedimientos completos y los checkpoints de la CNN se seleccionaron en esos mismos folds. La climatología más anomalía GFS sigue como candidato estadístico prioritario para la futura comparación residual. [Baselines A03](03_data_pipeline.md#ejecución-y-resultados)

| Fold | RMSE oficial RH / T / U / V | Entrenamiento (s) | Latencia CPU, mediana / p95 (ms) | Pico RAM de recarga (MB) |
|---|---:|---:|---:|---:|
| F1 | 7,747 / 0,942 / 1,510 / 1,330 | 778,3 | 12,8 / 16,6 | 825 |
| F2 | 10,357 / 1,065 / 1,759 / 1,641 | 1098,4 | 26,0 / 80,9 | 768 |
| F3 | 10,492 / 1,028 / 1,699 / 1,526 | 1030,4 | 7,7 / 9,3 | 735 |

143.956 parámetros entrenables y aproximadamente 1,46 MB por bundle original. El tiempo de entrenamiento incluye validación por época y hubo concurrencia de corridas en CPU. La latencia cubre preparación de una ventana GFS, modelo y reconstrucción para un anchor con el contexto ya disponible. La medición usa batch 1, cinco calentamientos y 30 repeticiones. El pico RAM corresponde al proceso de recarga que incluye validación completa. Quedaron sin medir el pico RAM de entrenamiento y la ejecución en CUDA.

### Serialización y entrega a revisión

Los pesos guardados por el notebook contienen el `state_dict`. El evaluador también guarda `processing.npz` con grillas, estadísticas y climatologías, y `config.json` con el procesamiento del fold. Todos los bundles reprodujeron exactamente las predicciones al recargar. La recarga en proceso limpio reprodujo las métricas en F1–F3 y en los controles QUICK original y modular. Los `reload.json` documentan la comprobación. Los hashes de los originales coinciden antes y después.

E00–E02, E05, E06 y los controles de supervisión están en el [registro experimental](../../experiments/registry.csv). Cada informe identifica las entradas, el HEAD `99a4111` y los SHA-256 de los archivos de implementación para distinguir el código local del commit base. Las ablaciones rápidas quedan limitadas a F1, dos épocas y semilla 0. Siguen pendientes la verificación completa de las reglas y la procedencia oficial, el score histórico del corte reservado y la revisión de equipo. La fase 05 permanece cerrada.

### Cotejo para 04B

La aprobación técnica condicionada se verificó repitiendo las 15 pruebas de fase 04 y la recarga de los tres bundles con igualdad de métricas. Evidencia en `.local-runs/phase04-E00-F*/reload-04b.json`. El registro conserva las épocas elegidas 20, 18 y 21. Estos resultados alimentan la política congelada de [04B](04b_reference_submission.md).
