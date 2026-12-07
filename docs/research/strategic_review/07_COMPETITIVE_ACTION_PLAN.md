# Plan competitivo y plan científico

## Plan inmediato

SK02 (0.47994) es el mejor resultado público del equipo confirmado por captura de Kaggle. UV8-UTC (0.47867) sigue como respaldo. Quedan pendientes el ID y el cotejo criptográfico remoto de SK02. SK02 + Z06 tiene prioridad de revisión para producción. M03 incluye Z06 al final y requiere confirmación comparable y revisión de su costo marginal. [Estado](00_EXECUTIVE_SUMMARY.md) · [Sesión 04](../../phases/08c/04_operators_and_consolidation.md)

| Prioridad | Acción y puerta | Recursos |
|---|---|---|
| Preparación competitiva | Auditar receta SK02 + Z06, sus hashes y paridad de recarga. La ganancia sobre SK02 ya consta en los tres cortes. Solicitar metadatos de 00 UTC y verificar condiciones antes de exportación o envío. | Reutilizar informes; medir latencia del pipeline completo si se considera producción. |
| Confirmación competitiva | Contrastar M03 y los brazos de un solo miembro en F1 con pesos congelados usando B histórico. Mantener M02 como candidato de menor costo. | Ajuste CPU F1 en curso. Costos de F2/F3 archivados. |
| Evidencia científica disponible | RQ-01/04 falla frente a controles, y RQ-06/07 mejora sobre EOF pero pierde como mezcla. RQ-02 diagnostica sensibilidad a la representación gruesa. | Tiempos CPU y RAM medidos en la sesión 04. |
| Línea compacta | EF01 y EF02 completaron sondas. Medir Skill exterior con prefijos equivalentes y verificar margen de no inferioridad. | REF01 puede avanzar de forma independiente si hay GPU. |

Congelar código, pesos, recarga, fallback, hash y cobertura antes de producción. Reservar el holdout y test según protocolo. El leaderboard queda para seguimiento de políticas congeladas. Un problema de linaje, divergencia de recarga o disponibilidad temporal cancela la promoción del candidato y conserva UV8-UTC. [Diseño](06_EXPERIMENTAL_DESIGN.md)

## Plan científico extendido

1. **Adjudicar el target.** Recuperar manifiesto de emisión, corrida y posprocesamiento. Cuantificar discontinuidades, duplicados y relación de agregación. Documentar qué parte se explica con archivos oficiales. La evaluación se limita al desarrollo disponible sin nuevas etiquetas.
2. **Medir suficiencia.** Ejecutar RQ-01/02, curvas de datos y mapas de coherencia direccional. Calibrar dispersión fuera de ajuste y sensibilidad por bloques. Si se obtiene otro período etiquetado autorizado, reservarlo antes de diseñar candidatos. Obtener réplicas WRF o verticales sería otra investigación con permisos y protocolo propio.
3. **Comparar mecanismos distintos.** Empezar con estadísticos directos, operador supervisado y respuesta de terreno, medir el efecto marginal del contexto global antes del decoder continuo/FNO/GNN. Separar modelo de viento y termodinámica cuando sus mecanismos y métricas diverjan. Solo abrir temporalidad recurrente, pérdidas multiescala o coherencia física si las sondas específicas aportan señal.
4. **Producir estimaciones de incertidumbre reproducibles.** Dos semillas para finalistas, múltiples orígenes temporales y sensibilidad al bloque de bootstrap. Publicar metodología y artefactos permitidos sin redistribuir la data.

Si 00 UTC explica una parte pequeña o la señal cambia por fecha, priorizar C1 y B1. Si la mezcla convexa mejorada deja de transferir pero el modelo directo gana con errores diversos, mantener SK02 + Z06 como referencia de desarrollo y evaluar sustitución por canal. Si ningún modelo afecta altas frecuencias y WRF agregado privilegiado recupera gran parte del error, invertir en procedencia y representación de estado grueso. Si tampoco ese oracle ayuda, investigar pérdida de escala, complejidad del target y señales faltantes antes de añadir parámetros. [Árboles de decisión](06_EXPERIMENTAL_DESIGN.md)
