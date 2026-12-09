# Frontend · Pastoreo Andino

F05.1 añade borradores y copias seleccionadas en el perfil del navegador. La red detectada por el navegador es una señal auxiliar y cada consulta informa la disponibilidad del servicio. [Informe F05.1](phases/F05_1_offline.md)

Mi rebaño agrupa alta y consulta de rebaños con Pasturas y Recorridos como vistas internas. Distinguir capacidades persistidas de propuestas de sesión. [Informe F03](phases/F03_livestock_workspace.md)

F00/F01 abre la interfaz web para consultar el tiempo antes de escoger cuándo y por dónde pastorear. El punto de referencia es ilustrativo. F02 incorpora la consulta geoespacial por hora y por punto, con fixtures independientes del backend. Comunidad, especies, lugares y frases en quechua se acordarán con el piloto.

El inventario inicial encontró el replay Python/Matplotlib en `app/pastoreo_andino.py` y el starter Python en `app/ejemplo_producto.py`. Ambos sirven de referencia de dominio. El árbol carecía de aplicación web y de `app/backend/` al iniciar esta fase. El frontend reside en `app/frontend/` y se integra por HTTP.

[Contexto del producto](../PRODUCT_CONTEXT.md) · [MVP](../MVP.md) · [Estado frontend](STATUS.md)

Seleccionar skills según funcionalidades, público, estética y restricciones. Para cambios visuales, aplicar el [sistema visual](DESIGN_SYSTEM.md) y verificar accesibilidad. Las integraciones de contrato conservan el diseño del visor.

En el replay histórico, Inicio y Mapa comparten bloque y hora en la URL. Un enlace no disponible requiere recuperación explícita. La revisión de I01 distingue emulación móvil de pruebas de campo o hardware. [Evidencia I01](../phases/I01_weather_integration.md)

I02 mantiene un modo real con P02 y P09 y un modo demo explícito de F03. Los borradores activos residen en memoria. La captura territorial usa coordenadas. Las geometrías mayores y con huecos se consultan completas y admiten edición de atributos. [Integración I02](../phases/I02_livestock_integration.md)

F04 incorpora evaluación histórica, elección y consulta de planes por UUID. El público exterior y la conectividad intermitente son hipótesis de diseño. La integración con servicios combinados en navegador y la persistencia offline pertenecen a puertas posteriores. [Informe F04](phases/F04_planning_workspace.md)

I03 verificó la compilación real en preview con los listeners locales. El planificador lista planes por rebaño y conserva la consulta por UUID. [Informe I03](../phases/I03_planning_integration.md)


F05.3 considera jornadas a pie, conexión intermitente y uso al sol como hipótesis. La emulación ejercita tamaños y estados. La prueba de campo requiere HTTPS controlado, consentimiento y equipos autorizados. [Informe GPS](phases/F05_3_gps.md)

La supervisión territorial se refiere al dispositivo de la aplicación en primer plano. La revisión de geocercas utiliza escenarios sintéticos y conserva los ensayos de uso exterior y teléfonos económicos para F06. [Geocercas](phases/F05_4_geofencing.md)

F05.5 usa es-PE para textos y formatos, y una preferencia separada para demo y real. [Contrato i18n](I18N_CONTRACT.md)

F06.1 aporta un acceso directo por teclado a Preparar alternativas y refuerza la presentación de controles existentes. Revisar capturas, mediciones y brechas antes de consolidar. [Informe](phases/F06_1_product_refinement.md)

MichiqÑan · El camino del pastor es la identidad del candidato local. El producto conserva los cinco destinos y usa el [guion reproducible con datos sintéticos](../DEMO_HACKATHON.md). [Cierre técnico](../MICHIQNAN_FINAL.md)
