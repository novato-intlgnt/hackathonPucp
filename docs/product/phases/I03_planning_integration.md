# I03 · Integración local de planificación histórica

**Cierre técnico local completado.** Planes guardados por rebaño, recuperación tras reinicio y reintento idempotente verificados con servicios locales. Se resolvieron los avisos npm. En la prueba hipotética a 128 kbps, la comparación grande agotó el timeout de cliente con y sin gzip.

La rama `integration/i03` reúne P02, P03, P09, F04 y SQLite v3. El frontend compilado emplea el proxy de origen común. P02 escucha en 8000 y el dominio en 8001, ambos en loopback. Preview en 4173 sirve para QA local. El dominio lee el NPZ fijado de M03@1 y conserva la huella de P02, la procedencia GFS y la evaluación persistida.

## Reproducción

1. Instalar el perfil `requirements-domain-geo.txt` con Python 3.15 y wheels. Para la suite científica usar también las dependencias del proyecto. Fijar `PASTOREO_REPLAY` al NPZ autorizado.
2. Ejecutar `python -m app.weather_api <NPZ> --port 8000` y `python -m app.herd_api --replay <NPZ> --database <SQLite-sintética-privada> --port 8001` desde la raíz. Usar ubicación ignorada y ruta absoluta para la base.
3. En `app/frontend`, ejecutar `npm ci`, `npm run build` y `npm run preview -- --port 4173`. La configuración real usa `/api` y `/domain-api`. El build de demo se verifica aparte con `vite build --mode demo --outDir <ruta-ignorada>`.
4. Ejecutar `npm run smoke:preview` y los scripts `smoke-i02-proxy.mjs` y `smoke-f04-proxy.mjs` con `I02_PORT=4173` y `F04_PORT=4173`. Ejecutar Vitest con `VITE_PASTOREO_TEST_API=http://127.0.0.1:8000/api` y Python con `python -m unittest discover -s tests`.

SHA-256 comprobado antes y después: `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Sin diferencias en `src/`, `train/` ni `experiments/` respecto de la base. Sin nuevas inferencias.

## Evidencia local

| Área | Resultado en Windows |
| --- | --- |
| Python con replay | 57 aprobadas antes y después del cambio HTTP. Incluye cálculo independiente sobre NPZ, casos sintéticos de cobertura y tiempo, migración desde v2 y transacciones. |
| Frontend | 36 Vitest con P02 real, TypeScript estricto, builds real y demo y smoke de preview. |
| Proxy integrado | Smokes I02 y F04, rutas, Host/Origin, límites de escritura, estados, Location, no-store, 201/200/409 y lectura por UUID. |
| Navegador | Chrome headless sin controlador MSW. Referencias sintéticas sembradas por HTTP, ocho alternativas, ventana de 24 instantes, grilla de 2.450 celdas, elección, guardado y apertura. |
| Persistencia | SQLite v3, `integrity_check=ok`, cero violaciones referenciales en la base de QA inspeccionada. Dos procesos nuevos, con y sin replay, recuperaron la misma evaluación y devolvieron el indicador de disponibilidad esperado. Un listener anterior había quedado activo al trasladar la base de QA. Se detuvo y se repitió el guardado y la consulta en el entorno verificado. |
| Dependencias | npm audit de producción reportó cero avisos. Auditoría completa reportó cuatro entradas, dos críticas, en el árbol de desarrollo. Uso local de `vitest run`, sin servidor de pruebas. La corrección mayor requiere verificar Vite/Vitest y CI conjuntamente. |

## Rendimiento

Benchmark P03 con replay residente: carga 385 ms y arrays de 20.697.600 B. Medianas del runner en caso pequeño y grande con geometría compartida: evaluación 7,35 y 507,97 ms, serialización 0,37 y 25,74 ms, HTTP 6,36 y 369,37 ms. El caso grande abarca ocho alternativas y 24 instantes. La traza de asignaciones de 6,53 MB excluye memoria nativa. Quedan escenarios de geometrías distintas y concurrencia.

En preview con Chrome y sin gzip de planificación, una pasada de ocho alternativas con pastura y recorrido transfirió 354.320 B. Las opciones estuvieron disponibles a los 862 ms, evaluación y render a los 827 ms, y grilla a los 108 ms. El smoke de ocho alternativas con pastura redujo el cuerpo de 268.545 B a 40.681 B con gzip, un 84,9 %. El smoke coteja igualdad exacta tras descomprimir, `Content-Length`, `Vary: Accept-Encoding`, `Cache-Control: no-store` y rechazo de gzip con `q=0`. Se reutilizó la negociación P02 y el proxy existente. Los resultados científicos y el contrato JSON son idénticos.

La evidencia privada está en `.local-runs/i03-evidence/`. Las capturas originales muestran resultados con grilla y guardado a 1280 × 900, consulta en escritorio, móvil 390 × 844, horizontal 844 × 390, tablet 820 × 1000 y texto al 200 % en tablet. Se comprobó ausencia de desborde horizontal y el enlace de salto. Quedan recorrido íntegro por teclado, lector de pantalla, zoom nativo, contraste de estados y hardware.

## Listado y recuperación

El planificador muestra planes por rebaño. Permite buscar por identificador cuando el rebaño está archivado. El listado pagina con cursor y presenta fecha de guardado, ventana y disponibilidad del snapshot. El detalle por UUID conserva la evaluación original. [Contrato](../backend/PLANNING_API.md)

La migración v4 agrega un índice sin reescribir planes. Las pruebas verificaron reversión transaccional, preservación del historial, cursores acotados al rebaño, empates de fecha, errores estructurados y recuperación con el replay ausente. Se verificaron integridad SQLite y claves foráneas tras reiniciar el listener.

En Chrome con preview compilado y servicios reales, QA descartó la primera respuesta al guardado tras recibirla del servidor. El listado vio una sola fila antes del reintento. El navegador reenvió el mismo cuerpo byte por byte con el mismo UUID y recibió 200 tras el 201 inicial. El listado actualizado conservó una fila. Se comprobó apertura, regreso y enlace directo. Evidencia ignorada en `.local-runs/i03-evidence/list-SbkUwo/`.

La medición del listado usó Windows 11, Intel i7-8650U (4 núcleos, 8 hilos), SQLite 3.53.4, 10 rebaños y resultados sintéticos de 18.680 B por plan. Con 31 repeticiones por caso y páginas de 20, las medianas de primera página y siguiente fueron 2,86 y 2,06 ms con 100 planes por rebaño, y 4,36 y 3,86 ms con 1.000. Los rangos intercuartílicos respectivos fueron 2,13–2,96, 1,97–2,20, 3,96–5,49 y 3,62–4,42 ms. `EXPLAIN QUERY PLAN` confirmó búsqueda por rebaño y límite de cursor sobre `plans_herd_date`. No hay consultas por elemento.

[Propuesta F05](../ROADMAP.md#f05--propuesta-para-revisión).

## Verificación de la ampliación

- Python 3.15.2: 58 pruebas aprobadas con el replay fijado. SHA-256 sin cambios. `src/`, `train/` y `experiments/` coinciden con la base de integración.
- Node 26.14.0 y npm 11.21.3: instalación limpia, 37 pruebas frontend, TypeScript y builds real y demo. Smokes de preview, I02 y F04 con servicios loopback y base sintética. Se registraron PIDs y se reinició solo el listener propio para recuperar planes sin replay.
- Vitest 5.1.2 sustituye 3.2.6, actualiza `@vitest/mocker` y retira tinypool. esbuild 0.28.2 usa el rango existente de Vite 7.3.8. Auditoría npm posterior a `npm ci`: cero avisos. CI conserva Ubuntu, Windows, macOS Intel y Apple Silicon. Las verificaciones nativas y CI remoto quedan pendientes.

### Motor y gzip

Windows 11, i7-8650U, Python 3.15.2, NumPy 2.5.5, Shapely 2.2.0 y GEOS 3.14.1. Cinco repeticiones por caso con replay residente, base sintética y calentamiento del motor. Medianas en ms. La dispersión Q1–Q3 y las mediciones de reglas, comparación y memoria Python se registran con `python tests/benchmark_planning.py`, ejecutado con `PYTHONPATH` apuntando a la raíz y `PASTOREO_REPLAY` al NPZ fijado. Evidencia local en `benchmark-extended.jsonl`.

| Escenario | Espacial | Extracción | Evaluación | JSON | Gzip | Descompresión | Guardado | HTTP | Tres solicitudes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 vértices, 1 alternativa, 1 instante | 1,3 | 0,7 | 4,3 | 0,2 | 0,06 | 0,05 | 12,2 | 7,0 | 32,1 |
| 100 vértices, 3 alternativas, 12 instantes, pasturas y recorridos | 57,3 | 27,7 | 341,3 | 7,5 | 0,93 | 0,36 | 106,0 | 291,6 | 448,8 |
| 2.000 vértices, 8 alternativas, 24 instantes, pastura compartida | 128,7 | 43,3 | 457,1 | 20,5 | 2,01 | 0,98 | 210,5 | 480,3 | 626,9 |
| 2.000 vértices, 8 alternativas, 24 instantes, pasturas distintas | 134,2 | 31,2 | 1.580,1 | 17,6 | 1,84 | 0,70 | 183,8 | 1.371,2 | 1.596,7 |
| 2.000 vértices, 8 alternativas, 24 instantes, pasturas y recorridos distintos | 139,6 | 36,1 | 1.475,7 | 31,6 | 4,11 | 1,72 | 222,8 | 1.153,2 | 1.513,0 |

Espacial y extracción miden una pastura y una ventana. Guardado incluye una reevaluación. Las tres solicitudes en paralelo fueron comparación, lectura de detalle y guardado, completadas por el listener serial. Las lecturas independientes que llegan durante una evaluación esperan a que termine. El presupuesto de 5 s es cooperativo y una llamada GEOS puede sobrepasarlo. El proxy espera 6,5 s y el cliente 8 s. Una conexión abandonada puede dejar trabajo en curso y una escritura ya persistida se recupera con el mismo UUID. En QA, el proxy real devolvió 503 a los 6.538 ms ante un upstream controlado sin respuesta. Cancelar otra solicitud y efectuar una lectura posterior consecutiva devolvió 200. La prueba del presupuesto cooperativo usa un deadline vencido, y la prueba de red a 128 kbps verificó el timeout desde el navegador.

El runner original de P03 con cinco repeticiones por árbol dio 142,2 ms en P03 y 168,6 ms en I03 para la evaluación grande, con respuesta de 276.596 B en ambos. El archivo `app/planning.py` es idéntico entre ramas. Los 349,90 y 507,97 ms anteriores no se reprodujeron con esta corrida, que no aísla carga del equipo ni variación de GEOS. No se atribuye una regresión causal.

El runner cotejó bytes descomprimidos y encabezados. Cuerpos HTTP antes y después, en bytes: 9.910 → 3.302 (pequeño), 236.466 → 45.882 (pastura compartida), 226.707 → 62.226 (pasturas distintas), 323.939 → 145.531 (pasturas y recorridos distintos), 48.558 → 20.921 (detalle en ese escenario) y 3.700 → 763 (listado). Una sola fila permanece por debajo del umbral de compresión.

### Conectividad controlada

Chrome headless con frontend compilado, CPU 4x, 150 ms de latencia emulada, caché de recursos del navegador habilitada y ancho de banda simétrico. Dos repeticiones por combinación; se modificó `Accept-Encoding` desde el depurador local. Se cronometró navegación hasta opciones de referencia y peticiones disparadas desde el navegador con timeout de 8 s. Tiempos en ms, rango de las dos observaciones.

| Perfil y codificación | Entrada y referencias | Evaluación pequeña | Evaluación grande | Guardado | Listado | Detalle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 128 kbps, gzip | 2091–2162 | 1010–1034 | timeout 2/2 | 1557–1603 | 184–189 | 1500–1506 |
| 128 kbps, identidad | 2116–2272 | 2313–2369 | timeout 2/2 | 3461–3467 | 282–284 | 3370 |
| 512 kbps, gzip | 1319–1358 | 370–403 | 2637–2638 | 543–546 | 173–187 | 501–505 |
| 512 kbps, identidad | 1148–1404 | 666 | 5743–5776 | 1001–1006 | 223–234 | 969–984 |
| 2 Mbps, gzip | 1248–1338 | 224–237 | 811–817 | 271–277 | 171–178 | 253–266 |
| 2 Mbps, identidad | 1095–1189 | 300–345 | 1632–1636 | 399–400 | 189–201 | 381 |

Datos en `list-0uxTK9/profiles.json`. Son perfiles hipotéticos y no mediciones de comunidades. El tamaño del listado varió al crear planes de prueba. Para referencia teórica, los 145.531 B del escenario grande del benchmark necesitan aproximadamente 9,1 s solo de transferencia a 128 kbps, mientras el cuerpo sin gzip de 323.939 B necesita 20,2 s. Los tiempos del navegador incluyen latencia, cálculo y transferencia, y usan un fixture distinto. El escenario grande a 128 kbps es una limitación reproducida.

La consulta de grilla T completa transfirió 26.105 B con gzip y 60.778 B en identidad. Rangos gzip e identidad, respectivamente: 1.778–1.784 y 3.936–3.943 ms a 128 kbps, 582–583 y 1.125–1.131 ms a 512 kbps, 270–280 y 424–425 ms a 2 Mbps. Las peticiones iniciales a grilla omitían parámetros obligatorios y devolvieron 422. La repetición corregida con `bbox` y `variables=T` está en `list-hvcMAF/profiles.json`. Abrir y renderizar las 2.450 celdas en el navegador sin limitación tomó 187 ms en una pasada, incluyendo espera de sondeo. La muestra histórica de 108 ms no tiene repeticiones bajo condiciones equivalentes para decidir un cambio de renderizador.

### Conflictos y accesibilidad

El navegador con servicios reales verificó revisiones ganadera y territorial obsoletas. El borrador retuvo la revisión elegida hasta consultar y confirmar la vigente. Una pastura archivada produjo el mensaje correspondiente. Un recorrido vinculado a otro rebaño mostró la incompatibilidad e impidió confirmar esa revisión. Las solicitudes desde el navegador verificaron además una referencia inexistente, `territory_link_conflict` y el mismo UUID con cuerpo distinto. Evidencia en `conflicts-run.txt` y captura `06-conflicto-archivo.png`.

La revisión visual incluyó 390 px de ancho, tablet y escritorio. La emulación de texto al 125 % y al 200 % verificó ausencia de desborde horizontal. El recorrido por teclado en Chrome headless completó referencias, borrador, recuperación de un error, límites, preferencias, evaluación, elección, guardado, listado y detalle. Se verificó el foco al entrar al detalle y al volver al encabezado del listado. Captura y evidencia en `list-wKHFTW/keyboard-list.png` y `keyboard-native.txt`. El recorrido posterior recuperó un plan de un rebaño archivado desde el formulario por UUID. Evidencia en `keyboard-archived.txt`. Se calcularon los contrastes de tokens usados por el listado. Texto sobre papel 13,79:1, control sobre papel 10,70:1, botón primario 11,67:1, anillo sobre papel 4,93:1 y estado de aviso 7,72:1. Quedan zoom nativo, lector de pantalla y hardware móvil.

## Git y cierre

Base `6faefe0`, I02 `b5015d5`, backend `cec8717`, frontend `2b49527`, main `697dcf8`, M04 `bad1ea3`. Merges locales `308be39` y `17a5c43`. Los conflictos en DELIVERY, STATUS, arquitectura y DOMAIN_API se resolvieron preservando resultados de ambos frentes y apuntando al contrato P03 canónico. Compresión `4444874`. Se actualizó Graphify en el worktree dedicado y se conservó el grafo previo del árbol frontend.

Commits locales de contrato y backend `562280a`, interfaz `c7d0698`, regresiones `0b1626a`, foco `fefb6cd` y `19cbad8`, búsqueda de archivados `f9ea17d`, dependencias `d6868d1` y rendimiento `726dc49`.

Impeccable guió la extensión del planificador con el sistema existente. Ponytail guió la reutilización de SQLite, proxy y negociación HTTP. `develop` integró `9334c3f` por fast-forward desde `6faefe0`. En ese árbol pasaron 58 pruebas Python con el replay autorizado, instalación npm limpia, 37 pruebas frontend, build real y smokes de preview, I02 y F04. En Chrome se repitió el guardado, reintento idempotente, listado y detalle. Se recuperaron dos planes tras reiniciar sin replay y SQLite pasó integridad y claves foráneas. Evidencia en `develop-9334c3f.txt` y `list-b52vlC/`. La apertura de 2.450 celdas tomó 119 ms en esta pasada. Los listeners de QA se cerraron.

`develop-frontend` y `develop-backend` se sincronizaron por fast-forward. Se conservaron los cambios locales de sus árboles. `main` permanece en `697dcf8`. El prompt y los artefactos de QA siguen excluidos. La revisión del equipo, validación con productores, hardware móvil, zoom nativo, lector de pantalla, CI remoto, verificación nativa macOS Intel, Apple Silicon y Linux, y meteorología operativa siguen pendientes. F05 queda preparada para revisión y requiere autorización propia antes de comenzar.
