# Arquitectura frontend

El build real F05.1 emite un worker de shell con inventario cerrado. La demo usa otro origen. Las copias se guardan en IndexedDB por acción explícita. [Contrato local](phases/F05_1_offline.md#contrato-local)

F05.2 agrega un almacén Outbox en IndexedDB v2. Las escrituras habilitadas esperan la transacción local y conservan los bytes del POST. Ajustes permite conciliar resultados inciertos con los recibos existentes. [Contrato Outbox](phases/F05_2_sync.md#contrato-local)

| Ruta bajo `app/frontend/` | Responsabilidad |
|---|---|
| `src/app/` | Arranque, providers, shell, rutas y tokens CSS |
| `src/api/` | Contratos DTO y transporte HTTP centralizado |
| `src/features/weather/` | Consultas, presentación física → UI y pantalla de inicio |
| `src/features/herds/` | Registro y consulta ganadera, prototipos territoriales con mapa diferido |
| `src/features/planning/` | Consultas de zonas, recorridos y comparación pendientes de acuerdo |
| `src/mocks/` | Worker, handlers HTTP, fixtures y pruebas de integración |

Inicio → TanStack Query → cliente `fetch` → HTTP. MSW intercepta en modo simulado, antes de montar React. El cliente acepta una URL absoluta o relativa con `VITE_API_BASE_URL` (predeterminado `/api`). `VITE_ENABLE_MOCKS=true` activa el worker y etiqueta visible. Con mocks deshabilitados, Inicio consulta el catálogo live configurado y muestra su disponibilidad. P01 tiene replay privado y su modo operativo sigue sujeto a validación. Se usa cancelación de TanStack Query y un límite total de 8 s, también para leer el cuerpo. Un error permite reintentar. La caché en memoria conserva consultas recientes durante la sesión. El shell usa el estado de red del navegador y los errores HTTP se muestran en la consulta.

El transporte centraliza errores HTTP, de red, de tiempo, de respuesta y 202. Catálogo y punto comprueban la identidad antes de presentar datos. El catálogo comprueba las unidades físicas para evitar conversiones incorrectas. La presentación convierte K a °C, muestra la rapidez escalar de U/V en m/s y presenta la hora válida en `America/Lima`. La identidad de catálogo conserva emisión, adquisición, rango y vigencia como campos separados.

F02 carga Leaflet bajo demanda en `/mapa`. `GeoMap` ofrece navegación, selección, marcadores y GeoJSON WGS84. `WeatherLayers` dibuja celdas sobre un Canvas de Leaflet. El selector conserva bloque/hora en URL y usa el mismo catálogo, claves y presentación que Inicio. Los cuatro campos de cada grilla se consultan juntos y cambiar de capa reutiliza los datos. Las solicitudes obsoletas consumen el AbortSignal de TanStack Query. La geometría de planificación se conectará al visor cuando se acuerden los endpoints. La persistencia se integrará como módulo propio cuando se acuerden caducidad, privacidad y sincronización. Los textos son castellano y se preparan para ajustar su longitud. El despliegue con rutas de navegador requiere fallback a `index.html` para rutas de UI y un proxy o base explícita para la API.

[Contrato HTTP](../API_CONTRACT.md) · [Meteorología](../WEATHER_CONTRACT.md) · [Geografía](../GEO_DATA_CONTRACT.md) · [Decisiones](DECISIONS.md)

F03 consume las operaciones P08 de rebaños desde `VITE_DOMAIN_API_BASE_URL` y mantiene las claves TanStack bajo `domain/herds`. El adaptador HTTP centralizado conserva cancelación de lecturas. El formulario controla el reintento idempotente. Los prototipos territoriales se restringen a la demo, con geometría sintética de sesión y Leaflet bajo demanda. [Informe y contrato fijado](phases/F03_livestock_workspace.md)

F04 carga `features/planning` desde `/planificador/*`. Usa `domainUrl` para P03/P09 y consultas P02 para el catálogo y grilla. El borrador, el cuerpo de reintento y la selección humana viven en memoria. TanStack Query gobierna la lectura por UUID y MSW opera solo en demo. El motor y Pareto se consumen como resultados de P03. [Matriz de consumo](phases/F04_planning_workspace.md#matriz-de-consumo)

I03 comprob? en preview la configuraci?n real de origen com?n con P02 y P03/P09 y la consulta de planes guardados. [Informe I03](../phases/I03_planning_integration.md)


F05.3 incorpora movilidad en Recorridos e IndexedDB v3 con puntos por sesión y tiempo. Los cierres se recuperan como interrupciones y el visor Leaflet carga bajo demanda sin teselas. El candidato 3D permanece aislado. [Arquitectura GPS](phases/F05_3_gps.md) · [Relieve](phases/F05_3_terrain.md)

F05.4 comparte adquisición GPS en primer plano con Recorridos y ejecuta una máquina de estados local independiente de Leaflet y MapLibre. IndexedDB v4 agrega un registro transaccional limitado por perfil y un Web Lock protege configuraciones y eventos. [Contrato](../GEOFENCE_CONTRACT.md)
