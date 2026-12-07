# Preguntas para organizadores y expertos

| Pregunta concreta | Impacto científico / competitivo | Urgencia y línea que bloquea |
|---|---|---|
| ¿Cuál es la versión oficial de los NPZ y sus hashes? ¿Qué fechas se excluyeron y por qué? | Muy alto / alto, define contrato y anomalías reproducibles | Inmediata. Bloquea atribución y certificación de producción. |
| ¿Qué run, hora de inicialización, lead, spin-up, fronteras y regla de empalme corresponden a cada hora WRF? ¿Qué sucede exactamente a 00 UTC? | Muy alto / muy alto | Inmediata. ¿Se puede esperar el mismo mecanismo de train a test? |
| ¿El GFS descargado es análisis o pronóstico? ¿Hora de emisión, lead y validez por fila? ¿Es el mismo forzante WRF y qué versiones se usaron? | Muy alto / alto | Inmediata. Bloquea atribución de desalineación y temporalidad operacional. |
| ¿Se permiten todos los GFS del NPZ de test, incluso posteriores a t? ¿Puede usarse historial multidiario anterior del train oficial y habría historial equivalente al reproducir? | Alto / alto | Antes de A02/temporal. La hora de validez por sí sola no certifica disponibilidad. |
| ¿Cómo se produjeron RH, T, U y V en cada modelo? ¿Alturas AGL, niveles, viento girado a coordenadas geográficas, unidades y fórmulas de RH? | Alto / alto | Antes de física dura, termodinámica y orientación vectorial. |
| ¿Hay relieve nativo GFS, variables verticales, rugosidad o metadatos oficiales autorizados? ¿Qué DEM usa WRF y cómo se agrega el SRTM de entrega? | Alto / medio-alto | Antes de atribuir errores a gradiente térmico u orografía. No suplir con datos ajenos. |
| ¿El duplicado WRF 10/03–11/03 y los huecos provienen de origen, selección de tiempo o vinculación posterior? | Alto / medio | Antes de adoptar máscara de limpieza. Solicitar manifiesto, no etiquetas extra del holdout. |
| ¿Se permite código académico sin sus datos/pesos? ¿Qué interpretación oficial se aplica a pesos pretrained y distribución de bundles derivados? | Medio / alto | Antes de cualquier reproducción importada o entrega de artefactos. Bases locales restringen datos externos para entrenar y predecir. |
| ¿Cuál es la regla vigente de cuotas, fecha límite, entorno de ejecución, auditoría y código privado de finalistas? | Bajo / muy alto | Inmediata. El contrato registra conflicto histórico de cuotas, y el README no reemplaza Kaggle. |
| ¿Pueden cotejar IDs/nombres de UV8_UTC_SK02 y 0.47272, y liderazgo público actual? | Bajo / muy alto | Inmediata para estado competitivo y reproducibilidad. |
| ¿El artículo andino usa el mismo WRF y dominio? ¿Podemos obtener métodos, suplementos o commit reproducible? | Alto / medio | Antes de afirmar réplica ConvLSTM o equivalencia de dataset. |

Con acceso abierto no se obtuvo un leaderboard utilizable ni las páginas normativas autenticadas. Las [bases v1.3](../../../.local-runs/phase08/official/Bases_Hackathon_IA_PUCP_2026.pdf), [contrato](../../DATA_CONTRACT.md), [registro](../../../experiments/submissions.json) y [Kaggle Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) son puntos de cotejo. Las preguntas quedan preparadas para el equipo.

**Pregunta documental prioritaria para autores y organizadores.** ¿Qué correspondencia exacta hay entre las corridas, grillas y preprocesado de Carhuancho et al. y cada NPZ del reto? Pedir un manifiesto de fechas/ciclos/lead, diferencia 36×71 vs 70×35, fuente del DEM, receta de pareado y definición de unidades/splits de la tabla 7. Impacto científico y competitivo alto y urgente. Sin confirmar identidad y permisos, las etiquetas, pesos y la orografía externa del artículo quedan fuera de investigación competitiva. [Ficha andina](03_LITERATURE_REVIEW.md#caso-andino)
