# Estado operativo

**Consolidación de entrega en revisión del equipo.** M03 es la referencia competitiva (0.49238) y M02 el respaldo eficiente (0.49212). La evidencia técnica, ramas, pruebas y artefactos están en el [informe de consolidación](DELIVERY.md). Pastoreo Andino ejecuta un replay privado.

## Siguiente paso del equipo

Pastoreo Andino completó la validación técnica local de I01 para el replay privado histórico de M03@1. P07 cerró la adquisición GFS con viabilidad predictiva condicionada. P08 comprobó alta y lectura persistente de rebaños con contratos para revisión antes de F03. [Informe I01](product/phases/I01_weather_integration.md) · [Informe P07](product/phases/P07_operational_weather.md) · [Informe P08](product/phases/P08_livestock_domain.md)

F03 verificó en frontend el registro ganadero y la demo territorial. [Informe F03](product/frontend/phases/F03_livestock_workspace.md)

Cotejar Kaggle con acceso autenticado y resolver permisos de pesos y derivados antes de liberar. Validar GFS de Open-Meteo y Z06 antes de presentar un flujo operativo. El reajuste integral requiere presupuesto y aprobación. Revisar el checklist, confirmar integrantes y preparar video y formulario. [Informe del producto](../REPORTE_PRODUCTO.md) · [Archivo científico](research/README.md)

I02 integró F03 y P09 en `develop` después de verificar el proxy, el replay privado y la persistencia ganadera y territorial en local. [Informe P09](product/phases/P09_livestock_persistence.md)

[Estado de integración I02](product/phases/I02_livestock_integration.md)

P03 queda en revisión técnica de equipo con planificación histórica, comparación y planes locales. [Informe P03](product/phases/P03_planning_engine.md)

F04 implementó el planificador histórico en `develop-frontend`, con verificación local de contratos P03, demo, proxy y guardado por UUID. La revisión del equipo y las comprobaciones combinadas de I03 siguen pendientes. [Informe F04](product/frontend/phases/F04_planning_workspace.md)

I03 integra P03 y F04 en una rama local de revisión. [Informe I03](product/phases/I03_planning_integration.md)

I03 incorporó el historial paginado y verificó recuperación tras reinicio sin replay. F05.1 pasó la verificación local y quedó integrada en develop. F05.2 quedó integrada localmente en develop en d1e735c. F05.3 incorpora movilidad local y queda en revisión en develop-frontend. [Cierre F05.2](product/frontend/phases/F05_2_acceptance.md) · [Informe F05.3](product/frontend/phases/F05_3_gps.md)

F05.3 superó el cierre técnico local de movilidad con replay y servicios de dominio. La validación GPS en campo queda pendiente. [Evidencia](product/frontend/phases/F05_3_gps.md)

I04 implementa sincronización explícita y recuperación de recorridos observados en la rama local de integración. La aceptación y consolidación siguen pendientes. [Evidencia I04](product/phases/I04_mobility_integration.md)

I04 completa la validación técnica local con cortes reales de conexión, reinicios, recuperación de 6.000 puntos y concurrencia acotada. La validación de campo sigue pendiente. [Cierre I04](product/phases/I04_mobility_integration.md)

Actualización F05.4. El responsable aprobó el cierre técnico local de I04 y autorizó F05.4. La supervisión de pasturas funciona offline en el dispositivo y queda en revisión en develop-frontend. Por decisión del responsable, F06 conserva teléfonos físicos, Safari/iOS, paquete topográfico offline, mediciones físicas de batería, GPU y rendimiento, operación exterior, suspensión y QA completo de PWA/WebGL en Firefox. La causa histórica de WinError 10053 sigue abierta. [Informe F05.4](product/frontend/phases/F05_4_geofencing.md)

F05.4 consolidada localmente en 42d0b35. F05.5 inició la infraestructura de localización y sigue en desarrollo. [Informe F05.5](product/frontend/phases/F05_5_internationalization.md)

F05.5 consolidada en develop tras QA local con replay, PWA, cambio de idioma durante operaciones y geocerca. Cusco-Collao sigue en preparación. F06 queda pendiente de autorización. [Cierre y plan](product/frontend/phases/F05_5_internationalization.md)

F06.1 está en revisión local en `develop-frontend`, con ajustes de navegación al formulario, controles táctiles cartográficos y presentación de Inicio y Ajustes. [Evidencia F06.1](product/frontend/phases/F06_1_product_refinement.md)

MichiqÑan es el candidato local de la hackathon tras F06-FINAL + R01 + D01. El flujo principal usa M03@1 histórico, proxy real y una base ganadera de demostración. [Verificación](product/MICHIQNAN_FINAL.md) · [Guion](product/DEMO_HACKATHON.md)
