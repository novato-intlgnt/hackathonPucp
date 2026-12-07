# API v1 · propuesta

Identidad común: mode (`historical`, `live`, `demo`), field_source (`gfs`, `ai`), forecast_id inmutable, grilla, emisión si se conoce, fecha de adquisición, rango de horas válidas, vigencia, cobertura, variables/unidades, versión y advertencias. Histórico exige fecha y snapshot/replay trazable. Vivo exige ciclo o snapshot trazable vigente, con antigüedad explícita si se sirve caché. Demo usa fixtures y etiqueta visible. Prohibir fallback implícito entre modos.

| Operación | Entrada | Salida |
|---|---|---|
| GET /v1/forecasts | modo, rango y dominio piloto | Catálogo de bloques y disponibilidad. |
| GET /v1/forecasts/{id}/point | lon, lat, hora/rango | Serie por punto, método de muestreo y celda. |
| GET /v1/forecasts/{id}/grid | bbox, hora y variables | Subgrilla con ejes, shape y máscara en orden nativo. |
| POST /v1/forecasts/{id}/polygon | GeoJSON, hora/rango | Resúmenes y cobertura por hora según contrato geográfico. |
| PUT /v1/plans/{id} | ID operación, revisión base, plan | Revisión persistida, mismo resultado al repetir operación idéntica. |

Forecasts se materializan por bloque fuera de cada consulta espacial. Límites de área, ventanas y vértices se fijarán con mediciones P02. Errores con código y detalle: 404 bloque desconocido, 409 conflicto de revisión o ID de operación reutilizado con otro contenido, 422 geometría, coordenadas o parámetros inválidos, 503 fuente no disponible y 202 si el bloque está en preparación. Campos ausentes usan null con motivo, nunca NaN JSON. Plan conserva forecast_id, geometría versionada y reglas aplicadas. Cliente muestra estado offline y conflictos pendientes. [Geografía](GEO_DATA_CONTRACT.md)
