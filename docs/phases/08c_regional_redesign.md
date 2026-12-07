# Fase 08C — Rediseño arquitectónico y aprendizaje regional-local

**08C en revisión de entrega.** [Consolidación](08c/10_delivery_consolidation.md)

RAL-Net recupera la reconstrucción residual de 05 y el encoder nativo y la U-Net de 06. Se investiga si el contexto GFS, la topografía y un operador lineal local mejoran la predicción WRF individual. El pipeline y la evaluación son comunes con 08B. La familia puede reemplazar, complementar o especializarse según los resultados pareados.

| Línea | Estado | Próxima decisión |
| --- | --- | --- |
| 08B competitiva | SK02 0.47994 histórico y UV8-UTC 0.47867 de respaldo. | Cotejar identidad remota y reglas autenticadas. |
| 08C arquitectónica | M03 0.49238 público y M02 0.49212 como referencia eficiente. | Cerrar admisibilidad, reproducción completa y producto con GFS operativo. |
| [RAL-Lite](08c/03_ral_lite.md) | E04 se mantiene como núcleo compacto. EF01/EF02 fallan no inferioridad y viento intenso. | Reservar el brazo de 3 lags y 48 canales para un objetivo de costo medido. |

[Sesión 01 — RAL-Net](08c/01_architecture_redesign.md) · [Sesión 02 — Selección y referencia causal](08c/02_reference_reproduction.md) · [Línea competitiva 08B](08b_competitive_optimization.md)

[Sesión 04 — Operadores meteorológicos y consolidación](08c/04_operators_and_consolidation.md)

[Sesión 05 — RAL-Lite y reconstrucción meteorológica regional-local](08c/05_regional_local_reconstruction.md)

[Sesión 06 — Predictibilidad regional y selección eficiente](08c/06_regional_predictability_and_selection.md)

[Sesión 07 — Producción competitiva](08c/07_competitive_production.md)

[Sesión 08 — Optimización predictiva de bajo costo](08c/08_low_cost_predictive_optimization.md)

[Sprint competitivo final](08c/09_final_competitive_sprint.md)
