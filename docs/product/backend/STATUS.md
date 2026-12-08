# Estado backend · Pastoreo Andino

**P02 en revisión.** Catálogo, grilla y punto funcionan con el replay privado M03@1 en Windows. La prueba HTTP de F02 pasó. [Auditoría, comandos, pruebas y mediciones](../phases/P02_weather_service.md)

P01 documenta un servicio meteorológico local, adquisición GFS para cotejo, replay físico privado y almacén NPZ. Esta es la evidencia de partida. La auditoría pendiente debe confirmar qué existe en el árbol actual, qué se expone por HTTP y qué requiere el visor. [P01](../phases/P01_weather_engine.md) · [Arquitectura](../ARCHITECTURE.md)

## Alcance auditado

- Recuperar fases y decisiones vigentes. Inventariar adquisición, catálogo, grilla, punto, almacenamiento y caché. Identificar servicios reutilizables y brechas verificadas antes de proponer P02. [Roadmap](../ROADMAP.md) · [Decisiones](../DECISIONS.md)
- Evaluar M03 y M02 por modo. Comparar inferencia precalculada y bajo demanda, almacenamiento, claves e invalidación de caché y costos medidos de CPU, memoria, latencia y disco. Conservar pruebas de regresión al sustituir modelos. [Evolución](../MODEL_EVOLUTION.md)
- Verificar catálogo, grilla y punto mediante pruebas con respuestas del servicio. Cotejar identidad, origen, vigencia, horas UTC, unidades, orientación, bbox, cobertura, máscara/null, errores y CORS. Registrar brechas y proponer el primer flujo del visor con una fuente identificada. [Contrato HTTP](../API_CONTRACT.md) · [Pendientes del visor](../frontend/DECISIONS.md#por-acordar-con-backend)

I01 requiere autorización para completar validación local en navegador. El modo operativo sigue condicionado al cotejo GFS y Z06, evidencia por modo y permisos aplicables.
