# F05.5 · Internacionalización

## Base F05.4

Consolidación local en develop, develop-backend y develop-frontend por fast-forward a 42d0b35 desde la base integrada 49a5262. main conserva 697dcf8. Se comprobaron previamente los árboles abiertos. Los cambios encontrados en los dos destinos pertenecían al grafo. Se conservaron los cambios locales y los árboles científicos.

Prueba contractual con 2.000 posiciones, incluidos cierre y clasificación interior, exterior y borde. Chromium migró desde IndexedDB v3 a v4 y preservó filas de borrador, Outbox y recorrido. QA real con perfil privado profile-PKtQuV. 51 Vitest con HTTP real y 62 Python en perfil completo. Auditorías npm completas y de producción sin hallazgos. SHA-256 verificado del NPZ autorizado: dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f.

## F05.5 en curso

- Internacionalización: proveedor React y catálogo estático integrado en el shell. Selección y fallback explícito en Ajustes. 55 pruebas Vitest con HTTP real, incluyendo cuatro nuevas de localización. La frase de Outbox para operaciones sin confirmar usa plural e interpolación.
- Localización regional: constructores Intl compartidos con los formatos existentes. Reglas de entrada y contratos preservados.
- Traducción: español para las claves extraídas. Cusco-Collao es candidato. Pendientes textos y revisión de variante, lengua, cultura y comprensión. [Glosario](../QUECHUA_GLOSSARY.md) · [Protocolo](../QUECHUA_VALIDATION.md)
- i18next + react-i18next ofrece integración React, namespaces diferidos, fallback, tipos y plural basado en Intl. Licencia MIT. FormatJS/react-intl ofrece mensajes ICU, plural e interpolación, contexto React y herramientas de extracción. Licencia BSD-3-Clause. Ambas pueden empaquetar recursos locales y dependen de la cobertura Intl o de polyfills según navegador. Tamaños comparativos sin medición. Esta primera fase usa React existente, claves TypeScript y recursos estáticos, con cero dependencias adicionales y responsabilidad local por validaciones y expansión. [i18next](https://github.com/i18next/i18next) · [react-i18next](https://github.com/i18next/react-i18next) · [FormatJS](https://github.com/formatjs/formatjs)
- Inventario parcial: shell, navegación, Ajustes, nombres accesibles del shell y primer mensaje dinámico de Outbox extraídos. Falta inventario exhaustivo de Inicio meteorológico, Mapa, Planificador, formularios ganaderos, Pasturas, recorridos, geocercas, sincronización, PWA instalada, relieve y errores de dominio, incluidos controles internos de mapas y demás textos accesibles.
- Faltan paridad, obsolescencia y cobertura multilingüe, QA exhaustivo de cambio de idioma por flujo, expansión al 125 % y 200 %, actualización con preferencia, mediciones de red y memoria y validación por hablantes.

F06 propuesto: validación física autorizada en campo, GPS, señal y suspensión, batería y GPU, Safari/iOS y Firefox PWA/WebGL. Terreno offline sujeto a procedencia, permiso y capacidad comprobada. Mantener WinError 10053 abierto y P07 condicionado.

## Evidencia de la primera entrega F05.5

- Builds real y demo, TypeScript estricto y smoke aprobados. JavaScript inicial real 102,05 kB gzip (+1,27 kB frente a F05.4). Shell de 24 recursos: 643.011 B en disco, 212.986 B como suma de gzip por recurso. MapLibre y su worker quedan fuera de ese inventario.
- Chromium compilado con proxy y dominio real, perfil privado profile-kzKvu0. El cambio en Ajustes se hizo durante una supervisión activa en otra pestaña y mostró el aviso a los 32 ms, incluida la detección del DOM por el arnés. La pestaña con geocerca mantuvo un watcher GPS y el estado dentro. La actualización del worker pasó al estado de espera, se reinició Chromium y Ajustes abrió offline con la selección conservada. Mediciones emuladas de escritorio, una corrida. [Captura Ajustes offline](../../../../.local-runs/f05-offline/profile-kzKvu0/f055-language-offline.png) · [Captura supervisión activa](../../../../.local-runs/f05-offline/profile-kzKvu0/f055-language-active-geofence.png)
- Regresión combinada profile-RT5EJR: PWA, Outbox, GPS, recuperación remota y recorrido extenso. Primera apertura y control del shell: 1.370 ms en esa corrida. Las mediciones de 128, 512 y 2.000 kbps de ese perfil corresponden a mutaciones chicas, no al coste i18n. Pendiente aislar memoria y renderizado atribuibles a i18n.
- Diff vacío en backend y núcleo científico entre la base integrada y F05.5. Replay HTTP del NPZ existente. Sin nuevas inferencias.

## Revalidación de la base parcial

- En `develop-frontend` (`5c14629`), TypeScript estricto y 55/55 pruebas Vitest con replay HTTP real. Python pasó 62/62 con el replay privado y ambos perfiles de recorrido habilitados (`OBSERVED_BENCH=1` y `OBSERVED_NETWORK=1`).
- SHA-256 recalculado sobre el NPZ autorizado de M03@1: `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`.
- Sigue pendiente completar la extracción y medir cobertura por módulo, validar catálogos, extender es-XA, probar cambio de idioma durante los flujos activos y repetir QA offline, accesibilidad y benchmarks específicos de i18n antes de la revisión final.

## Ampliación local F05.5

Se incorporaron textos de Inicio, mapa meteorológico, planificador, rebaños, pasturas, recorridos manuales y observados, GPS, geocercas, Outbox, PWA y terreno. Los errores conocidos de planificación y dominio se presentan por código. Los estados de GPS, geocerca y Outbox se traducen al renderizar y conservan el significado de dispositivo, consentimiento, señal insuficiente, conflicto y confirmación incierta. La selección rápida de idioma usa el proveedor existente desde la cabecera para cambiarlo durante el trabajo.

Implementación y contrato en el commit local `830cad5` de `develop-frontend`. La fase sigue en revisión técnica. `main` permanece en `697dcf8` y `develop` en `42d0b35`.

### Cobertura comprobada

| Módulo | Claves es-PE usadas | Candidatos directos AST |
|---|---:|---:|
| Aplicación, Ajustes, PWA y Outbox | 109 | 0 |
| Meteorología, Inicio y mapa | 124 | 0 |
| Planificación | 200 | 0 |
| Rebaños, pasturas y recorridos manuales | 153 | 0 |
| GPS y recorridos observados | 92 | 0 |
| Geocercas | 60 | 0 |
| Relieve | 15 | 0 |
| Funciones de i18n | 2 | 0 |

El catálogo tiene 746 claves distintas. La tabla cuenta referencias distintas por módulo, con reutilización entre módulos. La extracción directa no certifica cobertura integral. Quedan textos indirectos como etiquetas de opciones y leyendas construidas en helpers, algunos detalles de validación y errores, y mensajes libres del servicio. Mantener los datos del usuario, identificadores, unidades, nombres de lugar y atribuciones como valores de presentación o interpolación según el caso.

`npm run audit:i18n` usa TypeScript instalado. La opción `-- --json` da archivo y línea de cada candidato. El control aprobó claves duplicadas, inexistentes, obsoletas detectables, mensajes vacíos y forma de la interpolación y plurales. TypeScript comprobó parámetros por llamada. Vitest verificó cada clave con fallback y recurso es-XA. Cusco-Collao sigue candidato, con cero traducciones aprobadas. [Contrato](../I18N_CONTRACT.md) · [Validación lingüística](../QUECHUA_VALIDATION.md)

### Pruebas y mediciones

- TypeScript estricto, builds real y demo, smoke y 56/56 Vitest con replay HTTP. Python pasó 62/62 con replay y ambos perfiles de recorridos. Auditorías npm completa y de producción informaron cero hallazgos. El SHA-256 recalculado del NPZ autorizado coincide con `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Diff vacío en backend y núcleo científico respecto de `42d0b35`. Se sirvió el replay existente, sin inferencias nuevas.
- Chromium demo pasó siete rutas con 390×844, 844×390 y 768×1024 y texto al 100 %, 125 % y 200 %, sin desbordamiento horizontal del documento. Conservó el foco del selector local y la instancia de Leaflet al cambiar etiquetas entre pestañas. El incremento de fuente simula expansión de texto en escritorio. [Inicio](../../../../.local-runs/f05-offline/profile-fufLBI/f055-pseudo-home.png) · [Mapa](../../../../.local-runs/f05-offline/profile-fufLBI/f055-pseudo-map.png) · [Selector rápido](../../../../.local-runs/f05-offline/profile-fufLBI/f055-pseudo-language.png)
- Chromium real conservó borradores de rebaño y pastura, referencias y horas del planificador, operación Outbox incierta y mapa MapLibre al cambiar idioma en la pestaña activa. GPS siguió con un solo watcher y conservó los puntos. Geocerca verificó apertura del selector con teclado, foco, cambio local y remoto, un solo watcher, actualización PWA y preferencia tras reinicio offline. [Geocerca activa](../../../../.local-runs/f05-offline/profile-q29wfp/f055-language-active-geofence.png) · [Preferencia offline](../../../../.local-runs/f05-offline/profile-q29wfp/f055-language-offline.png) · [GPS](../../../../.local-runs/f05-offline/profile-lMz72y/gps-activo.png)
- QA real combinado de PWA, Outbox y GPS completó la conciliación después de reinicio, conflictos, recuperación de recorrido, envío extenso y reintentos. Terreno pasó aparte con Leaflet inicial, MapLibre diferido y regreso a 2D tras pérdida WebGL y bloqueo de teselas. Arranque y control del shell 1.154 ms, apertura y recuperación offline 394 ms. Reiniciar Chromium y reabrir geocerca offline tomó 2.264 ms. Cada cifra corresponde a una corrida de escritorio con sondeo DOM. [Terreno](../../../../.local-runs/f05-offline/profile-5gJCCH/relieve-real-escritorio.png)
- El JavaScript inicial real pesa 114.932 B gzip, 12,88 kB por encima de F05.5 parcial y 14,15 kB por encima de F05.4. El catálogo fuente pesa 54.607 B y 13.773 B gzip por separado. El shell conserva 24 recursos, 699.014 B en disco y 224.692 B como suma gzip por recurso. Huella de inventario `4c465864a988d60a5fef8e3f98524d8ad66d262a3ea4ec116a71b88879d10688`. MapLibre, su worker y el terreno se cargan bajo demanda.

| Perfil de red demo | Arranque hasta selector | Cinco cambios de idioma, rango | Heap JS observado |
|---|---:|---:|---:|
| Escritorio sin límite | 426 ms | 9–134 ms | 3,06–3,53 MB |
| 128 kbps | 15.224 ms | 43–840 ms | 3,14–3,61 MB |
| 512 kbps | 4.400 ms | 19–1.230 ms | 3,05–3,53 MB |
| 2 Mbps | 2.095 ms | 32–502 ms | 3,04–3,51 MB |

Los perfiles limitados usan 150 ms de latencia y CPU emulada 4×. Se midieron cambios de es-XA y es-PE en Ajustes, incluidos sondeo DOM y layout. El primer cambio fue el más caro en cada perfil. En escritorio, los cuatro siguientes tardaron 9–15 ms, con 1–2 ms de layout y 3–4 ms de script. La medición del catálogo y el delta del bundle acotan los bytes. El heap y arranque corresponden a la página completa. Se repitieron en frío dos muestras A/B a 512 kbps. La compilación parcial abrió Ajustes en 4.814–5.018 ms y la ampliada en 5.167–5.428 ms. Los primeros cambios se solaparon entre builds (638–1.209 ms en la parcial y 661–806 ms en la ampliada). El contraste incluye la ampliación del frontend y el selector de cabecera. La muestra y variabilidad no permiten atribuir un coste causal de memoria o renderizado a i18n.

### Puertas pendientes

Revisión manual de textos indirectos, matriz de interrupciones y cambio de idioma en todos los flujos entre pestañas, y verificación exhaustiva de accesibilidad. La validación física, Safari/iOS, Firefox PWA/WebGL completo, terreno offline, batería, GPU, exterior, suspensión, exactitud geodésica, parámetros de geocercas en campo y validación quechua quedan para F06 previa autorización. WinError 10053 sigue abierto y P07 condicionado.
