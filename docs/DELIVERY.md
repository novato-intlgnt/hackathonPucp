# Consolidación de entrega

**Estado: revisión del equipo.** M03 es la referencia competitiva, M02 el respaldo eficiente y Pastoreo Andino la demostración privada. [Comandos exactos](REPRODUCIBILITY.md)

## Respaldo y trazabilidad

- HEAD inicial `697dcf8529e2dcea76c3db13fc5ee1fe31e1da44`. Rama de respaldo `backup/pre-consolidacion-m03-697dcf8`. Rama de trabajo `delivery/consolidacion-m03`.
- Copia privada en `.local-runs/delivery-backup-697dcf8/`. Su manifiesto lista 220 archivos (682.879.280 bytes), con SHA-256 de origen y copia cotejados. Incluye entradas, bundles transitivos SK02, producción 08C y cambios pendientes fuera del grafo generado. Esa copia protege frente a cambios del árbol de trabajo y reside en el mismo disco.
- Se conservan las 1.379 filas del registro, con estructura completa y claves compuestas distintas. Todas las rutas de configuración y resultado declaradas resolvían en el entorno local auditado. Los 1.112 hashes de commit ausentes se mantienen sin atribución. [Índice experimental](research/README.md)

| Commit local | Contenido |
|---|---|
| `08e1c57` | Fases 07/08, controles simbólicos y evaluación independiente |
| `332cfff` | 08B, viento, ensembles, adaptación y arquitectura espacial |
| `ac069a2` | 08C, RAL, REF01, negativos, diagnósticos, registros y producción histórica |
| `cb69a3f` | Replay privado y documentación de Pastoreo Andino |
| `d594089` | Política congelada, inferencia compartida, manifiesto de entrenamiento y prueba de composición |
| `6cb7f73` | Notebook de entrenamiento canónico y referencias históricas |
| `26e5357` | Exclusiones privadas y retiro de la caché generada del índice |

La rama conserva los cambios en commits locales. `git log --oneline 697dcf8..HEAD` muestra también la implementación y los documentos de entrega.

## Inventario y limpieza

El árbol inicial tenía los mismos directorios principales y mezclaba instrucciones de plantilla, investigación y entrega. La estructura final conserva las rutas de importación y de evidencia e incorpora un punto de entrada activo, índices y política canónica. [Mapa final](ARCHITECTURE.md)

| Categoría | Rutas y acción | Dependencias, regeneración y publicación |
|---|---|---|
| A–D · Entrenamiento, inferencia, producto y configuración | `src/`, runners documentados de `experiments/`, `app/`, `train/submission_notebook.ipynb`, `experiments/configs/`. Versionados | M03 y M02 comparten runner, RAL, SK02 y Z06. El producto llama al replay M03. Código y configuración sujetos a revisión de publicación |
| E–G · Investigación y documentación | `experiments/phase*`, `docs/phases/`, `docs/research/`, notebooks históricos, documentos activos en `docs/`. Versionados | Parte de los runners históricos sigue siendo dependencia transitiva. Informes conservados como archivo; revisión de procedencia antes de liberar |
| H–I · Pesos y auxiliares | `.local-runs/phase08c-production/`, `phase08b-production/bundles/`, `phase08/full/`, `phase08b-production-v2/bundles/`, `phase08b-production-sk02/` bajo `.local-runs/`. Ignorados y respaldados | M03 requiere C02 y C03, M02 usa C03. Ambos requieren SK02 y Z06. Regeneración integral pendiente. Distribución de climatologías, referencias Kernel Ridge, residuos y normalizaciones en revisión |
| J–K · Resultados compactos y pesados | `experiments/registry.csv` y `submissions.json` versionados. JSON, logs, CSV, NPZ y checkpoints privados conservados bajo `.local-runs/` | CSV congelados y manifiesto son evidencias de paridad, demás corridas respaldan comparaciones. Regeneración variable por corrida |
| L · Temporales | `.venv/`, cachés Python, salidas de producto y caché uv | Regenerables. Permanecen locales para conservar el entorno y evitar descartar evidencia por patrón |
| M · Duplicado | `train/m03_training_reproduction.ipynb` retirado, 1.912 bytes | Coincidencia SHA-256 con `train/submission_notebook.ipynb`. Copia histórica conservada en Git y en el respaldo |
| N · Instrucciones antiguas | Instantáneas `STATUS_HISTORY.md` y `ROADMAP_HISTORY.md`, starter intacto | Evidencia histórica. El producto usa Pastoreo Andino; el ejemplo Open-Meteo corresponde al starter |
| O · Distribución pendiente | `data/`, bundles, CSV privados, derivados, bases archivadas y recursos de terceros | Los cuatro archivos oficiales están excluidos. Requieren acceso y términos de sus propietarios. Sin cambio de visibilidad ni licencia añadida |

Espacio recuperado en el árbol por eliminación de duplicados: **1.912 bytes**. Se retiraron 90 archivos de caché de Graphify del índice (1.569.940 bytes en la copia local), conservando sus copias locales e historial. Se añadieron aproximadamente 683 MB de respaldo. Se preservaron los históricos pesados. La enumeración de `.local-runs/` observó al menos 11 GB y dos directorios auxiliares de PDF sin permiso de lectura.

## Evidencia técnica

La revisión de la guía M03 confirmó la CLI con el entorno local, las cuatro huellas de entrada contra la configuración versionada y 32 pruebas. Queda pendiente ejecutar el reajuste completo con solo el dataset en una máquina limpia y comparar su CSV con la referencia congelada.

| Replay CPU | SHA-256 del CSV | Tiempo |
|---|---|---:|
| M03 | `646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd` | 65,62 s |
| M02 | `a70a1fcbc93816138abb0410e7e7f5c72a7f72228dd456be074812bc68398463` | 64,22 s |

Ambos reprodujeron exactamente 646.800 filas, 264 horas válidas, 2.450 celdas por hora, IDs únicos en orden de plantilla y RH/T/U/V en %, K y m/s, con orientación sur a norte y oeste a este. Los informes privados conservan los rangos, finitud, clipping y diferencia máxima de serialización de 0,0005. El NPZ de Pastoreo Andino tuvo la misma huella antes y después del cambio. El mapa de una segunda hora se generó desde caché. Evidencia local en `.local-runs/delivery-final-m03/` y `.local-runs/delivery-final-m02/`.

`uv sync --locked` instaló el proyecto en un entorno Windows limpio. Pasaron las 24 pruebas originales y la prueba de composición congelada, 25 en total, en los dos entornos locales. Las celdas de inferencia del notebook, con rutas remapeadas a montajes locales, reprodujeron M03 en el entorno limpio (57,36 s). La prueba en un kernel hospedado queda pendiente.

La búsqueda de patrones comunes de credenciales en código e historial revisado no devolvió coincidencias. El mayor archivo candidato a Git fue el HTML del grafo (1,52 MB). La validación de enlaces resolvió las rutas Markdown en la copia local, incluidas las referencias a evidencia privada. El acceso externo a enlaces privados y la revisión de licencias siguen pendientes.

## Integración P01 del producto

El núcleo meteorológico incorpora contratos físicos, manifiestos transitivos y selección M03/M02/M00. M03 y M02 reprodujeron el SHA-256 de sus CSV congelados desde los arrays del núcleo. La exportación se conserva como control de regresión y el producto consume directamente los arrays físicos. [Validación GFS y bloqueos](product/phases/P01_weather_engine.md)

## Evolución de modelos

P02 verificó el servicio local de replay usando el NPZ físico existente de M03@1. El informe registra pines, pruebas HTTP y científicas, mediciones y bloqueos operativos. [P02](product/phases/P02_weather_service.md)

El registro versionado conserva M03@1 activo para replay y M02@1 como respaldo histórico. Los candidatos requieren evidencia y aprobación por modo. [Procedimiento y matriz de pruebas](product/MODEL_EVOLUTION.md)

En `.local-runs/model-evolution-20261207-121516/` se reprodujeron los campos P01 de ambos modelos con igualdad exacta de tiempos, huella de insumo y valores físicos en las 264 horas. M03 ejecutó en 68,66 s con manifiesto `d0a7b2a0f5edb666812a2b2a86d386bcb95ab4dc5528928fe18bc15def86db0f`. M02 ejecutó en 67,64 s con manifiesto `e308008f8746fda52b4b84713c1f7e15a24314686b0a02eb74d978d51d000f90`. Se comprobó el render de una segunda hora desde la caché de M03. La evidencia de demostración y operación sigue pendiente.

La suite pasó 32 pruebas. Se verificaron el rechazo de evidencia alterada y la separación de aprobaciones por modo. Graphify se actualizó.

## Checklist

P07 obtuvo una muestra GFS por ciclo y ejecutó 38 pruebas con el replay privado. La viabilidad predictiva operativa sigue sin acreditar. [Evidencia, huellas y bloqueos P07](product/phases/P07_operational_weather.md)

F03 registra verificación frontend y evidencia sintética de Mi rebaño en la rama de frontend. La integración posterior requiere alcance aprobado. [Informe F03](product/frontend/phases/F03_livestock_workspace.md)

I01 verificó Inicio → Mapa → punto con el replay privado y contrastó grilla, procedencia, tiempos de respuesta y conectividad limitada. El cierre técnico cubre replay histórico. [Informe I01](product/phases/I01_weather_integration.md)

P08 valida el alta y la consulta persistentes de rebaños con pruebas de regresión del replay privado. Los contratos territoriales quedan para revisión previa a F03. [Informe P08](product/phases/P08_livestock_domain.md)

- [x] Conservar política competitiva, respaldo y trazabilidad científica.
- [x] Reproducir M03 y M02 desde los bundles en CPU local.
- [x] Verificar replay privado y caché del producto.
- [x] Instalar desde uv.lock en Windows limpio y ejecutar la suite.
- [ ] Ejecutar la reconstrucción integral con presupuesto y autorización y verificar Kaggle/Colab. La estimación histórica es 16,6 h CPU.
- [ ] Cotejar ID y huella remota, Guía, cupo y selección con acceso autenticado. [Registro de envíos](../experiments/submissions.json)
- [ ] Verificar coordenadas, resolución nativa, variables, niveles, unidades, hora válida, ciclo, continuidad, distribución y transferencia Z06 antes de habilitar GFS operativo. [Contrato meteorológico](product/WEATHER_CONTRACT.md)
- [ ] Confirmar redistribución de pesos y auxiliares, procedencia, licencias y acceso público real al remoto antes de publicar.
- [ ] Confirmar integrantes, video, reporte y formulario. La convocatoria fija el 8 de diciembre a las 23:59. [Convocatoria DSC PUCP](https://luma.com/rdg0awcq) · [Bases enlazadas por la organización](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view)

Las bases locales v1.3 conservaron su huella archivada. La convocatoria pública exige predicciones en Kaggle, GitHub público, producto y video. El acceso autenticado y la autorización para publicar derivados siguen pendientes. [Revisión de bases y evidencia](phases/08c/10_delivery_consolidation.md#admisibilidad-y-checklist)

La entrega backend P09 registra SQLite v2, operaciones ganaderas y territoriales y el diseño del puente de origen común. [Informe y matriz P09](product/phases/P09_livestock_persistence.md)

I02 integra los commits de F03 y P09 en un worktree local. El informe registra qué validaciones tienen evidencia, puertos y perfiles reproducibles, privacidad, huella del NPZ y condición de merge. [Informe I02](product/phases/I02_livestock_integration.md)

P03 verificó evaluación histórica, reglas, SQLite v3 y comparación en el worktree backend. [Pruebas, huella y rendimiento](product/phases/P03_planning_engine.md)

## Pastoreo Andino · F04

La evidencia local de planificación histórica, pruebas, huellas de referencia y límites de aceptación está en el [informe F04](product/frontend/phases/F04_planning_workspace.md).

La validación combinada de planificación queda registrada en el [informe I03](product/phases/I03_planning_integration.md).

El historial I03 usa SQLite v4 y conserva el replay privado y el núcleo científico. La evidencia de integración y los criterios pendientes se registran en el [informe I03](product/phases/I03_planning_integration.md).

F05.1 registra compilaciones, desconexión, privacidad y límites de revisión en [el informe frontend](product/frontend/phases/F05_1_offline.md).

F05.1 quedó integrada localmente en `3e9109f`. F05.2 registra matriz contractual, Outbox, migración IndexedDB v2 y QA de conciliación en su rama frontend. [Informe F05.2](product/frontend/phases/F05_2_sync.md)


F05.2 cerró sus comprobaciones locales y quedó integrada en d1e735c. F05.3 tiene evidencia sintética de movilidad y una prueba de concepto de relieve para revisión, con validación GPS física pendiente. [Auditoría F05.2](product/frontend/phases/F05_2_acceptance.md) · [Evidencia F05.3](product/frontend/phases/F05_3_gps.md)

F05.3 repitió la suite y el QA integrado con el replay M03@1 fijado. Consulte huella, pruebas y límites de hardware en el [cierre técnico](product/frontend/phases/F05_3_gps.md).

F05.4 añade supervisión local determinista en develop-frontend con el replay M03@1 materializado y cotejado. La decisión de aprobación de I04 y los controles de F05.4 se registran en el [informe de fase](product/frontend/phases/F05_4_geofencing.md). El equipo conserva la revisión de integración.

F05.5 verificó textos indirectos, accesibilidad técnica y continuidad de operaciones durante cambios de idioma. El informe conserva los perfiles de QA, comprobaciones de integración, huella del replay existente y pendientes de F06. [Cierre F05.5](product/frontend/phases/F05_5_internationalization.md)

### F06.1 · Refinamiento de producto

El cambio frontend `82a3b38` queda en revisión local. El informe enlaza evidencia privada, regresiones y mediciones con replay M03@1 materializado. [Informe F06.1](product/frontend/phases/F06_1_product_refinement.md)

### MichiqÑan · Candidato local

F06-FINAL + R01 + D01 integra la identidad, verifica el flujo de entrega y deja listo un guion reproducible con backend y replay reales. [Cierre](product/MICHIQNAN_FINAL.md) · [Demo](product/DEMO_HACKATHON.md)
