# Resumen ejecutivo

**SK02 conserva la mejor puntuación pública confirmada del equipo y UV8-UTC queda como respaldo.** SK02 + Z06 es el comparador de desarrollo de 08B. M03 conserva la mayor ganancia exploratoria. REF01 sigue como referencia de alta capacidad y RAL-Lite como línea experimental.

| Referencia | Skill público | Estado |
|---|---:|---|
| E16 | 0.45773 | Histórico registrado |
| Envío de identidad pendiente | 0.47272 | Comunicado por el equipo |
| D03 | 0.47412 | Histórico registrado |
| UV8 | 0.47812 | Histórico registrado |
| UV8-UTC | 0.47867 | Respaldo confirmado |
| SK02 | **0.47994** | Mejor del equipo confirmado por captura de Kaggle con nombre y score. ID y SHA-256 remoto pendientes |
| Referencia histórica | 0.53397 | Posición y vigencia actuales sin verificar |

La brecha entre SK02 y 0.53397 es **0.05403**, o **10.39 %** del error normalizado de SK02. [Registro](../../../experiments/submissions.json)

## Qué explica el estancamiento

- La reconstrucción desde 24 NPZ confirma que el promedio del núcleo conserva 89.8–93.1 % del MSE medio U/V. El oracle ampliado UTC suma +0.014753 en F3 y la transferencia recupera +0.003454. En F2 la misma transferencia da −0.000081. El resultado delimita la cartera y el simplex evaluados. [Cuellos de botella](02_PREDICTIVE_BOTTLENECKS.md)
- La excepción 00 UTC ya tiene una intervención reproducida. SK02 + Z06 supera SK02 en los tres folds. Atribuirla al empalme WRF requiere metadatos. El estrato P90 de viento carece de casos allí en esa evaluación. [Auditoría](01_EXPERIMENTAL_AUDIT.md)
- C03-S muestra que el criterio de elegibilidad de checkpoints puede cambiar el diagnóstico arquitectónico. La ganancia frente a C03 es clara en F3 e inconcluyente en F2. M03 muestra complementariedad exploratoria con SK02 + Z06. REF01 solo aporta una sonda de costo. [08C](../../phases/08c/02_reference_reproduction.md)

## Tres prioridades

1. Cotejar y congelar la receta local SK02 + Z06 como candidato de producción sujeto a revisión normativa y del equipo.
2. Probar una corrección de viento condicionada al flujo y a la exposición del terreno fuera de 00 UTC. Su control debe aislar el efecto direccional.
3. Medir si una regresión directa de campo con rango supervisado aprende patrones que EOF trunca. Parear contra regresión residual con igual ajuste, rango y escala.

Exposición y rango supervisado quedaron por debajo del criterio de integración. El diagnóstico con WRF grueso redujo el error bajo un soporte controlado. [Sesión 04](../../phases/08c/04_operators_and_consolidation.md) · [Plan](07_COMPETITIVE_ACTION_PLAN.md)
