# F06.1 · Refinamiento de producto y accesibilidad

**Evidencia previa al cierre unificado de MichiqÑan.** Base `4f482c3`, con F05.5 funcional en `cdaa442`. Cambio de producto `82a3b38`. El árbol de inicio incluía cambios previos en documentación, hooks, skills e inventario Graphify. Los commits seleccionan solo cambios de F06.1. Antes del cierre unificado, `main` seguía en `697dcf8` y `develop` y `develop-backend` en `4f482c3`. [Candidato MichiqÑan](../../MICHIQNAN_FINAL.md)

## Hallazgos y cambios

| Prioridad | Hallazgo en el producto compilado | Corrección |
| --- | --- | --- |
| Alta · acceso a la tarea principal | En el Planificador, el historial y las opciones de recuperación precedían al formulario y ocupaban la primera vista móvil. | El enlace «Preparar alternativas» lleva al encabezado del formulario por teclado o toque. Conserva el historial y su destino directo. Se eligió el enlace para evitar reordenar la recuperación de planes. |
| Alta · control táctil frecuente | El zoom de pastura y geocerca medía 30 px cuando la hoja de Leaflet se cargaba después. | El selector territorial tiene prioridad sobre Leaflet tras la carga diferida. Los dos controles miden 48 × 48 px y el contorno de foco se dibuja dentro. |
| Media · reconocimiento de controles | El selector de Ajustes se confundía con texto, salvo por la flecha. | El selector de idioma tiene borde, fondo, relleno y 48 px de altura mínima en Ajustes y en el acceso rápido. |
| Media · jerarquía y respuesta | La advertencia de Inicio de escritorio crecía con la tarjeta de datos, dejando una superficie de aviso vacía. | La advertencia ocupa la altura de su contenido. Se conservan su posición de lectura, el contenido científico y el acento de arcilla. |
| Media · foco y tacto | En pantallas bajas quedaba una reserva de desplazamiento para una barra que ya estaba en flujo. Los estilos de hover de botones y navegación aplicaban en tacto. | Se ajusta la reserva en ventanas bajas y el hover depende de la capacidad del puntero. El indicador de destino activo sigue visible. |

Impeccable guio la revisión del producto renderizado. Mobile Native orientó los objetivos táctiles y el hover. Ponytail acotó la solución a cuatro archivos, sin dependencias nuevas. Se conservan los cinco destinos, la paleta y los componentes existentes.

Se revisaron estados de recuperación y conexión, consentimiento, permiso, incertidumbre, archivo, confirmación, cambio de idioma, procedencia meteorológica y alternativa textual a mapas. Se mantiene la distinción entre copia local, resultado incierto y recibo, entre conteo cero y desconocido, y entre la ubicación del dispositivo y los animales. La hipótesis de reducir el esfuerzo en campo requiere validación con personas usuarias. Este trabajo utilizó datos sintéticos y emulación, sin investigación con usuarios.

## Evidencia y regresiones

Chromium utilizó builds de producción, Vite Preview con proxy local, P02 con el NPZ ya materializado y dominio real con SQLite sintético. El build real se preparó con `VITE_WEATHER_MODE=historical`. Se verificó la SHA-256 del NPZ antes y después, `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Los únicos archivos funcionales modificados están en frontend. No se ejecutaron inferencias.

- Python 62/62 con `OBSERVED_BENCH=1` y `OBSERVED_NETWORK=1`. Vitest 57/57 con replay HTTP. TypeScript estricto, build real, build demo y smoke de preview aprobados.
- Auditoría i18n con 879 claves es-PE, cero candidatos y cero traducciones quechuas. Chromium verificó es-PE y es-XA en demo, Leaflet preservado al cambiar idioma, fallback de Cusco-Collao y cambio de idioma durante geocerca en el perfil real.
- Auditorías npm completa y de producción con cero vulnerabilidades. Se mantiene el aviso de tamaño del chunk diferido de MapLibre.
- Chromium real verificó meteorología, navegación, planificación con guardado y recuperación, pasturas, operaciones ganaderas, GPS sintético, geocerca con migración IndexedDB, PWA, cuota, conflicto, conciliación, recibos y reapertura tras reinicio. La continuidad 2D/3D se comprobó con teselas privadas autorizadas y WebGL por software.
- Matriz de 320, 360, 390, 430, 768 y 1366 px y 844 × 390 horizontal. Sin desbordamiento horizontal en las 42 combinaciones por pasada. Se comprobó foco del enlace del Planificador con Enter. El QA integrado incluyó ampliación de texto al 125 % y 200 %. Contraste calculado para ejemplos de los tokens existentes. Tinta sobre superficie 14,90:1, verde del borde sobre superficie 11,56:1 y anillo de foco sobre superficie 5,33:1. La revisión técnica toma WCAG 2.2 AA como referencia y deja abierta una evaluación integral. [Foco visible y solapamiento](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html) · [Tamaño del objetivo](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)

Capturas y mediciones en `.local-runs/f061/`, ignorado por Git. `before-final/screens` y `after-repeat/screens` contienen Inicio, Mapa, Planificador, Mi rebaño, detalle de pastura y Ajustes a 320, 390 y 1366 px, relieve a 390 y 1366 px, y error del servicio meteorológico a 390 px. `before/geofence` y `after/geofence` contienen geocerca activa, offline y relieve del piloto. Las carpetas `mobility` incluyen recorrido activo, permiso denegado, incertidumbre, pausas, recuperación, Outbox, conflictos y recibos. Algunas capturas automáticas de recorridos muestran el encabezado por la posición de desplazamiento del caso de prueba.

## Mediciones locales

| Métrica | Base | Cambio |
| --- | ---: | ---: |
| JavaScript inicial gzip | 116.917 B | 116.889 B |
| Shell sin comprimir | 707.605 B | 707.885 B |
| Suma gzip por recurso | 225.783 B | 225.743 B |
| Recursos del shell | 24 | 24 |
| Medianas de apertura, dos pasadas de 42 combinaciones | 364 y 398,5 ms | 376 y 360,5 ms |
| Máximo de desplazamientos acumulados por apertura en esas pasadas | 0,0985 | 0,0985 |
| Control inicial del shell, muestra de QA integrado | 1.549 ms | 1.285 ms |
| Apertura y recuperación offline, muestra | 378 ms | 385 ms |
| Renderizado geocerca, muestra | 334 ms | 346 ms |
| Recuperación de recorrido y DOM, muestra | 83 ms | 68 ms |
| Recorrido extenso y heap, muestra | 460 ms y 30,1 MB | 486 ms y 30,6 MB |
| Recuperación de recorrido y DOM, repetición | 78 ms | 74 ms |
| Recorrido extenso y heap, repetición | 531 ms y 29,2 MB | 477 ms y 30,3 MB |
| Mutación pequeña a 128 kbps, mediana de tres en la repetición | 283,3 ms | 283,8 ms |

Los bytes se midieron en dos builds históricos con el mismo Node y algoritmo gzip. La diferencia del shell es +280 B, con 40 B menos en la suma gzip. Las muestras integradas se conservan como diagnóstico y muestran variación, incluida una subida en tiempo y heap del recorrido extenso y en el render de geocerca. El cambio CSS no permite atribuir esas diferencias por sí solo. Las pasadas de navegación se registraron por combinación de ruta y ventana. La suma de desplazamientos observados por apertura se usa como diagnóstico, sin denominarla CLS de campo.

## Pendientes y revisión

- Revisar la evidencia y priorizar una segunda pasada en los flujos con estados menos cubiertos. La edición geométrica avanzada y la investigación con usuarios permanecen fuera de esta fase.
- F06.2 propuesta después de la revisión del equipo. Arranque a 128 kbps, presupuesto de almacenamiento, memoria, robustez, reproducibilidad del inventario PWA, finales de línea y portabilidad. WinError 10053 sigue abierto como antecedente de red.
- F06.3. Teléfonos físicos, Safari/iOS, Firefox con PWA/WebGL, GPU y batería, visibilidad exterior, suspensión y lectores de pantalla físicos.
- F06.4. Confirmar Cusco-Collao, revisión lingüística, exactitud geodésica y validación física de geocercas. F06.5. Paquete topográfico offline sujeto a procedencia, permisos, cuota, integridad y rendimiento físico.
- P07 permanece condicionado. Cualquier integración, publicación o fase posterior requiere su autorización correspondiente.
