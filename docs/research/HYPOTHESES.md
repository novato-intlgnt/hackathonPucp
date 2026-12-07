# Hipótesis pendientes

| ID | Hipótesis | Control | Evidencia requerida |
|---|---|---|---|
| H1 | Anomalías GFS mejoran baseline | Climatología | RMSE/score temporal |
| H2 | Topografía/física mejora residual | Misma CNN sin feature/corrección | Ablación por grupos |
| H3 | Contexto recurrente mejora predicción | CNN concatenada | Folds y costo comparable |
| H4 | Gradiente adaptativo supera fijo | Fijo y Ridge/paramétrico | RMSE T y score global |
| H5 | PySR aporta mejora | Gradiente paramétrico y red pequeña | Generalización y costo de búsqueda |
| H6 | Coherencia RH-T mejora predicción | Cabezal directo | RMSE, consistencia, convenciones WRF |
| H7 | Destilación reduce costo sin pérdida relevante | Teacher y estudiante sin expresión | Tolerancia predefinida, latencia total, score |

Consultar VALIDATION.md para IDs E00–E16. H1 cuenta con evidencia predictiva preliminar de A03. Las demás hipótesis mantienen sus controles pendientes.

## Controles de fase 06

H1 se extiende a una CNN con pesos por variable ajustados en train. H2 se contrasta con E07 sobre E04. H3 exige comparar E10 con CNN que recibe los mismos lags y la misma máscara. Las variantes espaciales prueban si un campo receptivo mayor o una representación multiescala mejoran U/V con capacidad comparable. E05 cambia exclusivamente la pérdida, y el criterio de checkpoint se evalúa sobre la misma trayectoria. Las hipótesis térmicas y de saturación se revisan mediante residuos fuera del ajuste. El negativo E08 conserva su validez para la formulación probada. [Protocolo y resultados](../phases/06_neural_models.md)

La calibración neuronal de H1 mejoró F1, perdió Skill en F2 y quedó casi empatada en F3 con más error de U y V. E07 mostró mejora de U fuerte en F1 y pérdida de Skill en F2, evidencia mixta para H2. H3 queda abierta: ConvLSTM perdió Skill frente a la CNN temporal en QUICK y redujo el error de velocidad fuerte en esa exploración. Para H4–H7, la señal térmica varió entre folds y la saturación persistió después del clipping. El control paramétrico de humedad queda por evaluar y sigue sin demostrarse una ventaja de regresión simbólica o destilación. [Diagnósticos de fase 06](../phases/06_neural_models.md#viento-humedad-y-soporte-neurosimbólico)

## Evidencia de 06B

E16 muestra complementariedad entre E04 y E04 calibrado. La mezcla fija mejora los tres folds y supera la mezcla con pesos ajustados en periodos previos. Para H6, la RH predicha detecta una parte importante de la saturación WRF, con precisión limitada. Los desplazamientos constantes y por intervalos empeoran el sesgo saturado frente a clipping. Prioridad para revisión: probar calibración probabilística con características de inferencia y contrastar un cabezal de vapor solo tras verificar las convenciones de saturación. H4, H5 y H7 quedan sin respaldo nuevo para ampliar E08, buscar expresiones o destilar. [Resultados y limitaciones](../phases/06b_neural_extension.md#preparación-para-fase-07--humedad)

## Evidencia A02 y A03

| Hipótesis | Lectura preliminar | Prueba pendiente |
|---|---|---|
| H1 · Anomalías GFS | Persistencia y residuos estructurados justificaron los controles. A03 verificó mayor Skill Score con peso 1 en F1–F3 frente a climatología e interpolación directa. | Evaluar la CNN aprendiendo residuos respecto al baseline de anomalías. [A03](../phases/03_data_pipeline.md#ejecución-y-resultados) |
| H2 · Física y topografía en residuo | Residuo T cambia con elevación; asociaciones lineales viento–pendiente agregadas débiles. | E07/E08 por grupos de variables y elevación |
| H3 · Contexto | Persistencia de 1 h existe; el relleno importa cuando faltan lags. La superioridad de recurrencia sigue abierta. | E06 antes de E10 |
| H4 · Gradiente adaptativo | Se debilita la hipótesis de pendiente única universal: medianas térmicas y residuales varían por hora y elevación. En cota baja cambia al controlar geografía. | E08/E12 con controles fijos y estabilidad temporal |
| H5 · Regresión simbólica | No se ha medido una ventaja. Solo considerar cuando quede señal sistemática frente a un control paramétrico. | E13/E14 condicionados a resultados previos |
| H6 · RH–T | Covariación y saturación frecuentes motivan diagnóstico; la asociación con vapor derivado es en parte algebraica. | Verificar convención WRF y luego E11 |
| H7 · Destilación | Sin evidencia A02 pertinente. | E15 condicionado a un teacher validado |
| Bloque WRF de marzo | Confirmada repetición exacta de 24 horas. Contradicha la igualdad de GFS emparejado. No se conoce qué fecha WRF es correcta. | Cotejo de origen y comparación D0–D3 |
| Extremos RH | Se contradice la presencia de RH fuera del rango en targets de desarrollo. La interpretación de los ceros puntuales sigue abierta. | Convenciones WRF y E02 sobre predicciones |

[Resultados A02](../phases/02_eda_cleaning.md#ejecución-a02). Las asociaciones descriptivas no miden eficiencia ni mejora predictiva.

## Evidencia exploratoria de fase 04

H1 conserva el apoyo de los controles de A03. E01 obtuvo mayor Skill para la CNN en los tres folds de desarrollo y dejó abierta la evaluación futura de aprender residuos respecto al candidato estadístico. El experimento de ventana E06 no mejoró el control en F1 QUICK. H3 sobre contexto recurrente sigue pendiente. Las comparaciones de pérdida y máscaras se limitan a dos épocas y semilla 0. [Resultados de fase 04](../phases/04_starter_baseline.md#resultados)

## Evidencia de fase 05

H1 se refuerza en el baseline. Los coeficientes de anomalía por variable mejoran el Skill en F1–F3 y el RMSE de T y V, con deterioro en U. E04 evalúa por separado el beneficio de cambiar el baseline de la CNN. H2 y H4 se debilitan para la corrección térmica ensayada sobre anomalías. El coeficiente fijo empeora los tres folds y el calibrado cambia el Skill en menos de 0,00001. La utilidad de otros descriptores topográficos y su interacción con el viento sigue abierta. [Fase 05](../phases/05_physics_residual.md#resultados-estadísticos-e03-y-e08)

### Comparación neuronal E04

E04 frente a E00 común obtuvo ΔSkill +0.007944, +0.016239, +0.019373 en F1–F3. La mejora es consistente en los folds de desarrollo. El equipo puede revisar E04 como candidato. [Resultados](../phases/05_physics_residual.md).

## Evidencia de fase 07

En H4, las asociaciones térmicas marginales de E16 son débiles y el control lineal acotado pierde Skill en F2. Falta una ventaja transferible que habilite H5. En H6, intervalos y logística mejoran Brier respecto a prevalencia y los ajustes RH ensayados empeoran el sesgo saturado. E11 queda pendiente de conocer la convención de agua/hielo y el posprocesado de los NPZ. H7 sigue sin objetivo de compresión. El ensemble E16 mejora el RMSE de las cuatro variables en los tres folds frente a E04 y se conserva para desarrollo. [Resultados y límites](../phases/07_symbolic_support.md#lectura-de-resultados-y-decisión)

## Evaluación independiente de E16

La mejora de desarrollo de E16 corresponde al aprendizaje residual estadístico-neuronal y a la combinación fija. No se ha demostrado contribución predictiva neurosimbólica. La detección de saturación queda como diagnóstico probabilístico. E11 requiere identificar el diagnóstico meteorológico de origen. Ridge térmica y correcciones de RH no se incorporan. PySR y destilación quedaron sin ejecutar. La hipótesis de transferencia exige conservar la ventaja de E16 frente a E00 común y E04 peso 1 en el único holdout, bajo el criterio fijado antes de abrir etiquetas. [Decisión y controles](../DECISIONS.md#d024--aprobación-técnica-de-fase-07-y-apertura-exclusiva-de-fase-08) · [Protocolo](../phases/08_final_evaluation.md)

E16 cumple el criterio predictivo congelado. [Medición independiente](../phases/08_final_evaluation.md#resultados-de-fase-08)

## Hip?tesis de fase 08B

| ID | Hip?tesis y control | Evidencia inicial |
|---|---|---|
| H08B-A | M?s pasos de E04 mejoran Skill a scheduler y arquitectura comparables. Separar extensi?n, horizonte de OneCycleLR, capacidad y regularizaci?n. | E04 alcanza su m?ximo local antes de 25 en los tres folds. Atribuci?n y extensi?n pendientes. |
| H08B-B | Un encoder global predice coeficientes EOF aprovechables por s? solos o junto a un decoder local. Comparar Ridge, MLP, CNN y ablaci?n global/local. | Compresi?n ideal alta a 64?128 modos UV. Ridge EOF reduce error de viento intenso en F3 y pierde en Skill frente a E16. |
| H08B-C | ConvLSTM aprovecha contexto causal mejor que una CNN con iguales ventanas, m?scaras y horizonte. | Pendiente en presupuesto de convergencia comparable. |
| H08B-D | Un cabezal U/V con relieve direccional y p?rdidas vectoriales reduce RMSE de U/V y direcci?n. | Pendiente de ablaciones con DEM y GFS oficiales. |
| H08B-E | Miembros heterog?neos aportan errores complementarios. Control E16, pesos fijos o ajuste en cortes previos. | Tr?o U-Net y media de cuatro mejoran F1?F3. Falta evaluar semillas y bloques de selecci?n separados. |

[Resultados, controles y criterios](../phases/08b_competitive_optimization.md)

### Seguimiento de la segunda sesión

- H08B-A. En F1, ambos brazos de E04 a 50 épocas pierden Skill exterior entre las épocas 25 y 50. OneCycle 50 mejora con selección interna frente a la cola fija, con peor RMSE de viento intenso. El cambio de horizonte y continuar pasos tienen evidencia separada en un único corte y semilla. [Trayectorias](../phases/08b/02_heterogeneous_ensembles.md#reproducción-e04-de-25-épocas)
- H08B-B. El MLP EOF64 con pérdida de campo gana a su control de coeficientes en F1–F3 e I1. La ganancia convive con una brecha frente a E16 y con deterioro exterior al extender F3. DeepESD mejora viento intenso de F3 frente al decoder local, con evidencia desigual en los demás cortes. [Cribado](../phases/08b/02_heterogeneous_ensembles.md#cribado-neuronal-y-controles-pareados)
- H08B-D. La CNN U/V no mejora a E16 en la mezcla fija. El Ridge EOF64 sigue como control de viento intenso. El piloto global-local F3 distingue el desajuste fuera de ajuste y no muestra ventaja concluyente sobre ambos controles. [Piloto](../phases/08b/02_heterogeneous_ensembles.md#piloto-global-local-en-f3)
- H08B-E. La mezcla fija de cuatro predictores aplicada solo a U/V mejora +0.00536 en promedio, con IC positivos en tres cortes. Ridge EOF64 es complementario en viento intenso de F3. Kernel Ridge es sensible al corte. [Mezclas y correlaciones](../phases/08b/02_heterogeneous_ensembles.md#complementariedad-fija-de-controles)

## 08B — Tercera sesión

- **Reajuste cronológico.** El MLP EOF64 de campo y Ridge EOF64 pueden beneficiarse al reincorporar el tramo interno tras congelar época y regularización. Comparar mismo fold, horas y controles reajustados. La referencia histórica usa otra política de checkpoint.
- **Cabezal de viento.** W01–W03 deben reducir RMSE U/V respecto a W00 con capacidad pareja y aumentar Skill al combinar con RH/T de E16. Preservar el diagnóstico de rapidez, dirección y viento fuerte.
- **Memoria temporal.** TC06/12 pueden aportar sobre TC03, y CL03/06 puede añadir señal sobre la CNN con las mismas entradas y máscaras. Exigir presupuesto completo e intervalos pareados antes de decidir si ampliar la recurrencia.
- **Pérdida y relieve.** Probar rapidez, ángulo ponderado y RMSE como comparaciones controladas contra W02. Evaluar las covariables derivadas del DEM después de identificar el modelo de referencia. La proyección de pendiente es una característica geométrica.

## 08B — Cuarta sesión

- **Ridge dentro de B/C.** La regularización 0.30 × n podría mejorar la mezcla con peso fijo de 0.25. Comparar los cambios pareados frente a B/C y los errores correlacionados con E16 reajustado. Si mejora Ridge individual y los IC de las mezclas cruzan cero, la ventaja de la sustitución sigue sin confirmar.
- **Transferencia vectorial.** W01 aísla la especialización al comparar contra E04. W02 y W03 contrastan, por separado, pérdida de campo físico y escala residual común frente a W01. Una mezcla favorable con E16 puede aportar poco a C. Medir ambos controles con pesos 0.50 y 1.00 y verificar RMSE U/V y viento intenso.
- **Multihorizonte condicional.** Si TC o ConvLSTM aportan señal, contrastar salida única con una variante inspirada en la salida temporal de Carhuancho et al. Ambas reciben GFS hasta t. La salida primaria es WRF en t. WRF en t+1/t+2 interviene solo como etiqueta auxiliar de ajuste, con máscara por ausencia y por cruce del límite del tramo de ajuste. Inferencia consume exclusivamente la salida t.

## 08B — Quinta sesión

- **Ensemble de viento con B.** D01–D03 mejoran B en F1 por +0.00150 a +0.00169. Confirmar en F2/F3 con IC pareados. W01 gana contra E04 en los tres folds. W02 mejora la mezcla con E16 en los tres y carece de ventaja concluyente frente a W01.
- **Pesos por variable.** Optimizar MSE sobre el simplex con penalización hacia B y aportes equilibrados por fold. Contrastar F1 → F2 y F1/F2 → F3. La transferencia en ambos cortes precede a cualquier prueba por régimen. Posibles entradas de régimen son UTC, rapidez GFS, bandas del DEM y anomalías GFS derivadas del ajuste.
- **Relieve direccional.** Aislar primero elevación relativa en dos escalas, después pendientes físicas y proyecciones respecto a GFS. Neutralizar la dirección cerca de calma. Confirmar fuera del primer fold si el efecto es favorable.
- **Boosting residual.** Probar rondas acotadas para RH y U/V con GFS interpolado, anomalías, climatología, lags causales, gradientes, topografía y agregados regionales. Ajustar en instantes completos con muestreo de celdas reproducible y evaluación de malla completa. Medir complementariedad con B.
- **Análogos GFS.** Los ocho vecinos con distancia inversa superan puntualmente a climatología más anomalías solo en F3 (+0.000809, IC95 % que incluye cero). PCA, filtro por hora y mezcla con B en F1 carecen de ventaja confirmada. Mantener como control estadístico.

[Protocolos y evidencia](../phases/08b/05_ensemble_optimization.md#quinta-sesión--selección-competitiva-y-ensembles)

## 08B — Sexta sesión

- **Transferencia convexa.** La optimización de seis miembros mejora B en F2/F3 en estimación puntual. Su IC95 % de tres días cruza cero en F3. Añadir W01/W02 en U/V mejora a B, a los seis miembros y a D03 con IC95 % positivos en ambos destinos. Las bandas UTC mejoran marginalmente esa referencia en ambos destinos. Viento y elevación no sostienen una ventaja con IC95 % positivo en F3.
- **Climatología reciente.** La ventana de 30 días mejora el control de anomalías en F2/F3. La vida media de 15 días muestra IC95 % positivo en los tres folds. Falta medir cuánto se conserva sobre el ensemble B tras reajustar un predictor residual.
- **Diversidad tabular y relieve.** La mezcla boosting al 25 % mejora en F1, pierde en F2 y tiene IC amplio en F3. Las sustituciones totales por variable quedan por debajo de B. Las correcciones lineales sobre W01 con elevación relativa y proyecciones pierden en F3. Mantener estos resultados como evidencia negativa para los diseños ensayados. [Evidencia](../phases/08b/06_adaptive_weights.md#sexta-sesión)


## 08B — Hipótesis estacionales

| ID | Hipótesis | Evidencia |
| --- | --- | --- |
| H-S01 | La climatología reciente representa mejor los periodos posteriores. | Apoyo en Skill de baseline F1–F3. half15 tiene IC positivo en los tres. |
| H-S02 | La adaptación reduce sesgo estacional. | Apoyo parcial en RH/T de F2/F3. También cambia la varianza residual. |
| H-S03 | La referencia adaptativa facilita el aprendizaje neuronal residual. | S02 gana +0.00324 en F1 y +0.01582 en F3 con IC positivos. F2 cambia −0.00070 con IC que cruza cero. S01 gana +0.01236 en F3, empata en F1 y pierde −0.00823 en F2. Los IC de F2/F3 excluyen cero. |
| H-S04 | Ponderar la pérdida por actualidad mejora generalización. | En F3, half15 sobre baseline half15 pierde −0.01173 con IC negativo. Sobre baseline original pierde −0.00106 con IC que cruza cero. |
| H-S05 | Los errores adaptativos complementan UV8-UTC. | Sustitución Kernel con mejora marginal en F2/F3. S02 al 25 % aporta +0.00446 en F3 y pierde −0.00157 en F2, ambos IC excluyen cero. S01 al 25 % también gana en F3 y pierde en F2. |
| H-S06 | La climatología causal durante ajuste transfiere mejor que la estática. | Piloto escalar mixto. Comparación neuronal pendiente. |

[Resultados](../phases/08b/07_seasonal_adaptation.md#séptima-sesión--adaptación-estacional)

### 08B · Especialización RH/T y anomalías temporales GFS

- TH01 separa RH/T del aprendizaje de viento. Contraste con E04 sobre las mismas horas D0 y U/V fijos. TH02 cambia únicamente el baseline a half15. Interesa la mejora pareada de RH/T y su complementariedad al fijar el viento de UV8-UTC en folds con transferencia válida.
- A01/A02 contrastan si las anomalías lenta y rápida de GFS requieren ganancias distintas. La media es causal por hora UTC. A00 y el control de coeficientes unitarios verifican cobertura y equivalencia. Solo se abre una CNN multiescala si la evidencia de desarrollo muestra una ventaja útil y transferible.
- La reducción de la ventaja de S02 con el horizonte se observa en F3. Se contrasta en F1/F2 antes de proponer un peso dependiente de antigüedad.

En la octava sesión, la ganancia de TH02 sobre TH01 aparece en F3 con U/V fijos. Los reemplazos termodinámicos completos reducen el Skill del ensemble en F1/F3. A02 con tres días sostiene el incremento sobre calibración estática en F2/F3, incluso sobre half15. M02 como canales del encoder pierde en F2. S06 pierde en el pareado neuronal de F1 y requiere confirmación en F3 para valorar el cambio de referencia allí. [Resultados](../phases/08b/08_multiscale_thermodynamics.md#octava-sesión--horizonte-especialización-rht-y-anomalías-gfs)

### 08B · Margen de combinación y error compartido

| Hipótesis | Evidencia y siguiente contraste |
| --- | --- |
| La combinación convexa dispone de margen transferible | El oracle ampliado mejora en los tres folds. UTC transferible mejora F3 con IC95 % positivo y resulta inconcluyente en F2. Se limita la conclusión a los miembros, cortes y ajuste evaluados. |
| La anomalía T de GFS explica un error calibrable | El sesgo de T del ensemble sube del tercil frío al cálido en F1–F3. Contrastarlo con una pendiente estimada en folds previos, control de intercepto, estratificación UTC y RH/U/V fijos. Exigir reducción de RMSE T y Skill total sin degradación en F2/F3. Asociación descriptiva. |
| TH01/TH02 complementan al ensemble en dosis pequeñas | TH02 al 25 % gana +0.000868/+0.001591 en F1/F3 con IC positivos. F1 queda bajo +0.001. Se aplaza F2 y se conserva abierta la hipótesis de complementariedad. |
| El baseline A02 permite aprender un residual más transferible | El piloto E04 F2 con baseline A02 half15 pierde −0.007357 frente a S02 con IC95 % negativo. T mejora y U/V empeoran. Se aplaza F1/F3. El efecto estadístico de A02 y la hipótesis general siguen abiertos. |

[Sesión 09, matrices y limitaciones](../phases/08b/09_predictive_ceiling.md)

### 08B · Décima sesión

- La corrección lineal T con anomalías GFS pierde contra intercepto en F2 y queda inconcluyente en F3. Controlar UTC no cambia la decisión.
- Los predictores GFS/DEM reducen MSE común de U en F2, pero empeoran en F3. La señal regional de RH merece revisión separada. El error local conserva R² cercano a cero.
- La coherencia regional de RH/T persiste al retirar la duplicación de E04. La corrección reconstruida a 12/24 km pierde estabilidad entre folds. No se habilita la pérdida multiescala.
- El mínimo a 00 UTC aparece en GFS, baseline de anomalías y referencia, incluso con cobertura completa en F3. Continúa abierta la atribución a ciclo meteorológico o construcción del dataset. [Evidencia](../phases/08b/10_common_error_multiscale.md)

### 08B · Undécima sesión

- La sustitución fija de U/V a 00 UTC por climatología WRF más anomalía GFS mejora el Skill en ambos cortes posteriores con IC pareados positivos. La identificación previa del régimen en F1–F3 deja pendiente confirmación independiente y atribución del régimen de 00 UTC. El ajuste convexo añade una ganancia puntual marginal.
- El corrector RH regional de 24 km con termodinámica y exclusión de 00 UTC mejora en estimación puntual, pero el IC de F3 cruza cero en el objetivo regional, RH del ensemble y Skill. La evidencia es insuficiente para promoverlo.
- La interacción direccional entre viento y relieve queda como hipótesis de representación. Se propone verificarla con un control de capacidad equivalente y ablación con el mismo DEM, sin iniciar otra matriz. [Protocolo y evidencia](../phases/08b/11_hourly_regimes.md)


### 08B · Sesión 12

- La relación GFS–WRF a 00 UTC admite coeficientes locales estimados en el prefijo. Z05/Z06 mejoran los tres cortes de desarrollo. La causa de la singularidad horaria sigue abierta.
- Un filtro de caja fijo puede reducir ruido pero también atenuar viento fuerte. Este control deteriora el Skill y el viento intenso en F1–F3. Los coeficientes externos por escala pierden en los tres cortes y el ajuste cronológico pierde en F2/F3. Los análogos causales de detalle ayudan en F1/F3 y deterioran F2.
- La interacción FiLM con contexto regional y una rama lineal local se contrasta con inputs causales pareados. Las métricas por canal, la contribución de la rama y la mezcla fija con el ensemble sirven para evaluar generalización y complementariedad. [Sesión 12](../phases/08b/12_regional_film_pixel_linear.md)

### 08B · Hipótesis de sesión 13

La cabeza por píxel mejora R11 frente a R10 con 25–30 épocas. La proyección regional aporta señal frente a R11. La atención cruzada añade utilidad frente a R12 y frente al control con parámetros comparables. Buscar Skill positivo pareado y revisar RMSE de viento intenso antes de confirmar en F1 y varias semillas. [Hipótesis, criterios y mediciones](../phases/08b/13_regional_cross_attention.md)


## 08C ? Aprendizaje regional-local

- **H-08C-01.** C02 o C03 supera C00/C01 en F2/F3 con cobertura pareada y evidencia confirmatoria en F1. El contraste inicial estima el beneficio de la configuraci?n integrada.
- **H-08C-02.** El operador local aprendido mejora sobre interpolaci?n fija. Comparar A sin rama lineal con B inicializada a interpolaci?n y, por separado, B con coeficientes cero. Medir estabilidad f?sica entre folds. La eliminaci?n posterior mide dependencia.
- **H-08C-03.** FiLM o atenci?n cruzada aporta sobre la misma base regional. Si C03 muestra ventaja, contrastarla con el MLP por token de capacidad cercana. Embedding y decoders especializados requieren controles propios.
- **H-08C-04.** T01, supervisi?n auxiliar o L03 mejoran transferencia. Estimar cada cambio por separado con la misma arquitectura y climatolog?a. T02 requiere cotejo de disponibilidad y reglas.
- **H-08C-05.** Si el error de RAL complementa al de UV8-UTC, una mezcla fija de 25 % mejora en desarrollo. Medir individual primero y contrastar con ambos componentes. F1 usa B si no existe UV8-UTC transferible.

Todas quedan abiertas. [Sesi?n 01](../phases/08c/01_architecture_redesign.md)

### Contrastes de la sesión 04

- **RQ-01/04.** El ensayo de exposición de 6/12 km, evaluado en la banda primaria de 24 km, falla frente a D2/D4 en consistencia y transferencia. Se detiene esta especificación.
- **RQ-06/07.** Rango supervisado 64 mejora puntualmente frente a EOF. Ninguna mezcla fija mejora SK02 + Z06. Se conserva como evidencia metodológica.
- **RQ-02.** El contraste privilegiado favorece WRF agregado en U/V y en la banda regional bajo el soporte evaluado. La extensión a estructura local depende del canal y fold.
- **RQ-10.** El placebo limita la interpretación. El efecto de lags no transfiere de forma consistente. EF01/EF02 siguen con protocolo independiente. [Sesión 04](../phases/08c/04_operators_and_consolidation.md)

### Contrastes de la sesión 05

- **RG00.** Estimar U/V de (P(Y)) con GFS contemporáneo reduce MSE regional frente a GFS llevado al mismo soporte en ambos bloques. Las diferencias de escala fina del diagnóstico privilegiado motivan el contraste.
- **RG01.** Una no linealidad compacta puede mejorar frente a RG00 en el mismo soporte y con las mismas entradas. Pendiente de una señal o diagnóstico específico.
- **RG02.** Supervisar el estado regional puede mejorar Skill fino a decoder constante. Usar un único peso auxiliar inicial y el mismo presupuesto en el control.
- **RG03.** El residual local condicionado al estado regional estimado mejora Skill pareado o aporta complementariedad a costo competitivo. Condicionado a utilidad regional. [Diseño y estado](../phases/08c/05_regional_local_reconstruction.md)

### Evidencia de sesión 06

- **H-08C-05.** La mezcla fija M03 sobre M00 cumple criterio competitivo en F2/F3 con ambas semillas. F1 confirma complementariedad respecto a B + Z06. MS2 queda inconcluyente frente a MS0 y añade dos redes.
- **RG00.** Transferencia parcial. La climatología horaria mejora V regional y a 24 km en F2/F3. Los Ridge mejoran viento intenso en ambos cortes y fallan la puerta multicanal regional. A 00 UTC domina GFS proyectado. RG01–RG03 siguen condicionados a utilidad incremental frente a los controles.
- **EF01/EF02.** No inferioridad y viento intenso fallidos. EF02 reduce MAC y parámetros con ahorro de latencia limitado a F2. Falta la celda factorial de tres lags y 48 canales.
- **Selección.** La eliminación de Kernel elegida en F2 queda inconcluyente en F3. Las ablaciones retrospectivas muestran aporte de Ridge EOF y especialización de W01/W02. [Evidencia](../phases/08c/06_regional_predictability_and_selection.md)

### 08C · Optimización predictiva de bajo costo

- L03 puede mejorar la sustitución de C03 en M02/M03 sin cambiar costo de inferencia. Contrastar pérdida sola en F2/F3 y separar recencia de horas oficiales solo con señal favorable.
- EMA con 0.999 puede mejorar una sola red. Comparar estados a igualdad de pasos y seleccionar por Skill interno.
- Una compuerta por rapidez GFS puede combinar la estabilidad de climatología V y la señal intensa del Ridge. Exigir transferencia a Skill fino para ampliar RG02.
- Un MLP de capacidad comparable puede explicar parte de la ganancia atribuida a C03. Medir el control con la misma política y el mismo contexto. [Protocolo](../phases/08c/08_low_cost_predictive_optimization.md)

### 08C · Cabeza local y espectro

H01 contrasta regularización sobre incrementos respecto a la interpolación con C03 original. El déficit de potencia de U/V coexiste con mayor coespectro normalizado de M03 frente a C02/C03 en escalas de 4–8 celdas. La recuperación de detalle alineado sigue abierta. [Evidencia](../phases/08c/09_final_competitive_sprint.md)


### 08C · Cierre de investigación para la competencia

Las traslaciones enteras rígidas de hasta dos celdas dejan margen de RMSE pequeño en M03 y la regla cronológica por sector GFS queda en cero. El oracle usa WRF contemporáneo con finalidad retrospectiva. La topografía no local condicionada al flujo y el multihorizonte aislado quedan pendientes. REF01 no identifica el efecto aislado de capacidad ni de las salidas auxiliares. [Evidencia y líneas cerradas](../phases/08c/10_delivery_consolidation.md)

### 08C · Hipótesis independientes para después de la entrega

- **RQ-MOE.** Probar dos expertos pequeños entrenados conjuntamente con un tronco compartido y una compuerta basada en GFS causal. Igualar parámetros totales y comparar cómputo con una sola red, y contrastar contra mezcla uniforme. Registrar carga y entropía de los expertos, brecha interna/exterior y estabilidad entre folds. Controlar el colapso con una penalización de balance preespecificada. Las ganancias de mezclas fijas motivan el contraste, pero subir el peso RAL ya mostró transferencia limitada. [Shazeer et al.](https://arxiv.org/abs/1701.06538)
- **RQ-OPERATOR.** Probar primero un residual global de bajo rango frente al Ridge/EOF propio y a C03 con capacidad comparable. DeepONet separa la codificación del GFS de la base sobre coordenadas WRF. FNO ofrece mezcla espectral global y requeriría tratar los bordes y conservar una ruta local para escalas finas. En grillas fijas 17×13 → 70×35 y 2.935 horas autocorrelacionadas en total, medir transferencia temporal, error regional y coespectro antes de ampliar rango o modos. Las celdas de un campo comparten una misma realización. [Lu et al.](https://arxiv.org/abs/1910.03193) · [Li et al.](https://arxiv.org/abs/2010.08895) · [Kovachki et al.](https://jmlr.org/papers/v24/21-1524.html)
- **RQ-WARP.** El oracle rígido recupera 0.13 % y 0.31 % del MSE vectorial de M03 en el interior F2/F3. La fase espectral todavía admite deformaciones locales y otras causas. Antes de considerar una arquitectura deformable, exigir señal coherente en regiones predefinidas y transferencia de desplazamientos estimables con GFS. [Verificación espacial](https://journals.ametsoc.org/view/journals/wefo/24/6/2009waf2222298_1.xml) · [Diagnóstico propio](../phases/08c/10_delivery_consolidation.md#diagnósticos-y-plan-de-entrega)
- **RQ-DISTILL.** Usar un maestro propio reducido (primero C03) en bloques cronológicos con ajustes que terminen antes de cada bloque. Generar salidas físicas y conservar ventanas, cortes y hashes. Cada fold exterior queda ajeno al ajuste de maestro y estudiante. En las mismas horas y con la misma arquitectura, semilla y optimizador, comparar estudiante WRF, estudiante WRF + penalización MSE normalizada hacia el maestro, maestro propio y mezcla fija estudiante–maestro. Seleccionar el peso de destilación dentro del prefijo y medir Skill, error intenso, latencia y tamaño. [Hinton et al.](https://arxiv.org/abs/1503.02531)
- **RQ-TOPO.** Comparar WT00 con WT01, agregando primero una sola familia de exposición/abrigo direccional del GFS oficial y DEM oficial. Después considerar elevación relativa, pendiente paralela/transversal y valles/crestas. Definir celdas difíciles con errores fuera de ajuste previos al fold, revisar cobertura/calma y usar placebo rotado. El ensayo de 6/12 km perdió transferencia y empeoró U intenso. Los descriptores son geometría derivada condicionada al flujo GFS. [Winstral et al.](https://www.ars.usda.gov/research/publications/publication/?seqNo115=134431) · [Ensayo propio](../phases/08c/04_operators_and_consolidation.md#rq-0104--exposición-direccional)

Comparar con una semilla inicial y la puerta F3/F2 de 08C. Mantener junio final y test fuera de la selección. Las referencias motivan procedimientos propios. Toda implementación para Kaggle usaría los insumos oficiales y modelos propios.
