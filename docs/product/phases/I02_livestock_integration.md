# I02 · Integración ganadera y territorial

I02 integra F03 y P09 con el replay histórico I01. Los datos de dominio de la verificación son sintéticos y viven en SQLite local. M03@1 consume el NPZ autorizado con SHA-256 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. El modo meteorológico operativo devuelve 503. Se conserva el núcleo científico y el estado de M02, M03, M04 y Z06.

## Cierre local

`develop` integró I02 con el merge `b5015d5` a partir de `5c455c8`. La verificación posterior repitió 50 pruebas Python, 27 Vitest con P02, TypeScript, build, smoke de preview, proxy y lectura de SQLite en Chrome a través del preview del árbol `develop`. La primera corrida Python posterior al merge registró un `WinError 10053` transitorio en el POST directo de origen no permitido de la prueba P09. Pasaron la repetición dirigida y la suite completa consecutiva, con el rechazo Host/Origin confirmado en el proxy dev y preview. Se registró el incidente con las pruebas intactas.

El runner I01 con los pines corregidos también pasó en Chrome, con datos históricos, grilla, punto y teselas bloqueadas. La prueba adicional en preview creó un Polygon con hueco, editó su nombre y comprobó que la geometría completa permanecía idéntica y la nueva revisión era la cadena `"2"`. El contraste calculado en los controles revisados fue 14,90:1 para texto sobre superficie, 11,67:1 para el botón principal y 5,33:1 para el anillo de foco sobre superficie.

## Git

| Referencia de entrada | Commit |
|---|---|
| Base común y `develop` | `e21d731` |
| `develop-frontend`, F03 | `23f6589` |
| `develop-backend`, P09 | `025bf85` |
| `main` | `697dcf8` |
| Worktree científico M04 | `bad1ea3` |

Índices sin cambios staged y sin stashes al inicio. Frontend tenía hooks y Graphify modificados, además de skills, Impeccable, lock local de skills y evidencia sin seguimiento. Backend tenía Graphify modificado. M04 tenía cambios en `docs/research/M04.md`. El worktree dedicado `.local-runs/i02` conservó estos árboles. La enumeración global de ignorados encontró directorios históricos con acceso restringido. La comprobación dirigida confirmó que SQLite y auxiliares, NPZ, capturas, `.env.local` y dependencias se mantienen fuera del índice.

Merge F03 `cb5279d` sin conflictos. Merge P09 `caa21d6` tras resolver `docs/DELIVERY.md`, `docs/STATUS.md` y `docs/product/ROADMAP.md` por contenido. `docs/product/STATUS.md` se combinó automáticamente. P07, P08, F03, P09 e I01 conservan sus informes. Los tres workflows se preservan. El lockfile frontend conserva los pines y registra las actualizaciones dirigidas de seguridad. Graphify se regeneró en el worktree dedicado y sus salidas locales se preservaron en ambos frentes.

| Commit | Alcance |
|---|---|
| `9729690` | Proxy y cliente PUT |
| `80ee872` | Edición ganadera, conteo, historial, conflicto y recibos |
| `d2daf17` | Pasturas, recorridos, vínculos y edición territorial |
| `3c75fed` | Pruebas HTTP, navegador y benchmark |
| `fbb27be` | Actualización dirigida de Vite y React Router |
| `3a8876b` | Demo explícita, teclado y ampliación |

## Matriz funcional

| Flujo | Servicio y verificación |
|---|---|
| Alta, listado cursor y detalle de rebaño | P08. Cantidad desconocida y cero distintos. UUID y cuerpo constantes en reintento incierto |
| Edición de nombre y archivo | PUT P09 con revisión numérica. Confirmación de archivo. Detalle e historial accesibles por enlace |
| Conteo absoluto y observación | POST de manejo P09 con UUID estable. Conteo con revisión base. Hora introducida en Lima y convertida a UTC; historial muestra observación y recepción |
| Pasturas | Polygon WGS84 longitud, latitud. Alta, detalle, listado cursor, edición y archivo P09 |
| Recorridos | LineString manual. Alta, detalle, listado cursor, edición y archivo P09. Vinculación opcional con rebaño y pastura |
| Conflictos y recibos | Consulta del recurso vigente, borrador conservado y confirmación humana antes de nueva escritura. Los recibos antiguos invalidan consultas para seguir mostrando el estado vigente |
| Demo | F03 explícita, con ejemplos de sesión. Los errores de transporte del modo real se conservan como errores |
| Meteorología | P02 e I01. Histórico M03@1 con punto/grilla y operativo 503 |

El editor mantiene coordenadas con revisión cartográfica y permite capturar hasta 100 vértices y un anillo. El backend admite hasta 2.000 posiciones Polygon, incluyendo cierres y huecos, y un cuerpo territorial de 128 KiB. Se consultan todos los anillos. Para geometrías fuera de la capacidad del editor, se habilitan operaciones de atributos con geometría intacta. El control topológico P09 es autoritativo. Se conserva la captura por coordenadas y se aplaza el dibujo directo hasta diseñar su interacción táctil y de teclado con zoom, navegación y corrección de vértices.

## Ejecución local reproducible

Usar Node del pin del repositorio y CPython 3.15.2. Copiar `app/frontend/.env.example` a `app/frontend/.env.local`, o exportar las cuatro variables equivalentes. Para demo, usar el modo explícito `npm run dev:demo` con su archivo `.env.demo` y evitar sobreescribir sus variables con las del modo real en el entorno del proceso.

```dotenv
VITE_API_BASE_URL=/api
VITE_DOMAIN_API_BASE_URL=/domain-api
VITE_WEATHER_MODE=historical
VITE_ENABLE_MOCKS=false
```

Windows PowerShell, desde el repositorio, con una ruta autorizada definida en `PASTOREO_REPLAY`:

```powershell
if ((Get-FileHash -LiteralPath $env:PASTOREO_REPLAY -Algorithm SHA256).Hash -ne 'dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f') { throw 'NPZ distinto del autorizado' }
uv venv --python 3.15.2 .local-runs/domain-env
uv pip install --python .local-runs/domain-env/Scripts/python.exe --only-binary :all: -r requirements-domain-geo.txt
# Una terminal por servicio
.local-runs/domain-env/Scripts/python.exe -m app.weather_api $env:PASTOREO_REPLAY --port 8000
.local-runs/domain-env/Scripts/python.exe -m app.herd_api --port 8001 --database .local-runs/i02-synthetic.sqlite3
# En otra terminal
cd app/frontend
npm.cmd ci
npm.cmd run dev
```

macOS Intel, Apple Silicon y Linux, con la distribución nativa de Python y Node:

```sh
python3 -c 'import hashlib,os; actual=hashlib.file_digest(open(os.environ["PASTOREO_REPLAY"],"rb"),"sha256").hexdigest(); assert actual=="dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f"'
uv venv --python 3.15.2 .local-runs/domain-env
uv pip install --python .local-runs/domain-env/bin/python --only-binary :all: -r requirements-domain-geo.txt
# Una terminal por servicio
.local-runs/domain-env/bin/python -m app.weather_api "$PASTOREO_REPLAY" --port 8000
.local-runs/domain-env/bin/python -m app.herd_api --port 8001 --database .local-runs/i02-synthetic.sqlite3
# En otra terminal
cd app/frontend
npm ci
npm run dev
```

Abrir `http://127.0.0.1:5173`. Para preview local, detener dev o usar `npm run preview -- --port 4173` tras `npm run build`. El perfil geo fija Shapely y NumPy. P02 puede usar un entorno independiente con el NumPy fijado por sus requisitos. La matriz de workflows prevé Windows, macOS Intel, Apple Silicon y Linux. Se ejecutó en Windows x64. La matriz remota, ejecución nativa adicional, dispositivos físicos y validación de campo siguen pendientes.

### Proxy local

Vite dev y preview enlazan en loopback. El middleware comprueba Host exacto del listener y Origin exacto si viene presente. Permite GET en P02 y transmite GET, POST, PUT en P09, con comprobación adicional en el backend. Fija upstreams a `127.0.0.1:8000` y `127.0.0.1:8001`, reconstruye el Host y solo reescribe Origin validado al origen del listener local. El salto usa un conjunto acotado de cabeceras. Cuerpos de escritura requieren Content-Length, con 4.096 B de dominio y 128 KiB de territorio. El timeout de proxy es 6,5 s; el cliente espera 8 s. Preserva estados, Content-Type, Cache-Control y cuerpos, y traduce Location del dominio. Los fallos de upstream devuelven 503 específico. Vite sirve verificación local.

## Pruebas y rendimiento

- Regresión inicial tras merges: 50 pruebas Python incluidas dos omisiones de perfil/replay, 24 Vitest y una omisión de replay, TypeScript válido. Con perfil geo y NPZ fijado: 50 Python sin omisiones. Incluye migración sintética v1→v2, integridad, transacciones, relaciones, geometría, ausencia de perfil, orden de observación y replay contra NPZ.
- Vitest final con P02 real: 27 pruebas. Cubre PUT, cancelación, timeout, error estructurado, respuesta ilegible, revisión territorial en cadena, P02 y separación de mocks. TypeScript, build real, build demo y smoke de preview pasaron.
- `node scripts/smoke-i02-proxy.mjs` verifica Host, Origin, método, tamaño, 200/201/404/409/422/503, no-store, Location, prefijos y recibos en dev y preview. Usar `I02_PORT=4173` en preview.
- `node scripts/qa-i02.mjs` con `I02_CHROME` ejecuta Chrome real con SQLite sintético. Verifica alta, conflicto, reintento tras pérdida de respuesta, recibo antiguo, conteo, observación, edición de pastura, recorrido vinculado y archivo. Comprueba que el navegador carece de controlador MSW. Se detuvo P02 con P09 disponible y luego P09 con P02 disponible, comprobando los errores específicos y la independencia en Chrome. Se reiniciaron ambos servicios y una nueva sesión confirmó rebaño, conteo, observación, pastura, recorrido y archivos. SQLite devolvió `integrity_check=ok`, cero violaciones referenciales y esquema v2. Usar `I02_RESUME=1` después de reiniciar los servicios y `I02_ABSENT=weather` o `domain` en ensayos de aislamiento.
- Windows x64, Intel i7-8650U, Chrome 158.0.8127.108, Node 26.14.0/npm 11.21.3 y Python 3.15.2. `node scripts/benchmark-i02.mjs` mide HTTP loopback de extremo a extremo con Node y SQLite, cinco muestras secuenciales por tipo y sin caché HTTP de dominio. Dev y preview compartieron la misma base creciente y los resultados se presentan como mediciones independientes.

| Operación HTTP | Dev mediana ms | Preview mediana ms |
|---|---:|---:|
| Listado / alta / detalle rebaño | 11,59 / 26,22 / 8,43 | 13,46 / 21,51 / 6,38 |
| Editar / archivar rebaño | 22,00 / 20,12 | 18,58 / 21,33 |
| Conteo / observación / historial | 27,84 / 26,39 / 11,24 | 24,49 / 20,48 / 8,87 |
| Alta / edición recorrido | 27,89 / 28,78 | 18,39 / 20,87 |
| Alta / edición Polygon 5 | 25,32 / 21,56 | 19,43 / 19,12 |
| Alta / edición Polygon 100 | 29,28 / 26,85 | 25,39 / 23,08 |
| Alta / edición Polygon 2.000 | 110,91 / 115,69 | 94,88 / 128,61 |
| Detalle Polygon 2.000 | 35,17 | 21,83 |

Los detalles Polygon de 5, 100 y 2.000 posiciones transfieren 334, 4.145 y 79.477 B de JSON. Las páginas mixtas alcanzaron 420.026 B en dev y 594.924 B en preview. Solo la transferencia de 79.477 B ocuparía aproximadamente 4,97 s, 1,24 s y 0,32 s a 128, 512 y 2.000 kbps, respectivamente, antes de latencia y procesamiento. Mantener paginación y no-store. Si el piloto confirma el costo de los listados, evaluar un contrato resumido que cargue geometría bajo demanda. Bundle real gzip inicial JS 91,64 kB y CSS 3,99 kB. Diferidos gzip aproximados 6,62 kB Mi rebaño, 4,37 kB territorio y 44,69 kB Leaflet JS en el build de la primera verificación. Las cifras de dev y preview en la tabla preceden al parche dirigido de dependencias.

La prueba territorial en preview midió llegada del SVG en el navegador con latencia configurada de 150 ms, CPU ×4, teselas externas bloqueadas, caché HTTP desactivada y una observación por combinación. El primer trazo también cargó Leaflet. A 128, 512 y 2.000 kbps, 2.000 posiciones tardaron 5,48, 1,56 y 0,61 s. Los trazos de 100 posiciones tardaron 0,72, 0,35 y 0,28 s. El heap JS observado fue de 4,3 a 7,7 MB, excluye memoria nativa y total de Chrome. En tres arranques hasta respuesta HTTP válida, las medianas fueron P02 1.258 ms, P09 con base nueva 467 ms, Vite dev 1.353 ms y preview 1.419 ms con los pines corregidos. No se controló la caché del sistema operativo.

## Evidencia visual y acceso

Las capturas, métricas JSON y perfiles efímeros de QA quedan bajo `.local-runs/i02-browser` dentro del worktree y son ignorados por Git. Inicio/Mapa usan el replay privado; rebaños y territorio, datos sintéticos. La revisión preservó la paleta, tipografía, superficies y navegación existentes. Se emplearon Ponytail, Impeccable para extender el sistema existente y Emil Design Engineering para estados y controles sin movimiento adicional. Se descartaron rediseño, librería de dibujo y gestos nuevos. Las vistas emuladas abarcan escritorio, móvil vertical, horizontal, tablet y ampliación CSS del 125 % y 200 %. La prueba de registro comprobó avance de foco con Tab, contorno visible, etiquetas, controles de 48 px, preferencia de movimiento reducido y ausencia de desbordamiento horizontal en los doce casos de tamaños y ampliación. La revisión local deja pendientes dispositivos físicos y una auditoría WCAG integral.

| Archivos | Vistas |
|---|---|
| `01-*` a `06-*` | Inicio, Mapa, rebaños, alta, detalle, edición |
| `07-*` a `10-*` | Conflicto, interrupción, conteo e historial |
| `11-*` a `15-*` | Editor, pastura, recorrido con vínculos, confirmación y archivo |
| `16-*`, `17-*` | Móvil, horizontal, tablet y ampliación |
| `18-*`, `19-*`, `20-*` | Ausencia de cada servicio y foco del registro |

## Límites y siguiente fase

Antes de piloto o uso compartido quedan autenticación, autorización por ámbito, consentimiento, retención de historial y geometrías y transporte seguro. El historial guarda eventos de manejo y continúa sujeto a los permisos del sistema operativo. `npm audit` reportó avisos de lectura de archivos en Vite dev y avisos en React Router. Se actualizaron Vite a 7.3.8 y React Router a 7.18.7 en el lockfile y se repitió la validación. `npm audit --omit=dev` pasó con cero avisos. La auditoría completa sigue marcando dependencias de prueba incluidas por Vitest, con dos avisos críticos. La ejecución I02 usa `vitest run` con código y configuración locales de confianza, sin publicar una API, modo browser ni servicios de pruebas. La actualización mayor del ejecutor de pruebas queda pendiente fuera del cierre local.

F05 debe resolver persistencia de borradores e identidades, caducidad, privacidad, reintentos, conciliación y política de recibos. La propuesta para P03 conserva referencias a rebaños, revisiones territoriales, snapshots meteorológicos, identidad de planes, procedencia, restricciones y reproducibilidad. Corresponde proponer P03 al equipo tras la aceptación de I02 y acordar su alcance bajo autorización separada.
