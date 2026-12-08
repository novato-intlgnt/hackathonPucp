# F05.3 · Ubicación y registro territorial local

Recorridos, dentro de Mi rebaño, ofrece ubicación puntual, registro en primer plano, pausa, reanudación, recuperación, revisión y eliminación. El panel funciona con el shell PWA y su almacenamiento local aunque fallen P02 y P09/P03. La ubicación corresponde al dispositivo. Una posición fuera de cobertura meteorológica sigue siendo utilizable para un recorrido local. Manuales, planes y recorridos observados mantienen sus propios contratos.

## Permiso, consentimiento y operación

«Mi ubicación» solicita una lectura temporal y la mantiene en memoria. «Iniciar recorrido» comunica la retención y abre una sesión local. El permiso del navegador rige ambos casos y puede revocarse en sus ajustes. Los puntos se conservan hasta su eliminación explícita, limpieza del perfil o expulsión por el navegador. El borrado elimina atómicamente los puntos y metadatos de la sesión local. IndexedDB pertenece al perfil y al origen y la aplicación no aporta cifrado. No hay telemetría de ubicación, peticiones de teselas, sincronización de sesiones ni asociación automática a animales.

Servir directamente en HTTPS o desde loopback. En un teléfono, localhost es el teléfono. Para QA desde hardware, usar un proxy TLS en una red privada, con un certificado de confianza en el dispositivo, acceso restringido a los equipos autorizados y un origen estable. Servir el build y reenviar solo las rutas y métodos conocidos al proxy de la aplicación, que conserva las validaciones de Host y Origin y usa P02 y dominio en loopback. Mantener los puertos 8000/8001 privados. Para el primer piloto usar la página de nivel superior con `Permissions-Policy: geolocation=(self)` donde el navegador la aplique. Un iframe de otro origen necesita una política que permita el origen y el atributo `allow="geolocation"`, además del permiso del navegador. El procedimiento móvil HTTPS está diseñado y queda por ejecutar en hardware. [Geolocation W3C](https://www.w3.org/TR/2026/REC-geolocation-20260324/) · [Permissions Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Permissions-Policy/geolocation)

El navegador puede obtener la posición desde sensores u otras fuentes y puede fallar offline. La aplicación distingue carencia de API o contexto seguro, permiso sin solicitar, búsqueda, concesión con lectura, denegación, timeout, adquisición fallida, ubicación antigua y baja precisión. `watchPosition` solo vive durante una sesión activa y se limpia al pausar, finalizar, perder señal, salir de la vista o pasar a segundo plano. Pestañas ocultas, suspensión, bloqueo, cierre y reinicio pueden interrumpir la captura. Una sesión activa recuperada se presenta como interrumpida y reanudar requiere acción explícita. El service worker conserva el shell.

## Contrato local v1

Cada punto usa UUID, fuente declarada `device_geolocation`, coordenadas WGS84 `[longitud, latitud]`, adquisición y recepción en milisegundos UTC, precisión horizontal en metros y, cuando el dispositivo los ofrece, altitud, precisión vertical, velocidad en m/s y rumbo en grados. Se validan rangos y finitud y se preservan los valores cero y nulos. Los tiempos se presentan en Lima. Leaflet recibe `[latitud, longitud]` en el adaptador de mapa. El círculo muestra un radio de precisión estimado.

La lectura puntual y el registro solicitan alta precisión, caché con antigüedad máxima cero y timeout de adquisición de 20 s. Se marcan antiguas las posiciones con más de 30 s y se admiten al recorrido solo las de precisión horizontal indicada de hasta 50 m. Se omiten tiempos duplicados, fuera de orden o con más de 5 s en el futuro. Se confirma como máximo un punto cada 5 s, en una transacción por muestra. Durante la escritura, callbacks adicionales pueden omitirse. La API no garantiza intervalos y la alta precisión puede elevar el consumo energético. Los umbrales son iniciales para datos sintéticos y requieren validación de campo. No se conserva un historial de lecturas de baja calidad.

Pausa, reanudación o recuperación crean una discontinuidad. Tras un minuto sin puntos utilizables, la adquisición se interrumpe. Para saltos superiores a 12 m/s después de descontar ambos radios reportados, se inicia un nuevo tramo y se conserva la observación. La distancia suma Haversine con radio 6.371 km entre vecinos del mismo tramo. Derivada en memoria como MultiLineString, conserva separación y deja los tramos de un punto como marcadores. Los datos originales no se simplifican ni se interpolan. Se muestran duración transcurrida al finalizar, tiempo entre puntos del mismo tramo y pausas explícitas.

Estados persistibles: activa, pausada, interrumpida, finalizada para revisión y guardada localmente. Una sesión activa abandonada pasa a interrumpida al recuperar la vista. El mapa admite centrado y ajuste completos por petición explícita. Se conserva la exploración manual mientras llegan posiciones.

IndexedDB v3 añade `mobility` y conserva `drafts` y `outbox` en las bases separadas de real y demo. La clave compuesta sesión/adquisición ordena los puntos. Los metadatos viven en una fila reservada de tiempo cero, con índice por estado; la geometría se calcula a partir de puntos con clave positiva. Un Web Lock por perfil de aplicación cubre escritura y recuperación entre pestañas. Si falta espacio, el registro se detiene y conserva transacciones confirmadas. Tope inicial de 20 sesiones y 6.000 puntos por sesión, sin expulsión automática. Los límites operativos son independientes de la cuota de almacenamiento del navegador.

## Contrato remoto y F05.4

P09 limita cada geometría a 2.000 posiciones y 128 KiB. El editor manual admite hasta 100 vértices. Se propone una entidad remota propia en `develop-backend` (`4c09d1c`, `OBSERVED_ROUTE_API.md`). Su revisión debe fijar tamaño, retención, referencia opcional y semántica de conciliación antes de exponer un endpoint. Por ahora el botón Guardar recorrido local confirma el estado del navegador. SQLite v4 conserva el contrato actual.

Para F05.4, evaluar pertenencia con incertidumbre y un resultado indeterminado junto a límites. Las pruebas deberán cubrir posiciones antiguas, histéresis, permanencia temporal, falsos cruces y discontinuidades. Las alertas y su política de retención esperan autorización propia.

## Evidencia y apertura de revisión

- F05.2 se cerró en `integration/f05-2` y avanzó por fast-forward a `develop` y ambos frentes en `d1e735c`. [Auditoría de cierre](F05_2_acceptance.md)
- Windows. 58 pruebas Python con el replay autorizado, 43 Vitest incluyendo HTTP real, TypeScript, builds real y demo, smoke de preview y auditoría npm con cero vulnerabilidades. SHA-256 M03@1 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. SQLite v4 dio `integrity_check = ok` y `foreign_key_check` vacío durante el cierre de Outbox.
- Con el build real, ejecutar `node scripts/qa-offline.mjs` con `F05_GPS=1` y `F05_CHROME` apuntando a Chromium. El proveedor sintético verifica ausencia de solicitud automática, denegación, timeout, antigüedad, precisión, ubicación fuera del dominio meteorológico, inicio, pausa, reanudación, recuperación tras perder el documento, aborto por cuota, revisión y borrado. La prueba migra una base v2 con recibo y borrador, y actualiza el service worker. Host de prueba en loopback. Capturas en `.local-runs/f05-offline/`, con móvil, horizontal, tablet, texto 125 % y 200 %.
- El ensayo combinado añadió `F05_SYNC=1`, P02 y P09/P03 en loopback y una SQLite sintética nueva con el replay autorizado. Un intento con la SQLite reutilizada excedió la primera página de referencias del planificador. El ensayo con base nueva completó conciliación, conflictos, región sin teselas y movilidad offline. Capturas de la última corrida combinada en `.local-runs/f05-offline/profile-jsLcfZ/`.
- Firefox 161.0.1 comprobó acceso a la API y exclusión de Web Locks entre pestañas. Faltan la validación GPS física, Safari, sistemas distintos de Windows, lector de pantalla y zoom nativo. El público, la exposición al sol y la operación rural se mantienen como hipótesis.
- Impeccable guio la ampliación del flujo operativo y el uso de estados textuales, controles existentes y foco visible. Mobile Native guio tamaños táctiles y comprobaciones de ancho. Ponytail guio el uso de IndexedDB, Web Locks y Leaflet existentes. Se descartaron nuevas librerías, animaciones, gestos y caché de terreno por falta de necesidad para registrar en 2D.

| Puntos sintéticos | JSON de filas | GeoJSON derivado | Escritura individual media | Lote restante | Lectura |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 360 | 121.075 B | 6.079 B | 0,4 ms | 23,6 ms | 4,1 ms |
| 2.880 | 967.236 B | 48.360 B | 0,5 ms | 207,4 ms | 24,7 ms |
| 5.760 | 1.934.275 B | 96.679 B | 0,7 ms | 1.061,6 ms | 81,9 ms |

Una corrida Chromium de escritorio. Equivalen a 0,5, 4 y 8 h a intervalos de 5 s. La media individual corresponde a las primeras 10 transacciones de cada tamaño. La columna de filas incluye metadatos de una sesión. Veinte sesiones de ocho horas sumarían unos 39 MB de JSON, antes de índices y almacenamiento interno. Recuperar tres puntos desde la UI tomó 56 ms con sondeo del DOM. JS inicial 100,69 kB gzip frente a 100,60 kB de F05.2. Shell 605.221 B frente a 591.070 B declarados en F05.2. Los 201,5 ms de F05.2 corresponden a un lote de 1.000 altas pequeñas. Falta estimar la cuota por perfil en los dispositivos objetivo y medir CPU, memoria, batería y renderizado prolongado.

F05.3 queda en `develop-frontend` para revisión. Contrato local `c5aebd4`, almacenamiento `c13eef6`, captura y revisión `15f39fa`, laboratorio `0e06a51`, pruebas `fe14c55`. `integration/f05-3-review` reúne el frontend y el documento de contrato propuesto en backend. `develop` conserva el cierre de F05.2 y `main` permanece en `697dcf8`. El prototipo de relieve y su puerta de campo tienen un [informe independiente](F05_3_terrain.md).

## Cierre técnico local de F05.3

Revisión de 3dffff2 en Windows con Chromium y bases sintéticas nuevas. P02 y P09/P03 se sirvieron en loopback con el replay M03@1 autorizado, SHA-256 dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f, confirmado antes y después. La suite Python pasó 58 casos sin omisiones al repetirla. El primer intento registró WinError 10053 en la prueba del proxy. Pasaron 43 casos Vitest con replay HTTP, TypeScript, builds real y demo, smoke de preview y auditoría npm con cero vulnerabilidades.

El QA combinado de Chromium verificó la migración de IndexedDB, recuperación de borradores y sesiones, conciliación de Outbox, conflictos, caché PWA, permiso, timeout, calidad, pausa, discontinuidades, cuota y borrado. El shell tomó 1.660 ms, la apertura offline 406 ms y la recuperación del recorrido con DOM 79 ms. El perfil sintético local es profile-5iAnNO. Falta validación física GPS, incluida la operación en campo.

## Regresión de referencias en SQLite reutilizada

F05.3 está consolidada en develop desde fbf6457. El fallo anterior estaba en el QA, que esperaba encontrar cada UUID en la primera página. El selector ya ofrecía Más opciones y preservaba la selección al navegar. El QA ahora recorre las páginas de los controles de rebaño, pastura y recorrido antes de evaluar. F05_PAGINATION=1 exige que los tres registros queden fuera de la primera página.

Se probó sobre una copia SQLite del QA F05.2, con 45 filas sintéticas adicionales por colección y los servicios P02 y P09/P03 activos. Se seleccionaron rebaño en página 4, pastura en página 3 y recorrido en página 3. Pasaron evaluación, conciliación, conflicto y archivo, cacheo PWA, recuperación offline, GPS sintético, cuota y borrado. Suite Python 58/58 con el replay autorizado. En Vitest pasaron 42 casos y se omitió el caso HTTP de activación optativa. La copia y las capturas de Chromium quedan en .local-runs, perfil profile-jUv9nK. La validación GPS física sigue pendiente.
