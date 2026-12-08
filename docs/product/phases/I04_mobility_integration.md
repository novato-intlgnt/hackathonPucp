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

## Continuación ejecutiva

- `241b368` conecta el serializador con el Outbox v3 existente. Una operación conserva UUID, consentimiento, referencias y revisiones, versión del serializador, SHA-256, estado, intentos y recibo. Conserva los puntos en movilidad. El envío reconstruye y verifica los bytes, usa un Blob gzip de tamaño conocido y admite identity dentro del límite. El cliente no establece Content-Length. Web Locks ordena movilidad → Outbox y la eliminación local comprueba el estado bajo el mismo lock. La aplicación inicia transferencias por acción explícita.
- `7b4fa73` añade consentimiento, referencias, reintento, consulta paginada bajo demanda y borrados separados. Una eliminación remota incierta se conserva en Outbox y puede repetirse tras reabrir la vista. El detalle pide hasta 500 posiciones por página y conserva los puntos aislados.
- `0a5b00f` amplía QA de movilidad. `9fbf88d` guarda el estado de discrepancia de huella y conserva la protección si hubo un intento previo.

### Evidencia reproducible

- Se cotejó físicamente el SHA-256 del NPZ y se sirvió con `python -m app.weather_api <NPZ> --port 8000`. La suite `python -m unittest discover -s tests -q` con PASTOREO_REPLAY ejecutó 62 casos, 60 aprobados y dos benchmarks omitidos. Los cuatro casos de recorridos, incluidos ambos benchmarks, pasaron por separado con OBSERVED_BENCH=1 y OBSERVED_NETWORK=1. El diff científico indicado arriba sigue vacío.
- Vitest real con `VITE_PASTOREO_TEST_API=http://127.0.0.1:8000/api` aprobó 44 de 44. TypeScript, builds real y demo, smoke de preview y auditorías npm completa y de producción pasaron. El build medido quedó en 100,78 kB gzip iniciales y 299,25 kB gzip en TerrainMap.
- Iniciar `python -m app.herd_api --port 8001 --database <SQLite sintética nueva>`. Desde el worktree, usar F05_CHROME, F05_GPS=1 e I04_OBSERVED=1 con `node app/frontend/scripts/qa-offline.mjs` tras compilar. I04_TERRAIN=1 requiere compilar con el recorte GLO-30 privado ya preparado por F05.3.1.
- Chromium y preview reales verificaron captura sintética offline, pausa, reanudación, guardado, consentimiento, persistencia tras recargar, POST 201 gzip, descartar su respuesta en la frontera de fetch, una sola sesión en GET, POST 200 gzip e identity con idéntico recibo, GET de detalle, 2D y 3D, DELETE con respuesta descartada, repetición de DELETE tras recargar y borrado local separado. El proxy exige longitud y las solicitudes Blob se aceptaron sin fijarla desde JavaScript. El descarte en fetch reproduce la incertidumbre del cliente después de que la respuesta alcanzó Chromium.
- Capturas locales en `.local-runs/f05-offline/profile-UoO4sX/` relativas a este worktree. Archivos `i04-respuesta-incierta.png`, `i04-confirmado.png`, `i04-recuperado-2d.png`, `i04-recuperado-3d-movil.png` e `i04-recuperado-3d-escritorio.png`. WebGL de escritorio y móvil emulado.
- Se corrigió el reinicio del arnés Chromium al retirar el archivo de puerto de depuración de la instancia cerrada. El fallo observado fue ECONNREFUSED del puerto anterior. WinError 10053 sigue sin diagnóstico en esta fase.

### Mediciones sintéticas

| Posiciones | JSON B | Gzip B | Gzip ms | JSON y validación ms | HTTP y SQLite ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 360 | 83.088 | 23.298 | 3,0 | 14,4 | 45,9 |
| 2.880 | 662.924 | 183.413 | 24,3 | 85,0 | 191,7 |
| 5.760 | 1.325.706 | 366.354 | 43,2 | 154,3 | 842,6 |
| 6.000 | 1.380.872 | 381.490 | 202,7 | 726,3 | 1.855,3 |

A 6.000 posiciones, la subida directa controlada al backend tomó 23,853 s a 128 kbps, 5,962 s a 512 kbps y 1,527 s a 2 Mbps. La confirmación adicional fue 236,8, 316,8 y 186,5 ms respectivamente. Son muestras del arnés Python. Chromium midió 5,1, 146,5 y 278,7 ms para leer 360, 2.880 y 5.760 posiciones sintéticas en IndexedDB en una corrida. Falta medir distribución representativa y aislar la concurrencia del servidor serial. El timeout de 240 s del proxy sigue provisional.

### Pendiente para aceptación

- Interrupción real del socket de Chromium tras commit y durante subida, dos pestañas sincronizando el mismo recorrido, reinicio completo del navegador con operación observada pendiente y actualización del service worker con esa operación. La prueba PWA existente verifica espera, reinicio y conservación de borrador.
- Multipágina extensa en Chromium y matriz completa y repetida de tamaños y velocidades con tráfico de ganado y planificación en paralelo. Pendientes Firefox, Safari, contexto GPU físico y teléfonos de gama baja y media.
- Paquete topográfico offline pendiente de resolución de almacenamiento de derivados, integridad y presupuesto de cuota. Leaflet sigue disponible. Protocolo físico: usar HTTPS autorizado y SQLite sintética, medir precisión, memoria, batería, visibilidad, suspensión y recuperación en dos teléfonos y repetir en 2D, 3D y red limitada. Excluir coordenadas de los informes.
- F05.4 queda propuesta como evaluación geométrica offline independiente del visor, con incertidumbre horizontal, antigüedad de posiciones, estados indeterminados cerca de límites, histéresis, permanencia y discontinuidades.

I04 permanece en integration/i04. El cierre exige resolver las comprobaciones anteriores.
