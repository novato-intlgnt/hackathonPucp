# API v1 del dominio

Prefijo local `/api`. JSON UTF-8 y errores compatibles con `ApiError` (`code` estable y `detail` para diagnóstico). Los clientes traducen códigos a textos de interfaz. [API de meteorología](../API_CONTRACT.md)

## Implementado en P08

| Método y ruta | Entrada | Respuesta |
|---|---|---|
| POST /v1/herds | `id`, `name`, `head_count?` | 201 y Location relativo. Reintento con mismo ID y contenido normalizado, 200 con el registro. Mismo ID con otros datos, 409 |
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
| 405 | `method_not_allowed` para POST al detalle |
| 408 | `request_timeout` |
| 409 | `id_conflict` |
| 413 | `payload_too_large` (límite inicial 4.096 bytes) |
| 415 | `unsupported_media_type` |
| 422 | `invalid_input` |
| 500/503 | `storage_unavailable`; 503 admite reintento |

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
