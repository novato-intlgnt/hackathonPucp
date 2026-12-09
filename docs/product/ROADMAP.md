# Roadmap del producto

P01 fue autorizado y cuenta con replay físico reproducible. Su validación operativa y la revisión del equipo siguen pendientes. [Registro P01](phases/P01_weather_engine.md)

| Fase | Alcance | Salida verificable | Responsable propuesto |
|---|---|---|---|
| P01 | Núcleo meteorológico y adquisición | Manifiestos transitivos, adaptadores M02/M03, replay físico consumible y dictamen Open-Meteo por modo/régimen | Meteorología e integración |
| P02 | Servicio y geografía | API de punto/grilla/polígono, caché y single-flight medidos, geometrías piloto cuando estén autorizadas | Backend/geo |
| P03 | PWA y planificación | Comparación, reglas versionadas, estados de cobertura, plan offline y sincronización idempotente | Backend/Frontend/QA |
| P04 | Validación con comunidad | Acuerdo de piloto, observaciones autorizadas, comparación GFS/IA, revisión castellano/quechua | Campo y meteorología |
| P05 | Piloto controlado | Uso supervisado, geocerca opcional de aviso humano si está aprobada, revisión de fallos | Campo/QA |
| P06 | Preparación de operación | Decisión de continuidad, soporte y despliegue si hay permisos, evaluación de Capacitor según necesidades | Equipo completo |
| P07 | Viabilidad meteorológica operativa | Auditoría de linaje GFS, adquisición acotada y dictamen de transferencia M03/M02 y Z06 | Backend y meteorología |
| P08 | Fundación backend del dominio ganadero y territorial | Modelo y contratos para F03, alta y lectura persistente de rebaños independiente de meteorología | Backend |
| P09 | Persistencia ganadera y territorial | Edición, historial y territorio persistente con matriz de I02 | Backend |

## Secuencia de integración vertical

1. **Frontend · F02.** Visor geoespacial validado en I01 para replay histórico. [Estado frontend](frontend/STATUS.md)
2. **Backend · P02.** Servicio HTTP de replay privado validado en I01 para catálogo, grilla y punto sobre la salida física de P01. [Estado backend](backend/STATUS.md)
3. **Integración · I01.** Integración vertical de replay histórico con evidencia en navegador. [Informe I01](phases/I01_weather_integration.md)
4. **Backend · P07.** Adquisición satisfactoria con viabilidad predictiva condicionada. [Informe P07](phases/P07_operational_weather.md)
5. **Backend · P08.** Fundación ganadera y territorial. P03 conserva planificación y offline de planes. P04–P06 conservan validación de campo, piloto y preparación de operación. Los requisitos de sincronización de registros quedan disponibles para F05, cuyo alcance sigue por acordar. [Informe P08](phases/P08_livestock_domain.md)

6. **Backend · P09.** Operaciones persistentes para F03. [Informe P09](phases/P09_livestock_persistence.md)
7. **Frontend · F03.** Alta y consultas ganaderas según P08, con prototipos territoriales en demo. [Informe F03](frontend/phases/F03_livestock_workspace.md)

8. **Integración · I02.** Servicios ganadero, territorial y de replay histórico en origen común local. [Verificación I02](phases/I02_livestock_integration.md)

9. **Backend · P03.** Motor histórico y contratos de F04 en revisión. Plan offline del navegador y sincronización siguen como alcance por autorizar. [Informe P03](phases/P03_planning_engine.md)

Frontend usa `develop-frontend`, backend usa `develop-backend` y las integraciones usan `integration/*`. `develop` recibe integraciones aceptadas. [Flujo Git](GIT_WORKFLOW.md)

Alternar frontend, backend e integración según necesidades verificadas. Mantener informes por frente y compatibilidad con Windows, macOS y Linux. Seleccionar skills según contexto, funcionalidad, público, estética y restricciones. Al cierre de cada sesión registrar frente recomendado, justificación, dependencias satisfechas, bloqueadores, alcance y criterios de aceptación. Cada fase nueva requiere autorización. [Criterios](VALIDATION.md)

**P03 · PWA y planificación.** Motor backend disponible en `develop-backend` en `cec8717`. La PWA sigue pendiente.

**Frontend · F04.** Flujo histórico de evaluación, comparación y consulta por UUID. Revisión local del equipo antes de una eventual autorización I03. [F04](frontend/phases/F04_planning_workspace.md)

I03 incorporó el listado de planes y cerró la integración técnica local. F05 requiere autorización propia. [Informe I03](phases/I03_planning_integration.md)

### F05 · Propuesta para revisión

F05.1 integró shell PWA, borradores y copias explícitas. F05.2 integró Outbox localmente. F05.3 registra recorridos observados en el navegador y espera revisión. F05.3.1 propone validar relieve territorial. [Cierre F05.2](frontend/phases/F05_2_acceptance.md) · [F05.3](frontend/phases/F05_3_gps.md) · [Relieve](frontend/phases/F05_3_terrain.md)

| Entrega | Dependencia | Criterio de aceptación |
| --- | --- | --- |
| PWA y shell local | Cierre de I03, origen estable, alcance del operador | Service worker versionado con shell y recursos públicos. Arranque desde caché tras primera visita, actualización explícita y pruebas de despliegue y reversión. |
| Borradores e identidades | Política de privacidad y caducidad | IndexedDB versionada por operador/dispositivo. Recuperar, vencer y borrar borradores. Probar reinicio, migración, cuota y limpieza. |
| Cola y conciliación | Contratos de borrador e idempotencia | Cada operación guarda UUID y cuerpo estable. Reintentar al volver el backend, confirmar el recibo y resolver conflictos de revisión con decisión explícita. |
| Planes y meteorología disponibles offline | Política de retención, permisos de redistribución y espacio | Selección explícita, caducidad y borrado. Conservar huella P02, ventana y procedencia GFS. Mostrar disponibilidad y antigüedad. |
| F05.3 · GPS | Consentimiento y validación en dispositivos y campo | Consulta explícita, incertidumbre visible, almacenamiento local y recuperación de tramos. |
| F05.4 · Geocercas | Revisión de F05.3 y nueva autorización | Pertenencia con incertidumbre, histéresis, permanencia y pruebas de falsos cruces. |
| Internacionalización y quechua | Variante y revisores acordados con usuarios | Catálogo de textos, formatos locales, revisión humana y pruebas de legibilidad y desborde. |

La caída de Internet puede dejar disponible el backend loopback. La caída del backend habilita solo el contenido retenido de manera explícita. Un backend disponible puede carecer del snapshot solicitado y seguir devolviendo evaluaciones históricas guardadas. Probar los tres estados por separado.

I04 integra sincronización y consulta de recorridos observados de forma local. Las pruebas de fallo y carga pendientes condicionan su consolidación. F05.4 sigue pendiente de autorización de inicio. [Evidencia I04](phases/I04_mobility_integration.md)

I04 supera las comprobaciones técnicas locales en Windows. F05.4 mantiene el alcance propuesto sin iniciar. F06 conserva la preparación topográfica offline como opción condicionada por permisos de derivados y cuota.

El responsable aprobó el cierre técnico local de I04 y abrió F05.4. La fase de geocercas queda en revisión local. Por decisión del responsable, F06 conserva teléfonos físicos, Safari/iOS, paquete topográfico offline, mediciones físicas de batería, GPU y rendimiento, operación exterior, suspensión y QA completo de PWA/WebGL en Firefox. La causa histórica de WinError 10053 sigue abierta. F05.5 y F06 mantienen sus puertas de autorización. [Informe F05.4](frontend/phases/F05_4_geofencing.md)

F05.5 desarrolla catálogo, selección local y QA de internacionalización. La variante Cusco-Collao y el alcance F06 quedan sujetos a revisión. [Informe F05.5](frontend/phases/F05_5_internationalization.md)

F05.5 consolidó localmente la infraestructura de internacionalización. F06 propone optimizar arranque y almacenamiento, validar Cusco-Collao con hablantes y completar las pruebas de dispositivo y terreno cuando se disponga de equipos y permisos. [Plan priorizado](frontend/phases/F05_5_internationalization.md#plan-priorizado-para-f06-sujeto-a-autorización)

### F06.1 · En revisión local

Refinamiento de flujos existentes y accesibilidad técnica en `develop-frontend`. F06.2 (arranque y almacenamiento), F06.3 (dispositivos físicos), F06.4 (validación lingüística y territorial) y F06.5 (terreno offline) siguen pendientes de autorización. [Informe](frontend/phases/F06_1_product_refinement.md)

### F06-FINAL + R01 + D01

Cierre unificado para la hackathon con la identidad MichiqÑan, versión candidata local y guion reproducible. Los trabajos independientes F06 se suspenden antes del deadline. [Verificación y pendientes](MICHIQNAN_FINAL.md)
