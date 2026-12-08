# P08 · Fundación backend del dominio ganadero y territorial

**Fundación comprobada en Windows, en revisión de equipo.** P08 ocupa el siguiente número libre. P03 sigue siendo PWA y planificación, P04 validación de campo, P05 piloto, P06 preparación de operación y P07 viabilidad meteorológica condicionada. F03 queda pendiente de autorización. [Roadmap](../ROADMAP.md)

## Estado recuperado

| Fase o superficie | Evidencia |
|---|---|
| P01 y P02 | Núcleo científico y replay privados verificados. HTTP de catálogo, punto y grilla implementado. Agregados por polígono y persistencia de planes propuestos |
| F00–F02 e I01 | Inicio consulta tiempo histórico, Mapa muestra grilla y punto. Ajustes declara fuente y expone escenarios solo cuando MSW está activado. Planificador y Mi rebaño son destinos con texto de alcance, sin formularios, historial ni persistencia |
| Contratos y mocks existentes | `Mode`, `LonLat`, `Geometry`, `Line`, `Versioned<T>`, consultas de zonas/rutas y comparación son reutilizables en los contratos. Los fixtures tienen IDs ilustrativos. Ninguna pantalla llama a `planningQueries`. `request` infiere GET/POST y usa `ApiError`. PUT requerirá extensión explícita del transporte |
| P03–P06 | Alcance en roadmap, MVP y validación. P03 pendiente de implementación. P04–P06 pendientes de los acuerdos, permisos y evidencia del piloto |
| P07 | Seis GRIB2 NOAA del mismo ciclo, 24 mensajes RH/T/U/V, centros exactos 17 × 13, dos ventanas completas y una disponible antes de la validez. Linaje 2024, equivalencia, ensayos por ciclo y horizonte, Z06, inferencia operativa, permisos y campo pendientes |
| P08 | Alta idempotente, listado paginado y detalle de rebaños. Edición, historial, pasturas y recorridos tienen contratos propuestos |

[I01](I01_weather_integration.md) · [P07 y preguntas para organizadores](P07_operational_weather.md) · [Modelo, diagrama y matriz de casos](../backend/DOMAIN_MODEL.md) · [API y tipos](../backend/DOMAIN_API.md) · [Geografía](../GEO_DATA_CONTRACT.md)

## Decisiones técnicas

| Candidato HTTP | Evaluación |
|---|---|
| HTTPServer | Elegido para loopback, con ruta separada de P02. Biblioteca estándar, prueba HTTP real con unittest, errores JSON propios. Validación y OpenAPI son manuales. Procesamiento serial y timeouts simples, adecuados al flujo local |
| FastAPI + Pydantic + ASGI | Esquemas OpenAPI y tipos, validación declarativa, clientes de prueba y mayor integración con middleware. Suma dependencias y exige fijar el grafo completo, incluidas ruedas de Pydantic Core y el servidor elegido. FastAPI publica wheel universal y declara Python 3.15. Verificar instalación solo con ruedas en las cuatro plataformas antes de adoptarlo. Puede montar el adaptador de dominio primero y consumir contratos P02 desde un proxy o adaptador, preservando respuestas y aprobación por modo. [FastAPI en PyPI](https://pypi.org/project/fastapi/) |
| Starlette directo | Borde ASGI más pequeño, con middleware y herramientas de prueba. Aún requiere validación y documentación explícitas. Ganancia limitada para tres operaciones locales |

| Persistencia | Evaluación |
|---|---|
| SQLite | Elegida para pocos rebaños por instalación y escrituras cortas. Conexión por operación, sentencias parametrizadas, transacciones y deduplicación bajo bloqueo de escritura. Esquema v1 en `PRAGMA user_version`, inicialización transaccional y rechazo de versiones futuras desconocidas. Copiar con SQLite Backup API, o con servicio detenido, y verificar restauración antes de usar datos reales. SQLite ≥3.37 por tablas estrictas. [sqlite3](https://docs.python.org/3/library/sqlite3.html) |
| PostgreSQL | Candidato si se verifica uso compartido con concurrencia sostenida o aislamiento multiusuario. Añade servicio, migraciones, credenciales y copias gestionadas |
| PostgreSQL + PostGIS | Candidato si consultas espaciales indexadas, joins o grandes volúmenes lo justifican. GeoJSON de edición con validación en aplicación puede conservarse al migrar |
| NPZ / archivos JSON | NPZ de P02 sigue siendo apropiado para campos inmutables. Para registros mutables, SQLite incorpora transacciones y claves sin reproducirlas sobre archivos JSON |

`app/herds.py` valida alta y aloja el repositorio SQLite. `app/herd_api.py` implementa transporte y configuración sin cargar NumPy ni P02. El monolito modular conserva las fronteras de código en `app/`. Durante la fundación se ejecutan dos invocaciones locales opcionales, con integración de origen aplazada. Una integración futura puede compartir origen mediante un proxy local que preserve el borde loopback y valide Host/Origin, o mediante un adaptador único. La ruta del servicio P02 queda intacta.

El planificador podrá consumir el catálogo y las consultas P02 con un puerto lógico `catalog(mode, domain, from?, to?) → Catalog` y `point(forecast_id, position, time_or_range) → Point`. Para F03 se conserva el contrato actual de consulta point/grid. Resúmenes de polígono y ruta requieren el contrato espacial antes de exponer operaciones nuevas. El adaptador devuelve identidad, procedencia y vigencia, cobertura ausente o contexto insuficiente explícitos, y 503 para modo no disponible. No sustituye fuente o modo. El registro de dominio funciona con P02 detenido.

## Ejecución y privacidad

```sh
python -S -m app.herd_api
python -S -m unittest discover -s tests -p test_herd_api.py -v
```

Borde local en `http://127.0.0.1:8001/api/v1/herds`. Usar el JSON sintético del contrato para POST. Puede elegirse ruta privada con `--database`. La regla existente `/.local-runs/` cubre base por defecto, archivos auxiliares SQLite, exportaciones privadas, registros reales y geometrías privadas bajo ese directorio. Se verificó con `git check-ignore`. SQL, JSON y GeoJSON sintéticos siguen versionables. Usar cuenta/disco local con permisos restringidos y copias privadas.

La confianza termina en la cuenta local. El servicio comprueba Host y Origin, escucha en loopback, limita cuerpo/lectura, evita caché y omite logs que expongan identificadores. Un proceso local con acceso puede leer o escribir. El acceso desde otros equipos, cuentas no confiables o ámbitos múltiples exige autenticación, autorización por ámbito y recurso, protección de transporte, límites y controles de respaldo y retención. Visibilidad de ubicaciones, observaciones y recorridos requiere consentimiento antes del piloto.

## Verificación y Git

- Windows x64, Python 3.15.2, SQLite 3.53.4. 42 pruebas Python, incluida comparación exacta con el replay privado P02. Cuatro pruebas de dominio también con `-S`, sin paquetes de sitio. Cubren UUID, nombres, conteos, JSON, paginación, conflicto, concurrencia, reinicio, esquema y rechazo de orígenes externos. Las pruebas geométricas quedan ligadas al adaptador aún propuesto.
- SHA-256 del NPZ comprobado: `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Pasaron 15 pruebas frontend, incluida HTTP con replay privado y 503 operativo, junto con TypeScript, build y smoke de preview. No se requirió inferencia nueva para la regresión.
- Dependencias nuevas de terceros: ninguna. Objetivos Windows, macOS Intel/Apple Silicon y Linux. Verificar `import sqlite3` y su versión en cada distribución. Ejecución nativa de esta intervención comprobada en Windows. El entorno ligero P02 y la ciencia conservan sus dependencias.
- Skill aplicada: Ponytail full para aislar el flujo vertical y exigir pruebas de reintentos y persistencia. Se revisó el catálogo local. La política estética contextual queda para F03, con accesibilidad según el sistema visual.
- Base compartida `e21d731` en `develop` y `develop-frontend`, `main` en `697dcf8`, M04 en su worktree `bad1ea3`. Inicio en `develop-backend` un commit por delante de la base, `a4a1099` para P07, índice vacío. Aclaración de cierre P07 en `809a066`. Fundación y pruebas en `a5c2067`. Este informe y los contratos se registran juntos en el commit documental siguiente.
- Graphify actualizado por AST en el árbol local. El grafo generado ya contenía cambios locales al inicio y queda fuera del staging junto a hooks, skills y evidencia de investigación preexistentes.

## Puerta de aceptación propuesta para F03

1. Revisar contrato y vocabulario con equipo y confirmar campos de formularios con el piloto. Trabajar en Mi rebaño con alta, listado y detalle. Conservar Inicio, Mapa y escenarios meteorológicos.
2. Los estados de carga, vacío, error, sin conexión y conflicto son legibles con teclado y lector. Errores asociados al campo, reintentos que preservan UUID y datos del formulario. Diferenciar cantidad desconocida de cero. Probar en ancho móvil, conexiones lentas y hardware objetivo.
3. Mocks explícitos con UUID válidos, revisiones y esquemas reales. Altas y lecturas verificadas contra backend en una integración autorizada. Edición, archivado, pasturas y recorridos solo pueden presentarse como integración real una vez implementados sus endpoints. Hasta entonces, ensayar formularios y geometrías con mocks explícitos.
4. Probar edición y confirmación de geometría con alternativa accesible al gesto, avisos de topología y distinción entre territorio registrado y cobertura meteorológica. Conservar entradas al fallar la validación y usar geometrías sintéticas o autorizadas.
5. Diferir comparador, recomendación ganadera, GPS, geocercas y sincronización hasta sus puertas de evidencia y autorización. Mantener el sistema visual contextual de Pastoreo Andino. [Contexto frontend](../frontend/FRONTEND_CONTEXT.md) · [Sistema visual](../frontend/DESIGN_SYSTEM.md)
