# Fase 08B — Optimización competitiva

**Abierta como respaldo competitivo · Sesión 13 en revisión · Producto aplazado.**

La investigación de una arquitectura independiente continúa en [08C](08c_regional_redesign.md). Z06 y SK02 + Z06 mantienen evidencia de desarrollo y requieren autorización antes de exportar. [Resultados y puerta de producción](08b/13_regional_cross_attention.md#z06-y-combinación-predefinida)

## Objetivo competitivo

Mejorar el Skill oficial de downscaling GFS → WRF en RH, T, U y V.
La meta histórica de desarrollo es +0.015 sobre B, con evidencia cronológica.
La selección usa resultados locales y el leaderboard registra los envíos del equipo.

## Candidatos públicos y producción

| Candidato | Skill público | Estado |
| --- | ---: | --- |
| UV8-UTC | 0.47867 | Mejor confirmado y respaldo |
| UV8 | 0.47812 | Confirmado |
| D03 | 0.47412 | Confirmado |
| Envío sin identidad conciliada | 0.47272 | Nombre, ID y hash pendientes |
| E16 | 0.45773 | Respaldo histórico |
| UV8-UTC-SK02 | — | Generado, validado y pendiente de envío manual |

El equipo comunicará el score de SK02 cuando exista.
Se conservan UV8-UTC y UV8-UTC-SK02 con sus verificaciones independientes.
SK02 produjo 646.800 filas y el mismo SHA-256 en recarga y nuevo ajuste del notebook.

[Producción UV8-UTC](08b/06_adaptive_weights.md#producción-de-submissions-de-sexta-sesión)
· [Producción SK02](08b/08_multiscale_thermodynamics.md#producción-privada-uv8-utc-sk02)

## Arquitectura actual

- E16 combina E04 residual y su variante calibrada al 50 %.
- B combina E04, calibrado, dilatada, U-Net, Ridge EOF y Kernel residual.
- D03 conserva RH/T de B y mezcla el viento con 50 % B, 25 % W01 y 25 % W02.
- UV8 añade W01/W02 al conjunto elegible para U/V con pesos convexos por variable.
- UV8-UTC usa cuatro bandas de seis horas UTC, con pesos definitivos ajustados en F1–F3.
- SK02 reemplaza el Kernel original por un Kernel residual con climatología half15.
- SK02 conserva los otros siete miembros, bandas, pesos, interpolación y clipping.

[Política congelada](08b/06_adaptive_weights.md#política-congelada)
· [Configuración](../../experiments/configs/phase08b_production_v2.json)

## Ranking local de candidatos preparados

| Candidato | F2 | F3 | Media |
| --- | ---: | ---: | ---: |
| UV8-UTC-SK02 | 0.436688 | 0.478635 | 0.457662 |
| UV8-UTC | 0.436154 | 0.477264 | 0.456709 |

La media pondera F2 y F3 por igual. F1 usa B cuando falta transferencia válida de UV8-UTC.
SK02 gana +0.000535/+0.001371 con IC95 % positivos en ambos cortes.
D03 lideró el ranking de mezclas fijas con media 0.479953 en una cobertura distinta de F1–F3.

### Alternativas estacionales sobre las mismas horas de F2/F3

| Candidato | F2 | F3 | Media |
| --- | ---: | ---: | ---: |
| UV8-UTC + 25 % S01 en RH/T | 0.435023 | 0.481456 | 0.458240 |
| UV8-UTC con E04 sustituido por S02 | 0.435983 | 0.480492 | 0.458238 |
| UV8-UTC con E04 sustituido por S01 | 0.435588 | 0.480821 | 0.458204 |
| UV8-UTC + 25 % S02 completo | 0.434587 | 0.481727 | 0.458157 |
| UV8-UTC + 25 % S01 completo | 0.433487 | 0.482498 | 0.457992 |

Las cinco variantes empeoran F2. SK02 conserva la prioridad de envío manual.
[Ranking y contrastes](08b/08_multiscale_thermodynamics.md#sustituciones-fijas-dentro-del-ensemble)
· [Mezclas fijas](08b/06_adaptive_weights.md#comparación-exterior-contra-b)

## Protocolo vigente

- F1–F3 son periodos de desarrollo reutilizados.
- Skill con denominadores fijos del starter y horas UTC múltiplos de tres.
- Cobertura de 207, 239 y 120 horas, con 2.450 celdas por hora.
- Contrastes pareados en fechas, celdas y canales.
- IC95 % pareados por bloques de tres días.
- Selección interna cronológica y reajuste desde la semilla inicial en el prefijo completo.
- Climatologías, escalas y parámetros de cada fold calculados dentro del prefijo.
- Transferencia de pesos F1 → F2 y F1/F2 → F3.
- Oracle ajustado y puntuado en el mismo fold para estimar el margen de su familia.
- Holdout final de junio y test excluidos de esta sesión.
- Datos, predicciones y derivados restringidos permanecen en local.

[Validación](../VALIDATION.md) · [Datos](../DATA_CONTRACT.md) · [Registro](../../experiments/registry.csv)

## Evidencia acumulada

### Complementariedad

- El promedio heterogéneo mejoró E16.
- W01 mejora el viento de E04 en los tres folds.
- El 50 % de W02 complementa a E16 con IC95 % positivos en F1–F3.
- La superioridad directa de W02 sobre W01 sigue abierta.
- W03 perdió frente a su control pareado.
- Los pesos con ocho miembros mejoran B en F2/F3.
- Las bandas UTC aportan menos de 0.001 sobre los pesos constantes en esos cortes.
- Ridge30 aporta poco a B/C en F1 y reduce Skill en B en F2/F3.
- El Ridge con regularización seleccionada cronológicamente supera a su control fijo.

### Adaptación, RH/T y GFS multiescala

- Days30 y half15 mejoran el baseline, especialmente en F3.
- S02 supera E04 en F1/F3. F2 queda inconcluyente.
- El beneficio decreciente de S02 con el horizonte observado en F3 no se reproduce en F1/F2.
- Las sustituciones adaptativas RH/T dan resultados mixtos entre periodos.
- A02 de tres días supera el baseline calibrado en F2/F3.
- A02 conserva la ventaja incremental sobre half15 y la señal se concentra en RH.
- TH01 y TH02 pierden contra el ensemble con sustitución completa RH/T y U/V fijos.
- M02 pierde −0.009096 frente a E04 en F2.
- S06 pierde −0.033815 frente a su control de igual subconjunto en F1.

### Líneas aplazadas

- M01/M03, más S06, especialistas exclusivos RH/T y viento half15.
- ConvLSTM, boosting, PySR, análogos y ventanas concatenadas largas.
- Su reapertura depende de una hipótesis cuantitativa específica.
- La evidencia negativa corresponde a las variantes y controles efectivamente evaluados.

### Diagnóstico de la sesión 09

- El oracle ampliado por UTC gana +0.009782/+0.014753 sobre UV8-UTC en F2/F3.
- La transferencia de esa familia da −0.000081/+0.003454, con IC positivo solo en F3.
- TH02 al 25 % aporta en ambos controles, pero queda bajo el requisito de +0.001 en F1.
- U/V conservan 90–93 % del MSE individual en su componente común. El sesgo T cambia sistemáticamente del régimen frío al cálido.
- El residual E04 con baseline A02 half15 pierde −0.007357 frente a S02 en F2 con IC95 % negativo. Se aplazan F1/F3.
- Se prioriza revisar una calibración térmica acotada con ajuste cronológico.

[Oracle, error común y decisión](08b/09_predictive_ceiling.md)

## Hipótesis abiertas

- Margen convexo por variable y banda UTC con los predictores actuales.
- Transferencia de ese margen a folds posteriores.
- Persistencia del error compartido por UTC, relieve, viento, anomalías y escalas espaciales.
- Complementariedad de TH01/TH02 en pequeñas dosis con U/V fijo.
- Beneficio del baseline A02 half15 para el residual E04 con el encoder actual.

[Hipótesis y criterios](../research/HYPOTHESES.md)

## Bloqueadores

- Autorización y disponibilidad causal del GFS histórico multidiario en producción.
- Cotejo autenticado de los NPZ, denominadores vigentes y cupo de Kaggle.
- Alcance permitido para publicar climatologías y demás derivados.
- Score de SK02 pendiente de comunicación del equipo.
- Evidencia multisemilla limitada y revisión técnica de la fase.

[Reglas y procedencia](08_final_evaluation.md#reglas-y-procedencia)

## Informes por sesión

| Sesión | Evidencia |
| --- | --- |
| [01](08b/01_initial_diagnostics.md) | Diagnóstico inicial y respaldo E16 |
| [02](08b/02_heterogeneous_ensembles.md) | Ensembles heterogéneos y controles de campo |
| [03](08b/03_vector_specialization.md) | Reajuste cronológico, viento, recurrencia y producción B/C |
| [04](08b/04_temporal_models.md) | Confirmación vectorial y modelos temporales |
| [05](08b/05_ensemble_optimization.md) | Selección competitiva, ensembles y análogos |
| [06](08b/06_adaptive_weights.md) | Pesos adaptativos, pilotos y producción UV8/D03 |
| [07](08b/07_seasonal_adaptation.md) | Adaptación estacional y controles causales |
| [08](08b/08_multiscale_thermodynamics.md) | Horizonte, RH/T, GFS multiescala y SK02 |
| [09](08b/09_predictive_ceiling.md) | Potencial convexo, error compartido y complementariedad · aprobada técnicamente |
| [10](08b/10_common_error_multiscale.md) | Calibración T, error común, 00 UTC y descomposición espacial · aprobada técnicamente |
| [11](08b/11_hourly_regimes.md) | Auditoría horaria, variantes Z y corrector regional RH · aprobada técnicamente |
| [12](08b/12_regional_film_pixel_linear.md) | Auditoría de referencia, transferencia de posprocesos y piloto RFPL-Net |
| [13](08b/13_regional_cross_attention.md) | SK02 + Z06 en desarrollo y runner CPU de ancho 32 con atención cruzada |

[Informe acumulativo original, copia íntegra](08b_competitive_optimization_archive.md)

## Próximas acciones

1. Revisar autorización y reglas de Z06. Cotejar R10/R11 completados en CPU F2 antes de ampliar la matriz. [Sesión 13](08b/13_regional_cross_attention.md)
2. Tramitar la consulta preparada sobre metadatos, reglas y disponibilidad del GFS multidiario.
3. Conservar los envíos congelados y conciliar el historial de SK02 antes de registrar un score.

[Estado](../STATUS.md) · [Decisiones](../DECISIONS.md) · [Hoja de ruta](../ROADMAP.md)

## Revisión científica independiente

La revisión estratégica conserva 08B abierta. La evidencia de 00 UTC ya se incorporó al comparador SK02 + Z06 de desarrollo. El contraste propuesto para revisión busca predictibilidad del error U/V fuera de esa hora, y usa interpolación, corrector regional y placebo direccional como controles. La auditoría recalculó las matrices del núcleo desde las predicciones exteriores archivadas. [Revisión y plan](../research/strategic_review/README.md)
