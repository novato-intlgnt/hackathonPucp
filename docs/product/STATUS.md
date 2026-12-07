# Estado · Pastoreo Andino

**Replay privado de M03 verificado. Validación operativa y revisión del equipo pendientes.** Esta línea corre en paralelo a 00–08C. HEAD de referencia `697dcf8`; el árbol ya contenía cambios de investigación al iniciar P00.

## Evidencia P00

- Coincidieron 32 huellas SHA-256 del manifiesto congelado y las cuatro entradas de `data/` con los pines locales de producción. También coincidieron las huellas de los siete bundles dependientes de SK02 y de su archivo kernel contra sus registros.
- Se reconstruyeron en memoria 565.950 filas por candidato M02/M03 fuera de 00 UTC usando los arrays físicos archivados. Z06 se recargó e infirió para las 80.850 filas de 00 UTC por candidato A/B/C. Tras recortar RH y redondear a tres decimales, cada valor cotejado coincidió con su CSV congelado. Los CSV sirvieron de referencia de regresión.
- La prueba usa predicciones archivadas de los miembros salvo Z06. La ejecución desde todos los pesos sobre un bloque de producto queda en P01. Se preservaron runners, datos, pesos y resultados previos. No hubo entrenamiento, descarga operativa, commit ni envío. P00 añade los doce documentos de producto y un enlace en el estado raíz. La auditoría sin ejecución de experimentos se registra aquí.

## Bloqueos y revisión

- Cotejo autenticado de versión oficial, reglas, envíos y permisos de distribución de los componentes derivados. La autorización archivada de generación local no cubre su distribución.
- Identidad y niveles del GFS de entrenamiento, ciclos, plazos, empalmes y tratamiento operativo de 00 UTC. Open-Meteo aún carece de una prueba pareada de compatibilidad.
- Confirmación de comunidad, ovinos, zonas y recorridos, responsables y revisión lingüística.

Siguiente decisión del equipo: aprobar o ajustar este alcance y autorizar P01. Primera entrega de P01: flujo físico reproducible en replay y dictamen de compatibilidad GFS, según sus puertas. [Inventario](ARCHITECTURE.md) · [Integración](MODEL_INTEGRATION.md) · [Controles](VALIDATION.md) · [Roadmap](ROADMAP.md) · [Decisiones](DECISIONS.md)


## Evidencia de integración

Se recargaron pesos y estadísticos de SK02, C02, C03 y Z06. La reconstrucción privada de 264 horas produjo el mismo SHA-256 del CSV de M03 en 68,38 s y se verificó el mapa de una segunda hora con la caché. El producto guarda el lote local, informa errores de artefacto y hora y muestra la hora de Lima. [Consolidación y requisitos](../phases/08c/10_delivery_consolidation.md) · [Aplicativo](../../app/pastoreo_andino.py)
