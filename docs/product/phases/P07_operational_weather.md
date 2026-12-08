# P07 · Viabilidad meteorológica operativa

**Cierre de adquisición satisfactorio, viabilidad predictiva condicionada.** El commit `a4a1099` registra seis GRIB2 adquiridos directamente de NOAA NOMADS de un mismo ciclo, 24 mensajes RH/T/U/V validados, grilla 17 × 13 con centros exactos y dos ventanas completas. Una ventana se observó disponible antes de su hora objetivo. Sigue vigente el 503 de P02 en modo operativo sin snapshot autorizado.

Siguen abiertos linaje oficial de 2024, equivalencia meteorológica, validación por ciclo y horizonte, generalización de Z06, inferencia operativa, redistribución y validación de campo.

Preguntas para revisión del equipo antes de cualquier contacto: ¿qué producto, versión, niveles y unidades GFS corresponden a cada variable de 2024? ¿Se pueden obtener ciclos, plazos y metadatos por hora, incluidos empalmes y ajustes? ¿Qué artefactos pueden redistribuirse y bajo qué términos?

**Dictamen del 7 de diciembre de 2026 (Lima).** NOAA entregó un recorte GFS por ciclo para todo el dominio de entrada. La viabilidad predictiva de M03@1 queda pendiente. El dataset oficial identifica GFS vía Open-Meteo, pero el contrato y los NPZ no aportan linaje por hora suficiente para verificar niveles, producto y versión exactos, ciclos, plazos, empalmes ni procesamiento de 2024. El predictor exige además la huella del bloque histórico oficial. La prueba termina en adquisición y validación de insumos. [Contrato de datos](../../DATA_CONTRACT.md) · [P01](P01_weather_engine.md) · [Predictor](../../../app/weather_engine.py)

P03 conserva su alcance de PWA y planificación. Esta intervención autorizada toma P07 en `develop-backend`. Inicio en `develop` y cambio a backend con ambos en `e21d731`, igual que frontend. Se verificaron `integration/i01=03eb92e`, merge `f32b1d0`, `main=697dcf8` y worktree M04 `bad1ea3`. Se conservaron cambios locales de hooks, grafo, skills, Impeccable y matriz histórica. [Flujo Git](../GIT_WORKFLOW.md) · [I01](I01_git_audit.md)

## Fuentes y compatibilidad

- **NOAA/NCEP NOMADS.** GFS determinista `pgrb2.0p25`, GRIB2 en grilla global de latitud/longitud de 0,25°. Ciclos 00, 06, 12 y 18 UTC. Paso horario hasta f120, luego cada 3 h hasta f384. Grib Filter permite seleccionar variables, niveles y región por HTTPS. La retención es móvil. NCEP publica un monitor de producción y NOMADS pide espaciar al menos 10 s las descargas en bucle. La hora del ciclo no es la de entrega. Medir primera disponibilidad de cada mensaje requerido, por ciclo y horizonte, en el canal efectivo. Esta sonda da un límite superior puntual, sin caracterizar la latencia típica. [Inventario](https://www.nco.ncep.noaa.gov/pmb/products/gfs/) · [Cadencia](https://www.nco.ncep.noaa.gov/pmb/products/gfs/nomads/) · [Grib Filter](https://nomads.ncep.noaa.gov/info.php?page=gribfilter) · [Monitor](https://www.nco.ncep.noaa.gov/pmb/nwprod/prodstat_new/)
- **NOAA NODD en AWS.** Distribución pública de GFS por ciclo en `noaa-gfs-bdp-pds`. Para el mismo producto, los índices y rangos HTTP permiten seleccionar mensajes completos antes de recortar localmente. Confirmar disponibilidad histórica y cotejar versión, contenido y tiempo de llegada antes de adoptar esta ruta. Sin latencia medida para AWS en P07. Los productos 0,5° y 1° son incompatibles con la grilla contractual de entrada. [Registro NOAA](https://registry.opendata.aws/noaa-gfs-bdp-pds/)
- **Adquisición existente.** `OfficialReplayProvider` verifica hashes de test y estática y entrega el bloque histórico. `WeatherBlock` es reutilizable para validar unidades, ejes, UTC, finitud y consistencia de metadatos tras decodificar, con procedencia por mensaje validada antes de construirlo. `OpenMeteoProvider` sirve para cotejo de coordenadas, series y unidades. Convierte °C a K y viento de procedencia a U/V. Carece de ciclo/plazos trazables y P01 recibió nulos y unidades indefinidas. El ejemplo `gfs_forecast.py` corresponde al starter. [Código de adquisición](../../../app/weather_sources.py) · [Contrato](../WEATHER_CONTRACT.md)

| Original | NOAA GRIB2 | Nivel candidato | Unidad y convención | Resolución/cadencia | Transformación | Disponibilidad y estado frente a M03 |
|---|---|---|---|---|---|---|
| RH | RH, 0/1/1 | 2 m AGL | %, instantánea | 0,25° / 1 h hasta f120 | Decodificar y ordenar | Inventario y sonda; pendiente de comprobación histórica de nivel y cálculo de RH |
| T | TMP, 0/0/0 | 2 m AGL | K, instantánea | 0,25° / 1 h hasta f120 | Decodificar y ordenar | Inventario y sonda; pendiente de comprobación histórica del nivel y ajuste de elevación |
| U | UGRD, 0/2/2 | 10 m AGL | m/s, este positivo | 0,25° / 1 h hasta f120 | Decodificar y comprobar orientación del vector antes de ordenar | Inventario y sonda; pendiente de comprobación histórica de nivel y rotación |
| V | VGRD, 0/2/3 | 10 m AGL | m/s, norte positivo | 0,25° / 1 h hasta f120 | Igual que U | Inventario y sonda; pendiente de comprobación histórica de nivel y rotación |
| Estática y DEM | `static.npz` oficial local | Grilla WRF | DEM en m, filas hacia el norte | 70 × 35, ~3 km / fija | Reutilizar estática y hash congelados | Disponible localmente y compatible con los bundles del replay. Permisos operativos pendientes |
| Ciclo, lead y emisión históricos | Metadatos GRIB2 y registro de disponibilidad | Por mensaje | UTC y horas | Por mensaje | Emparejar por ciclo, lead y validez | No disponibles en el bloque oficial. El GRIB2 actual da inicialización y lead. La emisión del producto se registra aparte |

Los identificadores son disciplina/categoría/parámetro GRIB2. Los niveles históricos requieren confirmación de la organización. La geometría compatible por transformación verificada solo acredita representación. El cotejo meteorológico requiere pares de 2024 con el mismo origen y régimen, separados por hora, horizonte y elevación. Medir faltantes, diferencias por variable, cuantiles, sesgo, extremos y coherencia espacial. Posibles cambios de distribución incluyen cambio de versión GFS, análisis frente a pronóstico, ajustes de Open-Meteo, altitud de superficie y clima estacional. [Inventario de niveles y unidades](https://www.nco.ncep.noaa.gov/pmb/products/gfs/gfs.t00z.pgrb2.0p25.f003.shtml)

## Tiempo, espacio y receta congelada

| Miembros | Ventana válida | Dependencia |
|---|---|---|
| SK02 E04, calibrated, dilated, U-Net, W01 y W02 | Tres frames horarios `t−2,t−1,t` en el bloque de consulta | Configuración congelada de cada bundle, reloj UTC, DEM y normalización. La política starter sustituye internamente el lag ausente por el frame de la hora objetivo. Exigir los tres frames reales en la prueba y excluir el calentamiento de los objetivos emitidos |
| SK02 Ridge EOF64 y Kernel half15 | Mismos lags exactos, más hora e indicadores | Concatenación cronológica de GFS de ajuste 2024 y consulta, con 2.935 referencias, climatologías y estadísticos fijos. Los huecos históricos conservan su codificación interna congelada |
| C02 y C03 | `t−2,t−1,t`; fallback causal de hasta 1 h por lag | RAL T00 antepone dos filas finales de train. Por distancia temporal no dan contexto a un ciclo actual. Usa anomalías por hora de origen, disponibilidad y edad, pendientes del DEM y climatología WRF congelada |
| Z06 | Solo GFS válido a las 00 UTC | Cuatro esquinas por celda más los cuatro canales bilineales, estática y bundle congelado |

Para una primera verificación con ventana completa, exigir un solo ciclo y todos los leads contiguos requeridos ya recibidos al emitir. Sea `C` la inicialización, `f` el lead y `t=C+f` la validez. Para objetivos de la receta (múltiplos de 3 UTC), `f≥3` permite obtener los tres frames del mismo ciclo en el rango horario. Validar inicialmente dentro de f120 y exigir `adquisición ≤ emisión < t` para cada objetivo futuro. Un objetivo f000 carece de lags negativos del mismo ciclo y llega después de su validez. Z06 a 00 UTC podría recibir, por ejemplo, f006 del ciclo anterior 18 UTC. Su validez sería 00 UTC, aunque la emisión tendría que preceder a esa hora. La sonda descargada después de 00 UTC acredita disponibilidad retrospectiva, así que ese intento no reúne esta condición de emisión. Los tiempos válidos futuros que ya existen en archivos publicados son pronósticos conocidos al emitir. Los análisis publicados después, archivos tardíos y rellenos inventados quedan fuera. Un futuro empalme requiere política por lead, prueba retrospectiva con disponibilidad real y aprobación científica. [Arquitectura M03](../../ARQUITECTURA_M03.md) · [Ventanas](../../../src/hackathonpucp/pipeline.py)

La entrada contractual es lat/lon regular con GFS norte→sur y oeste→este, de −7,25° a −11,25° y de −79° a −76°. La envolvente equivalente en GRIB2 es 281°–284° E. Comprobar plantilla y datum/forma de la Tierra del GRIB, normalizar la longitud y ordenar por coordenadas físicas. Verificar 17 × 13 centros exactos y cobertura del objetivo, sin reproyectar a partir de índices. La salida conserva centros WRF 70 × 35, sur→norte y oeste→este, DEM y huellas. Reutilizar bilineal por coordenadas, orden de esquinas, normalización y pendientes congeladas. Las máscaras de referencia WRF pertenecen al ajuste/evaluación. Para servir, conservar huella espacial y política de cobertura P02 y distinguir ausencias de entrada de puntos fuera de dominio. [Contrato geo](../GEO_DATA_CONTRACT.md)

### Z06 · Evidencia insuficiente

Regresión Ridge multisalida por celda con 123 casos de ajuste de 00 UTC y penalización 1. El bundle guarda medias y coeficientes estimados con WRF de 2024. Al inferir necesita GFS de esa hora, las cuatro esquinas y la proyección bilineal sobre la grilla congelada. WRF contemporáneo no interviene. El ensamblado sustituye los cuatro canales a las 00 UTC, convierte Z06 a float32 para insertarlo y recorta RH tras la composición. Los miembros SK02 y RAL también conservan sus referencias WRF ajustadas. La aplicabilidad computacional de Z06 depende de los mismos insumos y permisos. Su transferencia meteorológica sigue sin medir. Comparar por lead, elevación, estación y extremos frente al GFS de base y una referencia independiente. Una ablación sin Z06 o una recalibración serían candidatos científicos separados, con nueva identidad, evaluación y autorización. [Z06 y composición](../../ARQUITECTURA_M03.md#4-z06) · [Implementación congelada](../../../experiments/phase08c_production.py)

## Sonda reproducible

NOMADS, inicialización 2026-12-07 18 UTC. Tres archivos del mismo ciclo prueban una ventana horaria completa de medianoche. El primer intento f006 en sandbox falló por conexión TCP. Las URLs construidas en comillas simples con una variable de PowerShell devolvieron HTTP 500. Las solicitudes con leads literales corrigieron la construcción. Almacenamiento excluido por Git. La primera disponibilidad real de estos archivos es desconocida.

| Lead | Hora válida UTC | Adquisición UTC 2026-12-08 | HTTP | Bytes | Segundos | SHA-256 |
|---|---|---|---:|---:|---:|---|
| f004 | 2026-12-07 22:00 | 01:09:22 | 200 | 1906 | 0,566643 | `8bc9a9249300a5cb64d8d79de4903cd9a728e03d3b4e3edf51b92908f21a4e97` |
| f005 | 2026-12-07 23:00 | 01:09:05 | 200 | 1878 | 0,552983 | `7a3c1608e4fda13057ca6a90c7e2ef9fe76afde1871a8f8fe73bde9aa9c51e12` |
| f006 | 2026-12-08 00:00 | 00:55:06 | 200 | 1878 | 0,907476 | `1568ef485ef5ad0a2c7ed3fb739ba2f8888dcf179eecb2d47b41ef60651145d4` |
| f007 | 2026-12-08 01:00 | 01:11:05 | 200 | 1878 | 0,667058 | `dd65b59c4bef29add0c5c15036d4902449522c9ec7a1e33cb3be63a98e4b0eae` |
| f008 | 2026-12-08 02:00 | 01:11:16 | 200 | 1878 | 0,613109 | `10c7919eccc44f09fe2d3cb093fdb4d824e633368340f160a3d2ac71709bf50f` |
| f009 | 2026-12-08 03:00 | 01:11:27 | 200 | 1851 | 0,751510 | `77106361ef64d36c56624f43ee2ce7b6affb7b7305e07017c0b8f940f733c37a` |

La segunda ventana reúne f007–f009 a las 01:11:27 UTC, **1 h 48 min 33 s antes de la validez objetivo de 03 UTC**. Esto acredita disponibilidad previa a una emisión hipotética para ese objetivo y ciclo, con los tres frames procedentes del mismo pronóstico. El lag de 01 UTC ya había pasado a la hora de adquisición y su archivo seguía siendo un pronóstico f007 del ciclo 18 UTC. Se verificaron los 24 mensajes de las dos ventanas, con idénticos centros y sin faltantes. La ventana de 00 UTC sigue siendo retrospectiva y la latencia típica queda pendiente.

```powershell
$probeDir = '.local-runs/p03'
New-Item -ItemType Directory -Force $probeDir | Out-Null
$probeUrl = 'https://nomads.ncep.noaa.gov/cgi-bin/filter_gfs_0p25.pl?file=gfs.t18z.pgrb2.0p25.f006&lev_2_m_above_ground=on&lev_10_m_above_ground=on&var_RH=on&var_TMP=on&var_UGRD=on&var_VGRD=on&subregion=&leftlon=281&rightlon=284&toplat=-7.25&bottomlat=-11.25&dir=%2Fgfs.20261207%2F18%2Fatmos'
$probeFile = "$probeDir/gfs.20261207.t18z.f006.grib2"
[DateTime]::UtcNow.ToString('o')
curl.exe --fail --silent --show-error --max-time 35 --max-filesize 200000 --write-out 'HTTP %{http_code} bytes %{size_download} seconds %{time_total}\n' --output $probeFile $probeUrl
if ($LASTEXITCODE -ne 0) { throw 'Falló la descarga' }
[DateTime]::UtcNow.ToString('o')
Get-FileHash $probeFile
```

Para los otros leads, sustituir `f006` en la URL y en el nombre local. Dejar al menos 10 s entre solicitudes. Si el ciclo sale de la retención NOMADS, seleccionar explícitamente otro ciclo disponible o recuperar el mismo producto de un archivo que lo conserve. Registrar el nuevo identificador, momento y hash. El recorte NOMADS y un recorte generado localmente desde S3 pueden tener bytes distintos.

**Validación del recorte.** ecCodes 2.50.1, instalado en un directorio ignorado, decodificó exactamente cuatro mensajes instantáneos `2r,2t,10u,10v` por archivo con niveles y unidades de la matriz. Ciclo común, lead y validez coherentes y tres horas consecutivas pese al cambio de fecha UTC. Plantilla `regular_ll`, forma de la Tierra 6 (esfera de radio 6.371.229 m), viento terrestre (`uvRelativeToGrid=0`). Los mensajes llegan sur→norte. Ordenando puntos por latitud descendente y longitud ascendente y restando 360° a longitud, los 221 pares de cada campo coinciden exactamente con `static.npz`. Aplicar la misma permutación a los valores. Cada mensaje contiene 221 valores finitos y cero faltantes. Los rangos siguientes usan f006.

| Campo | Mín–máx de la sonda | Mín–máx de test oficial (792 horas) |
|---|---:|---:|
| RH (%) | 66,20–99,20 | 6,00–100,00 |
| T (K) | 274,93–300,04 | 263,45–309,85 |
| U (m/s) | −4,21–3,56 | −8,41–8,31 |
| V (m/s) | −2,61–8,63 | −9,61–10,01 |

El test completo es finito. Los rangos comparan una hora de diciembre con un bloque de julio–agosto de 2024 y solo sirven como control físico descriptivo. La comparabilidad meteorológica sigue pendiente. Para repetir la inspección con un entorno que tenga ecCodes, usar `grib_ls -p shortName,typeOfLevel,level,units,stepType,gridType,shapeOfTheEarth,dataDate,dataTime,validityDate,validityTime,forecastTime,Ni,Nj,uvRelativeToGrid,numberOfMissing,min,max $probeFile`. Para cotejar los centros con el NPZ, leer `latitudes` y `longitudes` de cada mensaje con `codes_get_array`, ordenar con `np.lexsort((lon, -lat))` y comparar igualdad con los ejes expandidos de la estática.

## Costos, servicio y siguiente puerta

Los replays CPU históricos de 264 horas con recarga de bundles tomaron 68,66 s para M03@1 y 67,64 s para M02@1 en la evidencia de evolución. M03 agrega C02 y C03 a SK02 y M02 agrega solo C03. Ambos conservan Z06 y el costo dominante compartido del ensamblado y los estadísticos. No hay medición pareada de pico de memoria de inferencia operativa. Los Skills competitivos 0,49238 y 0,49212 describen aquella evaluación. M03 sigue autorizado para replay y M02 queda como respaldo. P02 midió 18.722.020 bytes para el NPZ, 153,5 ms en primera carga y 82,4 MB de pico en el proceso de medición del servicio. [Entrega](../../DELIVERY.md) · [P02](P02_weather_service.md)

Flujo propuesto tras aceptar la fuente: adquirir por ciclo/lead y hash → validar campos, procedencia y disponibilidad UTC → aplicar preprocesamiento congelado → inferir fuera de HTTP → validar forma, cobertura, unidades, finitud y vigencia → escribir NPZ y manifiesto en staging privado → promover con reemplazo atómico del puntero a snapshot aprobado → servir por API. Clave idempotente por fuente, ciclo, leads, hashes de insumos/estática y manifiesto del modelo. Reintentos acotados por archivo para errores transitorios. El lote incompleto permanece aislado. Un fallo conserva el último snapshot aprobado mientras esté vigente y con su emisión original visible. Un lote vencido o ausente devuelve 503 en modo operativo. El registro por modo, permisos y revisión científica son puertas de promoción. Un archivo suelto carece de esa aprobación. Separar replay, fixtures, experimentos y pronósticos mediante registro y procedencia explícitos. Mantener P02 histórico e interfaz F02. [API](../API_CONTRACT.md) · [Registro por modo](../MODEL_EVOLUTION.md)

Adquisición aislada HTTPS + decodificador GRIB2. ecCodes tiene binarios Conda para Windows x64, macOS Intel, Apple Silicon y Linux x64. NetCDF es opcional para inspección. Inferencia científica CPU con entorno fijado y validación de paridad por plataforma antes de ampliar soporte. Servicio ligero con NumPy y NPZ sin PyTorch. Frontend usa HTTP y conserva su toolchain. La ejecución aquí acredita Windows local. [Binarios ecCodes](https://anaconda.org/conda-forge/eccodes/files) · [Instalación ECMWF](https://confluence.ecmwf.int/spaces/ECC/pages/45757987/ecCodes+installation)

Para evaluar precisión, primero recuperar linaje oficial y comprobar entradas pareadas. Después ejecutar un ensayo prospectivo privado con timestamps de llegada y emisión, estaciones autorizadas con control de calidad y elevación, referencia regional independiente cuando exista y GFS base. Segmentar por lead, elevación, hora, estación y extremos de interés, con métricas por variable, sesgos, intervalos por bloques temporales y diagnóstico de representatividad de celda versus estación. Documentar incertidumbre ante eventos escasos. La validación de campo requiere evidencia y autorización de piloto.

## Permisos

| Activo | Investigación, uso local y demo privada | Redistribución, publicación y uso comercial |
|---|---|---|
| GFS NOAA directo/NODD | Datos abiertos con procedencia identificada | NOAA permite reutilización, solicita atribución y pide distinguir modificaciones y evitar implicar aval. Acceso operativo sujeto a capacidad del canal |
| NPZ del reto, WRF AIRE-ANDINO y estática oficial | Uso local académico y competitivo según documentación archivada. Mantener acceso privado autorizado | El contrato registra restricción de redistribución y uso no comercial. Cotejar Kaggle Rules/Data y alcance de demo con titulares |
| DEM | SRTM fuente pública identificada en el contrato. La copia promediada y empaquetada es el activo del reto | Confirmar producto SRTM exacto, licencia, atribución y permiso específico para el DEM derivado y sus coordenadas |
| Pesos, climatologías, residuos, referencias Kernel, coeficientes y predicciones | Replay/auditoría local con acceso controlado | Aclaración escrita por clase de artefacto. La exigencia competitiva de entregar pesos requiere cotejo con bases y alcance de auxiliares. Uso comercial pendiente |
| Mapa base OSM | Mantener atribución visible y política del servidor de teselas | Datos ODbL y uso de teselas sujetos a condiciones distintas. Servidor público sin descarga masiva ni prefetch; revisar cobertura de uso y entrega offline por separado |

[Fuentes y bases archivadas](../DATA_SOURCES.md) · [NOAA NODD](https://registry.opendata.aws/noaa-gfs-bdp-pds/) · [Aviso NWS](https://www.weather.gov/disclaimer/) · [Guía SRTM NASA](https://www.earthdata.nasa.gov/s3fs-public/2025-05/SRTM_Quick_Guide.pdf) · [Datos OSM](https://www.openstreetmap.org/copyright) · [Teselas OSM](https://operations.osmfoundation.org/policies/tiles/)

**Regresión.** 38 pruebas Python en Windows, incluido cotejo HTTP con NPZ privado fijado a `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`, políticas por modo y fallo cerrado. Sin cambios en ruta predictiva, frontend o dependencias fijadas. Siguiente puerta: obtener linaje 2024 y permisos, cotejar un bloque pareado y medir disponibilidad antes de autorizar inferencia operativa. P07 queda para revisión del equipo en backend.
