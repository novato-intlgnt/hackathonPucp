# Instrucciones permanentes - Hackathon IA PUCP 2026

Consultar primero `docs/STATUS.md`, `docs/DELIVERY.md` y las decisiones pertinentes. El repositorio y la evidencia registrada son la fuente de verdad. La fase actual es consolidacion de entrega en revision del equipo.

- M03 es la referencia de entrega y M02 el respaldo. Preservar pesos, politica, unidades, orientacion, UTC, Z06 y orden de operaciones.
- Consultar el contrato de datos para entradas y el indice de investigacion para evidencia historica.
- Antes de cambiar codigo, inspeccionar Git, dependencias y controles de paridad. Ejecutar la suite y repetir el replay si cambia la ruta predictiva.
- Mantener datos y artefactos originales intactos y privados. Las bases oficiales prevalecen y los permisos de redistribucion de derivados siguen en revision.
- No iniciar experimentos ni reajuste integral sin alcance, presupuesto y autorizacion explicita.
- I01 e I02 autorizan ramas, commits y merges locales controlados en sus respectivos alcances. Antes de actualizar un árbol ya abierto, verificar cambios locales y si admite fast-forward. Auditar Git al iniciar cada fase y preservar cambios previos, historial cientifico y archivos privados. Pushes, publicaciones, submissions y merges hacia main requieren permiso explicito. [Flujo Git](docs/product/GIT_WORKFLOW.md)
- Antes de cerrar, registrar pruebas, huellas, decisiones y bloqueos en los documentos de entrega. Una corrida tecnica no reemplaza la revision del equipo.
- En frontend, seleccionar skills según funcionalidad, público, estética y restricciones. Aplicar el sistema visual y comprobar accesibilidad cuando haya cambios de interfaz. [Contexto frontend](docs/product/frontend/FRONTEND_CONTEXT.md)

- F04 consume el motor P03 de referencia en `cec8717`. Conservar la separación entre huella P02 y procedencia GFS, conflictos explícitos y reintentos con el mismo cuerpo. La revisión integrada I03 y la persistencia offline requieren autorización propia. [Informe F04](docs/product/frontend/phases/F04_planning_workspace.md)

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

I03 completó el cierre técnico local. F05.1 está integrada en develop. F05.2 cerró sus controles y está integrada localmente en develop. F05.3 registra ubicaciones del dispositivo en primer plano y queda en revisión en develop-frontend. F05.3.1, F05.4 y la sincronización remota esperan revisión y autorización. [Informe F05.3](docs/product/frontend/phases/F05_3_gps.md) Al reintentar, conservar identidad, cuerpo y revisión base. Consultar pruebas, privacidad y bloqueos antes de iniciar otra fase. [Informe F05.2](docs/product/frontend/phases/F05_2_sync.md)

I04 mantiene la sincronización observada en integration/i04 hasta completar la aceptación. Preservar el orden de locks movilidad → Outbox, el consentimiento explícito y la huella de los bytes JSON antes de reintentar. [Informe I04](docs/product/phases/I04_mobility_integration.md)

I04 limita el backend local a ocho solicitudes activas y dos subidas observadas. Mantener los plazos escalonados de backend, proxy y navegador, y la validación física como puerta de despliegue. F06 conserva el terreno offline condicionado.

I04 cuenta con cierre técnico local aprobado. F05.4 queda en revisión local en develop-frontend. Preservar una revisión territorial inmutable por copia, pruebas de incertidumbre y continuidad, consentimiento en primer plano y separación entre eventos del dispositivo y recorridos. IndexedDB v4 es aditiva y su lock de geocerca es independiente de Movilidad y Outbox. F05.5, F06 e integración de F05.4 requieren autorización propia. [Contrato](docs/product/GEOFENCE_CONTRACT.md)

F05.4 consolidada localmente en 42d0b35. F05.5 en develop-frontend con catálogo es-PE parcial y fallback explícito. Conservar estados durante el cambio de idioma. F06 requiere autorización propia.

F05.5 consolidada localmente. Mantener presentación por claves para textos de interfaz y estados activos, los contratos y cuerpos serializados intactos, es-XA en demo y el fallback es-PE para la preferencia preparatoria Cusco-Collao. F06 requiere autorización propia. [Cierre F05.5](docs/product/frontend/phases/F05_5_internationalization.md)

F06.1 está en revisión local en `develop-frontend`. Mantener el acceso por teclado a las alternativas del Planificador, el selector de idioma visible y los objetivos táctiles del zoom territorial. F06.2–F06.5 requieren autorización propia. [Informe F06.1](docs/product/frontend/phases/F06_1_product_refinement.md)

El cierre unificado F06-FINAL + R01 + D01 adopta MichiqÑan y sustituye las fases F06 independientes antes del deadline. Usar el guion y mantener los identificadores internos y la evidencia privada. [Cierre MichiqÑan](docs/product/MICHIQNAN_FINAL.md)
