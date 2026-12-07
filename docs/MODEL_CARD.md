# Ficha de modelo · M03

M03 estima campos WRF de humedad relativa, temperatura y viento sobre una grilla de 70 × 35 celdas de la Cordillera Blanca. Usa GFS de 17 × 13 celdas y la estática oficial. Los campos WRF son salidas de un modelo numérico. La resolución de grilla y el Skill competitivo no cuantifican la precisión frente a estaciones o en un sendero concreto.

| Evidencia | Resultado |
|---|---|
| Ajuste | 2.935 horas oficiales de 2024 |
| M03 · Skill público comunicado | **0.49238** |
| M02 · Skill público comunicado | **0.49212** |
| M03 · Skill local | F2 0.443813, F3 0.491022, agregado 0.459092 |
| Reajuste completo | Estimación histórica de 16,6 h CPU. Verificación integral pendiente |
| Portabilidad | Paridad exacta acreditada en el entorno CPU local. Otros dispositivos requieren verificación |

La métrica compara el error de RH/T/U/V con el error de la climatología de referencia. [Protocolo](VALIDATION.md) · [Resultados públicos](../experiments/submissions.json)

El ensemble combina miembros estadísticos y neuronales con C02/C03 y reemplazo Z06. Los pesos, normalizaciones, climatologías y referencias forman un conjunto inseparable para el replay. [Metodología](METHODOLOGY.md) · [Recursos e instalación](REPRODUCIBILITY.md)

Uso acreditado para reconstrucción privada y evaluación competitiva con datos oficiales. Para decisiones meteorológicas sensibles, usar fuentes oficiales y juicio local. La transferencia a GFS operativo, las condiciones de redistribución y las pruebas con observaciones o usuarios quedan pendientes.
