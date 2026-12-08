# I03 · Integración local de planificación histórica

Estado en revisión. La rama `integration/i03` reúne P02, P03, P09, F04 y SQLite v3. El frontend compilado emplea el proxy de origen común. P02 escucha en 8000 y el dominio en 8001, ambos en loopback. Preview en 4173 sirve para QA local. El dominio lee el NPZ fijado de M03@1 y conserva la huella de P02, la procedencia GFS y la evaluación persistida.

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
| Persistencia | SQLite v3, `integrity_check=ok`, cero violaciones referenciales en la base de QA inspeccionada. Dos procesos nuevos, con y sin replay, recuperaron la misma evaluaci?n y devolvieron el indicador de disponibilidad esperado. Un listener anterior hab?a quedado activo al trasladar la base de QA. Se detuvo y se repiti? el guardado y la consulta en el entorno verificado. |
| Dependencias | npm audit de producción reportó cero avisos. Auditoría completa reportó cuatro entradas, dos críticas, en el árbol de desarrollo. Uso local de `vitest run`, sin servidor de pruebas. La corrección mayor requiere verificar Vite/Vitest y CI conjuntamente. |

## Rendimiento

Benchmark P03 con replay residente: carga 385 ms y arrays de 20.697.600 B. Medianas del runner en caso pequeño y grande con geometría compartida: evaluación 7,35 y 507,97 ms, serialización 0,37 y 25,74 ms, HTTP 6,36 y 369,37 ms. El caso grande abarca ocho alternativas y 24 instantes. La traza de asignaciones de 6,53 MB excluye memoria nativa. Quedan escenarios de geometrías distintas y concurrencia.

En preview con Chrome y sin gzip de planificación, una pasada de ocho alternativas con pastura y recorrido transfirió 354.320 B. Las opciones estuvieron disponibles a los 862 ms, evaluación y render a los 827 ms, y grilla a los 108 ms. El smoke de ocho alternativas con pastura redujo el cuerpo de 268.545 B a 40.681 B con gzip, un 84,9 %. El smoke coteja igualdad exacta tras descomprimir, `Content-Length`, `Vary: Accept-Encoding`, `Cache-Control: no-store` y rechazo de gzip con `q=0`. Se reutilizó la negociación P02 y el proxy existente. Los resultados científicos y el contrato JSON son idénticos.

La evidencia privada está en `.local-runs/i03-evidence/`. Las capturas originales muestran resultados con grilla y guardado a 1280 × 900, consulta en escritorio, móvil 390 × 844, horizontal 844 × 390, tablet 820 × 1000 y texto al 200 % en tablet. Se comprobó ausencia de desborde horizontal y el enlace de salto. Quedan recorrido íntegro por teclado, lector de pantalla, zoom nativo, contraste de estados y hardware.

## Decisiones pendientes

La consulta continúa por UUID. Para resolver descubrimiento diario, evaluar GET de colección con `herd_id` obligatorio, cursor, orden por fecha e ID, límite acotado, resúmenes sin geometría ni evaluación, y acceso a históricos de rebaños archivados. Usar una consulta por página. El detalle actual conserva las entradas. La autorización multiusuario queda pendiente. El listado y su aceptación requieren una decisión de alcance.

F05 requiere acordar borradores e identidades locales, caducidad, conciliación de revisiones, reintentos con cuerpo estable y privacidad de almacenamiento. Distinguir desconexión de Internet con backend local disponible y caída del backend. GPS, geocercas, quechua y PWA requieren alcance y validación propios.

## Git y cierre

Base `6faefe0`, I02 `b5015d5`, backend `cec8717`, frontend `2b49527`, main `697dcf8`, M04 `bad1ea3`. Merges locales `308be39` y `17a5c43`. Los conflictos en DELIVERY, STATUS, arquitectura y DOMAIN_API se resolvieron preservando resultados de ambos frentes y apuntando al contrato P03 canónico. Compresión `4444874`. Se actualizó Graphify en el worktree dedicado y se conservó el grafo previo del árbol frontend.

Ponytail guió la reutilización de la negociación HTTP. La revisión de navegador usó el sistema existente. Quedan comprobaciones de accesibilidad, validación de campo, CI remoto y ejecución nativa macOS Intel, Apple Silicon y Linux. I03 sigue en revisión y no habilita F05. Merge a develop y sincronización sujetos a aceptación.
