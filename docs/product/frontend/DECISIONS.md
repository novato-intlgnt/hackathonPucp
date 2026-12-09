# Decisiones frontend · en revisión

- F03 mantiene cinco destinos y reúne las vistas ganaderas y territoriales en Mi rebaño. Usar un UUID estable al repetir un alta con el mismo contenido y resolver conflictos con una acción explícita. [Contrato fijado y verificación](phases/F03_livestock_workspace.md)

| ID | Decisión |
|---|---|
| F-D01 | Aplicación autónoma React y TypeScript estricto, Vite, Tailwind 4, React Router y TanStack Query. Lucide aporta iconos y Vitest verifica transporte y fixtures. |
| F-D02 | MSW intercepta solicitudes HTTP con fixtures deterministas. Mocks requieren activación explícita. Replay usa un snapshot identificado como fixture y M03@1 como referencia simulada. |
| F-D03 | Usar estilos y elementos nativos para F01. Leaflet, Zustand, i18next, Dexie, Capacitor, Playwright y shadcn/ui quedan para fases que los necesiten. |
| F-D04 | Punto ilustrativo y selección inicial del primer bloque del catálogo. El usuario verá la hora válida de ese bloque, en Lima. La selección real de punto y hora depende de cobertura y UX acordadas. |

| F-D05 | F02 usa Leaflet 1.9.4 y React Leaflet 5.0.0 en ruta diferida. Rectángulos proyectados sobre un Canvas y límites en puntos medios para ejes WRF 1D crecientes. OSM estándar a demanda con atribución. La capa se consulta aun cuando fallen las teselas. |
| F-D06 | El selector muestra el inicio explícito de bloques disponibles y lista los bloques no disponibles por separado. El ID y la hora van en URL y la grilla por bloque/hora se comparte entre variables. Conservar UTC durante el transporte y presentar fecha/hora Lima. |
| F-D07 | Escalas de presentación fijas, máscara y null dibujados en gris, °C desde K y rapidez desde U/V. Dirección meteorológica de procedencia en el detalle y calma como dirección ausente. |
| F-D08 | Se conservan Node 26.14.0 LTS y npm 11.21.3. Matriz CI propuesta en la carpeta F02 hasta coordinación para incorporarla. Validación nativa de macOS y Linux pendiente. |

La evidencia de F-D05 a F-D08 está en el [informe F02](phases/F02_weather_map.md).

## Por acordar con backend

| Tema | Propuesta concreta |
|---|---|
| Catálogo y punto | Acordar nombres JSON de `domain`, `mode`, `from`/`to` en UTC, `valid_at`, envoltorios `forecasts` y `series`, valores de disponibilidad y criterio de orden/prioridad de bloques. Publicar ejemplos o OpenAPI. |
| Linaje y vigencia | Confirmar `field_source`, modelo versionado, `snapshot_id`, `input_hash`, grilla, `issued_at`, `acquired_at` y vigencia. Definir caducidad live y semántica de `current`/`stale`/`historical`, y distinguir hora de emisión, adquisición y objetivo. |
| Grilla | Confirmar bbox oeste/sur/este/norte, variables separadas por comas, matrices fila sur→norte y columna oeste→este sobre WRF, y semántica de máscara, celdas nulas y recorte vacío. Acordar orientación cuando la fuente sea GFS nativo. |
| Errores y disponibilidad | Confirmar `{code, detail}`, mensajes para usuario, null con motivo, estado de preparación 202 y si expondrá instrucciones de reconsulta. Acordar límites y códigos de cobertura y contexto por hora. |
| Integración F02 | Acordar lista explícita de horas UTC por bloque con disponibilidad y motivo por hora, orden en solapes, bbox de centros por dominio, límites de recorte y si el servicio admite bbox WGS84 completo. Confirmar ejes 1D, máscara/null y serialización alternativa con centros y esquinas 2D si aparece una grilla curvilínea. Para punto, confirmar celda elegida y distinción entre máscara, null y contexto. |
| Zonas | Proponer `GET /v1/zones?domain=…` con IDs y versiones, Polygon/MultiPolygon GeoJSON WGS84. Acordar catálogo, acceso y paginación. |
| Recorridos | Proponer `GET /v1/routes?zone_id=…` con LineString WGS84 y referencias versionadas. Acordar granularidad, filtros y acceso. |
| Comparación | Proponer `POST /v1/plans/compare` con `forecast_id`, ID/versión de recorrido y hora por alternativa. Respuesta con cobertura y evaluación/motivo, versión de reglas y procedencia. Acordar soporte de GFS/IA y evidencia de umbrales antes de evaluar. |
| Conexión real | Acordar proxy/CORS y autenticación según geometrías piloto y autorización. Confirmar cómo se seleccionará un replay real y cómo se expone por separado del modo live. |

Los tres endpoints de planificación en la tabla se limitan a la propuesta y al entorno simulado. El contrato existente conserva agregación por polígono y persistencia idempotente de planes. Esas operaciones se integrarán cuando la interfaz las requiera. El encabezado `X-Pastoreo-Fixture` se envía exclusivamente con mocks activos.

I04 reutiliza IndexedDB v3 y conserva solo la intención y el recibo observado en Outbox. Las sesiones guardadas conservan los puntos. La sincronización verifica la huella antes de transmitir y requiere acción explícita. [Informe I04](../phases/I04_mobility_integration.md)

I04 mantiene Blob gzip monolítico, con plazos exclusivos de 225 s para lectura backend, 240 s en el proxy y 245 s en el navegador. Leaflet sigue disponible y MapLibre se carga bajo demanda.

F05.4 guarda una revisión territorial inmutable y un historial acotado en IndexedDB v4. Las reglas deterministas requieren margen de precisión y permanencia. Por decisión del responsable, F06 conserva teléfonos físicos, Safari/iOS, paquete topográfico offline, mediciones físicas de batería, GPU y rendimiento, operación exterior, suspensión y QA completo de PWA/WebGL en Firefox. La causa histórica de WinError 10053 sigue abierta. [Contrato](../GEOFENCE_CONTRACT.md)

F05.5 incorpora catálogo TypeScript estático y formatos Intl con es-PE y America/Lima. La preferencia se mantiene fuera de los contratos de dominio. [Contrato i18n](I18N_CONTRACT.md)

Se acepta el cierre técnico local de F05.5 con React, TypeScript e Intl. Las opciones y los estados se traducen al presentar, con fallback es-PE y seudolocalización en demo. Las traducciones revisadas por hablantes y la optimización de arranque pasan a F06, previa autorización. [Cierre F05.5](phases/F05_5_internationalization.md)

### F06.1 · Acceso a alternativas y controles existentes

Se eligió un enlace nativo a la sección de alternativas para reducir desplazamiento y conservar el historial en su ubicación conocida. Se mantuvieron la escala y los tokens de las vistas mientras se corrigieron la superficie del selector, la cascada de zoom territorial y la altura del aviso de Inicio. [Evidencia](phases/F06_1_product_refinement.md)

### F06-FINAL · MichiqÑan

Usar la marca seleccionada y poses estáticas oficiales. Separar los recursos de producción del material fuente y mantener la identidad PWA y de almacenamiento existente. [Cierre](../MICHIQNAN_FINAL.md)
