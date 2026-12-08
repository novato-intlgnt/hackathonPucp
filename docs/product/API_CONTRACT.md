# API v1 · replay histórico P02

El contrato ganadero y territorial usa el mismo prefijo y formato de errores, con servicio local independiente durante P08. [API de dominio](backend/DOMAIN_API.md)

I01 ofrece gzip a clientes que lo anuncian para cuerpos de al menos 1.024 bytes. `Vary` incluye origen y codificación. Se mantiene `Cache-Control: no-store` y el JSON decodificado es idéntico. [Validación integrada](phases/I01_weather_integration.md)

Identidad común: mode (`historical`, `live`, `demo`), field_source (`gfs`, `ai`), forecast_id inmutable, grilla, emisión si se conoce, fecha de adquisición, rango de horas válidas, vigencia, cobertura, variables/unidades, versión y advertencias. Histórico exige fecha y snapshot/replay trazable. Vivo exige ciclo o snapshot trazable vigente, con antigüedad explícita si se sirve caché. Demo usa fixtures y etiqueta visible. Prohibir fallback implícito entre modos.

| Operación | Entrada | Salida |
|---|---|---|
| GET /v1/forecasts | modo, rango y dominio piloto | Catálogo de bloques y disponibilidad. |
| GET /v1/forecasts/{id}/point | lon, lat, hora/rango | Serie por punto, método de muestreo y celda. |
| GET /v1/forecasts/{id}/grid | bbox, hora y variables | Subgrilla con ejes, shape y máscara en orden nativo. |
| POST /v1/forecasts/{id}/polygon | GeoJSON, hora/rango | Resúmenes y cobertura por hora según contrato geográfico. |
| POST /v1/plans, POST /v1/plans/compare, GET /v1/plans/{id} | Solicitud versionada o ID del plan | Evaluación histórica por el listener de dominio. [API P03](backend/PLANNING_API.md) |

Forecasts se materializan por bloque fuera de cada consulta espacial. Límites de área, ventanas y vértices se fijarán con mediciones P02. Errores con código y detalle: 404 bloque desconocido, 409 conflicto de revisión o ID de operación reutilizado con otro contenido, 422 geometría, coordenadas o parámetros inválidos, 503 fuente no disponible y 202 si el bloque está en preparación. Campos ausentes usan null con motivo, nunca NaN JSON. Plan conserva forecast_id, geometría versionada y reglas aplicadas. Cliente muestra estado offline y conflictos pendientes. [Geografía](GEO_DATA_CONTRACT.md)

P02 implementa los tres GET con prefijo configurable en el cliente, `/api` en el servidor local. El catálogo indica disponibilidad y metadatos del único dominio `cordillera-blanca`. `from`/`to` son inclusivos y opcionales en catálogo. `hours` enumera únicamente horas materializadas en ese rango. `forecast_id` es el SHA-256 del NPZ y permanece estable al filtrar. `acquired_at`, `issued_at` y `generated_at` admiten null si la procedencia carece de fecha verificable. Modos `live` y `demo` devuelven 503.

Grilla acepta `bbox=O,S,E,N`, `valid_at` y `variables=RH,T,U,V` o un subconjunto sin duplicados. Una hora ausente devuelve 404. Punto acepta hora exacta o rango completo y devuelve `insufficient_context` para una hora exacta ausente. En un rango devuelve las horas materializadas. Fecha UTC con formato `YYYY-MM-DDTHH:MM:SSZ`. Coordenadas inválidas, parámetros repetidos y rangos invertidos devuelven 422. El servidor limita la consulta a 2.048 caracteres y la grilla a su dominio de 2.450 celdas. El endpoint meteorológico de polígono sigue como propuesta. P03 evalúa geometrías guardadas por el listener de dominio. [Informe P02](phases/P02_weather_service.md)

La API de dominio P09 añade escrituras y lecturas territoriales, edición ganadera e historial bajo su borde HTTP loopback. El contrato de P02 sigue rigiendo el replay y el 503 operativo. [API de dominio](backend/DOMAIN_API.md)

## Consumo del Planificador

El catálogo P02 sigue siendo fuente de las horas originales. El frontend envía `forecast_id` como `snapshot_id` de solicitud P03 y presenta la procedencia GFS de `snapshot.snapshot_id` por separado. Las operaciones de planificación usan el prefijo público del dominio y siguen el contrato backend fijado en `cec8717`. [Matriz F04](frontend/phases/F04_planning_workspace.md#matriz-de-consumo)

Las respuestas exitosas de planificaci?n de al menos 1 KiB negocian gzip y mantienen no-store. [I03](phases/I03_planning_integration.md)
