# F05.1 · Aplicación y trabajo local

**Integrada localmente en `3e9109f`.** La auditoría de entrada a F05.2 repitió las verificaciones críticas en un árbol dedicado antes del fast-forward de develop y develop-backend. [Cierre y evidencias](F05_2_sync.md#qa-y-alcance-de-revisión)

Base I03: `c47f990` en `develop-frontend`. Alcance de un operador en un origen estable. P03 conserva su alcance original.

## Capacidades

| Situación | Disponible | Depende del servicio |
| --- | --- | --- |
| Internet caído, loopback disponible | Rutas, meteorología histórica y planificación | Teselas externas, cuya ausencia debe indicarse |
| P02 detenido | Dominio y planes existentes si el dominio responde | Consultas meteorológicas nuevas |
| P03 detenido | Meteorología si P02 responde | Evaluación, guardado y verificación de revisiones |
| Ambos detenidos | Shell preparado y trabajo guardado explícitamente en el origen | Consultas y escrituras remotas |
| Snapshot ausente | Detalle histórico si SQLite responde | Reevaluación con el snapshot solicitado |

React Router usa navegación local. TanStack Query conserva sus consultas en memoria. Leaflet y las capas propias son recursos de la aplicación. Las teselas externas requieren conectividad separada. React sigue consumiendo los contratos existentes a través del proxy. SQLite v4 conserva la autoridad sobre planes y revisiones.

## Decisión

Service worker propio con inventario generado por Vite. Workbox ofrece estrategias y pruebas maduras a cambio de otro runtime. vite-plugin-pwa automatiza integración, manifest y registro, con una superficie de configuración adicional. El inventario estático y un único fallback de navegación permiten aplicar una lista explícita de recursos sin dependencias nuevas.

IndexedDB nativo es la base para persistencia explícita. idb reduce código de transacciones y Dexie facilita índices y consultas complejas. Reevaluar si el esquema crece. La caché del shell no admite API, mutaciones ni teselas externas. Los orígenes real y demo deben usar puertos o nombres distintos.

El teléfono interpreta localhost como el propio teléfono. QA móvil requiere un origen HTTPS controlado que mantenga los upstreams privados y las comprobaciones del proxy. Preview sirve para QA local. [Contexto seguro y ciclo de vida](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API/Using_Service_Workers).

## Estado

Implementación en `develop-frontend`, pendiente de revisión y de completar la matriz de ciclo de vida.

## Contrato local

IndexedDB `pastoreo-real` y `pastoreo-demo`, versión 1. El almacén `drafts` usa clave `slot`. Una escritura se confirma al completar la transacción. El cierre ante `versionchange` permite futuras migraciones. Una migración debe preservar slots anteriores y bloquear cambios incompatibles en pestañas antiguas.

| Entrada | Clave y contenido | Retención |
| --- | --- | --- |
| Borrador | Formulario y, cuando existe, ID de entidad. UUID local, fecha, esquema, campos, referencias y revisiones originales | Hasta borrado o reemplazo explícito. Crear una copia no registra una entidad |
| Punto histórico | `weather:reference`. Un punto y una hora, catálogo, ubicación, unidades y valores físicos | Una selección reemplazable. Fecha válida y fecha de copia se muestran por separado |
| Grilla histórica | `weather:grid`. Un instante con las cuatro variables, ejes, máscaras, bbox, unidades y procedencia | Una selección reemplazable. Límite de 512 KiB por copia. Sin teselas almacenadas |
| Plan histórico | `plan:<uuid>`, detalle P03 original evaluado, fecha de copia y versión del formato | Hasta borrado explícito. Límite de 512 KiB por copia. La disponibilidad actual del snapshot se consulta al servidor |

Las copias quedan en el perfil del navegador y no están cifradas por IndexedDB. Cualquier persona con acceso al perfil o script con acceso al origen podría leerlas. Ajustes abre y elimina copias de ese origen. El navegador puede expulsarlas y sus estimaciones de espacio incluyen el shell. La eliminación termina en IndexedDB y no toca SQLite. El modo real y la demo usan orígenes distintos en QA, por omisión 5173 y 5174. Para perfiles que reutilizaron un puerto entre modos, retirar el registro de servicio obsoleto desde el inspector, preservando IndexedDB.

El service worker instala una lista cerrada de recursos versionada por contenido. Si falla la preparación, borra su caché incompleta y la versión activa conserva su shell. Tras una instalación correcta espera hasta que se cierran las pestañas anteriores. Ajustes indica si hay una actualización pendiente. La activación retira exclusivamente cachés de shell antiguas. Al servir una ruta de React Router conserva HTML y chunks de la misma versión. La caché nunca contiene respuestas P02/P03, POST ni recursos de terceros. Las respuestas no-store y las comprobaciones del proxy continúan vigentes.

Se midieron una copia de grilla de **208.479 B JSON** y un shell de **577.359 B** de cuerpos sin comprimir. El JS inicial mide 296,25 kB y 95,17 kB gzip en el build. El chunk diferido de Leaflet mide 153,29 kB y 44,69 kB gzip. JSON es una aproximación al tamaño de una copia y excluye índices y metadatos de IndexedDB. Dos slots para meteorología evitan almacenar todos los instantes. Los planes se seleccionan por UUID. No se fija una cuota universal ni se pide almacenamiento persistente.

La copia de un borrador territorial de edición conserva la revisión original. Su editor necesita volver a consultar la entidad en una nueva sesión. El alta territorial permite trabajar con coordenadas sin recuperar una edición existente. El planificador conserva campos, ventanas y referencias, y necesita catálogo y servicios para evaluar. Sus reintentos de resultado incierto conservan UUID y cuerpo en la sesión conforme a I03.

## QA y límites

Preparar `npm ci` y `npm run build` bajo `app/frontend`. Configurar `F05_CHROME` con el binario de Chromium y ejecutar desde la raíz `node app/frontend/scripts/qa-offline.mjs`. El script utiliza un perfil sintético por ejecución, preview loopback y captura ignorada. Los perfiles hipotéticos usan `F05_KBPS` con 128, 512 o 2000, latencia de 150 ms y CPU 4×. La preparación mide hasta control del worker y formulario visible, y el guardado hasta su anuncio. La limitación CDP de la página no garantiza que las solicitudes internas del worker se limiten de la misma forma. Los perfiles no representan mediciones de campo.

Verificación Windows con Node 26.14.0, npm 11.21.3 y Vite 7.3.8. Instalación limpia y auditoría con cero avisos, TypeScript estricto, builds real y demo, 37 Vitest con P02 real y smokes de preview, I02 y F04. QA integrado usó P02/P03 loopback, SQLite sintética y replay autorizado. Chrome comprobó el 201/200 con el mismo cuerpo ante respuesta perdida, apertura por UUID, copia offline del plan, copia de grilla y visualización sin teselas. SQLite recuperó dos planes tras reiniciar el dominio sin replay y pasó integridad y claves foráneas.

El SHA-256 del replay se cotejó con `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. `src/`, `train/` y `experiments/` coinciden con la base. La suite Python ejecutó 58 pruebas en esta rama, con 57 aprobadas y un aborto de socket WinError 10053. Dos corridas abortaron en casos HTTP distintos. El árbol I03 pasó 58 con el mismo replay. Los smokes del proxy y la recuperación SQLite pasaron en esta rama. Queda confirmar la estabilidad de la suite completa.

La repetición posterior pasó las **58 pruebas Python** en esta rama. La aceptación conserva el antecedente de WinError 10053 en dos corridas HTTP y el resultado positivo de la base.

| Perfil hipotético | Primera apertura y control del shell | Guardado local | Recarga y recuperación offline |
| --- | ---: | ---: | ---: |
| 128 kbps | 8.288 [7.839–8.737] | 203 [193–212] | 741 [721–761] |
| 512 kbps | 3.484 [3.428–3.539] | 223 [215–230] | 748 [722–774] |
| 2 Mbps | 1.951 [1.949–1.953] | 192 [186–197] | 706 [696–715] |

Mediana redondeada y rango en ms, dos perfiles nuevos por velocidad, Windows 11 y Chrome headless. Estas seis pasadas usaron un shell de 577.037 B. Una prueba adicional con la compilación final y sin limitación midió 554 ms de preparación, 121 ms de guardado y 397 ms para recarga y recuperación. Son tiempos observados por el script con sondeo del DOM, no tiempos aislados de transacción. El presupuesto de transferencia teórico de la grilla de 208.479 B en identidad sería de 13,0 s a 128 kbps. El navegador integrado transfirió 123.365 B con gzip en loopback, sin medir la grilla bajo cada perfil.

Chrome comprobó una actualización en espera con cachés coexistentes, cerró el navegador y reinició el mismo perfil con preview detenido. La versión nueva activó su caché, retiró la anterior y recuperó el borrador. Se forzó cuota baja por CDP y se comprobó conservación de la copia anterior. El flujo también recuperó alternativas del planificador y coordenadas de una pastura, y listó copias en Ajustes sin servicios.

Capturas sintéticas en `.local-runs/f05-offline/`: `borrador-recuperado.png`, `ajustes-offline.png`, `cuota-insuficiente.png` y, en `qa-mfCP5v/`, `06-plan-offline.png`, `07-grilla-offline.png`, `08-punto-offline.png`, móvil vertical/horizontal, tablet y texto ampliado al 200 %. El recorrido de regresión comprobó salto al contenido y foco inicial con teclado. Pendientes instalación en dispositivo, zoom nativo, lector de pantalla, Firefox/Safari, CI remoto, evicción real, reinicio del equipo y primera migración sobre un esquema anterior cuando se defina la v2. El alcance de plataforma de desarrollo conserva Windows, Linux y macOS Intel/Apple Silicon. La ejecución local de F05.1 se comprobó únicamente en Windows.

Impeccable orientó las acciones dentro de formularios y Ajustes, Mobile Native el uso de controles nativos y zoom, y Ponytail la elección de APIs nativas. Se reutilizaron tipografía, paleta e icono Mountain de Lucide. Se descartaron animación añadida, nuevas pantallas de navegación y librerías de almacenamiento equivalentes. El público altoandino, el uso en exteriores y los dispositivos económicos siguen siendo hipótesis de diseño.

I03 constató que una comparación grande supera los 8 s a 128 kbps. Un cuerpo gzip de 145.531 B requiere 9,1 s de transferencia ideal. Esta entrega conserva los presupuestos HTTP. La copia histórica y la reducción voluntaria de alternativas permiten usar resultados anteriores o acotar solicitudes. La entrega bajo demanda de una evaluación completa requeriría un contrato backend separado. El acceso multiusuario y P07 siguen condicionados.

Commits locales de shell `1b30294`, persistencia e interfaz `5c0fd9b` y QA `fdb1943` y `dee4251`. Graphify se actualizó en el árbol que ya tenía cambios locales del grafo y estos quedan fuera de los commits selectivos. Los cambios quedan en `develop-frontend`. `develop` y `develop-backend` permanecen en `c47f990`, `main` en `697dcf8`. A la espera de revisión del equipo y de autorización propia para F05.2.

## Propuesta F05.2

1. Definir un outbox versionado, separado del borrador, antes de habilitar el primer envío. Cada operación conserva UUID, cuerpo, revisión base, dependencias y estado. Probar recuperación tras cierre y resultado incierto.
2. Autorizar una cola en primer plano con inicio explícito, backoff acotado y recibo verificable. Ante conflicto, conservar el cuerpo original, consultar revisión nueva y confirmar por separado cualquier operación nueva. El reintento repite UUID y cuerpo. Deduplicar en el servidor. Permitir cancelar operaciones todavía sin envío. Una recepción incierta se concilia por recibo.
3. Evaluar Background Sync después de verificar disponibilidad en navegadores objetivo. La vía de primer plano debe seguir disponible.
4. GPS requiere HTTPS, permiso, precisión, fecha y medición de batería. Geocercas requieren tolerancia a incertidumbre y falsos cruces, y validación independiente en primer plano. i18n requiere catálogo, formatos y plurales. Validar variantes y traducciones quechuas con hablantes antes de incorporarlas.
