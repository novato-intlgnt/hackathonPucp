# API local de recorridos observados

La API de dominio escucha en loopback y opera con o sin NPZ. Los recorridos declarados siguen disponibles en su colección manual. La migración v5 amplía SQLite en una sola transacción. I04 integra el proxy y Outbox en la rama local de integración.

## HTTP

| Método y ruta | Resultado |
| --- | --- |
| POST /api/v1/observed-routes | 201 al confirmar por primera vez. 200 con el recibo original si coincide la huella. |
| GET /api/v1/observed-routes?after=UUID&limit=50 | Metadatos de sesiones activas por UUID ascendente, hasta 100 por página, con next_cursor. |
| GET /api/v1/observed-routes/UUID?offset=0&limit=100 | Metadatos, posiciones en orden de adquisición con segment_id, y next_offset. Máximo 500 posiciones por página. |
| DELETE /api/v1/observed-routes/UUID | 200 con id y deleted_at, también al repetir. |

Enviar application/json UTF-8 con Content-Length. Se admite identity o un miembro gzip completo. Límite de 3 MiB para JSON y 768 KiB de gzip. Un exceso devuelve 413 y una codificación desconocida devuelve 415. Un documento inválido devuelve 422. Un UUID inexistente en lectura, eliminación o referencia devuelve 404. Los conflictos id_conflict, observed_deleted, archived_record y revision_conflict devuelven 409.

## Documento v1

```json
{
  "id": "98a66cd8-f74b-4bae-a8a5-ba054dbe9068",
  "schema_version": 1,
  "quality_version": 1,
  "source": "device_geolocation",
  "consent": true,
  "started_at": "2026-12-08T14:00:00Z",
  "ended_at": "2026-12-08T14:10:00Z",
  "segments": [{
    "id": "8282357a-976f-4df9-9372-61b59a330810",
    "positions": [{
      "id": "ff764c5a-03e3-42c0-987c-1a18abbd3c94",
      "coordinates": [-71.6, -13.5],
      "acquired_at": "2026-12-08T14:00:01Z",
      "received_at": "2026-12-08T14:00:02Z",
      "accuracy": 12.5
    }]
  }]
}
```

Se admiten hasta 6.000 posiciones en tramos no vacíos. Se conservan las observaciones de un solo punto. UUIDv4 canónicos y únicos por tipo dentro de la sesión. Coordenadas WGS84 en orden longitud, latitud. Precisión en metros. Campos opcionales ausentes o nulos altitude y altitude_accuracy en metros, speed en m/s y heading en grados [0, 360). Cada fecha debe usar Z y un máximo de seis decimales. Las adquisiciones crecen estrictamente y las recepciones son no decrecientes dentro de la sesión. Se admiten hasta cinco segundos de diferencia de reloj entre adquisición y recepción. Al incluir herd o zone, pasar un objeto con id y version de la referencia activa. El servidor verifica la revisión al confirmar la transacción.

El recibo contiene id, version, sha256 y confirmed_at. La huella se obtiene de los bytes UTF-8 descomprimidos, incluso sus espacios. El cliente debe conservar la misma serialización en todos los reintentos. Si cambia la codificación de transporte y los bytes JSON coinciden, el recibo se conserva. Una sesión confirmada es inmutable.

## Retención y Outbox

El piloto conserva la sesión local de servidor hasta eliminación explícita. DELETE elimina posiciones, segmentos, metadatos y huella, y conserva UUID y fecha de borrado para impedir que reaparezca por un reintento tardío. SQLite usa secure_delete en esa operación. Las copias previas de la base requieren su propia política de borrado. La autenticación, cuotas de servidor, autorización por propietario y retención de copias requieren revisión antes de desplegar fuera de loopback.

Para I04, la intención debe vincularse a una sesión confirmada e inmutable de IndexedDB. Guardar en Outbox la versión del serializador, el UUID original, asignación estable de UUID por tramo, referencias y revisiones, consentimiento y huella. Reconstruir el cuerpo de los puntos existentes y comprobar su huella antes de cada reintento. Conservar la sesión mientras la intención esté pendiente, o cancelar explícitamente la intención antes de borrarla. Tras confirmar, conservar el recibo. Si la reconstrucción difiere, requerir revisión y consentimiento de una nueva intención. Mantener captura y revisión local operativas sin el servicio.

I04 conserva las intenciones en IndexedDB v3. Un Blob de longitud conocida transporta los bytes verificados y admite gzip con respaldo identity dentro del límite. La interfaz de recorridos reintenta POST para recuperar el recibo y DELETE para conciliar una eliminación incierta.

El servicio local admite hasta ocho solicitudes activas y dos subidas observadas simultáneas. Para POST de recorridos observados aplica cinco segundos de inactividad de lectura y 225 segundos para leer el cuerpo. Una tercera subida activa puede devolver 503 y se puede reintentar conservando el mismo documento.
