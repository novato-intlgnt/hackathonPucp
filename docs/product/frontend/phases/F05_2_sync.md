# F05.2 · Trabajo pendiente y conciliación

Implementación en `develop-frontend`, sobre F05.1 `3e9109f`. La integración de esta fase queda pendiente de QA y revisión. P08, P09 y P03 ya ofrecen los recibos requeridos. Se conserva SQLite v4.

## Matriz contractual

Las rutas se indican relativas a `/domain-api/v1`. 422 indica validación, 404 una referencia ausente, 409 conflicto o archivo y 5xx indisponibilidad o fallo de servicio. Recepción incierta permite repetir exactamente la solicitud. El estado vigente se consulta por GET.

| Operación | Método y ruta | Clave, revisión y dependencias | Validación, recibo y conciliación | Outbox |
| --- | --- | --- | --- | --- |
| Alta de rebaño | POST `/herds` | UUID de entidad por colección, sin revisión ni padre | Nombre y cantidad opcional absoluta. Entidad original, 201/200. Nombre distinto con la misma clave puede dar `id_conflict`. | Sí |
| Editar rebaño | PUT `/herds/{id}` | `operation_id` global, `base_version` entera, rebaño existente | Nombre editable. Revisión y entidad original, 200. Revisar detalle vigente ante conflicto. | En memoria |
| Archivar | PUT `/herds/{id}`, `/zones/{id}`, `/routes/{id}` | `operation_id` global y revisión vigente | Cambio exclusivo `archived:true`. Recibo original 200. Detalle sigue disponible. | En memoria |
| Conteo | POST `/herds/{id}/records` | UUID de evento global, rebaño confirmado, revisión entera | Total absoluto 0–2.147.483.647 y fecha observada con zona. Recibo `record,herd`, 201/200. Revisar revisión, archivo u orden observado. | Sí |
| Observación | POST `/herds/{id}/records` | UUID de evento global, rebaño confirmado, sin revisión | Texto de 1–1000 caracteres y fecha observada con zona. Recibo `record,herd`, 201/200. No incrementa revisión. | Sí |
| Alta de pastura | POST `/zones` | UUID de entidad por colección, sin revisión ni padre | Polygon WGS84 validado en servidor. Recibo territorial original 201/200. Editor admite un anillo de hasta 100 vértices. | Sí |
| Editar pastura | PUT `/zones/{id}` | `operation_id` global, revisión decimal opaca | Atributos o geometría. Recibo original 200. Consultar detalle vigente para revisar. | En memoria |
| Alta de recorrido | POST `/routes` | UUID por colección, vínculos opcionales activos | LineString WGS84 y vínculos. Recibo original 201/200. Revisar vínculos faltantes o archivados. | En memoria |
| Editar recorrido | PUT `/routes/{id}` | `operation_id` global, revisión decimal opaca, vínculos opcionales activos | Atributos, geometría o vínculos. Recibo original 200. Consultar detalle vigente para revisar. | En memoria |
| Guardar plan | POST `/plans` | UUID de plan, snapshot fijado, rebaño y zona vigentes, recorrido opcional | Una alternativa evaluada. Recibo de plan original 201/200. Si falla por revisión, revisar referencias y evaluar de nuevo antes de confirmar un nuevo UUID. | Sí |

## Contrato local

IndexedDB `pastoreo-real` y `pastoreo-demo` pasan a v2. Se agrega `outbox` con clave local UUID y se conserva `drafts` sin reescritura. El cliente anterior que pide v1 recibe un error de versión. Las conexiones actuales se cierran en `versionchange`. Una conexión bloqueante produce un aviso y permite repetir el acceso. El envío espera el evento `complete` de cada transacción.

El formato de operación v1 guarda UUID local e identidad contractual, tipo, referencia del padre si corresponde, cuerpo JSON exacto, dependencias locales, fecha de creación, intentos, fecha del intento, estado, ventana de reintento y fallo estructurado. El cuerpo guarda las revisiones y la hora observada originales. La ruta POST se deriva del tipo y de un UUID validado. El recibo local registra la identidad confirmada y el instante de verificación. El estado confirmado requiere un recibo coherente, con validación de la evaluación guardada en planes.

La confirmación del formulario persiste la intención antes del envío. Alta de rebaño ofrece además guardar para enviar después. Ajustes muestra los envíos y permite reintentar uno por vez. No existe disparador de escrituras al reconectar, al abrir la página o al activar el worker.

Pendiente o bloqueada puede pasar a enviando cuando se satisfacen las dependencias. Solo una operación sin intentos puede cancelarse. Enviando queda como resultado por confirmar si se pierde el proceso o falla el recibo local. La siguiente acción explícita repite los mismos bytes y UUID. 409 conserva el cuerpo como conflicto. La mayoría de 4xx quedan rechazados, mientras 408, 425, 429, 5xx y fallos de transporte o respuesta quedan inciertos. Hay un intento por acción y espera exponencial con jitter hasta 60 s, ampliada por `Retry-After`. El límite HTTP general sigue en 8 s.

Web Locks serializa lectura, persistencia y envío entre pestañas del mismo origen. Un cierre libera el lock y conserva la marca enviando. En un navegador sin Web Locks, el cliente informa el bloqueo y evita enviar. Las dependencias se validan por UUID de Outbox contra ausencias y ciclos. Los formularios solo materializan registros que ya disponen de una referencia y revisión contractual. La UI no crea un conteo para un alta pendiente.

Los reintentos invalidan consultas para que el estado vigente provenga de GET. En un conflicto de conteo se consulta el rebaño y se muestran los totales enviado y vigente. Al abrir el formulario el usuario revisa la intención y confirma un nuevo evento. Para el plan, se recuperan la alternativa y las preferencias como entradas revisables en el planificador. La reevaluación requiere el backend y su snapshot. El recibo histórico no se usa para actualizar una entidad vigente.

## Datos y operación

La cola es privada al perfil del navegador y no se cifra por aplicación. La demo no usa la cola real. El origen de despliegue sigue siendo estable y de un operador. No se guardan credenciales ni se registran cuerpos en logs de producción. La limpieza de copias opera en `drafts`. Las operaciones pendientes e inciertas carecen de expulsión automática. Se conserva el tope de 512 KiB de F05.1 para grillas y planes descargados. La estimación del navegador incluye shell y todos los almacenes. Sin presupuesto total validado todavía.

Se mantiene no-store y la verificación Host/Origin del backend. Los listeners de QA usan loopback. El service worker solo maneja el shell y conserva los filtros de F05.1. P07 y acceso multiusuario siguen condicionados. La evaluación grande a 128 kbps continúa limitada por los 8 s documentados en I03. Una respuesta resumida con detalle bajo demanda requeriría una propuesta contractual independiente.

## QA y alcance de revisión

Con frontend compilado, P02 y P09/P03 en 8000 y 8001, ejecutar en `app/frontend` `npm ci`, `npm run build` y `node scripts/qa-offline.mjs` con `F05_SYNC=1` y `F05_CHROME` apuntando a Chromium. La prueba simula pérdida de respuesta en la página después de recibir 201 de SQLite, actualiza service worker, reinicia el perfil y exige 200 con cuerpo idéntico. Usa registros sintéticos y guarda capturas bajo `.local-runs/f05-offline/`. La suite Vitest cubre identidad, serialización, payload recuperado, dependencias, clasificación y espera.

En Windows, F05.1 pasó 58 pruebas Python con replay, 37 Vitest con P02 real, build, smoke de preview, I02, F04 y QA offline de Chromium. F05.1 avanzó por fast-forward desde `c47f990` en el árbol local `integration/f05-1`, luego en develop y develop-backend. `9334c3f` es ancestro directo de `c47f990`. Los cambios previos de Graphify del árbol backend se conservaron. `main` sigue en `697dcf8`.

La investigación de WinError 10053 observó un aborto en `test_domain_http_mutations_and_territories` al esperar la respuesta 415. El mismo caso falló nuevamente en la cuarta de cinco ejecuciones focalizadas. Las otras cuatro pasaron. El listener enlaza puerto efímero, apaga con `shutdown`, espera al hilo y cierra el socket mediante el context manager. Python rechaza el tipo de contenido antes de leer el cuerpo de ese POST. El cierre con bytes pendientes es una hipótesis, sin causa confirmada. La corrida completa con las dependencias correctas pasó 58/58. El fallo observado sigue registrado y la suite carece de reintentos automáticos.

M03@1 cotejado con SHA-256 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Sin nuevas inferencias ni cambios en ciencia. Evidencia, cuerpos de prueba, perfiles y SQLite en rutas ignoradas. Impeccable orientó la extensión de Ajustes con controles existentes, mensajes de estado y recuperación. Ponytail guió el uso de IndexedDB y Web Locks nativos sin dependencia adicional. Se descartaron animación decorativa, navegación principal nueva y envío en segundo plano.

### Resultados reproducibles

Windows y Chromium verificaron altas de rebaño y pastura, conteo cero, observación y guardado de plan con backend real. El alta incierta se recuperó tras reiniciar el navegador y actualizar el worker. El plan incierto devolvió el recibo original al reenviar el mismo cuerpo, con una sola fila en el listado. Dos pestañas que intentaron enviar la misma alta generaron un POST. Un conteo con revisión obsoleta conservó el intento y mostró total enviado 4 y total vigente 0. Con cuota inyectada antes de persistir, se mostró el error y se observaron cero POST. Las pruebas frontend pasaron 41/41 con P02 real. Build real y demo y auditoría npm sin avisos.

La segunda pestaña bloqueó deliberadamente la migración v1, recibió `versionchange` y al cerrar permitió reabrir con los cuatro registros sintéticos preservados. La inyección de aborto y cuota al guardar el recibo local dejó el alta por confirmar. El reintento recuperó el registro ya confirmado por el backend. Se canceló una intención aún sin envío y con dependencia ausente. El backend devolvió 404 al buscar esa alta.

La prueba de procesos propios comprobó 503 de proxy con ambos servicios detenidos, catálogo disponible con solo P02 y lectura y reintento del plan con solo dominio reiniciado sin replay. El mismo UUID de plan con otro cuerpo y un nuevo evento para un rebaño archivado devolvieron 409. SQLite v4 conservó un plan y dos eventos en la base de QA aislada. `integrity_check` dio `ok` y `foreign_key_check` salió vacío. El runner local y la base sintética quedaron en `.local-runs/f05-sync-1856cda1/`.

Evidencia sintética en `.local-runs/f05-offline/profile-Vmy5Sm/`. Incluye preparación offline, trabajo pendiente en móvil, horizontal y tablet, texto al 125 % y 200 %, resultado incierto, recuperación, confirmación, cuota, dependencia bloqueada y revisión de conflicto. Las vistas son emulación de Chromium. La ampliación del texto motivó limitar el ancho proporcional de la navegación lateral y mantener una sola columna de operaciones.

| Muestras IndexedDB | JSON de las filas | Escritura por lote Q1/mediana/Q3 (ms) | Lectura Q1/mediana/Q3 (ms) |
| --- | ---: | ---: | ---: |
| 10 | 2.941 B | 1,7 / 1,9 / 2,4 | 0,7 / 0,8 / 0,9 |
| 100 | 29.401 B | 15,3 / 17,0 / 18,8 | 1,9 / 3,0 / 3,1 |
| 1.000 | 294.001 B | 177,6 / 201,5 / 214,9 | 23,0 / 29,3 / 32,7 |

Siete repeticiones por tamaño. La escritura es una transacción y la lectura recupera el almacén completo. Los bytes representan JSON sin overhead de IndexedDB. Mil altas pequeñas ocuparon unos 287 KiB serializados, por debajo de una copia histórica máxima de 512 KiB. El shell real sumó 591.070 B sin gzip en esa corrida frente a 577.382 B de F05.1. El JS inicial compilado fue 313,07 kB y 100,60 kB gzip. La conciliación tras reiniciar y actualizar obtuvo confirmación visible en 64 ms en loopback, incluido el sondeo del DOM.

Cinco altas HTTP pequeñas por perfil, latencia de 150 ms y CPU 4×. Q1/mediana/Q3 en ms: 267,5/291,7/294,6 a 128 kbps, 228,7/234,2/237,0 a 512 kbps y 208,3/231,8/239,5 a 2 Mbps. Son mediciones hipotéticas del POST y su lectura de respuesta. La evaluación grande se rige por el perfil separado de I03. Consumo de memoria y presupuesto total por operador siguen abiertos.

### Integración propuesta

Mantener F05.2 en frontend hasta la revisión y el cierre de comprobaciones pendientes. Quedan los recorridos completos de archivo e identidad desde la cola, compatibilidad nativa Firefox/Safari, macOS Intel/Apple Silicon y Linux, lector de pantalla, zoom nativo y hardware móvil. Al reanudar offline, el formulario de conteo u observación requiere el detalle vigente en la sesión. El formulario de alta permite preparación offline desde el shell sin ese requisito. Los estados y cuerpos pendientes se conservan al volver a abrir Ajustes.

Commits de implementación y QA. Migración `1e0ea79`, contrato `8e551e7`, motor `92b989d`, flujos `b93d4fc`, interfaz y revisión `a8b323a`, endurecimiento `421576e` y `81d1fde`, QA `6bffa08` y `413ffce`, migración bloqueada y ampliación de texto `6fcdb90`. Graphify se actualizó localmente y se preservó una copia ignorada del estado previo.

Propuesta para F05.3: evaluar coordinación en navegadores objetivo y capacidad de almacenamiento con datos representativos antes de ampliar las mutaciones. GPS y geocercas requieren autorización independiente.
