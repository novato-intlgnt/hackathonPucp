# F05.3 · Viabilidad de relieve territorial

El laboratorio aislado `app/frontend/scripts/fixtures/terrain-lab.html` dibuja una malla sintética en Canvas con giro, inclinación y restablecimiento por teclado o puntero. Muestra una pastura y dos tramos discontinuos. Las alturas están en unidades del laboratorio. El fixture se sirve de forma explícita en QA. Su costo en el build y el shell de la aplicación es cero. Leaflet sigue disponible para trabajar en 2D.

## Datos y motor

El DEM de WRF de aproximadamente 3 km pertenece al dominio meteorológico. No se identificó una fuente territorial local autorizada y publicable en el inventario versionado. Copernicus GLO-30 es un modelo de superficie a unos 30 m, con referencia horizontal WGS84, datum vertical EGM2008 y obligaciones de atribución para derivados. SRTM de un segundo de arco, aproximadamente 30 m, usa EGM96 y requiere verificar la variante, vacíos y cobertura. Antes de integrar una fuente se deben registrar versión, área, fecha, resolución, CRS, datum, unidades, señal de ausencia, licencia, tamaño de teselas y permiso de redistribución. Validar puntos de cotejo y discontinuidades del relieve local. La elevación del teléfono y la del modelo requieren comparación con referencias verticales explícitas. [Copernicus GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) · [USGS SRTM](https://www.usgs.gov/centers/eros/science/usgs-eros-archive-digital-elevation-shuttle-radar-topography-mission-srtm)

| Alternativa | Ajuste al piloto |
| --- | --- |
| MapLibre GL JS | Candidato para F05.3.1. Proyección cartográfica y terreno raster DEM con capas GeoJSON. Requiere evaluar WebGL, memoria, costo de teselas propias y compatibilidad móvil. |
| CesiumJS | Adecuado para globo y terreno en 3D Tiles. Agrega un formato y una cadena de publicación que el piloto local aún puede evitar. |
| deck.gl | Capas de terreno y 3D Tiles, con workers y GPU. Habría que controlar el empaquetado de workers y la combinación con un mapa base. |
| Three.js | Control de malla y cámara. La georreferenciación, controles cartográficos y manejo de teselas quedarían a cargo de la aplicación. |
| Leaflet y extensiones | Reutiliza el mapa 2D. El sombreado 2D puede dar contexto con menor costo, pero la inclinación y navegación 3D requerirían un motor adicional. |

[MapLibre raster-dem](https://maplibre.org/maplibre-style-spec/sources/#raster-dem) · [deck.gl TerrainLayer](https://deck.gl/docs/api-reference/geo-layers/terrain-layer)

## Propuesta F05.3.1

Conservar geometrías GeoJSON WGS84 y el estado de selección por fuera del adaptador gráfico. Precargar solo el adaptador Leaflet actual. Abrir el adaptador 3D por acción explícita y liberar su mapa, listeners, texturas y peticiones al salir. Si WebGL falta o pierde contexto, volver a 2D preservando posición, selección y capas que sigan disponibles. Controles simples de giro, inclinación, norte y centrado. Empezar con exageración vertical 1×. Cálculos de distancia y pertenencia independientes de la representación.

Publicar teselas bajo el origen controlado del operador, con caché limitada a áreas elegidas cuando licencia y cuota lo permitan. Estimar transferencia y almacenamiento para un área piloto a dos niveles de detalle antes de autorizar el despliegue. El relieve offline tiene prioridad inferior a sesiones y Outbox. Conservar metadatos y atribución. Las capas meteorológicas conservarán cobertura, hora, resolución efectiva y semántica de cada variable. El relieve aporta referencia visual para tramos y desniveles. Las inferencias de seguridad y transitabilidad requieren evidencias propias.

Chromium de escritorio verificó el primer dibujo, un giro y el restablecimiento. Doce redibujos y el restablecimiento tardaron 86,1 y 172,8 ms en dos corridas. Es tiempo agregado de JavaScript y Canvas en el laboratorio. Para aprobar el adaptador territorial, medir en 2D y 3D primera representación, bytes y memoria, tiempos de cuadro durante giro y zoom, duración de carga para 128 kbps, 512 kbps y 2 Mbps, sesiones largas, recuperación de contexto y costo de caché. Falta terreno autorizado con procedencia cotejada y medición en teléfonos de gama baja y media. Estas puertas son específicas del relieve y la captura local puede pasar a revisión por separado.
