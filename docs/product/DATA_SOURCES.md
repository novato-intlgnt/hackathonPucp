# Fuentes y separación

Mantener `data/` y los bundles competitivos en su ubicación actual. Ubicar insumos, cachés y ejecuciones de producto en `.local-runs/pastoreo-andino/`, bajo la exclusión existente. Usar catálogos y acceso explícito por modo; las rutas del producto no participan en entrenamiento o submissions.

| Fuente | Uso | Estado |
|---|---|---|
| NPZ oficiales locales | Auditoría/replay privado autorizado de Kaggle | SHA-256 cotejados con producción; versión remota aún pendiente. |
| Open-Meteo NCEP GFS025 | Adquisición privada para cotejo vivo e histórico | P01 solicita el producto de 0,25° con celda más cercana y ajuste de elevación desactivado. Ciclo, emisión, horizontes, términos y equivalencia con el reto pendientes. |
| NOAA GFS por ciclo | Control de procedencia en la prueba de compatibilidad | Fuente candidata solo para verificación del producto; Open-Meteo sigue como insumo del núcleo para el reto. |
| Zonas, recorridos y observaciones | Piloto y validación del producto | Por acordar. Registrar autorización de uso, precisión, representatividad y acceso restringido para ubicaciones sensibles. |
| Fixtures sintéticos | Demo y pruebas | Etiquetar claramente, con versión y procedencia sintética. |

Catálogo por activo: identificador, proveedor/origen, enlace y licencia/permiso, fecha UTC de adquisición y vigencia, cobertura espacial y temporal, resolución, CRS, variables/unidades, transformaciones, versión/hash y condiciones de retención/distribución. Registrar explícitamente metadatos desconocidos.

Las bases v1.3 archivadas, p. 6, restringen Kaggle a datos oficiales para entrenamiento e inferencia. Exigen el mismo núcleo competitivo con Open-Meteo en el producto del reto y restringen compartir código y predicciones entre equipos. La entrega pública de pesos indicada en las bases requiere aclarar qué archivos auxiliares pueden distribuirse: `processing.npz`, DEM, climatologías, referencias kernel, residuos y coeficientes. Mantener esta auditoría y futuras pruebas privadas dentro del permiso aplicable. Antes de distribuir, confirmar por escrito cada clase de artefacto y cotejar Rules/Data autenticados. Las páginas públicas consultadas en P00 no devolvieron el contenido de Rules ni del PDF remoto. [Cotejo archivado](../phases/08_final_evaluation.md#reglas-y-procedencia) · [Kaggle Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules)
