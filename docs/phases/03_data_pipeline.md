# Fase 03 — Pipeline común

**Estado: EN REVISIÓN DEL EQUIPO.** Fase 04 pendiente de autorización.

## Alcance y controles

La fase 02 quedó aprobada técnicamente para los resultados descriptivos tras reproducir A02. La fase 03 comprueba si las coordenadas locales preservan la orientación al interpolar, si D0–D3 afectan solo a WRF y si el ajuste queda aislado de datos posteriores a cada corte. Usa los NPZ locales cotejados con A01, el starter original como control de ventanas y los cortes de [VALIDATION](../VALIDATION.md). Los días 10 y 11 de marzo siguen siendo candidatos de exclusión de supervisión.

## Interfaz común

[Pipeline](../../src/hackathonpucp/pipeline.py) reutiliza la lectura NPZ y las utilidades de auditoría, la interpolación bilineal de A02 y sus máscaras. La interpolación usa coordenadas geográficas, invierte la latitud GFS junto con las filas y conserva el orden WRF sur–norte y oeste–este. U y V conservan su signo. Las pruebas incluyen extremos de grilla, campo constante, rampa y una referencia independiente con dos interpolaciones lineales unidimensionales sobre ejes no uniformes.

`FittedFold.fit(x, y, times, grid, fold, variant, baseline)` recibe arrays NHWC y ajusta exclusivamente con horas anteriores al corte del fold. Conserva todo GFS de ajuste para sus estadísticas y climatología horaria. Solo los valores WRF finitos y admitidos por la máscara aportan a la climatología WRF y a la normalización residual. Un promedio sin cobertura de ajuste por hora, celda y canal produce un error explícito. Las desviaciones nulas usan escala 1. Los tres baselines disponibles son climatología WRF, interpolación GFS y climatología WRF más la anomalía GFS interpolada con peso 1. Con otro baseline se recalculan las estadísticas residuales.

`fit.dataset(x, times, y=None, ...)` expone muestras indexables con GFS nativo normalizado LCHW, GFS interpolado en unidades físicas LCHW, DEM compartido CHW, hora cíclica, baseline CHW, timestamp y estado de cada lag. Si hay Y, incluye target original, máscara por celda/canal y residuo normalizado con ceros en posiciones excluidas para aplicar pérdida enmascarada. Para reconstruir, sumar al baseline el resultado de `fit.residual_scaling.restore` sobre residuos con canales al final. Para inferencia, omitir Y y construir la partición test por separado.

- `starter` usa el campo actual en cada lag ausente. `previous` busca el timestamp disponible anterior o igual al lag, con antigüedad máxima configurable. `exact` exige coincidencia.
- `availability` indica coincidencia exacta y `source_present` indica que hay un campo utilizable. `age_hours` mide hora solicitada menos hora fuente. Es negativa para sustituciones del starter y NaN si falta la fuente. Un lag sin fuente se codifica como cero y se identifica por su máscara.
- Dentro de train oficial, la validación puede usar GFS anterior al corte como contexto. Construir cada conjunto con las horas GFS de su partición y seleccionar los anchors mediante `fold_masks`. Las ventanas solo leen GFS hasta el anchor y carecen de contexto WRF. La ejecución de fase 03 reserva el holdout.
- La topografía opcional añade pendientes este/norte en m/m y su magnitud al DEM. Gradientes térmicos fijos y adaptativos, contribución de pendientes a U/V, clipping RH y formulación termodinámica siguen como hipótesis experimentales.

## Ejecución y resultados

Desde la raíz, con el entorno local bloqueado por `uv.lock` y un destino de salida nuevo:

```powershell
$env:PYTHONPATH = 'src'
.venv/Scripts/python.exe -m unittest discover -s tests -v
.venv/Scripts/python.exe -m hackathonpucp.validate_pipeline data .local-runs/phase03-reproduction
```

[Validador](../../src/hackathonpucp/validate_pipeline.py) escribe un JSON local con hashes, configuración, versiones, cortes, conteos y métricas. Ejecución A03 en `.local-runs/phase03-pipeline/report.json`. Los hashes de los cuatro archivos de entrada permanecieron idénticos. Las doce pruebas pasan e incluyen paridad de la ventana con la función original del notebook, huecos breves y largos, fechas y límites, orientación, WRF ausente, comprobación de estadísticas enmascaradas y métrica global. Sustituir X e Y posteriores al ajuste por NaN deja intactas las climatologías y escalas en los cuatro cortes sintéticos. En los tres cortes reales de desarrollo, ningún grupo WRF repetido cruza ajuste y validación. Se verificaron 646.800 IDs de plantilla con cobertura, orden y valores finitos.

| Verificación | Resultado |
|---|---|
| D0 / D1 / D2 / D3, horas supervisadas de desarrollo | 2599 / 2575 / 2575 / 2551 |
| Horas GFS de desarrollo bajo cualquiera de D0–D3 | 2599 |
| F1, F2, F3, ajuste / validación / evaluadas cada 3 h UTC | 903 / 617 / 207; 1520 / 719 / 239; 2239 / 360 / 120 |
| Final, solo conteo estructural | 2599 / 336 / 112 |
| L=3, slots exactos / sustituidos / ausentes | Starter 7763 / 34 / 0; anterior ≤1 h 7763 / 10 / 24; exacto 7763 / 0 / 34 |

Skill Score con D0 e idéntica cobertura evaluada por fold:

| Baseline | F1 | F2 | F3 |
|---|---:|---:|---:|
| Climatología WRF | 0,4396 | 0,2422 | 0,0630 |
| Interpolación GFS | 0,0187 | −0,0692 | −0,1232 |
| Climatología WRF + anomalía GFS | 0,4785 | 0,3446 | 0,3157 |

Una segunda ejecución en `.local-runs/phase03-pipeline-repeat` produjo el mismo JSON byte a byte (SHA-256 `e9625f23bab3bd54a9a0418ad8155b83d3573ca6c4db39bd06d6424258d94667`). El hash del starter también permaneció intacto.

El informe local incluye D0–D3 para las mismas horas de validación, score relativo a la climatología local, RMSE, MAE, sesgo, cobertura y recuento de RH fuera de rango. All-hours figura por separado. La interpolación sola queda por debajo de la climatología en los tres folds. El resultado con anomalías corresponde a estos cortes de desarrollo. D0–D3 siguen abiertas para la evaluación posterior.

## Revisión y traspaso

Sigue pendiente cotejar versión oficial, contenido de Kaggle Rules/Data y el pareado físico y geográfico independiente de los campos. La comparación numérica independiente usó NumPy. El registro [A03](../../experiments/registry.csv) enlaza la ejecución.

### Cotejo de aprobación técnica

Se reprodujeron las 12 pruebas originales. `.local-runs/phase03-phase04-gate/report.json` coincide byte a byte con A03. Los cuatro SHA-256 de los datos coinciden con A01. La cobertura y los cortes conservaron los conteos de la tabla. La autorización condicionada de fase 03 se satisface con estas verificaciones, y habilita exclusivamente la [fase 04](04_starter_baseline.md).
