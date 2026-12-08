# Cierre técnico de F05.2

Base común `3e9109f`, frontend auditado `1e3cfcd`, pruebas de cierre `8dfca73`. El ensayo se ejecutó en el worktree `integration/f05-2`, con servicios P02 y P09/P03 en loopback y SQLite sintético v4. P03 requiere iniciar el servicio de dominio con `--replay` para evaluar; P02 y P03 cargaron el mismo artefacto fijado.

- Chromium verificó pérdida de respuesta y conciliación con el cuerpo original, recuperación tras reinicio y actualización del worker, cuota antes del POST y al confirmar recibo, migración bloqueada y posterior preservación de borradores, revisión de conteo obsoleto, plan sin duplicados, exclusión entre pestañas y dependencia cancelable.
- Los conflictos de identidad y de rebaño archivado quedaron en estado de revisión. El ensayo cotejó UUID, bytes y número de intentos en la cola. El alta con identidad nueva recibió confirmación y el rebaño archivado conservó su historial.
- Firefox 161.0.1 en Windows verificó disponibilidad de Geolocation API en loopback, exclusión de Web Locks entre dos pestañas y liberación al cerrar la que mantenía el lock. Sin Web Locks, Outbox conserva el fallo cerrado. Safari y otros sistemas quedan pendientes de validación nativa.
- Python pasó 58 pruebas con el replay existente. El caso HTTP de 415 pasó 20 repeticiones dirigidas. El WinError 10053 previo sigue siendo una limitación de estabilidad con causa abierta. No se cambió el transporte ni se añadieron reintentos de prueba.
- SHA-256 del NPZ `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Los registros de QA, capturas y perfiles quedan en `.local-runs/`.

Reproducción en el frontend con el build real y los dos upstreams. Ejecutar `node scripts/qa-offline.mjs` con `F05_SYNC=1` y `F05_CHROME` apuntando al ejecutable. Ejecutar `node scripts/qa-firefox-locks.mjs` con `F05_FIREFOX` apuntando a Firefox.
