# Roadmap del producto

P01 fue autorizado y cuenta con replay físico reproducible. Su validación operativa y la revisión del equipo siguen pendientes. [Registro P01](phases/P01_weather_engine.md)

| Fase | Alcance | Salida verificable | Responsable propuesto |
|---|---|---|---|
| P01 | Núcleo meteorológico y adquisición | Manifiestos transitivos, adaptadores M02/M03, replay físico consumible y dictamen Open-Meteo por modo/régimen | Meteorología e integración |
| P02 | Servicio y geografía | API de punto/grilla/polígono, caché y single-flight medidos, geometrías piloto cuando estén autorizadas | Backend/geo |
| P03 | PWA y planificación | Comparación, reglas versionadas, estados de cobertura, plan offline y sincronización idempotente | Frontend/QA |
| P04 | Validación con comunidad | Acuerdo de piloto, observaciones autorizadas, comparación GFS/IA, revisión castellano/quechua | Campo y meteorología |
| P05 | Piloto controlado | Uso supervisado, geocerca opcional de aviso humano si está aprobada, revisión de fallos | Campo/QA |
| P06 | Preparación de operación | Decisión de continuidad, soporte y despliegue si hay permisos, evaluación de Capacitor según necesidades | Equipo completo |

## Secuencia de integración vertical

1. **Frontend · F02.** Visor geoespacial validado en I01 para replay histórico. [Estado frontend](frontend/STATUS.md)
2. **Backend · P02.** Servicio HTTP de replay privado validado en I01 para catálogo, grilla y punto sobre la salida física de P01. [Estado backend](backend/STATUS.md)
3. **Integración · I01.** Integración vertical de replay histórico con evidencia en navegador. [Informe I01](phases/I01_weather_integration.md)
4. **Intervención propuesta · Meteorología operativa.** Cotejar GFS, estática y Z06 bajo autorización separada. Coordinar la puerta de permisos y la validación de campo.
5. **Frontend · F03.** Mi rebaño implementa alta y consultas según P08. Pasturas y Recorridos tienen prototipos de sesión en demo. Revisar la experiencia y acordar el alcance de I02 bajo autorización propia. [Informe F03](frontend/phases/F03_livestock_workspace.md)

Frontend usa `develop-frontend`, backend usa `develop-backend` y las integraciones usan `integration/*`. `develop` recibe integraciones aceptadas. [Flujo Git](GIT_WORKFLOW.md)

Alternar frontend, backend e integración según necesidades verificadas. Mantener informes por frente y compatibilidad con Windows, macOS y Linux. Seleccionar skills según contexto, funcionalidad, público, estética y restricciones. Al cierre de cada sesión registrar frente recomendado, justificación, dependencias satisfechas, bloqueadores, alcance y criterios de aceptación. Cada fase nueva requiere autorización. [Criterios](VALIDATION.md)
