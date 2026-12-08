# P03 · Motor backend de planificación

**Verificación técnica local completada. Revisión del equipo pendiente.** P03 conserva el nombre «PWA y planificación» del roadmap. Esta entrega cubre su motor backend. F04 e I03 requieren autorización propia. [Modelo](../backend/PLANNING_MODEL.md) · [API y consumo F04](../backend/PLANNING_API.md) · [Reglas y fuentes](../backend/PLANNING_RULES.md)

## Arquitectura y alcance

El motor puro consume arrays de un `Replay` P02 residente más entradas resueltas. El adaptador de planificación lee revisiones en una sola transacción SQLite y reutiliza la validación de referencias P09. El listener del dominio comparte JSON, loopback, Host y Origin con I02. El listener meteorológico sigue independiente. Cada proceso habilitado carga el NPZ una vez y el planificador nunca lo abre por alternativa. Los métodos de consulta de FieldStore y el predictor quedan en la ruta científica existente. El lector P02 aporta verificación de huella, ejes, tiempos y metadatos de la salida física.

El aprendizaje está en M03@1. GEOS, NumPy, las reglas y la comparación posterior son deterministas. La composición es híbrida y las reglas simbólicas son posteriores a la predicción. La implementación conserva el entrenamiento y la receta originales. La complejidad de intersección se acota con cajas, filtros topológicos, máximo de vértices y reutilización intra-solicitud. Extracción acotada por 2.450 celdas, 24 instantes y ocho alternativas. Pareto realiza hasta 64 comparaciones dirigidas por seis criterios. El filtro territorial `domain` sigue diferido. Su eventual semántica es intersección de dimensión suficiente con la huella del dominio nombrado, independiente de las máscaras; la cobertura y disponibilidad se consultarían al evaluar. Registrar territorio fuera de la huella sigue permitido.

## Persistencia, seguridad y restauración

SQLite v3 añade una tabla estricta, una clave externa al rebaño y una fila por plan. Una transacción valida y guarda la evaluación y las geometrías versionadas exactas usadas, una proyección por territorio de la alternativa guardada. Se conservan forma, ID, revisión y origen manual; se omiten atributos ganaderos que el cálculo no necesita. El rebaño queda identificado en solicitud y clave externa. Guardar cada proyección hace reproducible el plan tras las ediciones de v2, donde solo existe el estado vigente. El snapshot se referencia por huella y procedencia; la base no copia el NPZ. El contenido lógico del resultado determinista se conserva aparte de la fecha de evaluación. `snapshot_available` describe el proceso consultado. La reproducción futura exige la huella original, las entradas inmutables privadas y una versión compatible del motor. No hay ruta de recálculo ni cambio automático de revisión.

La migración ocurre en la transacción de arranque. Se comprobaron v2 preexistente, bases nuevas, reversión por fallo inducido y rechazo de versión desconocida. Antes de actualizar una instalación, generar una copia privada con la API de backup de SQLite. Para restaurar la versión anterior, cerrar ambos listeners y abrir la copia v2 en otro archivo privado, conservando la v3 con sus planes. La migración descendente requeriría un procedimiento aprobado. La retención, autenticación y autorización por ámbito quedan pendientes para uso compartido. I02 mantiene límites de origen, loopback y no-store. Los servicios no registran coordenadas ni solicitudes. La comprobación de ignorados cubrió bases, NPZ y archivos generados de frontend.

## Validación local

- Windows x64, Intel i7-8650U, CPython 3.15.2, NumPy 2.5.5, Shapely 2.2.0, Node 26.14.0. Se reutilizaron los perfiles científico y geoespacial. La matriz de CI mantiene Windows, Linux, macOS Intel y Apple Silicon, con wheels obligatorios. CI remoto y macOS/Linux nativos quedan sin ejecución en esta fase.
- 57 pruebas Python con `PASTOREO_REPLAY`; incluyen P02, P08, P09 y siete P03. Seis pruebas P08 con `python -S` verificaron el modo sin paquetes de sitio. Fixtures en grilla 2 × 3 comprueban soporte, huecos, cruce, borde, gradiente y máscara conjunta. Con 0/2/10/12 °C la media es 6 °C y la desviación poblacional √26. U=3 y V=4 m/s produce 5 m/s; invertir el segundo vector deja rapidez media 5 m/s y dirección agregada nula. Tolerancia sintética 10⁻¹² en la desviación.
- Replay privado M03@1, SHA-256 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Caso reproducible con la primera fila y columnas 0–2, pasturas dentro, parcial y fuera, línea que atraviesa tres celdas, contraste de dos horarios y tick ausente 31 de julio 00 UTC. Las medias de temperatura y rapidez coincidieron con el cálculo independiente del NPZ a escala 10⁻¹⁰. Los 264 instantes, origen y fechas desconocidas quedaron trazables. Se comprobó 503 live. Esta evidencia mide corrección de cálculo sobre el replay y deja pendiente representatividad y utilidad de campo.
- TypeScript, build y smoke de preview pasaron. El smoke del proxy I02 verificó límites, Host/Origin, recibos y replay en loopback. Vitest pasó 27 pruebas con P02 real; la primera corrida solo omitió la prueba HTTP por no configurar su URL y luego pasó al conectar P02. Node emitió avisos de deprecación y de localStorage experimental. Auditoría de producción npm sin avisos. Instalación completa reportó cuatro avisos, dos críticos, en dependencias de desarrollo ya registradas en I02. Se usó `vitest run` local, sin servidor de pruebas ni modo browser. Revisar una actualización mayor del ejecutor en un cambio separado.

### Rendimiento

Medianas de cinco mediciones secuenciales en loopback, misma máquina y replay autorizado. Carga completa con verificación de huella, sin garantía de caché fría de disco, 326,53 ms. Array de campos residente 20.697.600 bytes. Las operaciones de consulta se midieron con datos residentes y calentamiento GEOS. El caso grande repite la misma pastura en ocho ventanas, e incorpora el beneficio de reutilizar intersecciones.

| Etapa | 5 posiciones, 1 alternativa, 1 tick | 2.000 posiciones, 8 alternativas, 24 ticks |
|---|---:|---:|
| Preparación espacial | 2,93 ms | 92,65 ms |
| Extracción por alternativa | 2,30 ms | 23,42 ms |
| Reglas | 0,017 ms | 0,021 ms |
| Comparación | 0,027 ms | 0,465 ms |
| Evaluación completa | 8,71 ms | 349,90 ms |
| Guardar una alternativa | 70,61 ms | 231,52 ms |
| Serialización JSON | 0,61 ms | 15,90 ms |
| HTTP con lectura del cuerpo | 11,96 ms | 380,33 ms |
| Pico rastreado de asignaciones de evaluación | 8.029 bytes | 6.535.903 bytes |
| JSON sin compactar para medición | 10.457 bytes | 276.596 bytes |

La traza de asignaciones no incluye la memoria nativa de GEOS ni mide RSS. El primer benchmark del polígono grande tardó 1,4 s en el cruce espacial; tras usar predicados para celdas contenidas, la preparación bajó a 93 ms. No se midió una distribución de latencias de campo ni el máximo teórico con 16 geometrías distintas. Para repetir, ejecutar `python tests/benchmark_planning.py` con la raíz en PYTHONPATH y PASTOREO_REPLAY apuntando al NPZ autorizado. Pruebas con `python -m unittest discover -s tests` desde la raíz.

## Git, skills y siguiente puerta

`develop`, `develop-backend` y `develop-frontend` partieron en `6faefe0`. I02 merge `b5015d5`, punta integrada `5c455c8`, base anterior `e21d731`, F03 `23f6589`, P09 `025bf85`, main `697dcf8` y M04 `bad1ea3` verificados. La igualdad de puntas confirmó la sincronización previa; no se requirió fast-forward. Se reutilizó el worktree `domain-backend`. Los cambios previos del grafo se respaldaron en el área ignorada y se mantuvieron fuera del staging de implementación. Frontend e integración conservan sus worktrees.

| Commit | Alcance |
|---|---|
| `3896183` | Formulación, reglas, fuentes y contrato F04 |
| `29c933c` | Cobertura, tiempo, características, reglas y Pareto |
| `8ececa0` | Referencias, API y persistencia v3 |
| `4353e0a` | Pruebas, benchmark y matriz CI |

Ponytail guió la reutilización de P02/P09 y el uso de NumPy y GEOS sin dependencias nuevas. Caveman Commit se aplicó a los mensajes de commit. El inventario no ofreció una skill específica de meteorología o formulación geoespacial; se siguieron los contratos y fuentes y se contrastaron resultados con cálculos independientes. Impeccable y las skills de diseño conservan su rol en fases de interfaz. Se evaluaron área y longitud ponderadas, PyProj, índices, FastAPI, HTTP entre servicios, optimizadores y modelos adicionales. En este alcance bastan topología, agregación no ponderada, comparación determinista y adaptadores internos.

El backend está preparado para iniciar F04 histórico descriptivo y comparativo tras revisión. El límite de 4 KiB del proxy I02 puede afectar comparaciones con muchos criterios o restricciones; alinearlo antes de exponer todo el contrato por ese borde. La sincronización offline, la validación ganadera y la meteorología operativa conservan puertas propias. El trabajo queda local en `develop-backend`.

I03 repiti? el benchmark sobre el NPZ y verific? gzip y recuperaci?n en un proceso nuevo. [Informe I03](I03_planning_integration.md)
