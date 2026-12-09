# F05.4 · Geocercas y supervisión territorial offline

**Implementada en develop-frontend y en revisión del equipo.** Mi rebaño → Pasturas permite revisar un límite, preparar una copia, iniciar o detener supervisión, consultar el historial y eliminar la copia. La aplicación conserva una pastura por perfil. La evaluación sigue disponible con el shell instalado y el backend inaccesible. La vista Leaflet funciona sin teselas. MapLibre comparte GeoJSON y queda diferido y sujeto al recorte del piloto. La pérdida de contexto deja disponible Leaflet.

[Contrato de geocercas](../../GEOFENCE_CONTRACT.md) · [Cierre I04](../../phases/I04_mobility_integration.md)

## Decisiones

- Validación al preparar o reanudar, con coste cuadrático en la comprobación de topología. Evaluación por lectura lineal en segmentos. Se reutilizan las operaciones segmentarias del editor, el control de saltos de movilidad, IndexedDB y los adaptadores existentes.
- Se evaluó la alternativa de módulos Turf. Su pertenencia MIT admite huecos, concavidad y política de frontera. Su distancia a Polygon ofrece modo geodésico y trata el hueco como exterior. Incorporarlos añade módulos y otra semántica de distancia que habría que cotejar contra aristas GeoJSON y el backend. Se eligió la proyección local para el dominio piloto y se comprobó la referencia planar con Shapely 2.2.0 y GEOS. El tamaño de Turf queda sin medir. [Pertenencia Turf](https://github.com/Turfjs/turf/blob/master/packages/turf-boolean-point-in-polygon/README.md) · [Distancia Turf](https://turfjs.org/docs/7.2.0/api/pointToPolygonDistance)
- La implementación reside en el cliente. Una posible extensión remota requerirá consentimiento, contrato versionado, identidad idempotente y Outbox. El motor simbólico podría aportar trazabilidad a planificación y meteorología mediante evidencia explícita por pastura y revisión. La fase no combina automáticamente cruces y predicciones.
- Se reutilizaron controles táctiles y jerarquía de Pasturas, con texto para el estado, avisos visibles, controles de teclado y mapas opcionales. Impeccable orientó el tratamiento de estados y Mobile Native el flujo táctil. Ponytail guió la reutilización de GPS, almacenamiento y visores.

## Pruebas y rendimiento

- Windows, Python del perfil local, replay HTTP de M03@1 y benchmarks habilitados. 62/62 Python. El SHA-256 del NPZ coincidió antes y después con dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f. Diff vacío en backend y núcleo científico respecto de 49a5262. La fase reutilizó el NPZ materializado.
- Vitest con HTTP real 50/50. TypeScript, builds real y demo, smoke y auditorías npm completos. Ambas auditorías reportaron cero vulnerabilidades. JavaScript inicial real 100,78 kB gzip, igual a la referencia redondeada de I04. MapLibre mantiene su chunk diferido.
- GEOS verificó cinco clasificaciones de la misma geometría cóncava con hueco, incluyendo vértice y borde interior. Distancia de 111,195 m al hueco en el plano local, con tolerancia de 0,01 m en Vitest. El ensayo extremo comprueba límites WGS84. La exactitud física de la proyección queda pendiente.
- Reproducción sintética con semilla 542026, 24 trayectorias, 2.160 lecturas y 48 cruces de referencia. Los escenarios varían ruido, precisión, velocidad, intervalo y cercanía al borde. Un duplicado experimental es una repetición en la misma dirección durante el tramo posterior a un cruce ya detectado. La mediana de demora se calcula entre los cruces detectados.

| Regla | Falsas entradas | Falsas salidas | Detectados / omitidos | Demora mediana | Indeterminados | Duplicados |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A · pertenencia | 181 | 187 | 48 / 0 | 0 s | 0% | 117 |
| B · precisión | 95 | 99 | 47 / 1 | 0 s | 22,27% | 63 |
| C · precisión + margen | 61 | 63 | 47 / 1 | 0 s | 37,64% | 36 |
| D · margen + permanencia | 1 | 0 | 47 / 1 | 15 s | 37,64% | 0 |

D redujo 368 falsas transiciones de A a una en este conjunto. La demora y el cruce omitido justifican medir sensibilidad y comprensión en campo antes de ajustar los parámetros. Estas cifras caracterizan trayectorias reproducibles.

Medianas de lotes y P95 de la evaluación completa, en ms, con Node 26 y Windows. Las mediciones por etapa se toman en lotes separados. Cada ensayo usa nueve repeticiones y reporta Q1, mediana, Q3 y P95. El heap medido antes y después incluye recolecciones y registra diferencias negativas, por lo que queda como diagnóstico del proceso. Se conserva el JSONL local junto al árbol de trabajo. La carga de una cerca basta para la versión inicial. Los lotes de cuatro cercas son comparaciones sintéticas.

| Vértices | Lecturas | Cercas | Pertenencia | Distancia | Transición | Completa | P95 completa |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 360 | 1 | 4,28 | 0,37 | 0,52 | 4,85 | 5,43 |
| 100 | 360 | 4 | 17,84 | 1,51 | 0,80 | 17,69 | 18,40 |
| 20 | 2000 | 1 | 4,18 | 0,42 | 1,06 | 5,89 | 6,88 |
| 20 | 2000 | 4 | 16,54 | 1,61 | 3,03 | 22,02 | 23,26 |
| 100 | 2000 | 1 | 19,64 | 1,75 | 0,69 | 22,87 | 24,13 |
| 100 | 2000 | 4 | 76,65 | 7,34 | 2,79 | 87,46 | 88,01 |
| 500 | 2000 | 1 | 101,77 | 8,49 | 0,69 | 107,35 | 110,63 |
| 500 | 2000 | 4 | 548,61 | 37,35 | 2,87 | 427,12 | 437,26 |
| 100 | 2880 | 1 | 28,67 | 2,52 | 1,00 | 32,98 | 33,26 |
| 100 | 2880 | 4 | 111,36 | 10,55 | 4,24 | 128,06 | 128,35 |
| 100 | 5760 | 1 | 57,75 | 5,28 | 2,12 | 126,49 | 160,09 |
| 100 | 5760 | 4 | 328,96 | 42,00 | 17,83 | 272,52 | 315,60 |
| 100 | 6000 | 1 | 156,39 | 6,66 | 4,65 | 89,69 | 101,40 |
| 100 | 6000 | 4 | 216,34 | 18,58 | 8,26 | 420,31 | 690,42 |

Desde app/frontend, ejecutar node scripts/benchmark-geofence.mjs. Para Chromium compilado, el arnés qa-offline.mjs usa F054_GEOFENCE=1, F05_CHROME, I04_PYTHON y PASTOREO_REPLAY. Los perfiles y capturas sintéticas se conservan en .local-runs/f05-offline/. El perfil profile-ecGAtB verificó API real, cuota inyectada, consentimiento por teclado, exclusión entre pestañas, GPS compartido, navegación offline, dentro/fuera/indeterminado, cruces, interrupción, recuperación, revisión nueva y eliminación. Durante supervisión activa, Chromium abrió el relieve de la geocerca dentro del piloto, perdió el contexto WebGL simulado y volvió a Leaflet con el mismo watcher y estado dentro. También verificó actualización PWA en espera, reinicio del navegador y reapertura offline de la geocerca con reanudación explícita. La corrida combinada profile-w6OzoB verificó GPS, Outbox, recorrido extenso y relieve de I04. A 390 px, la interfaz mantuvo el ancho con texto al 200 %. Los contrastes de aviso, texto secundario y anillo de foco con sus superficies fueron 9,79:1, 7,39:1 y 5,33:1. También se verificó la activación por teclado.

En Chromium, el visor Leaflet offline apareció en 322 ms medidos desde abrir el detalle hasta detectar su contenedor. Esta medida incluye el sondeo del DOM. Un evento sintético con tres lecturas ocupó 517 B JSON y la copia de prueba con 200 eventos ocupó 97.401 B JSON. En nueve operaciones de una base sintética, escritura mediana 1,2 ms (Q1–Q3 1,1–1,3 ms), lectura 0,7 ms (0,7–0,8 ms). Estas medidas describen el navegador de escritorio con viewport emulado. [Captura 2D offline](../../../../.local-runs/f05-offline/profile-ecGAtB/f054-offline-mobile.png) · [Captura 3D](../../../../.local-runs/f05-offline/profile-ecGAtB/f054-terrain-mobile.png)

 El caso de cambio de revisión muta exclusivamente la SQLite sintética del arnés.

## Alcance pendiente

F06 conserva los ensayos en teléfonos físicos, Safari/iOS, Firefox PWA/WebGL completo, relieve offline, validación exterior y suspensión física, consumo, GPU y rendimiento móvil. Ensayar con equipos autorizados trayectorias paralelas al límite, entradas y salidas con permanencias variables, huecos, mala señal, precisión variable y laderas. Separar sesiones con y sin recorrido y con 2D y 3D, medir consumo y latencia y comprobar visibilidad exterior, lectura de avisos y recuperación. Documentar el consentimiento y las referencias controladas antes de cualquier salida. La causa y frecuencia históricas de WinError 10053 siguen abiertas. P07 sigue condicionado.

Revisión recomendada del equipo sobre reglas, privacidad, validación geométrica y evidencia de QA antes de integrar. F05.5 y F06 requieren autorización propia.

## Trazabilidad

Fast-forward local de develop-frontend desde 49254e1 a 49a5262. develop y develop-backend apuntaban a 49a5262. main conserva 697dcf8. Se copiaron y conciliaron los cinco documentos solapados, cuyas adiciones locales se conservaron junto al historial integrado. Las ramas y árboles científicos permanecen separados. Commits de geometría 827f9b3, reglas 5f35720, persistencia 615c38f, adquisición 0cd4e3c, operación f2976a1, interfaz y mapas 49176e7 y 7f5a293, pruebas 71d242f y benchmark 1ecdbef. Evidencia cartográfica efímera 3003bc6, reinicio y métricas IndexedDB aae64ef, separación de etapas 5b1616b. Evidencia privada local, pendiente de revisión del equipo.
