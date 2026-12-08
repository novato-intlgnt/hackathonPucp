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

P01 usa M03 por defecto, M02 como alternativa de menor costo y M00 como referencia. P02 queda pendiente. [Registro P01](phases/P01_weather_engine.md) · [Inventario](ARCHITECTURE.md) · [Controles](VALIDATION.md) · [Roadmap](ROADMAP.md) · [Decisiones](DECISIONS.md)


## Evidencia de integración

Se recargaron pesos y estadísticos de SK02, C02, C03 y Z06. La reconstrucción privada de 264 horas produjo el mismo SHA-256 del CSV de M03 en 68,38 s y se verificó el mapa de una segunda hora con la caché. El producto guarda el lote local, informa errores de artefacto y hora y muestra la hora de Lima. [Consolidación y requisitos](../phases/08c/10_delivery_consolidation.md) · [Aplicativo](../../app/pastoreo_andino.py)

## Cierre de sesión · P02 en revisión

| Campo | Recomendación |
|---|---|
| Frente | Integración · I01 en preparación sobre `integration/i01`. |
| Justificación | El backend local y el cliente F02 ya intercambian datos reales de replay histórico. Falta comprobar el recorrido completo en navegador. |
| Dependencias satisfechas | NPZ M03@1 verificado, API de catálogo, grilla y punto, CORS y contrato del cliente comprobados en Windows. |
| Bloqueadores | F02 sigue en revisión. Pendientes las demás plataformas y CI remoto. El modo operativo requiere GFS/Z06, validación de campo y permisos aplicables. |
| Alcance | Probar Inicio y Mapa con el replay privado, selección de hora, capa, punto y procedencia. |
| Aceptación | El mismo bloque y hora en ambas vistas. Grilla y punto coherentes en bordes, procedencia e historial visibles, errores explícitos y ausencia de fallback a mocks. |

[Frontend](frontend/STATUS.md) · [Backend](backend/STATUS.md) · [Evidencia P02](phases/P02_weather_service.md)

## I01 en revisión

Base compartida `a43f011` de `delivery/consolidacion-m03`. F02 y P02 se incorporaron en `integration/i01`. Chrome verificó Inicio y Mapa con replay privado y MSW desactivado. `develop` queda en la base hasta cotejar los criterios completos del prompt principal de I01. [Auditoría I01](phases/I01_git_audit.md) · [Flujo Git](GIT_WORKFLOW.md)
