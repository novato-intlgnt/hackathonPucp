# F02 · Visor meteorológico geoespacial

**En revisión.** Visor independiente con MSW en modo demo y el mismo cliente HTTP para el servicio configurado. Se conservan los acuerdos y bloqueos de F00/F01.

## Implementación

- Leaflet 1.9.4, React Leaflet 5.0.0 y tipos Leaflet 1.9.21 sobre React 19. La ruta diferida `/mapa` contiene el mapa, leyenda, consulta por punto y procedencia. `GeoMap` acepta geometrías GeoJSON WGS84 y marcadores. Leaflet convierte internamente Polygon, MultiPolygon y LineString. Los puntos del contrato se pasan de longitud/latitud a latitud/longitud solo en el borde cartográfico.
- La grilla WRF rectilínea de P01 tiene 70 filas sur→norte y 35 columnas oeste→este. Las consultas aceptan recortes. Se valida identidad, hora, rango de coordenadas, ejes estrictamente crecientes, shape, máscara y matrices físicas. Cada rectángulo se proyecta desde límites obtenidos por puntos medios, con media separación al borde exterior. El bbox mostrado delimita centros y se usa para ajustar la vista. El servicio de punto decide cobertura respecto al dominio de centros. Ejes con un solo centro requieren límites explícitos para pintar sus celdas. Una geometría curvilínea requerirá centros y esquinas reales, según acuerdo pendiente.
- Un Canvas Leaflet dibuja hasta 2.450 celdas. El gris con etiqueta «Sin dato» representa máscara falsa o null. Las escalas fijas tienen cortes en 0, 5, 10, 15 y 20 °C, 20, 40, 60 y 80 % RH y 2, 5, 8 y 12 m/s. Los extremos son abiertos según la etiqueta. Se convierten K a °C y U/V a rapidez en presentación. La dirección meteorológica se mide desde el norte en sentido horario y describe procedencia, con dirección ausente para calma. Se conservan U/V para incorporar una capa vectorial más adelante.
- La hora consume inicios explícitos de bloques disponibles del catálogo F01, en orden UTC. Los bloques no disponibles se listan con motivo. La fecha y hora se presentan en Lima, incluidos los cruces de medianoche. `bloque` y `hora` en URL comparten selección con Inicio. Las capas comparten una consulta por hora con los cuatro campos físicos. El cambio de hora y de punto aborta consultas obsoletas. La lista discreta y el selector pueden alimentar una futura reproducción o serie temporal.
- El mapa base solicita teselas estándar de OpenStreetMap solo para la vista y mantiene atribución. Si fallan las teselas, muestra un aviso y conserva la capa, zoom y consulta. El detalle por punto identifica la celda más cercana y admite coordenadas con teclado. Los fixtures cubren una grilla completa, huecos, un cambio de día local, máscaras, null, cobertura parcial, 202, 500, falta de red y vigencia pasada. [Política de teselas](https://operations.osmfoundation.org/policies/tiles/) · [Atribución](https://www.openstreetmap.org/copyright)

## Verificación y portabilidad

| Entorno | Evidencia |
|---|---|
| Windows x64 | Node 26.14.0 LTS Lithium y npm 11.21.3. `npm ci`, TypeScript, 14 pruebas Vitest, compilación y arranque de preview. La suite Python pasó 32 pruebas. |
| macOS Intel y Apple Silicon | Binarios opcionales presentes en lockfile. Instalación y ejecución nativas pendientes. |
| Linux | Binarios opcionales presentes en lockfile. Instalación y ejecución nativas pendientes. |

El lockfile contiene binarios opcionales de esbuild, Rollup, Tailwind Oxide y Lightning CSS para Windows x64/arm64, macOS x64/arm64 y Linux x64/arm64. Se conservó el pin de F01 porque la versión instalada pertenece a la rama LTS Lithium. [Distribuciones de Node](https://nodejs.org/download/release/v26.14.0/) · [Guía de instalación](../../../../app/frontend/README.md)

La [propuesta CI](F02_frontend_ci.yml) incluye las tres plataformas solicitadas, instalación reproducible, TypeScript, pruebas, build y smoke de preview. Su incorporación a `.github/workflows` queda pendiente de coordinación. La matriz base tampoco sustituye una corrida en macOS Intel si el runner elegido es arm64.

Lockfile SHA-256 `932777346b819c6a1743011f78111ab59e62177f60b5c0ab388fe299e8bc6338`. Worker MSW SHA-256 `6230924fcbea80ab68c7bc5be6c85e632cff6e89aa90db3aaba677e96743a509`. Graphify actualizado.

## Navegador y mediciones

Chrome headless en Windows verificó la grilla Canvas, cambio de capa y de hora, selección rápida, punto por clic y formulario, cobertura, 202, 500, red interrumpida, vigencia y ausencia de fallback a mocks en preview. La comprobación de disposición cubrió 1440 × 900, 375 × 812, 667 × 375 y 768 × 1024, con texto al 125 % y movimiento reducido en los tamaños móviles. Las teselas remotas se bloquearon deliberadamente para comprobar la degradación del mapa base.

| Medición | Resultado |
|---|---:|
| Navegación inicial hasta Canvas disponible | 2.631 ms |
| Cambio de temperatura a rapidez del viento y dos cuadros de navegador | 60 ms |
| Cambio a hora sin caché y dos cuadros de navegador | 478 ms |
| Heap JavaScript en la sesión de prueba | 52,4 MB |
| JS y CSS iniciales, gzip de producción | 94,53 kB |
| JS y CSS de ruta cartográfica diferida, gzip de producción | 55,72 kB |

Se midió una corrida local con Vite demo, latencia MSW de 350 ms por consulta y Chrome sin limitación de CPU. La carga inicial incluye Vite, MSW, catálogo y grilla. La medida de heap es del navegador durante la sesión. En esa corrida, dos horas llegaron a HTTP 200, con un intento inicial cancelado por StrictMode de desarrollo y un intento cancelado por navegación rápida. Se reutilizó la respuesta al regresar a la hora anterior. Cambiar de variable reutilizó los cuatro campos de la grilla. Scripts, mediciones y capturas en `.local-runs/pastoreo-f02/`.

## Integración pendiente

El catálogo F01 carece de lista de horas intrabloque y bbox publicado. El visor usa horas iniciales explícitas y solicita el bbox WGS84 completo para recuperar la grilla del dominio seleccionado. El backend deberá confirmar los límites de consulta o publicar bbox por bloque. Quedan por confirmar identidad de modelo y grilla, disponibilidad por hora, estados de punto, CORS y ejemplos reales. Las escalas son de lectura meteorológica. Los umbrales de planificación necesitan validación aparte.

Rendimiento en Android físico y uso de memoria del dispositivo quedan pendientes. F03 queda fuera de esta fase. Su alcance se acordará después de revisar F02. [Decisiones](../DECISIONS.md)
