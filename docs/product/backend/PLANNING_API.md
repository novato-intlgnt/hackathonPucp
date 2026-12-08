# P03 · API de planificación

El listener de dominio conserva el prefijo local `/api/v1`. Arrancar con `python -m app.herd_api --replay <NPZ-autorizado> --database <base-privada> --port 8001` y el perfil de `requirements-domain-geo.txt`. P02 conserva su proceso y sus rutas. El servicio de dominio puede arrancar sin replay para gestionar el dominio y leer planes guardados.

| Operación | Contrato |
|---|---|
| POST /plans/compare | Evalúa entre una y ocho alternativas, 200. Sin escritura. |
| POST /plans | Guarda una alternativa y su evaluación, 201 y Location. Una repetición idéntica devuelve 200 y la evaluación original. El mismo ID con otras entradas devuelve 409. |
| GET /plans?herd_id={uuid} | Lista resúmenes históricos del rebaño. |
| GET /plans/{id} | Lee `{id,evaluated_at,evaluation,snapshot_available}` por UUID; 404 si no existe. |

Ejemplo de evaluación para referencias sintéticas que deben existir en la base.

```json
{
  "id": "d4d087fb-577b-46d6-83cf-337abf36435a",
  "snapshot_id": "dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f",
  "alternatives": [{
    "id": "db650c2b-d95b-43bb-a726-bcb07e9a714e",
    "herd": {"id": "280c3850-9164-4655-b969-0e2b5fe41988", "version": 1},
    "zone": {"id": "80826d0f-8983-4614-9203-ec4c00a6d4cc", "version": "1"},
    "from": "2024-07-30T18:00:00Z",
    "to": "2024-07-30T21:00:00Z"
  }],
  "preferences": [{"scope": "zone", "metric": "wind_speed_m_s", "statistic": "max", "direction": "minimize"}]
}
```

- `route` es opcional y usa la misma referencia que `zone`. Omitir propiedades opcionales sin valor. UUID v4 canónico para solicitud, referencias y alternativas. IDs de alternativas únicos por solicitud. Las ventanas inclusivas se alinean a UTC 00, 03, …, 21 h en 2000–2099 y admiten hasta 24 instantes. Consultar horas de P02 GET /forecasts para facilitar la elección. El SHA de P02 `forecast_id` se envía como `snapshot_id` en P03. El campo `snapshot.snapshot_id` de la respuesta conserva el identificador de procedencia GFS de P02.
- Hasta seis preferencias por solicitud, con combinación única de `scope`, `metric` y `statistic`; hasta seis `constraints` declaradas por alternativa. Ambos usan ámbito `zone|route`, métricas `temperature_c|relative_humidity_pct|wind_speed_m_s` y estadístico `min|max|mean`. Preferencias con `direction: minimize|maximize`. Restricciones con `operator: at_most|at_least` y `limit` numérico finito entre −10⁶ y 10⁶ en la unidad del indicador. Los extremos del límite son un control de entrada.
- El listener admite JSON UTF-8 hasta 32 KiB y aplica los límites P09 de hasta 2.000 posiciones y 16 anillos a geometrías persistidas. Evaluación cooperativa de hasta cinco segundos, comprobada tras cada territorio para respetar el timeout de 6,5 s de I02. Una llamada GEOS ya iniciada termina antes de comprobar el tiempo. El proxy I02 vigente admite hasta 4 KiB para planes. Solicitudes mayores se prueban contra el listener y requieren alinear el límite del proxy para uso integrado.

## Respuesta

`request` conserva la solicitud; `snapshot` conserva metadatos P02, dominio y tiempos válidos completos; `algorithm` y `rules_version` fijan semántica. `results` preserva el orden de las alternativas e incluye identidad, estado, instantes esperados, reglas y resultados por territorio. Cada territorio devuelve pares [fila, columna] en orientación nativa, número de celdas, cobertura geométrica total booleana, instantes materializados y ausentes, número de instantes con muestras, pares válidos/esperados y sus estadísticas globales y por instante. Sin muestras, los agregados son null. El viento informa rapidez escalar y vector medio por separado. El catálogo de reglas describe las unidades y los resultados.

| Estado del resultado | Lectura |
|---|---|
| complete | Todos los territorios están cubiertos por la huella y todos los pares celda–instante esperados tienen datos. |
| partial | Hubo alguna muestra y falta cobertura de huella, instantes o muestras en al menos un territorio. |
| no_coverage | Ningún territorio tuvo celdas con intersección de dimensión suficiente. |
| insufficient_data | Hubo celdas en al menos un territorio, sin pares válidos para la ventana. |
| constraint_unmet | Un límite declarado se incumplió con soporte completo en su territorio. Se conservan los estados de cobertura por territorio. |

`comparison` devuelve `status`, criterios, vectores de valores originales por ID en el orden de los criterios, exclusiones, pares de dominancia, frente de Pareto y `selected` nullable. Los estados son `descriptive`, `incomparable` y `pareto`. Cualquier regla no evaluable impide seleccionar esa alternativa. Una sola alternativa no dominada produce selección si hay al menos dos elegibles y ninguna exclusión. Los empates y compensaciones conservan varios IDs en el frente.

Errores estructurados P09 más 409 `territory_link_conflict`, 503 `snapshot_unavailable` y 503 `evaluation_timeout`. Una referencia ausente devuelve 404, una obsoleta o archivada 409 y una entrada mal formada 422. Estas respuestas invalidan la solicitud completa. `topology_unavailable` indica ausencia del perfil geoespacial. `snapshot_available` solo informa si el snapshot está cargado en este proceso. La reproducción también requiere las entradas guardadas y la versión correspondiente del algoritmo con sus dependencias.

## Consumo F04

1. Leer rebaños, pasturas y recorridos activos en las rutas P09. Tomar ID y versión del detalle elegido. Presentar la ruta como declaración de la persona. Filtrar visualmente por vínculos explícitos, manteniendo visible si falta cobertura tras evaluar.
2. Leer catálogo histórico P02. Mostrar horas disponibles en America/Lima y enviar las UTC originales. Conservar el rótulo «Datos históricos» en la selección y al abrir un plan.
3. Mostrar los resultados por alternativa en el orden pedido. Presentar primero cobertura y datos faltantes. Mostrar temperatura, humedad y viento con unidades separadas y etiquetas que expliquen el resumen no ponderado. En mapa, usar ejes o celdas de P02. Las celdas mantienen su escala nominal de 3 km.
4. Mostrar preferencias y restricciones como decisiones de la persona. Ante empate o alternativas incomparables, ofrecer las diferencias observadas y dejar la elección a la persona. Explicar que una selección solo responde a las preferencias indicadas.
5. Guardar una alternativa usando un nuevo ID de plan distinto del ID de evaluación temporal. Ante desconexión, conservar el borrador según el alcance aprobado de F04 y mostrar el estado de sincronización. Reintentar el mismo cuerpo tras un fallo de transporte. Ante 409 de revisión, volver a cargar el recurso y confirmar la entrada actualizada con la persona. El plan guardado se puede consultar localmente aun sin el NPZ; una copia offline en el navegador requiere su propio diseño de persistencia y privacidad.

Las respuestas exitosas de al menos 1 KiB admiten gzip si el cliente lo solicita con calidad positiva. Incluyen Vary: Accept-Encoding y Content-Length correspondiente a la representaci?n transmitida. Cache-Control permanece en no-store.

## Listado de planes

`herd_id` exige un UUID v4 canónico y admite rebaños archivados. `limit` acepta 1 a 100 y vale 50 por defecto. `after` toma el `next_cursor` de la página anterior para el mismo rebaño. El orden es descendente por `evaluated_at` y luego por `id`.

La respuesta incluye `plans` y `next_cursor` (nulo al terminar). Cada resumen contiene `id`, `herd_id`, `zone_id`, `evaluated_at`, `from`, `to`, `forecast_id`, `status` y `snapshot_available`. La fecha de guardado proviene del reloj del servidor. La ventana `from–to` pertenece al historial meteorológico UTC. `forecast_id` conserva la huella P02 y el detalle por UUID conserva la procedencia GFS completa.

El servidor devuelve `404 not_found` si el rebaño no existe y `422 invalid_input` si faltan parámetros, se repiten, son inválidos o el cursor no pertenece al listado. Aplica `Cache-Control: no-store` y negociación gzip. El filtro de rebaño selecciona registros en el entorno local de un operador. El despliegue compartido requiere autorización multiusuario.
