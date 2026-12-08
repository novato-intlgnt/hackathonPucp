# P09 · Persistencia ganadera y territorial

Lista para revisión técnica en `develop-backend`. El roadmap backend termina en P08 y el de F03 no reserva otro número. Se asignó P09, el siguiente disponible, a esta intervención autorizada. I02 conserva su propia autorización. [Roadmap](../ROADMAP.md)

## Auditoría de entrada y commits

Se creó un worktree en `.local-runs/domain-backend` para conservar el árbol de F03 con cambios locales previos. Al inicio, `develop-backend` estaba limpio en `e425d6a`, con implementación P08 en `a5c2067`. F03 consume ese contrato y registra implementación `4748e5c`, pruebas `a6fb8ea` y cierre `23f6589`. Se consultó con `git show`, incluido transporte, tipos, editor, mocks y documentación. El ancestro común de las ramas y la punta de `develop` eran `e21d731`. `main` estaba en `697dcf8` y M04 en `bad1ea3`. El remoto existente es `origin`. Índice inicial de backend y lista de stashes vacíos.

| Commit | Cambios |
|---|---|
| `672cdb8` | Validación geográfica y perfil fijado |
| `d17550e` | Migración, repositorio y rutas de dominio en una unidad funcional |
| `b4e2c5c` | Pruebas, benchmark y matriz CI |
| Commit de este informe | Contratos y cierre documental |

Los controles Git excluyen las bases, journals, copias, dependencias locales y configuración privada. Graphify se actualizó por AST en el worktree. Los archivos generados del grafo quedan locales, como en F03. El conjunto de cambios de P09 carece de cambios de frontend, ciencia o P02.

## Matriz F03 → API

Prefijo `/api` en el listener de dominio. La tabla usa el [contrato v1](../backend/DOMAIN_API.md). Las pruebas de P09 se ejecutaron directamente en SQLite y en HTTP loopback. Las acciones nuevas de interfaz requieren revisión de alcance en I02.

| Flujo | Método y endpoint | Estado y evidencia backend | Trabajo de I02 |
|---|---|---|---|
| Alta y reintento de rebaño | POST `/v1/herds` | 201, 200 con respuesta original y 409 por colisión. UUID del cliente, null y cero distintos. Reintento simultáneo y tras reinicio | Conservar UUID ante respuesta incierta. Verificar transporte, caché, visualización y conflicto. Refrescar detalle si hubo edición posterior a un alta repetida |
| Listado y detalle | GET `/v1/herds`, GET `/v1/herds/{id}` | Cursores UUID, orden estable, 404, persistencia real. Tipos F03 compatibles | Verificar rutas reales a través del proxy y desactivación de MSW |
| Alta, listado y detalle de pastura | POST/GET `/v1/zones`, GET `/v1/zones/{id}` | SQLite y validación Polygon con GEOS, procedencia manual, revisión en cadena. Reinicio, orientación, exclusión de huecos inválidos, geometrías fuera de P02 | Reemplazar estado de sesión por cliente del dominio en modo real. Conservar edición por coordenadas. Tratar 422/503 y página/cursor. El editor F03 solo captura un anillo |
| Alta, listado y detalle de recorrido | POST/GET `/v1/routes`, GET `/v1/routes/{id}` | SQLite, LineString manual, filtro por zona, vínculos verificados, pruebas HTTP y de repositorio | Conectar prototipo a API real. Si se habilitan vínculos, ofrecer selección opcional y errores de referencia |
| Edición y archivo | PUT `/v1/{herds,zones,routes}/{id}` | Revisión base y recibo de operación, archivo conserva detalle y relaciones. Pruebas de edición, archivo, enlaces y conflictos | Acordar si entra en primera entrega I02. Conservar cambios ante 409, recuperar revisión y pedir decisión a la persona |
| Historial | POST/GET `/v1/herds/{id}/records` | Conteo absoluto transaccional, observación, UTC, cursor, reintento. Pruebas de retroceso de conteo y rollback forzado | Acordar pantallas. Enviar instante con zona, UUID, revisión y conservar borrador. Mostrar fuente y tiempos distintos |

El frontend usa las mismas formas de `Herd`, `Versioned<Geometry>` y `Versioned<Line>` para los campos comunes. F03 tenía HTTP de rebaños y dos prototipos en sesión, así que todavía no consume las rutas territoriales. El filtro meteorológico `domain` queda en P03. Un recorrido manual representa un recorrido declarado. Las pasturas expresan uso declarado. Ambos carecen de certificación de derechos, seguridad, disponibilidad, capacidad de carga o desplazamiento real. Evaluar delimitación directa sobre mapa como deuda de usabilidad y conservar coordenadas como alternativa accesible.

## Persistencia, operación y restauración

SQLite v2 usa tablas STRICT, `PRAGMA user_version`, claves UUID, claves foráneas, índices para rutas por pastura, registros por rebaño y último conteo. SQLite ≥3.37 cubre STRICT y RETURNING. Se activa integridad referencial por conexión. `BEGIN IMMEDIATE` serializa cada mutación y el chequeo de recibo, versión, relaciones y escritura. Errores revierten la transacción. Se usa un timeout de SQLite de dos segundos. Los eventos admiten altas y lecturas, sin rutas de edición. El fichero local sigue sujeto a los permisos del sistema operativo, por lo que no ofrece un historial a prueba de manipulación administrativa.

El paso v1→v2 agrega tablas e índices y conserva todas las filas de rebaños. Se reconstruye el recibo de alta con la fila v1, que solo admitía altas y lecturas. Un error revierte DDL y versión. Una versión futura se rechaza. Arranque nuevo crea el mismo esquema final. El archivo conserva las relaciones y bloquea nuevas asociaciones y modificaciones. `updated_at` cambia con edición, archivo o conteo efectivo de revisión. Las observaciones conservan el instante declarado y no tocan el agregado.

Para una instalación existente, detener el servicio durante el cambio, mantener una copia privada con `sqlite3.Connection.backup` y verificar `PRAGMA integrity_check`, `PRAGMA foreign_key_check`, `user_version` y recuentos. Probar apertura en una copia separada antes de actualizar la base de trabajo. Para recuperar, detener el servicio, guardar la base problemática con sus auxiliares y abrir la copia validada mediante `--database`. Una copia v1 abierta con P09 vuelve a migrar. Conservar la copia v1 intacta si se necesita regresar a P08. Usar una ruta excluida y permisos de usuario local. La comprobación restauró una copia sintética mediante Backup API y comprobó integridad y lectura.

## Decisiones técnicas y portabilidad

| Opción | Dictamen |
|---|---|
| HTTPServer y sqlite3 | Se conservan. El número de rutas cabe en el enrutador explícito y JSON compartido. Las pruebas HTTP pasan con biblioteca estándar. Proceso serial y esquema HTTP documentado manualmente |
| FastAPI/Pydantic y ASGI | Buen candidato compartido por validación automática, OpenAPI, middleware y pruebas. Agrega servidor y dependencias con ruedas por plataforma. Posponer hasta justificar un borde compartido o un contrato automatizado |
| WSGI con Flask, ORM o PostGIS | Agregan dependencias y un borde de despliegue. PostGIS sería pertinente con búsqueda espacial o multiusuario. Las consultas parametrizadas de SQLite cubren el alcance |
| Validación acotada existente | Los controles de F03 sirven para respuesta temprana y se replican en el borde donde corresponde. LineString usa validación acotada y permite cruces propios y regreso por un tramo |
| Shapely/GEOS | Valida topología Polygon con huecos, autointersecciones y degeneración. Normaliza orientación sin invertir ejes ni simplificar. El adaptador se carga solo para escrituras Polygon |
| PyProj, GDAL, algoritmos propios | PyProj sería pertinente para métricas o reproyección, GDAL para formatos/transformaciones adicionales. Se descartó reimplementar topología compleja y calcular métricas sobre grados |

El perfil de pasturas utiliza equirements-domain-geo.txt` con Shapely 2.2.0 y NumPy 2.5.5, GEOS 3.14.1 en la rueda comprobada. El dominio base y los recorridos funcionan con biblioteca estándar y P02 detenido. Un Polygon sin perfil recibe 503. PyTorch queda fuera de ambos perfiles del dominio. No hubo cambios de lockfile científico ni frontend. Se verificaron ruedas publicadas CPython 3.15 para Windows x64, Linux x64 y macOS Intel/Apple Silicon. El objetivo macOS 15 está cubierto por las etiquetas de las ruedas. Instalación y ejecución nativa solo en Windows x64. Workflow de dominio configurado para las cuatro plataformas. CI remoto todavía pendiente. [Shapely 2.2.0](https://pypi.org/project/shapely/2.2.0/) · [NumPy 2.5.5](https://pypi.org/project/numpy/2.5.5/)

Skill aplicada: Ponytail. Se reutilizaron servidor, UUID, SQLite, paginación y pruebas con unittest. Se inspeccionó el inventario instalado. Las skills de interfaz no se aplicaron a esta fase. Se descartaron geocercas, captura GPS, métricas territoriales, ORM, microservicios y sincronización automática.

## Verificación y rendimiento

- Windows x64, Intel Core i7-8650U, Python 3.15.2 y SQLite 3.53.4. Pasaron 50 pruebas con el entorno científico existente y el perfil geoespacial. El intento inicial con el entorno de dominio pasó dominio y P02, y la suite completa necesitó las dependencias científicas ya instaladas.
- Sin paquetes de sitio se ejecutaron seis pruebas HTTP y seis de repositorio. Pasaron once y se omitió la de topología de Polygon por depender del perfil opcional. La suite completa sí validó Polygon. El dominio HTTP y el puente sintético funcionaron con P02 detenido.
- En el árbol F03 pasaron las 25 pruebas Vitest, incluida la consulta P02 real con el NPZ autorizado, y TypeScript. El ensayo HTTP independiente de Polygon comprobó 201/200 al habilitar el perfil y 503 con base vacía al omitirlo.
- La prueba de replay cotejó la grilla y el punto contra el NPZ autorizado M03@1, SHA-256 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Se verificó el 503 operativo en las regresiones de contrato. Se trabajó sobre el artefacto materializado y la ruta predictiva no se ejecutó.
- Verificación dirigida de privacidad con `git check-ignore -v --no-index`. El árbol de código del núcleo científico, P02, dependencias globales y frontend quedó intacto respecto de `e425d6a`.

Benchmark reproducible con `python -m tests.benchmark_domain` y el perfil geoespacial. Cinco bases temporales, 25 iteraciones por base, registros sintéticos. Veinticinco registros permiten medir una página de 20 con datos restantes. Cada polígono tiene 2.000 posiciones para ensayar el límite contractual. Tiempos de repositorio con SQLite y validación real, sin latencia HTTP, caché de aplicación ni emulación de navegador. Primera importación GEOS incluida. Una ejecución separada mide asignaciones Python con tracemalloc.

| Operación | Mediana ms | Máximo ms | Muestras |
|---|---:|---:|---:|
| Arranque y migración de base nueva | 21,349 | 35,598 | 5 |
| Alta de rebaño | 13,562 | 22,241 | 125 |
| Detalle de rebaño | 4,580 | 8,442 | 125 |
| Edición de rebaño | 11,452 | 22,631 | 125 |
| Conteo e historial transaccional | 16,223 | 25,606 | 125 |
| Lectura de historial | 5,044 | 11,399 | 125 |
| Alta de recorrido | 13,118 | 28,784 | 125 |
| Validación y alta de pastura de 2.000 posiciones | 78,773 | 480,489 | 125 |
| Listados de rebaño / recorrido / pastura | 5,408 / 2,498 / 116,027 | 6,181 / 3,805 / 162,299 | 5 por colección |
| Cuatro reintentos concurrentes, una sola alta | 54,231 | 64,377 | 5 lotes |

Cada base terminó en 6.340.608 B. Pico Python rastreado 7.939.239 B. El pico excluye memoria nativa de bibliotecas y el proceso completo. Las bases incluyen tres representaciones de la geometría de alta: registro, solicitud y resultado. Medir en equipos objetivo antes de aplicar optimizaciones o fijar presupuestos de carga de navegador.

## I02 · Propuesta y criterios

1. Tras aprobación, crear `integration/i02` desde `e21d731` o revalidar la base si cambian las puntas. Integrar commits originales de frontend y backend con merges controlados allí. Resolver `docs/DELIVERY.md`, `docs/STATUS.md`, `docs/product/ROADMAP.md` y `docs/product/STATUS.md` por contenido. P07/P08 solo están en backend y F03 en frontend. Contratos de dominio y su única actualización vienen de backend. Auditar workflows y gráfica de dependencias. El workflow de dominio y la configuración Vite deben coexistir sin resolver conflictos con cambios científicos.
2. Iniciar dominio local con `python -m pip install --only-binary=:all: -r requirements-domain-geo.txt` y `python -m app.herd_api --port 8001 --database .local-runs/pastoreo-domain/herds.sqlite3`. Iniciar P02 con `python -m app.weather_api <NPZ-autorizado> --port 8000 --origin http://127.0.0.1:5173`. Pasar el NPZ original por entorno o argumentos locales, tras cotejar su huella.
3. Usar Vite local en `127.0.0.1:5173` con `npm run dev -- --host 127.0.0.1 --strictPort`. Fijar `VITE_API_BASE_URL=/api`, `VITE_DOMAIN_API_BASE_URL=/domain-api`, `VITE_WEATHER_MODE=historical` y `VITE_ENABLE_MOCKS=false`. Propuesta de rutas de proxy: `/api/*` → P02 y `/domain-api/v1/*` → `http://127.0.0.1:8001/api/v1/*`. Aplicar validación exacta de Host y Origin en middleware antes de reenviar, y ajustar únicamente el Host y el Origin ya validado del salto local al listener correspondiente. Denegar destinos dinámicos, mantener puertos fijos y preservar estados, cuerpos y `Cache-Control`. Traducir `Location: /api/v1/…` de dominio a `/domain-api/v1/…`. Probar el borde también en preview antes de afirmar equivalencia. Un solo listener con adaptadores es posible pero acopla el despliegue. Ampliar orígenes permitidos y CORS mantendría dos bases HTTP en navegador y más configuración. Se recomienda proxy de origen común.
4. El ensayo aislado `test_same_origin_proxy_with_isolated_domain` hace un POST real pasando por un proxy sintético y comprueba lectura persistente, rechazo directo por P08/P09 y rechazo de origen externo en el proxy. Sirve para comprobar la traducción del salto. La configuración Vite y el flujo de navegador quedan para I02.
5. Aceptación I02: ejecutar Python, el workflow multiplataforma, TypeScript, Vitest, build y smoke, y verificar navegador local sin MSW. Crear rebaño y territorio desde F03, consultar detalle y paginación, reiniciar servicios y confirmar SQLite. Repetir después de una respuesta perdida, confirmar 404/409/422/503 y que abrir el frontend con P02 apagado permite el dominio. Cotejar replay, modo operativo 503 y error de transporte sin simulación automática. Verificar los flujos de edición e historial si quedan autorizados en el alcance. Comprobar privacidad e ignorados antes de cualquier integración posterior a develop.

Para P03, definir snapshots y referencias a revisiones territoriales antes de persistir planes. Para F05, acordar persistencia del borrador y sus identificadores, caducidad, tratamiento de archivo, rebobinado de paginación ante insertos, conciliación tras 409 y política de conservación de recibos. Antes de uso compartido o piloto, exigir autenticación, autorización por ámbito, transporte seguro, consentimiento y retención de geometrías e historial. El servicio y las pruebas usan loopback.

**Recomendación.** P09 puede pasar a revisión del equipo. Con aprobación, I02 puede comenzar en local con el perfil Polygon y el proxy propuesto. Quedan pendientes la conexión efectiva de F03 en navegador, la revisión de qué acciones nuevas expone I02, CI remoto y ejecución nativa en macOS/Linux. Las puertas científicas y de permisos de P07 siguen vigentes.
