# P03 · Modelo de planificación

Cada solicitud toma un snapshot histórico fijo y una lista explícita de alternativas. Una alternativa fija rebaño, pastura, recorrido opcional y ventana UTC, con revisiones exactas. Las únicas variables de decisión son las elecciones ya enumeradas por la persona. El objetivo descriptivo es obtener indicadores de soporte y condiciones meteorológicas comparables. Las restricciones son referencias vigentes, vínculos declarados coherentes y disponibilidad de la evidencia necesaria para aplicar cada preferencia o restricción declarada. Edad, especie, esquila, refugio, carga forrajera y tiempos de desplazamiento permanecen desconocidos.

1. Evaluar produce cobertura, estadísticas y reglas por alternativa.
2. Comparar muestra esos resultados en el orden pedido.
3. Con preferencias explícitas se calcula el conjunto no dominado entre alternativas elegibles de un mismo rebaño, duración y conjunto de tipos territoriales. Una sola alternativa no dominada entre dos o más elegibles identifica la selección condicionada.
4. La optimización automática queda fuera del contrato.

Para geometría G se preseleccionan celdas por caja envolvente. Se incluye C si la intersección G∩C tiene dimensión 2 para pastura o 1 para recorrido. Una línea sobre un límite común aporta las dos celdas cerradas y una intersección puntual no cuenta. Los huecos se excluyen por topología. Se publica si la huella cubre la totalidad de G. La fracción de pares válidos mide disponibilidad del subconjunto intersectado. Ninguna de estas medidas expresa un porcentaje de área o longitud.

Los instantes esperados son los ticks UTC de tres horas entre extremos inclusivos. Se distingue su intersección con los índices materializados y se conserva la lista de ausencias. Estadísticas sobre pares celda–instante con los cuatro campos finitos. Media aritmética sin ponderación, extremos y desviación poblacional. Cada instante también produce estadísticas espaciales. La ruta se mide simultáneamente en cada instante. Temperatura en °C mediante K−273,15, RH en %, rapidez en m/s mediante hypot(U,V) por par. Se conserva la procedencia de componentes originales.

Sin selección explícita de preferencias, la salida es descriptiva. Con preferencias, para cada criterio se conserva el valor en su propia unidad. El cálculo compara el valor tal cual si se minimiza y su negativo si se maximiza. A domina B si A es igual o mejor en todos los criterios y estrictamente mejor en alguno. No se establecen escalas comunes ni pesos. Comparación y selección son distintas de optimización, y el motor no enumera combinaciones adicionales.

Las pruebas topológicas emplean GEOS sobre WGS84. El signo de área o longitud determina la dimensión de contacto y no se transporta como medida. Las celdas enteramente contenidas se resuelven con predicado topológico y solo las celdas candidatas de borde se recortan. No se requiere PyProj para este método. Un área o longitud física futura necesita geodesia o una proyección local validada. Una misma celda aporta un voto aunque su intersección sea pequeña. La escala de 3 km y el relieve limitan la representatividad parcelaria.

I03 verific? que la consulta de una evaluaci?n persistida conserva su contenido al arrancar otro proceso de dominio con o sin replay. [Evidencia I03](../phases/I03_planning_integration.md)

## Historial persistido

SQLite v4 agrega el índice `plans_herd_date(herd_id, evaluated_at DESC, id DESC)` en una transacción. Preserva las filas v3. La lectura se limita a una página y extrae campos originales de `request` y `result`. El territorio se representa mediante su ID histórico. La disponibilidad indica si el servicio tiene cargada la misma huella P02.

Antes de migrar una base real, generar una copia consistente con la API de respaldo SQLite o con el listener detenido. Para recuperar v3, detener el listener propio, preservar la base migrada y abrir el respaldo con la revisión anterior tras verificar `integrity_check` y `foreign_key_check`.
