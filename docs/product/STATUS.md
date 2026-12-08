# Estado · Pastoreo Andino

**P01 autorizado. Núcleo físico M03/M02 verificado en replay privado. Validación operativa y revisión del equipo pendientes.** Esta línea corre en paralelo a 00–08C. HEAD de referencia de P00 `697dcf8`.

## Evidencia P00

- Coincidieron 32 huellas SHA-256 del manifiesto congelado y las cuatro entradas de `data/` con los pines locales de producción. También coincidieron las huellas de los siete bundles dependientes de SK02 y de su archivo kernel contra sus registros.
- Se reconstruyeron en memoria 565.950 filas por candidato M02/M03 fuera de 00 UTC usando los arrays físicos archivados. Z06 se recargó e infirió para las 80.850 filas de 00 UTC por candidato A/B/C. Tras recortar RH y redondear a tres decimales, cada valor cotejado coincidió con su CSV congelado. Los CSV sirvieron de referencia de regresión.
- La prueba usa predicciones archivadas de los miembros salvo Z06. La ejecución desde todos los pesos sobre un bloque de producto queda en P01. Se preservaron runners, datos, pesos y resultados previos. No hubo entrenamiento, descarga operativa, commit ni envío. P00 añade los doce documentos de producto y un enlace en el estado raíz. La auditoría sin ejecución de experimentos se registra aquí.

## Bloqueos y revisión

- Cotejo autenticado de versión oficial, reglas, envíos y permisos de distribución de los componentes derivados. La autorización archivada de generación local no cubre su distribución.
- Identidad y niveles del GFS de entrenamiento, ciclos, plazos, empalmes y tratamiento operativo de 00 UTC. Las sondas Open-Meteo revelaron diferencias de coordenadas con GFS global y falta de datos para los lotes GFS025 probados. Sigue pendiente el cotejo pareado.
- Confirmación de comunidad, ovinos, zonas y recorridos, responsables y revisión lingüística.

P01 usa M03 por defecto, M02 como alternativa de menor costo y M00 como referencia. [Registro P01](phases/P01_weather_engine.md) · [Inventario](ARCHITECTURE.md) · [Controles](VALIDATION.md) · [Roadmap](ROADMAP.md) · [Decisiones](DECISIONS.md)


## Evidencia de integración

F03 queda para revisión de equipo en `develop-frontend`. Incluye el cliente de alta, listado y detalle P08 y prototipos territoriales de sesión. El puente de origen con P08 y la persistencia territorial quedan pendientes. [Informe F03](frontend/phases/F03_livestock_workspace.md)

Se recargaron pesos y estadísticos de SK02, C02, C03 y Z06. La reconstrucción privada de 264 horas produjo el mismo SHA-256 del CSV de M03 en 68,38 s y se verificó el mapa de una segunda hora con la caché. El producto guarda el lote local, informa errores de artefacto y hora y muestra la hora de Lima. [Consolidación y requisitos](../phases/08c/10_delivery_consolidation.md) · [Aplicativo](../../app/pastoreo_andino.py)

## I01 · Replay histórico

F02 y P02 quedan técnicamente validados para la consulta histórica. Chrome en Windows verificó Inicio y Mapa con MSW desactivado. Se comprobaron el bloque y la hora compartidos, las capas, la consulta por punto y la consistencia de cobertura. [Informe y evidencia I01](phases/I01_weather_integration.md) · [Auditoría Git inicial](phases/I01_git_audit.md)

P07 cerró la adquisición GFS con viabilidad predictiva condicionada. P08 validó alta y lectura de rebaños localmente. F03 documentó el contraste con estos contratos. Permisos de redistribución, validación de campo, CI remoto, plataformas nativas adicionales y Android físico siguen abiertos. [Roadmap](ROADMAP.md) · [Informe P08](phases/P08_livestock_domain.md)

P09 completa las operaciones backend para revisión de I02. La experiencia F03 permanece en `develop-frontend`. [Informe P09](phases/P09_livestock_persistence.md)

## I02 · Integración local

I02 se verificó localmente e integró F03 y P09 en `develop` mediante `b5015d5`. El informe conserva la matriz frontend–backend, la verificación de SQLite y la condición de merge. [Informe I02](phases/I02_livestock_integration.md)
