# I04 · Integración de movilidad y relieve

Validación técnica local completada en Windows. Las limitaciones de despliegue y de compatibilidad se detallan al final.

## Integración local

- Base `c1c2a33`, con `fbf6457` como ancestro. F05.3.1 `49254e1` y F05.3.2 `c4df699` se integraron mediante `7ff262b` y `6fe1c22`.
- Proxy `15951a1`. Acepta POST de colección y GET/DELETE de detalle. Aplica 3 MiB identity o 768 KiB gzip y reenvía Content-Encoding. El plazo total de 240 s es provisional hasta medir transferencia lenta y bloqueo de otras consultas.
- Serializador v1 `24e0fe9` con prueba `89351a1`. Usa el primer UUID de posición de cada tramo como ID de tramo, determinista en el espacio de IDs separado. La continuación ejecutiva documenta su conexión y verificación.
- La integración incorpora SQLite v5. IndexedDB sigue en v3. El diff de `src/`, `experiments/` y `train/` frente a develop está vacío. La referencia M03@1 sigue siendo `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. El cotejo se registró en la continuación ejecutiva.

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

### Pendientes al iniciar la validación final

- Interrupción real del socket de Chromium tras commit y durante subida, dos pestañas sincronizando el mismo recorrido, reinicio completo del navegador con operación observada pendiente y actualización del service worker con esa operación. La prueba PWA existente verifica espera, reinicio y conservación de borrador.
- Multipágina extensa en Chromium y matriz completa y repetida de tamaños y velocidades con tráfico de ganado y planificación en paralelo. Pendientes Firefox, Safari, contexto GPU físico y teléfonos de gama baja y media.
- Paquete topográfico offline pendiente de resolución de almacenamiento de derivados, integridad y presupuesto de cuota. Leaflet sigue disponible. Protocolo físico: usar HTTPS autorizado y SQLite sintética, medir precisión, memoria, batería, visibilidad, suspensión y recuperación en dos teléfonos y repetir en 2D, 3D y red limitada. Excluir coordenadas de los informes.
- F05.4 queda propuesta como evaluación geométrica offline independiente del visor, con incertidumbre horizontal, antigüedad de posiciones, estados indeterminados cerca de límites, histéresis, permanencia y discontinuidades.

I04 permanece en integration/i04. El cierre exige resolver las comprobaciones anteriores.

## Validación final

- `4a9901f` acota el servidor de dominio a ocho solicitudes activas y dos subidas observadas. SQLite sigue usando conexiones independientes. Planificación conserva ejecución serial propia. El benchmark detectó que el servidor anterior retrasaba hasta unos 24 s incluso la consulta ganadera durante una subida de 6.000 puntos a 128 kbps. Con el cambio, en tres corridas de 6.000 puntos la consulta ganadera, territorial, recuperación de plan y comparación respondieron en 4–13 ms durante la subida.
- Se mantienen 5 s de inactividad de lectura en el backend. La lectura observada tiene un límite total de 225 s, el proxy 240 s y el navegador 245 s. A 128 kbps, el máximo identity de 3 MiB requiere unos 197 s antes de latencia y procesamiento. Los plazos escalonados dejan margen y mantienen acotado el uso del servicio. Se conserva gzip monolítico.
- `0fa552a` prueba un relay de QA fuera de producción que resetea el socket al subir parte del cuerpo y después de recibir el 201 sin entregarlo a Chromium. El primer corte no creó registros. El segundo dejó una sesión. El reintento después de reiniciar el backend recuperó el recibo original y la variante identity dio la misma huella. Chromium bloqueó la eliminación local con intención pendiente e incierta. Una segunda pestaña quedó excluida por Web Locks. No hubo envíos automáticos tras reabrir el mismo perfil y activar el trabajador nuevo. DELETE repetido después de recargar devolvió la confirmación.
- Chromium reconstruyó 6.000 posiciones exactas en 12 páginas de 500 y en tres tramos, incluido un punto aislado. Se comprobó 2D, 3D y rechazo 409 del reintento tardío tras DELETE. En una muestra, recuperación y primer dibujo 2D tomaron 672,3 ms y el heap JS total fue 27,2 MB. Preparación de ese fixture: serialización 2,9 ms, hash 11,6 ms, compresión 36 ms y 240.700 B gzip. POST local y recepción completa del recibo: 461,5 ms. Las lecturas IndexedDB de 360, 2.880, 5.760 y 6.000 muestras fueron 12,2, 72,9, 221,1 y 158,2 ms en una corrida separada.
- Evidencia Chromium en `.local-runs/f05-offline/profile-Dciqts/`, incluidas capturas `i04-extenso-2d.png` e `i04-extenso-3d.png`. El perfil `profile-r0qQal` incluye la ejecución combinada de Outbox ganadero y GPS. Repetir con `I04_PYTHON` y `PASTOREO_REPLAY` para iniciar y reiniciar SQLite sintética automáticamente en QA. Usar `F05_SYNC=1` para cubrir también Outbox ganadero.
- Windows reprodujo cierres de socket controlados y el caso Python de cuerpo truncado. El registro de esta sesión no contiene WinError 10053 como fallo inesperado. La causa y frecuencia históricas quedan indeterminadas.
- Firefox 162 pasó round-trip gzip, lectura y escritura IndexedDB, disponibilidad de Service Worker y geolocalización, y exclusión entre pestañas. Quedan el flujo PWA completo y WebGL en Firefox, Safari y hardware móvil. La medición física y la revisión del paquete topográfico offline quedan fuera de la consolidación local. F06 conserva el terreno offline como opción pendiente de permiso de almacenamiento de derivados y presupuesto de cuota. F05.4 conserva el alcance propuesto en este informe.

### Matriz final de transporte

Tres repeticiones por combinación. Mediana y extremos entre corchetes. Las cuatro consultas concurrentes de cada muestra devolvieron HTTP 200. Repetir con OBSERVED_BENCH=1, OBSERVED_NETWORK=1 e I04_MATRIX=1.

| Posiciones | kbps | Subida s | Confirmación posterior ms |
| ---: | ---: | ---: | ---: |
| 360 | 128 | 1.455 [1.454–1.456] | 35.1 [26.5–42.4] |
| 360 | 512 | 0.364 [0.364–0.364] | 31.0 [24.4–36.5] |
| 360 | 2000 | 0.094 [0.093–0.094] | 54.7 [35.2–55.4] |
| 2880 | 128 | 11.467 [11.463–11.468] | 108.4 [106.2–303.0] |
| 2880 | 512 | 2.866 [2.865–2.867] | 100.7 [97.9–101.5] |
| 2880 | 2000 | 0.734 [0.734–0.734] | 139.8 [135.0–202.5] |
| 5760 | 128 | 22.895 [22.893–22.897] | 277.3 [198.2–471.0] |
| 5760 | 512 | 5.723 [5.723–5.725] | 207.2 [205.2–250.6] |
| 5760 | 2000 | 1.466 [1.465–1.467] | 188.8 [188.4–188.8] |
| 6000 | 128 | 23.856 [23.850–23.898] | 236.1 [172.2–1122.5] |
| 6000 | 512 | 5.962 [5.961–5.962] | 176.5 [170.4–184.9] |
| 6000 | 2000 | 1.527 [1.527–1.528] | 252.5 [231.8–335.5] |

El salto previo de 5.760 a 6.000 no se reprodujo en siete repeticiones intercaladas. Validación mediana 100,0 vs. 104,5 ms y HTTP más SQLite 227,7 vs. 243,5 ms. Rangos de validación 91,8–119,8 y 98,6–150,8 ms. Rangos HTTP/SQLite 214,7–238,3 y 219,0–271,6 ms. La causa del valor histórico queda indeterminada.

El QA de cancelación confirmó que seleccionar un recorrido local durante la consulta remota aborta la señal de la consulta. El ensayo posterior volvió a recuperar las doce páginas sin duplicados. QA terreno registró 892 ms en escritorio y 250 ms para 12 cuadros de giro con WebGL por software.

Resultado local previo a consolidar: 62 casos Python con benchmarks habilitados, 44 Vitest con HTTP real, QA Chromium, QA Firefox parcial, TypeScript, builds real y demo, smoke y ambas auditorías aprobados.

### Consolidación local

`develop` y `develop-backend` avanzaron por fast-forward a `0d016bc`. Después se repitió la suite Python en el worktree de develop con replay y benchmarks habilitados. Pasaron los 62 casos. Sobre el mismo árbol Git se repitieron 44 pruebas Vitest con HTTP real, TypeScript y smoke. El diff científico frente a c1c2a33 sigue vacío.

Git rechazó el fast-forward de `develop-frontend` desde `49254e1` porque habría sobrescrito cambios locales en AGENTS.md, DELIVERY.md, STATUS.md, ROADMAP.md y DECISIONS.md. El árbol abierto y esos cambios quedaron preservados. main conserva `697dcf8`. No hubo push ni inicio de F05.4.
