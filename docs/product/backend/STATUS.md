# Estado backend · Pastoreo Andino

**P02 validado para replay histórico en I01.** Catálogo, grilla y punto funcionan con el replay privado M03@1 en Windows. [Evidencia I01](../phases/I01_weather_integration.md) · [Auditoría P02](../phases/P02_weather_service.md)

P01 conserva adquisición para cotejo, replay físico y almacén NPZ. La consulta meteorológica conserva los modos explícitos y metadatos de procedencia. [P01](../phases/P01_weather_engine.md) · [Contrato HTTP](../API_CONTRACT.md) · [Evolución](../MODEL_EVOLUTION.md)

P07 cerró la adquisición NOAA GFS 0,25° con viabilidad predictiva condicionada. P02 conserva 503 para solicitudes operativas. [Informe P07](../phases/P07_operational_weather.md)

P08 implementa alta idempotente, listado y detalle de rebaños en SQLite. P09 añade persistencia territorial, edición, archivo e historial. F03 se audita en su rama y la conexión real queda para I02. [Informe P08](../phases/P08_livestock_domain.md)

[Operaciones, pruebas y bloqueos P09](../phases/P09_livestock_persistence.md)

P03 verifica evaluación descriptiva y comparación histórica, con almacenamiento SQLite v3 y contrato consumible por F04. [Informe](../phases/P03_planning_engine.md)
