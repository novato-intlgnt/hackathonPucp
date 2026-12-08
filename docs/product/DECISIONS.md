# Decisiones del producto

| ID | Estado | Decisión |
|---|---|---|
| P-D01 | En revisión | Línea Pastoreo Andino independiente y monolito modular. Mantener 00–08C y los runners como linaje científico. |
| P-D02 | Vigente en P01 | M03 es el candidato provisional predeterminado. M02 queda como alternativa de menor costo y M00 (SK02 + Z06) como referencia. Preservar Z06 a la hora válida 00 UTC. La liberación live depende de evidencia operativa. |
| P-D03 | En revisión | Open-Meteo para el núcleo del producto del reto según bases 7d. Separar insumos de producto de Kaggle. Resolver permisos de redistribución por tipo de artefacto. |
| P-D04 | Pendiente | Comunidad, especie, recorridos, métricas de campo, umbrales y material quechua. Ovinos es hipótesis. |
| P-D05 | Pendiente | Umbrales de compatibilidad GFS, tratamiento de empalmes, versión distribuible del bundle y horizonte operativo. |
| P-D06 | Pendiente | Persistencia compartida y Capacitor dependen de necesidades verificadas. Geocerca de aviso humano opcional. |
| P-D07 | Implementada para replay privado | Identidad `modelo@versión`, selección por modo y aprobación explícita con evidencia fijada. M03@1 y M02@1 conservan el alcance histórico de P01. Demostración y operación siguen pendientes de revisión. [Procedimiento](MODEL_EVOLUTION.md) |
| P-D08 | Vigente | Desarrollar por integraciones verticales según las dependencias del producto. Mantener separados frontend, backend y núcleo científico, con contratos HTTP verificables y mocks explícitos. F02 conserva su alcance. Cada fase nueva requiere autorización. [Secuencia](ROADMAP.md) |
| P-D09 | Validada en I01 | Servir M03@1 histórico desde el NPZ fijado de P01, cargado una vez, mediante HTTP local. Usar límites de celdas coherentes con punto y habilitar selección explícita de modo histórico. [Evidencia](phases/P02_weather_service.md) |
| P-D10 | Validada para replay histórico | Compartir bloque y hora por URL, indicar selección ausente y separar la procedencia visible de los metadatos técnicos. Servir el mismo JSON con gzip negociado y mantener no-store. [I01](phases/I01_weather_integration.md) |
| P-D11 | Dictamen P07 en revisión | GFS directo de NOAA queda como candidato de cotejo por ciclo. Mantener la habilitación operativa condicionada a linaje, evidencia meteorológica, disponibilidad al emitir y permisos. Z06 conserva su receta y tiene evidencia operativa insuficiente. [Auditoría P07](phases/P07_operational_weather.md) |
| P-D12 | Implementada en P08 | Monolito modular con borde HTTPServer de loopback separado de P02 para validar altas y lecturas. Conservar contratos y evaluar FastAPI antes de un borde de despliegue. [Decisión](phases/P08_livestock_domain.md#decisiones-técnicas) |
| P-D13 | Implementada en P08 | SQLite local y revisión transaccional de esquema. PostgreSQL queda sujeto a concurrencia compartida y PostGIS a consultas espaciales justificadas. [Decisión](phases/P08_livestock_domain.md#decisiones-técnicas) |

[Decisiones científicas](../DECISIONS.md) · [Estado](STATUS.md)

P-D14 · En revisión. HTTPServer y SQLite v2 conservan el borde local. Los recibos transaccionales preservan respuestas de mutaciones. GEOS valida Polygon mediante un perfil opcional fijado. I02 probará un proxy de origen común tras autorización. [Decisión P09](phases/P09_livestock_persistence.md)

### I02 · Revisiones y recibos

Los recibos idempotentes confirman la operación original. El cliente recupera el detalle vigente mediante GET. Conserva la revisión de base mientras se edita y requiere intervención humana para formular una operación sobre una revisión posterior. Las revisiones territoriales se transportan como cadenas. [I02](phases/I02_livestock_integration.md)

P-D15 · Implementada para revisión local. P03 agrega celdas intersectadas con pesos iguales y máscara conjunta, compara por Pareto solo con preferencias declaradas y conserva planes inmutables con sus geometrías de entrada. [Modelo](backend/PLANNING_MODEL.md)

I03 reutiliza gzip negociado en respuestas exitosas de planificación a partir de 1 KiB. Preserva el contrato JSON y el acceso a planes persistidos por UUID. [Evidencia I03](phases/I03_planning_integration.md)

I03 lista planes por rebaño mediante un cursor UUID y un índice SQLite v4. Preserva los IDs históricos y mantiene la evaluación completa en el detalle. [Contrato](backend/PLANNING_API.md)
