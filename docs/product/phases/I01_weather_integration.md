# I01 · Integración del replay meteorológico

I01 conecta el NPZ privado de M03@1 con P02, Inicio y Mapa. El alcance cubre la consulta histórica de la Cordillera Blanca. La preparación Git y sus merges se conservan en la [auditoría inicial](I01_git_audit.md).

## Integridad y funcionamiento

- P02 verifica SHA-256 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f` antes de servir. Los 264 frames están ordenados en UTC y corresponden a un bloque. El selector salta del 30 de julio a las 21 UTC al 1 de agosto a las 00 UTC, que corresponde al 31 de julio a las 19:00 en Lima. Emisión, adquisición y generación quedan nulas.
- La selección de bloque y hora viaja en la URL entre Inicio y Mapa y sobrevive a recargar. Un enlace con una hora ausente recibe un mensaje explícito, con acceso a la primera hora disponible desde Mapa.
- Los arrays RH/T/U/V, los ejes sur→norte y oeste→este y los puntos coinciden con el NPZ en las horas de regresión. Se cotejaron las cuatro esquinas, centro, extremos de temperatura y viento, el hueco y 00 UTC. El cotejo adicional con la estática oficial confirmó el DEM mínimo de 115,27 m y máximo de 5.781,83 m y verificó los cuatro bordes y el primer valor representable fuera de cada borde.
- La grilla nominal WRF de 3 km conserva su máscara y su huella. El visor convierte K a °C y calcula rapidez y dirección meteorológica de U/V. La ficha redondea visualmente a un decimal y la calma carece de dirección. El resultado corresponde a la celda más cercana. [Meteorología](../WEATHER_CONTRACT.md) · [Geografía](../GEO_DATA_CONTRACT.md)
- El replay conserva la intervención Z06 ya materializada de P01, sin ejecutar inferencia nueva. M02@1 sigue documentado como respaldo histórico de menor costo. M04 conserva su worktree independiente. [Modelo](../MODEL_EVOLUTION.md)

## Revisión de interfaz

Inicio prioriza fecha histórica y valores del punto de referencia. Mapa prioriza hora, capa y cobertura. El origen GFS y la referencia WRF quedan junto a los controles. Los identificadores técnicos quedan en el desplegable. La recuperación de un enlace inválido y el fallo de teselas tienen acciones o explicación visible. El selector móvil usa fecha local abreviada y conserva el modelo. El texto ampliado cabe sin scroll horizontal en la muestra de Chrome, con etiquetas de navegación partidas a 200 %. Esa vista sigue siendo una limitación de legibilidad.

| Skill | Decisión |
|---|---|
| Impeccable | Revisión de una pantalla de uso operativo con datos reales. Se conservaron la paleta de ladera y arcilla, tipografía local, curvas de nivel y componentes existentes. |
| Mobile Native | Controles nativos de 48 px, tamaño de texto táctil de al menos 16 px en los campos del mapa y prueba táctil emulada. |
| UI/UX Pro Max | Se aplicaron orden de lectura, contraste y etiquetas claras como criterios de revisión. Se conservó la paleta documentada. |
| Taste y Emil Design Engineering | Se consideraron coherencia visual y respuesta inmediata. La introducción de fotografías, decoración animada o gestos propios añadiría costo y competiría con el mapa y con los gestos de Leaflet. |

Se revisó foco visible, consulta por formulario, toque emulado y texto al 125 % y 200 %. El texto secundario sobre superficie alcanza 7,39:1, el texto principal sobre fondo 13,79:1, la ficha oscura 11,67:1, la advertencia 7,72:1 y el anillo sobre superficie 5,33:1. Se conservaron los cambios de mapa sin transición. El uso exterior, las pantallas de gama baja y los distintos niveles de alfabetización digital permanecen como hipótesis. Falta comprobar Android físico y validar con usuarios.

## Capturas locales

Las capturas y métricas quedan bajo `.local-runs/pastoreo-i01/final/`, excluido de Git. El script de verificación usa capturas de Chrome con teselas deliberadamente bloqueadas para medir la capa y probar la degradación sin descargar mapas base.

| Capturas | Contenido |
|---|---|
| `01-inicio-escritorio.png`, `05-inicio-movil.png` | Histórico, hora local, modelo y punto de referencia. |
| `02-mapa-escritorio.png`, `06-mapa-movil.png` | Grilla real y controles. |
| `03-viento-selector.png`, `04-punto.png` | Variable, selector y consulta con valores. |
| `07-sin-teselas.png`, `08-fuera-cobertura.png`, `12-error-de-conexion.png` | Degradación y mensajes de cobertura y conexión. |
| `09-horizontal.png`, `10-tablet.png`, `11-texto-200.png` | Disposición al 125 % horizontal/tablet y 200 % en móvil. |

## Reproducción

El servicio puede iniciarse con `python -m app.weather_api ruta/al/replay.npz --origin http://127.0.0.1:5173`. El frontend usa `npm run dev -- --host 127.0.0.1 --strictPort` desde `app/frontend`, con `VITE_WEATHER_MODE=historical`, `VITE_ENABLE_MOCKS=false` y `VITE_API_BASE_URL=http://127.0.0.1:8000/api` en su entorno o `.env.local`. Para preview de producción esas variables deben estar presentes en el build y el origen CORS debe coincidir con el de preview.

El [verificador Chrome](../../../app/frontend/scripts/qa-replay.mjs) inicia servicios en loopback en los puertos 18302/18303. Desde la raíz, configurar `PASTOREO_REPLAY` y `I01_CHROME` con las rutas locales, y opcionalmente `I01_PYTHON` e `I01_OUTPUT`. Ejecutar `node app/frontend/scripts/qa-replay.mjs`. Para repetir en preview, compilar primero con URL `http://127.0.0.1:18303/api`, modo histórico y MSW desactivado, y ejecutar con `I01_PREVIEW=1`. Los comandos independientes funcionan sin un shell específico.

## Rendimiento y conectividad

Las métricas crudas quedan en `metrics-dev.json` y `metrics-preview.json`. Los tiempos de navegación parten de la apertura del documento con caché HTTP desactivada. Los tiempos interactivos incluyen confirmación del estado y dos cuadros de pintura. Las series incluyen cinco repeticiones en loopback. La memoria es heap JS aproximado en una sesión, excluye memoria del backend y la GPU.

| Medida (ms) | Vite dev · mediana [mín–máx] | Preview · mediana [mín–máx] |
|---|---:|---:|
| Inicio con valores | 255 [224–1.151] | 140 [139–402] |
| Canvas de Mapa | 712 [686–731] | 509 [490–553] |
| Cambio de capa | 82 [82–103] | 61 [53–63] |
| Cambio de hora sin caché | 165 [145–185] | 103 [103–149] |
| Cambio de hora con caché | 123 [103–144] | 42 [40–144] |
| Consulta por punto | 123 [123–124] | 102 [101–103] |

Arranque completo del proceso backend de 0,99–1,28 s en las tres sesiones medidas. Heap JS aproximado de 51,5 MB en dev y 38,1 MB en preview. El build reportó aproximadamente 284 kB JS inicial (91 kB gzip) y 165 kB JS de la ruta Mapa (49 kB gzip), más 12 y 18 kB CSS respectivamente. La ruta y los datos se pidieron bajo demanda.

| Perfil simétrico | Inicio · mediana [mín–máx] | Canvas · mediana [mín–máx] |
|---|---:|---:|
| 128 kbps | 7,13 s [7,12–7,19] | 18,98 s [18,96–19,02] |
| 512 kbps | 2,52 s [2,44–2,53] | 5,83 s [5,82–5,99] |
| 2 Mbps | 1,31 s [1,28–1,31] | 2,56 s [2,56–2,58] |

Tres navegaciones por perfil, 150 ms de latencia configurada y ralentización CPU 4× en Chrome. Esta emulación mide el costo del build servido desde preview, catálogo y consultas meteorológicas, con teselas bloqueadas. Las teselas son un costo adicional variable en uso normal. Se mantiene atribución y carga bajo demanda de OpenStreetMap. [Política de teselas](https://operations.osmfoundation.org/policies/tiles/)

En el primer frame, la grilla pasó de 201.144 B a 123.111 B con gzip de nivel 1 (38,8 % menos), con paridad byte a byte al descomprimir en la prueba de contrato. La mediana de siete solicitudes en loopback en preview fue de 9,8 ms [8,5–11,7] sin compresión y 13,7 ms [12,3–14,8] con ella. Chrome registró 34 respuestas de catálogo (hasta 2.031 B), 23 de grilla (hasta 139.882 B) y 29 de punto (hasta 349 B) en toda la prueba, según Content-Length. P02 midió unos 7,3 kB de catálogo sin compresión. F02 usó MSW y 350 ms de latencia simulada por consulta. P02 midió solo HTTP local, sin navegador ni CPU limitada. La prueba aislada anterior de 144 ms queda como antecedente, con un protocolo distinto.

Se mantiene la reutilización por hora en la caché de consultas de la sesión. ETag y almacenamiento HTTP requerirían una política de persistencia para el replay privado. El recorte existente por centros sirve a consultas acotadas, mientras el visor necesita mostrar la cobertura completa. Separar ejes y metadatos aportaría poco frente al peso de los campos y agregaría una dependencia entre respuestas. Se mantiene JSON y se difiere el almacenamiento offline.

## Plataforma y operación

Validación local en Windows x64, Intel Core i7-8650U, Chrome 158.0.8127.108, Node 26.14.0/npm 11.21.3 y Python 3.15.2/NumPy 2.5.5. Los workflows configuran Windows, Linux y macOS Intel/Apple Silicon. Disponibilidad oficial consultada. CI remoto y ejecución nativa en macOS/Linux siguen pendientes. [Node y npm](https://nodejs.org/es/download/archive/v26.14.0) · [Python](https://www.python.org/downloads/release/python-3152/) · [NumPy](https://pypi.org/project/numpy/2.5.5/)

HTTPServer en loopback es suficiente para un operador y un snapshot precalculado. Revisar límites, concurrencia y controles de acceso si se añade acceso remoto, usuarios concurrentes o cómputo por solicitud. El servicio de replay necesita NumPy y la biblioteca estándar.

La siguiente intervención propuesta es meteorología operativa. Primero cotejar GFS con variables, niveles, ciclos, horas y continuidad exigidos por M03, después validar DEM/estática y aplicabilidad de Z06. La redistribución y la validación de campo tienen puertas independientes. Open-Meteo conserva su identidad de fuente para cotejo. [Bloqueadores P01](P01_weather_engine.md)

## Pruebas y aceptación

- Suite Python, 38 aprobadas con la regresión privada. Suite frontend, 15 aprobadas con el contrato HTTP histórico real y la respuesta 503 de modo operativo. TypeScript, build y smoke de preview aprobados.
- Chrome dev y preview, sin controlador MSW. Se verificaron clic, toque emulado, formulario, hora ausente, recarga, cambio rápido, teselas caídas, red bloqueada, API detenida y perfiles con red/CPU limitadas. Las primeras corridas del verificador se ajustaron para esperar la navegación y la recarga antes de consultar el DOM.
- `git check-ignore` verificó datos oficiales, predicción generada, checkpoints, entornos privados y capturas. Los ejemplos de entorno, lockfiles, workflows, fixtures sintéticos y `experiments/registry.csv` siguen versionables. No hay rutas privadas en el staging de I01 ni diff científico respecto de `a43f011`.
- F02 y P02 satisfacen los criterios técnicos de I01 para replay histórico. Cambios de cierre en `812ec29` (HTTP), `616ff6b` (visor) y `dbafd94` (verificador). Se conserva el historial de preparación en el [anexo Git](I01_git_audit.md).

## Cierre Git

`integration/i01` quedó en `03eb92e`. Merge local sin conflictos en `develop` mediante `f32b1d0`, desde la base verificada `a43f011`. En el árbol integrado volvieron a pasar Python (38), frontend (15 con contrato real), TypeScript, smoke y Chrome dev sin MSW. La evidencia posterior está en `.local-runs/pastoreo-i01/post-merge/`. Se sincronizaron por fast-forward `develop-frontend` y `develop-backend` con el cierre documentado en `develop`.

El árbol conserva cambios locales en hooks, Graphify, skills, Impeccable y evidencia histórica fuera de los commits de I01. `main` permanece en `697dcf8` y M04 en su worktree `bad1ea3`. Sin push ni nueva fase.
