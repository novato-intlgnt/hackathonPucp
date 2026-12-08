# API v1 del dominio

Prefijo local `/api`. JSON UTF-8 y errores compatibles con `ApiError` (`code` estable y `detail` para diagnóstico). Los clientes traducen códigos a textos de interfaz. [API de meteorología](../API_CONTRACT.md)

## Implementado en P08

| Método y ruta | Entrada | Respuesta |
|---|---|---|
| POST /v1/herds | `id`, `name`, `head_count?` | 201 y Location relativo. Reintento con mismo ID y contenido normalizado, 200 con el resultado original. Mismo ID con otros datos, 409 |
| GET /v1/herds | `limit` 1–100, por defecto 50. `after` UUID opcional | 200 `{herds: Herd[], next_cursor: string \| null}`. Orden lexicográfico por ID. Pasar el cursor como `after`. Insertos concurrentes requieren refrescar desde el inicio para una vista actualizada |
| GET /v1/herds/{id} | UUID canónico | 200 con registro o 404 |

```ts
type Herd = {
  id: string
  name: string
  head_count: number | null
  version: number
  created_at: string
  updated_at: string
  archived_at: string | null
}
type HerdCreate = Pick<Herd, 'id' | 'name'> & { head_count?: number | null }
```

El UUID v4 usa representación canónica minúscula. `name` recorta espacios exteriores y requiere 1–120 caracteres imprimibles tras recortar. `head_count` cuenta cabezas, de 0 a 2.147.483.647. Ausente equivale a null (desconocido). Alta devuelve versión 1, fechas iguales y `archived_at: null`. Sin campos adicionales, JSON duplicado ni coerción de tipos.

| HTTP | Código |
|---|---|
| 400 | `invalid_host`, `invalid_length` |
| 403 | `invalid_origin` |
| 404 | `not_found` |
| 405 | `method_not_allowed` con cabecera Allow |
| 408 | `request_timeout` |
| 409 | `id_conflict`, `revision_conflict`, `archived_record`, `observation_out_of_order` |
| 413 | `payload_too_large` (4.096 bytes o 128 KiB en escrituras territoriales) |
| 415 | `unsupported_media_type` |
| 422 | `invalid_input` |
| 500/503 | `storage_unavailable`; 503 admite reintento
| 503 | `topology_unavailable` si falta el perfil de validación Polygon |

Ejemplo sintético para POST:

```json
{"id":"32c7314f-850c-4687-bafb-d90474fa1138","name":"Rebaño de prueba","head_count":12}
```

## Propuesta para evolución

Los métodos siguientes requieren implementación y pruebas de contrato antes de conectar UI real. Mantener `Versioned<Geometry>` y `Versioned<Line>` como proyecciones mínimas de lecturas territoriales. Los metadatos de ciclo de vida son los de Herd, con revisión decimal en cadena para geometrías. `source: 'manual'` es asignado por el servidor.

| Ruta | Métodos y atributos específicos |
|---|---|
| /v1/zones, /v1/zones/{id} | POST de pastura con `id,name,geometry` Polygon. GET listado `{zones,next_cursor}` y detalle. `domain` es filtro opcional de intersección con huella meteorológica conocida para consumidores de planificación; omitirlo lista territorio completo. PUT permite nombre, nueva geometría y archivado |
| /v1/routes, /v1/routes/{id} | POST con `id,name,geometry` LineString, `zone_id?`, `herd_id?` (UUID o null, por defecto null). GET listado `{routes,next_cursor}` y detalle. `zone_id` filtra por pastura vinculada. PUT actualiza nombre, geometría, vínculos y archivado |
| /v1/herds/{id} | PUT para cambiar `name` o archivar. Cantidad se cambia mediante evento |
| /v1/herds/{id}/records | GET `{records,next_cursor}`; POST `id,kind,observed_at` y `head_count` entero si `kind=count` o `text` de 1–1000 caracteres si `kind=observation`. La respuesta de alta contiene evento con `created_at,herd_id,source` y el rebaño resultante |

Colecciones replican semántica de cursor, alta y reintento. Las mutaciones PUT llevan `operation_id` UUID v4, `base_version` del mismo tipo que el registro y `changes` con campos editables o `{archived:true}` por separado. Los conteos además llevan `base_version` del rebaño y usan el ID del evento para deduplicar antes de revisar la versión. Éxito 200 con revisión actualizada. 409 `revision_conflict`, `id_conflict`, `archived_record` o `observation_out_of_order`; 404 para referencia ausente y 422 `invalid_input` para esquema o geometría. Incrementar el límite de cuerpo de las rutas de geometría a 128 KiB y mantener el límite de vértices del contrato. `/v1/plans` y `/v1/plans/compare` conservan su alcance de planificación.
## Operaciones P09

Las rutas de la tabla llevan el prefijo `/api`. Listados y detalles siguen las reglas de paginación y UUID de P08. Un UUID mal formado produce 422 y una referencia ausente produce 404.

| Ruta | Métodos y atributos específicos |
|---|---|
| /v1/zones | POST `id,name,geometry` Polygon. GET `{zones,next_cursor}` de pasturas activas |
| /v1/zones/{id} | GET incluye archivadas. PUT cambia nombre, geometría o archiva |
| /v1/routes | POST `id,name,geometry` LineString, `zone_id?` y `herd_id?` UUID o null. GET `{routes,next_cursor}` admite filtro `zone_id` por vínculo exacto |
| /v1/routes/{id} | GET incluye archivados. PUT cambia nombre, geometría, vínculos o archiva |
| /v1/herds/{id} | PUT cambia `name` o archiva. La cantidad se actualiza mediante un registro de manejo |
| /v1/herds/{id}/records | GET `{records,next_cursor}` aun con el rebaño archivado. POST `id,kind,observed_at`, más `head_count,base_version` para `count` o `text` para `observation` |

Territorio conserva `Versioned<Geometry>` / `Versioned<Line>`, con revisión decimal positiva en cadena, fechas de ciclo de vida y `source: 'manual'`. Los vínculos omitidos equivalen a null. Las altas territoriales repiten semántica y Location de P08. El filtro `domain` se difiere a P03 y hoy devuelve 422. [Validación y alcance geográfico](../GEO_DATA_CONTRACT.md)

PUT recibe exactamente `{operation_id,base_version,changes}`. La revisión tiene el mismo tipo que la del recurso. Los cambios incluyen uno o más campos editables, o exclusivamente `{archived:true}`. Éxito 200 con el registro resultante. Los reintentos reconocidos devuelven su resultado original aunque haya revisiones posteriores. Un registro archivado conserva detalle y referencias. Nuevos vínculos hacia destinos archivados reciben `archived_record`.

POST de manejo devuelve 201 con `{record,herd}`, o 200 con la misma respuesta al repetirlo. El evento proyecta `id,herd_id,kind,observed_at,created_at,source` y su campo específico. El servidor asigna procedencia `manual`. `observed_at` requiere segundos, hasta seis decimales opcionales y zona explícita, y se normaliza a UTC con seis decimales. `count` es un entero en el rango de P08. Su registro, agregado y revisión se escriben en una transacción. Se rechaza un conteo anterior al último aceptado. Instantes iguales se distinguen por identidad y revisión. `observation` acepta texto de 1–1.000 caracteres tras recortar y conserva la revisión del agregado. La API expone el historial mediante alta y lectura.

La deduplicación es local a la instalación. Las altas se distinguen por colección e ID. PUT comparte `operation_id` entre colecciones. Los eventos comparten ID entre rebaños. Para cada operación se valida y normaliza la entrada, se consulta el recibo y se verifica revisión y estado. Una misma clave con solicitud válida diferente produce 409. Las marcas de tiempo de recepción vienen del servidor.

Host debe coincidir con `127.0.0.1:<puerto>` y Origin, si está presente, con el origen del listener. Los cuerpos requieren `Content-Length` único, JSON UTF-8 y una conexión sin Transfer-Encoding. El servicio usa un timeout de socket de cinco segundos y respuestas `Cache-Control: no-store`. El perfil geoespacial opcional habilita escrituras de Polygon. Sin él, devuelven 503 `topology_unavailable`. Las lecturas y las operaciones que no cambian geometría siguen disponibles.
