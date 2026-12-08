# F05.3.1 · Relieve territorial

Estado de revisión. El laboratorio Canvas aislado se ejecutó durante el cierre F05.3. Registró 84,2 ms para doce redibujos y restablecimiento en Chromium de escritorio. El JS inicial del build 2D fue 100,69 kB gzip. Estas mediciones corresponden al prototipo y al build 2D existente.

## Fuentes candidatas

Copernicus GLO-30 y GLO-90 son modelos digitales de superficie, con cobertura terrestre global, WGS84 horizontal y alturas en metros referidas a EGM2008. Sus resoluciones nominales son 1 y 3 segundos de arco. CDSE ofrece DGED y DTED y documenta el acceso registrado. El piloto requiere fijar la edición y el identificador exacto del producto antes de preparar teselas. Las licencias libres de ambos productos contienen obligaciones de atribución para adaptaciones y comunicación pública. Verificar la licencia aplicable a la edición elegida, incluidos el aviso de responsabilidad y las condiciones del canal de descarga. [Ficha oficial](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) · [Acceso CDSE](https://documentation.dataspace.copernicus.eu/Data/Others/CCM.html)

SRTM Global de 1 segundo de arco usa EGM96. Puede servir de verificación independiente de cobertura y características topográficas. Comparar alturas absolutas requiere armonizar referencias verticales y considerar diferencias entre sensores. [Ficha USGS](https://doi.org/10.5066/F7PR7TFT)

## Diseño pendiente de validar

Seleccionar un recorte público de unos 10 × 10 km por cobertura y variedad de pendientes. Comparar GLO-30 y GLO-90 dentro del mismo recorte. Conservar el original en almacenamiento privado y registrar adquisición, licencia, versión, hash, extensión, CRS, datum, unidades, resolución, estadísticas y celdas ausentes. Evaluar Rasterio en un entorno independiente. Comparar precisión y tamaño de Terrarium y Terrain RGB y comprobar los valores decodificados y las juntas de teselas contra la fuente y puntos de control.

El candidato de interfaz conserva Leaflet como modo inicial y carga MapLibre bajo demanda. Comparte geometrías WGS84, selección y segmentos de movilidad. Mantiene exageración 1× y retorno a 2D ante pérdida de contexto o teselas. La consulta meteorológica histórica sigue en 2D hasta verificar identidad y máscara de celdas sobre relieve. Los paquetes offline requieren una cuota independiente y deben dar prioridad a sesiones y Outbox.

Quedan por verificar el recorte, la adquisición, las teselas, los puntos de control, MapLibre, la accesibilidad y el rendimiento físico móvil. Una prueba de hardware debe medir cuadros, CPU, memoria, alternancia de visores y redes de 128 kbps, 512 kbps y 2 Mbps.
