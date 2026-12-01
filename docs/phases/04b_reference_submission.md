# Fase 04B — Submission de referencia S00

Estado: GENERATED_PENDING_UPLOAD.

## Política congelada

E00 seleccionó las épocas 20, 18 y 21 en F1, F2 y F3 mediante Skill Score local all-hours. Se eligió la mediana, 20, para evitar que un solo fold determine la época. S00 ejecuta las 25 épocas del presupuesto y conserva el checkpoint de la época 20. OneCycleLR cubre los 2.050 pasos previstos. El entrenamiento usa 2.599 horas anteriores a 2024061600 UTC, con estadísticas ajustadas exclusivamente sobre ese conjunto. La política se fija antes de inferir test.

CNN original de ancho 64 con DEM, hora UTC y GFS nativo. Baseline de climatología WRF por hora, procesamiento original, D0, MSE, lags [2, 1, 0] con sustitución por el anchor, semilla 0, batch 32, AdamW con LR máxima 0,002 y weight decay 0,0001. Inferencia CPU con batch 128. El CSV limita RH a [0,100] y serializa con tres decimales. El tensor crudo mantiene toda la salida del modelo.

La hipótesis operativa es que el pipeline de fase 04 puede producir un candidato reproducible usando el checkpoint congelado. Aceptación por igualdad de recarga, 792 horas, 264 horas oficiales, 646.800 filas, coincidencia exacta de IDs, unidades del contrato, finitud y SHA-256. Se preservan los datos, el notebook, los checkpoints y los CSV previos.

## Reproducción

Desde la raíz, con el entorno local de `uv.lock` y rutas nuevas:

```powershell
$env:PYTHONPATH = 'src'
.venv/Scripts/python.exe -m unittest discover -s tests -v
.venv/Scripts/python.exe -m hackathonpucp.train_s00 data .local-runs/phase04b-S00-repeat
.venv/Scripts/python.exe -m hackathonpucp.submission data .local-runs/phase04b-S00-repeat .local-runs/phase04b-S00-repeat-export
```

Para regenerar desde pesos existentes, pasar `.local-runs/phase04b-S00` como checkpoint al último comando y elegir un destino nuevo. Test aporta sus propias ventanas, sin contexto de train. `training.json` identifica datos, código y pesos. `submission.json` identifica entradas, checkpoint, CSV y controles de inferencia. Los artefactos quedan en rutas locales excluidas de Git.

## Reglas y envío

El 1 de diciembre de 2026, las páginas de Rules y Data de la competencia siguieron inaccesibles a la consulta. El organizador enlaza las bases en Drive desde Luma y no se pudo leer el contenido de esa carpeta. El contrato previo menciona cinco envíos diarios y el PDF local menciona diez. El límite específico y el cotejo oficial de la copia permanecen pendientes. La preparación es local y el envío requiere una acción posterior independiente. [Kaggle Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Kaggle Data](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/data) · [Evento del organizador](https://luma.com/rdg0awcq) · [Auditoría de procedencia](01_data_audit.md#procedencia-discrepancias-y-revisión-pendiente)

## Resultado local

- `.local-runs/phase04b-S00-export/submission.csv`, 29.264.209 bytes. SHA-256 `9d1f7362f4b7d6df963d9bb61b98fb05f2e2c7c9e7dccc9938148deae37b4a8f`. Segunda exportación en proceso independiente con el mismo SHA-256.
- 792 horas de test inferidas como partición independiente, 264 horas elegibles y 646.800 IDs únicos en el orden exacto de la plantilla. Columnas `id,RH,T,U,V`, unidades %, K, m/s y m/s, valores finitos y precisión de tres decimales.
- El clipping corrigió 1.236 celdas por debajo de 0 % y 4.821 por encima de 100 %. `raw_predictions.npz` conserva las 792 horas sin clipping, con sus timestamps.
- Las recargas reprodujeron exactamente el tensor de test y una sonda de ocho horas calculada con el modelo en memoria en la época 20. Pasaron 16 pruebas y la repetición QUICK de F1 conservó los hashes del bundle y todas las métricas de fase 04.
- Se completaron 25 épocas en 1.336,8 s en CPU, con 143.956 parámetros. El registro de entrenamiento conserva las pérdidas y los hashes de las entradas y el código. El holdout final sigue reservado.

[Registro de submissions](../../experiments/submissions.json) relaciona S00 con E00 F1–F3, el código, el checkpoint y los resultados. Cada candidato tiene su propio registro. Tras un envío manual autorizado, anotar el ID de Kaggle, fecha UTC y scores cuando estén disponibles. S00 aún carece de esos resultados.
