# Roadmap del producto

Cada transición requiere revisión del equipo. P01 está pendiente de autorización. La primera entrega funcional será el flujo meteorológico reproducible para consumo local, antes de ampliar la interfaz o integrar hardware.

| Fase | Alcance | Salida verificable | Responsable propuesto |
|---|---|---|---|
| P01 | Núcleo meteorológico y adquisición | Manifiestos transitivos, adaptadores M02/M03, replay físico consumible y dictamen Open-Meteo por modo/régimen | Meteorología e integración |
| P02 | Servicio y geografía | API de punto/grilla/polígono, caché y single-flight medidos, geometrías piloto cuando estén autorizadas | Backend/geo |
| P03 | PWA y planificación | Comparación, reglas versionadas, estados de cobertura, plan offline y sincronización idempotente | Frontend/QA |
| P04 | Validación con comunidad | Acuerdo de piloto, observaciones autorizadas, comparación GFS/IA, revisión castellano/quechua | Campo y meteorología |
| P05 | Piloto controlado | Uso supervisado, geocerca opcional de aviso humano si está aprobada, revisión de fallos | Campo/QA |
| P06 | Preparación de operación | Decisión de continuidad, soporte y despliegue si hay permisos, evaluación de Capacitor según necesidades | Equipo completo |

Asignar una persona titular y revisora por frente en la revisión de P00. Integración depende de linaje y permisos; QA conserva escenarios y resultados; campo define consentimiento, lugares y umbrales con la comunidad. [Criterios](VALIDATION.md)
