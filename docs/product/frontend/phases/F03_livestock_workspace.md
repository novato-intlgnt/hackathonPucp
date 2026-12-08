# F03 · Experiencia ganadera y territorial

Intervención frontend en `develop-frontend`, para revisión del equipo. Base compartida con `develop` en `e21d731e0451c4f87134539d302f894a3a830c66`. Referencia de ambos contratos de dominio en `e425d6afa0fd4d290654d2e077d06b9def49529d` de `develop-backend`, inspeccionada mediante `git show`. P08 implementa el servicio en `a5c2067`. La fase se mantiene separada de I02 y de la activación meteorológica.

- `git show e425d6a:docs/product/backend/DOMAIN_API.md`
- `git show e425d6a:docs/product/backend/DOMAIN_MODEL.md`

Para una integración futura autorizada, usar los commits originales de las dos ramas desde el ancestro compartido. Una corrección contractual se publica una sola vez en su rama de origen y se incorpora por historial al integrar las ramas. [P08](../../phases/P08_livestock_domain.md) · [Flujo Git](../../GIT_WORKFLOW.md)

## Arquitectura de información y flujos

Se mantienen cinco destinos principales. `/rebano` reúne Rebaños, Pasturas y Recorridos. El listado lleva a registro y detalle, con regreso directo. El Planificador conserva su alcance futuro. Inicio y Mapa mantienen sus flujos meteorológicos. El ajuste compartido de navegación permite redistribuir destinos completos cuando crece el texto y retira el dock fijo en pantallas bajas.

| Flujo | Soporte y comportamiento |
|---|---|
| Alta de rebaño | POST P08. Nombre obligatorio y cantidad agregada opcional. Cero se muestra como cero. Campo vacío se envía como null. UUID v4 del navegador en origen seguro. |
| Reintento | Un solo envío pendiente y nueva solicitud solo por acción de la persona. Si la respuesta es incierta, se conservan los campos y UUID para repetir la operación. Un 409 ofrece generar un UUID nuevo de forma explícita. |
| Listado y detalle | GET P08. Páginas de 20 con cursor, orden de servidor, regreso a primera página, mensajes de carga, vacío y error. Invalidación del listado y actualización de caché de detalle al confirmar el alta. |
| Pasturas | Prototipo explícito de sesión en modo demo. Listado, detalle, captura y revisión de Polygon manual. La geometría representa uso declarado. |
| Recorridos | Prototipo explícito de sesión en modo demo. Consulta y creación de LineString manual. Planificación y observación GPS quedan pendientes. |
| Edición, archivo e historial de rebaños | Contratos propuestos. La interfaz P08 ofrece alta y lectura. |

El editor permite modificar el texto de coordenadas, revisar el trazo, cancelar y confirmar. Valida rangos, mínimos, duplicados consecutivos, cierre, orientación y cruces de un anillo local. Usa hasta 100 vértices como límite del prototipo. WGS84 y orden longitud, latitud. El mapa Leaflet se carga al consultar o previsualizar el trazo y funciona sin teselas. Conserva navegación y zoom de Leaflet. Los vértices se pueden consultar como texto. La validación definitiva, revisión de concurrencia espacial y límites de producción corresponden al adaptador backend.

## Transporte, mocks y conectividad

`VITE_DOMAIN_API_BASE_URL` configura el origen o ruta de dominio. El transporte común reutiliza errores, timeout y señal de cancelación. El origen meteorológico mantiene `VITE_API_BASE_URL`. P08 restringe Host y Origin a su listener loopback en 8001. Para habilitar uso desde navegador con P08 se necesita un origen común o un proxy local que respete ese borde. La configuración y pruebas del puente de servicios quedan para integración autorizada.

`npm run dev:demo` activa MSW. En real, un error se muestra en UI y únicamente un nuevo intento solicitado repite el transporte. Ningún error conmuta a simulación. Para revisar casos de ganadería en demo usar `/rebano?ganaderia=empty`, `/rebano?ganaderia=interrupted`, `/rebano/nuevo?ganaderia=interrupted` o `/rebano/nuevo?ganaderia=conflict`. El mock ganadero conserva altas, revisiones y cursor en memoria e imita 201/200/409. Los prototipos territoriales guardan ejemplos sintéticos en React/JS de sesión, sin emitir solicitudes a endpoints propuestos. Los fixtures meteorológicos previos se conservan.

La caché y el borrador son de memoria. Al recargar o salir de la experiencia se puede perder el borrador. P03 necesita gobernar identidades, revisiones y snapshots de planes. F05 deberá definir almacenamiento, caducidad, recuperación, privacidad y conciliación antes de implementar persistencia y sincronización del navegador.

## Auditoría visual y skills

- **Impeccable · Operate.** Extensión del sistema vigente con una lista legible, superficies de papel, ladera para acciones y foco visible. Georgia queda en el encabezado de página y el sistema sans en campos, acciones y datos. Las curvas de nivel conservan su papel en meteorología. El trazo territorial aporta la expresión visual cuando comunica geometría.
- **Mobile Native.** Objetivos de 48 px, campos de al menos 16 px, teclado numérico, redistribución de navegación y controles explícitos. Conservamos zoom del navegador y respuesta inmediata. Uso al sol, equipos económicos, edades y alfabetización diversa son hipótesis de diseño pendientes de campo. El texto quechua necesita revisión con hablantes locales.
- **Ponytail.** Reuso de shell, botones, tipo geográfico, transporte, caché, MSW y Leaflet. Se priorizó la captura de vértices por coordenadas y un mapa que previsualiza. Se descartaron librerías de dibujo, gestos propios, teselas para el prototipo, métricas decorativas y animaciones nuevas. Impeccable y Mobile Native cubren la revisión de esta extensión sin una exploración estética adicional.

## Verificación local

- Windows x64. TypeScript, build normal y demo, smoke de preview y 25 pruebas Vitest con replay histórico local. Las 38 pruebas Python pasaron con el mismo replay P02. SHA-256 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Lockfile frontend `6bdf4a6525251f20c46250accceefa4f0d8d40771d84e6ff5c2c45d51bb1d0d7`.
- Chrome headless verificó foco visible, validación asociada y foco en primer error, alta y confirmación, contexto vacío, la repetición del mismo cuerpo ante error de red, UUID nuevo tras conflicto, representación territorial y navegación sin desbordamiento horizontal en los anchos ensayados. La navegación se redistribuyó al 200 %. Se revisaron los pares de contraste de cuerpo sobre papel (13,79:1), texto secundario sobre superficie (7,39:1), acción principal (11,67:1), error sobre arena (7,02:1) y foco sobre superficie (5,33:1). La UI nueva carece de animaciones propias y las transiciones de ajuste de mapa se desactivan.
- El verificador I01 en dev completó Inicio → Mapa → punto contra replay real, incluido error de transporte sin sustitución por MSW. Se verificó la huella antes de servir. La ruta predictiva no requirió una inferencia nueva.
- Índice de 16 capturas sintéticas, mediciones JSON y verificador local en `.local-runs/pastoreo-f03/`, ignorado por Git. Las capturas de Mapa usan datos meteorológicos sintéticos y teselas externas bloqueadas. El replay privado de regresión queda en un subdirectorio separado.
- Las dependencias y workflows conservan los objetivos Windows, macOS Intel y Apple Silicon y Linux. Las ejecuciones de F03 acreditan Windows y emulación Chrome. Quedan pendientes CI, ejecución nativa en macOS/Linux, Android/iOS físicos, lector de pantalla y validación de campo.

### Paquetes de producción

| JavaScript | F03 sin comprimir | F03 gzip | I01 aproximado |
|---|---:|---:|---:|
| Inicial | 284,91 kB | 91,61 kB | 284 kB / 91 kB |
| Mi rebaño | 12,56 kB | 4,73 kB | Sin equivalente |
| Mapa, incluido Leaflet compartido | 164,88 kB | 49,22 kB | 165 kB / 49 kB |
| Editor territorial | 3,48 kB | 1,69 kB | Sin equivalente |
| Previsualización territorial, incluido Leaflet compartido | 154,02 kB | 45,18 kB | Sin equivalente |

Valores de Vite. Mi rebaño y Mapa cuentan el pequeño chunk de icono compartido. Leaflet y su CSS se solicitan bajo demanda. Los CSS inicial y ganadero pesan 14,13 / 3,99 kB y 3,61 / 1,09 kB respectivamente (sin comprimir / gzip). La comparación con I01 se limita a tamaños de producción.

Demo en preview, una sesión Chrome, latencia configurada MSW de 350 ms por consulta. Listado inicial 1.147 ms, apertura del formulario 49 ms, alta a detalle 448 ms y trazo hasta render 353 ms. Para listado a 128 kbps, 150 ms y CPU 4×, tres muestras de 2.599, 2.212 y 2.012 ms. Heap observado 18,5 MB y 16 solicitudes API en la sesión de prueba. Son tiempos de extremo a extremo con sondeo de 100 ms. El rendimiento de P08 y el de equipos físicos quedan por medir.

## Git y siguiente intervención

Implementación `4748e5c`, pruebas `a6fb8ea` y cierre documental en el commit de este informe. Se conservó el estado de `develop` en `e21d731`, `develop-backend` en `e425d6a`, `main` en `697dcf8` y el worktree M04 en `bad1ea3`. Graphify se actualizó por AST en el árbol local. Sus cambios generados se mantienen fuera de los commits F03 junto con los cambios previos de hooks, skills, Impeccable y evidencia. El flujo F03 usa commits locales selectivos y deja las integraciones posteriores para autorización separada.

La siguiente intervención debería acordar el alcance de I02 después de revisar F03. Para rebaños, comprobar el proxy/origen compartido con 200/201/404/409 y SQLite en el flujo de navegador. Para territorio, completar POST, listado y detalle de pasturas y recorridos junto con validación espacial, cursor, revisiones y pruebas de conflictos. Para incluir edición, archivado o historial, cerrar PUT con `operation_id` y `base_version`, conteos transaccionales y registro de manejo antes de habilitar cada acción. Resolver autorización de geometrías y alcance multiusuario antes del piloto.
