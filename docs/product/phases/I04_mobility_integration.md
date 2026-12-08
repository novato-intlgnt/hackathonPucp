# I04 · Integración de movilidad y relieve

Estado parcial en `integration/i04`. La consolidación en develop queda pendiente de la aceptación técnica.

## Integración local

- Base `c1c2a33`, con `fbf6457` como ancestro. F05.3.1 `49254e1` y F05.3.2 `c4df699` se integraron mediante `7ff262b` y `6fe1c22`.
- Proxy `15951a1`. Acepta POST de colección y GET/DELETE de detalle. Aplica 3 MiB identity o 768 KiB gzip y reenvía Content-Encoding. El plazo total de 240 s es provisional hasta medir transferencia lenta y bloqueo de otras consultas.
- Serializador v1 `24e0fe9` con prueba `89351a1`. Usa el primer UUID de posición de cada tramo como ID de tramo, determinista en el espacio de IDs separado. Falta conectarlo a Outbox y verificar huella y equivalencia gzip/identity contra el backend real.
- La integración incorpora SQLite v5. IndexedDB sigue en v3. El diff de `src/`, `experiments/` y `train/` frente a develop está vacío. La referencia M03@1 sigue siendo `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Falta cotejar el artefacto privado y el replay autorizado.

## Pruebas ejecutadas

| Control | Antes | Después |
| --- | --- | --- |
| `python -m unittest discover -s tests -q` con venv y PYTHONPATH a src | 56 pasaron, 2 omitidas | 58 pasaron, 4 omitidas |
| `npm.cmd test` en app/frontend | 42 pasaron, 1 omitida | 43 pasaron, 1 omitida |
| `npm.cmd run build` | — | Build real correcto. JS inicial 100,69 kB gzip, chunk TerrainMap 299,25 kB gzip |
| `npm.cmd run typecheck` | — | Correcto tras incorporar el serializador |

## Pendiente para aceptación

- Outbox persistente, consentimiento y referencias, reintento byte a byte, conciliación y recibo.
- Listado y detalle paginados, visualización de recuperados en 2D/3D y eliminación local/remota.
- Chromium con P02 y SQLite sintética, pérdida de respuesta, dos pestañas, GPS sin servicios, reinicios, migraciones y actualización PWA con operaciones pendientes.
- Builds demo, smoke, QA, auditorías, replay y diagnóstico WinError 10053.
- Mediciones de transferencia, bloqueo del servidor, memoria y renderizado. Verificación de licencia, paquete offline y teléfonos físicos.

Para validar en hardware, usar una compilación servida por HTTPS autorizado, un teléfono de gama baja y otro de gama media, datos sintéticos de servidor y un recorrido de prueba consentido. Registrar permisos, precisión, memoria, batería, visibilidad exterior, suspensión y recuperación. Repetir en 2D y 3D y con red limitada. Mantener las coordenadas fuera del informe.

F05.4 queda propuesta como evaluación geométrica offline independiente del visor, con incertidumbre horizontal, antigüedad de posiciones, estados indeterminados cerca de límites, histéresis, permanencia y discontinuidades.
