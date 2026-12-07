# 08B · Sesión 12 — U-Net regional FiLM y aprendizaje lineal por píxel

**Fase abierta · Desarrollo F1–F3 · Producto aplazado.** UV8-UTC conserva **0.47867** público confirmado. La anotación **0.47994** sigue sin vínculo remoto conciliado. UV8-UTC-SK02 conserva su independencia y su estado en el registro. Los experimentos usan la copia local cotejada por SHA-256 y predicciones propias. [Índice](../08b_competitive_optimization.md) · [Registro de envíos](../../../experiments/submissions.json)

## Revisión de la sesión 11

Aprobación técnica de la evidencia documentada. Las sesiones 09 y 10 observaron que el error común U/V equivale aproximadamente al 90–93 % del MSE individual medio y que la corrección regional-local cambia de signo entre F2 y F3. Z02 mejora el Skill sobre Z00 en **+0.000974 / +0.000794 / +0.001799** en F1/F2/F3. Z04 agrega +0.000013 y +0.000020 en F2/F3 sobre Z02. La ganancia marginal favorece la regla fija. El corrector regional RH queda por debajo del criterio de promoción porque el IC de F3 admite deterioro. El salto WRF de 23 a 00 UTC está medido y su causa permanece abierta. La evidencia nueva justifica reabrir un piloto arquitectónico acotado. [Sesión 11](11_hourly_regimes.md)

## Auditoría de referencia

Se inspeccionaron directamente las celdas de ambos notebooks locales. La revisión usó esos archivos para orientar el diseño propio. El repositorio del equipo incorpora únicamente implementaciones y resultados propios. Los autores declaran los siguientes scores públicos. La sesión carece de reproducción independiente de dichos scores.

| Versión declarada | Skill |
| --- | ---: |
| v8 | 0.50188 |
| v12 | 0.50501 |
| v12 + Ridge 00 UTC | 0.50745 |
| v12 + Ridge y suavizado U/V | 0.51006 |
| v12 + Ridge, suavizado y análogos de detalle | 0.51063 |

| Componente | Comportamiento identificado |
| --- | --- |
| Selección | El notebook final fija lineal. El notebook v12 también instancia lineal_fis en M y lo selecciona si gana al menos 0.003 en Skill. FULL usa una variante con ensamble de semillas. En el notebook final la última celda además copia la salida final a submission.csv. |
| Entrada de lineal | Lags GFS 24, 12, 5, 4, 3, 2, 1, 0, −1, −2, −3. Vista fina con anomalías interpoladas, GFS absoluto en t, rapidez/divergencia/vorticidad, nueve resúmenes móviles, climatología WRF, seno/coseno UTC, dos proyecciones orográficas de viento, 13 mapas estáticos y dos canales de insolación. Vista nativa con los lags, tres diagnósticos de viento y nueve resúmenes móviles. El screening puede añadir canales finos de gradiente térmico, RH corregida, amplitud diaria, insolación de terreno y exposición de viento. |
| Contexto y FiLM | Una CNN regional con reducción espacial y promedio global produce 64 rasgos. Un MLP con seno/coseno UTC produce el vector FiLM de 128. Otra CNN regional, con dilatación y mapa de 16 canales, se muestrea por coordenadas GFS→WRF. Cada bloque residual aplica escala y sesgo tras su segunda normalización. |
| U-Net y geografía | Embedding entrenable de ocho canales en 70×35. Anchos 64/128/256. Tres reducciones, bottleneck de 256 y tres etapas de subida con skips. Cabezas de dos convoluciones para RH/T y U/V sobre un decoder espacial compartido. Cada cabeza representa tres horizontes. |
| Lineal por píxel | Coeficientes en cero al inicio, separados por horizonte, variable, lag y celda. Suma la combinación de anomalías de la misma variable a la U-Net con lags 3, 1, 0, −1 y −3. 147.000 coeficientes. lineal_fis añade 33 lags nativos de −24 a 72 cada tres horas y una segunda rama cruzada de siete canales, con 51.450 coeficientes adicionales. Es un operador aprendido. |
| Pérdida | Media por canal de RMSE físico normalizado por denominadores oficiales, calculada en minibatch. Peso 2 en horas oficiales y rampa de recencia 1→3. Salidas t−1, t y t+1 con pesos 0.25/1/0.25 y máscaras de objetivos autorizados. Reconstrucción con climatología WRF horaria más anomalía. |
| Optimización | AdamW, weight decay 0.01, dropout 0.05, ruido 0.03, batch 32, OneCycle con máximo 0.002, 50 épocas, recorte de gradiente a 1, EMA 0.999 tras los batches. AMP cuando hay CUDA. |
| Snapshots y semillas | M registra instantáneas EMA cada dos épocas desde 16 hasta 50 y usa 48/50 para el centro fijado en 50 según la función de ventanas. El texto de v12 menciona 46/48/50. Tres semillas por variante en M, hasta catorce en FULL según presupuesto, una en QUICK. Catorce es el número declarado para la versión pública lineal. |
| Ramas inactivas | Ligado a configuración: la cabeza cruzada y ventana larga están apagadas para lineal. También quedan fuera los objetivos suavizados de viento, anomalía de 30 días, condición seca, mezcla auxiliar por escala, importancia por permutación y mezcla con envíos previos en valores por defecto. El Ridge MOS auxilia el screening y LightGBM está apagado. El ensamble neuronal usa una variante. |
| Correcciones | Mezcla temporal fija U/V de 0.25 con el promedio de vecinos, β por componentes de anomalía respecto de climatología WRF, Ridge dedicado a medianoche con GFS crudo e intercepto libre, caja 7×7 parcial en U/V fuera de medianoche y reemplazo parcial de detalle mediante análogos de igual UTC. El AnEn de referencia usa 6/3/0/−3 y una combinación bilineal de vecinos seleccionados por nodo GFS. |

**Parámetros verificados por instanciación aislada de definiciones inspeccionadas.** A ancho 64 y tres horizontes, el caso base con 83 canales finos y 56 nativos da **4.632.548** parámetros para lineal. lineal_fis con 86 finos y 188 nativos da **4.992.332**. Cada canal fino seleccionado suma 640 parámetros en el primer bloque, incluidas sus conexiones residuales. No hay configuración de screening de la corrida pública en los dos archivos; el total exacto de ese checkpoint queda indeterminado. La comprobación cuenta arquitectura únicamente.

## Protocolo propio

- F1–F3 son cortes de desarrollo ya inspeccionados. F1 usa B como Z00 auxiliar, F2/F3 usan UV8-UTC archivado. El holdout de 16–30 junio queda reservado. Las pruebas usan las ocho horas oficiales y las mismas 2.450 celdas por hora. Los controles de tiempo, orientación y paridad se apoyan en el pipeline común y en las sesiones 09–11.
- Climatología, escalas, biblioteca y ajuste de parámetros usan el prefijo. Cualquier screening, PCA, búsqueda de lags o selección de arquitectura debe realizarse dentro de un corte interno cronológico, reajustando después con todo el prefijo. Esto evita el alcance de TRAIN_ROWS, del PCA previo al fold y del screening con las etiquetas de M de la referencia. Las unidades vienen del contrato. La referencia infiere la conversión térmica a partir de GFS concatenado en el cálculo de presión de vapor. Las primeras 36 horas se conservan. Una exclusión requiere un control separado.
- Las reglas específicas de Kaggle quedaron sin cotejo autenticado. El NPZ local indexa horas de validez. Disponibilidad operacional de t+1 a t+3 requiere tiempos de emisión, plazos de publicación y confirmación de procedencia. Hasta entonces, las variantes propias usan validez ≤ t y representan huecos con disponibilidad y edad o abstención de la corrección. El origen del salto WRF requiere metadatos de la organización.
- Cada ejecución tiene directorio nuevo, config congelada e identificación SHA-256. Los pesos propios se guardan junto con configuración y resultados. La referencia reanuda por nombre y semilla sin identificación completa de datos, arquitectura e hiperparámetros. Los diagnósticos de viento intenso usan P90 de rapidez WRF de cada prefijo. El IC de Skill usa bootstrap pareado por bloques de tres días UTC.
- Hipótesis A: los cambios localizados pueden reducir el error sin perjudicar viento intenso. Aceptación preliminar: ganancia consistente y cobertura completa. Hipótesis B: el contexto regional y la rama lineal mejoran respecto de controles con las mismas entradas y presupuesto. Promoción requiere estabilidad, reproducibilidad y cumplimiento de reglas. Referencias competitivas +0.015 y +0.030 sobre el ensemble comparable para priorizar y reconsiderar arquitectura principal, respectivamente. [Contrato](../../DATA_CONTRACT.md) · [Validación](../../VALIDATION.md)

## A · Transferencia de posprocesamiento

A1 ajusta por píxel WRF y a 00 UTC un Ridge con 20 entradas GFS crudas (16 esquinas + cuatro bilineales), intercepto sin penalización y λ=1. Z05 reemplaza U/V y Z06 reemplaza RH/T/U/V. λ fijo permite evaluar antes de considerar Z07. A2 aplica 7×7 con borde replicado y pesos 0.20/0.24, dejando RH/T y 00 UTC intactos. A3 divide la anomalía predicha en media del dominio, anomalía regional suavizada con σ=6 y detalle residual. Se centra el regional para conservar el balance de medias. β externo sigue los valores solicitados. β ajustado usa solo predicciones exteriores de cortes previos, penalizado hacia uno. Para F2 esa transferencia aprende sobre B y se aplica a UV8-UTC. Esta calibración modifica componentes de la predicción. La sesión 10 estimaba componentes del error común.

A4 causal normaliza anomalías GFS con el prefijo, usa lags exactos 6/3/0 y una distancia por nodo con caja 3×3. Selecciona quince vecinos de igual UTC en el prefijo, mezcla bilinealmente su detalle WRF y modifica solo el detalle de la predicción con σ=6 y pesos RH/T/U/V 0.40/0/0.22/0.30. Las consultas con contexto incompleto conservan la referencia. A5 requiere dos componentes complementarios con respaldo estable. Z02, Z05 y Z06 compiten por las mismas horas, el suavizado y la calibración empeoran, y los análogos fallan en F2. La evaluación para promoción conserva los contrastes individuales.

| Variante | Δ F1 | Δ F2 | Δ F3 |
| --- | ---: | ---: | ---: |
| Z00 | +0.000000 | +0.000000 | +0.000000 |
| Z02 | +0.000974 | +0.000794 | +0.001799 |
| Z05 | +0.001043 | +0.000948 | +0.002094 |
| Z06 | +0.001350 | +0.002030 | +0.005717 |
| smooth | -0.002346 | -0.000277 | -0.002148 |
| scale | -0.007579 | -0.004648 | -0.009820 |
| analog_causal | +0.002643 | -0.001529 | +0.002463 |
| scale_fit | — | -0.008547 | -0.001068 |

| Fold | Skill Z06 | IC95 % Δ, 3 días | RMSE global Z06 | RMSE a 00 UTC Z00 → Z06 |
| --- | ---: | --- | --- | --- |
| F1 | 0.532115 | [+0.001092, +0.001709] | 7.365 / 0.848 / 1.470 / 1.298 | 3.768 / 0.276 / 0.442 / 0.329 → 3.777 / 0.204 / 0.215 / 0.176 |
| F2 | 0.438184 | [+0.001666, +0.002445] | 9.721 / 0.972 / 1.718 / 1.568 | 5.047 / 0.374 / 0.433 / 0.365 → 4.416 / 0.223 / 0.226 / 0.178 |
| F3 | 0.482981 | [+0.004882, +0.006627] | 9.461 / 0.888 / 1.576 / 1.412 | 7.366 / 0.526 / 0.549 / 0.497 → 5.231 / 0.230 / 0.199 / 0.184 |

RMSE en orden RH/T/U/V. Z06 reduce las cuatro RMSE globales de F2/F3. F1 registra un pequeño aumento de RH a medianoche. Z05 supera a Z02 en los tres folds. Z05 y Z06 conservan el RMSE de viento intenso porque el estrato P90 carece de pares a medianoche. El suavizado incrementó el RMSE de U/V intenso en cada corte y amplió el sesgo negativo de rapidez entre 0.110 y 0.123 m/s. Los análogos preservaron la cobertura completa y modificaron 178/207/104 horas de 207/239/120, con variaciones pequeñas de RMSE de viento intenso y un aumento de RH global en F2.

La ejecución completa tardó 108.9 s en CPU. Los JSON conservan sesgo por canal, viento intenso, RMSE a medianoche y cuantiles espaciales 10/50/90 de RMSE por píxel. El manifiesto coteja insumos y fuentes. [Configuración](../../../experiments/configs/phase08b_session12.json) · [Código](../../../experiments/phase08b_session12.py) · [Resultados locales](../../../.local-runs/phase08b-session12-a3/manifest.json)

## B · RFPL-Net

La implementación propia usa el contrato de observaciones del pipeline, GFS causal de tres posiciones consecutivas, máscara de hora exacta, edad de la observación, reloj UTC y relieve oficial. Proyecta la vista nativa normalizada por geografía para mantener coherencia espacial. El piloto fija salida central y compara dos reconstrucciones, climatología WRF y climatología WRF más anomalía GFS. La rama local tiene parámetros separados por lag, canal y píxel. Se inicia en cero.

```mermaid
flowchart LR
  G["GFS nativo causal"] --> R["Encoder regional"]
  R --> V["Promedio regional + hora UTC"]
  V --> F["FiLM en bloques residuales"]
  R --> M["Muestreo geográfico a WRF"]
  G --> P["Interpolación geográfica"]
  P --> L["Rama lineal por píxel"]
  P --> U["U-Net con skips"]
  M --> U
  E["Relieve, reloj, máscaras, edad y embedding"] --> U
  F --> U
  U --> T["Decoder RH/T"]
  U --> W["Decoder U/V"]
  T --> S["Suma y reescala"]
  W --> S
  L --> S
  C["Baseline físico"] --> S
```

Presupuesto de piloto: semilla 0, ancho 8, batch 32, dos épocas, AdamW 0.002 máximo, weight decay 0.01, dropout 0.05 y OneCycle. Se utilizó L01. El ejecutor expone L00 MSE normalizado histórico, L02 con peso doble en horas oficiales y L03 con rampa de recencia 1→3. La matriz de pérdida y EMA 0.999 se contrasta en F1. El ruido 0.03 queda como prueba posterior. La referencia propaga parte del ruido mediante un redimensionamiento del dominio nativo completo. En la prueba propia, una misma perturbación nativa se debe proyectar con las coordenadas WRF. El multihorizonte se abre si el piloto muestra utilidad, con pérdida auxiliar 0.25 por vecino y exclusión de targets fuera del ajuste. La mezcla 0.25 desde vecinos requiere declarar el contexto efectivo, en particular el ancla t+1.

| Control o variante | F1 | F2 | F3 | Parámetros |
| --- | ---: | ---: | ---: | ---: |
| E04 | 0.515330 | 0.412843 | 0.439685 | — |
| U-Net histórica | 0.518148 | 0.410452 | 0.446017 | — |
| B | 0.530765 | 0.430883 | 0.471527 | — |
| Z00 (B / UV8-UTC) | 0.530765 | 0.436154 | 0.477264 | — |
| Z06 | 0.532115 | 0.438184 | 0.482981 | — |
| integrated / anomaly | 0.484844 | 0.353760 | 0.370271 | 67244 |
| integrated / climatology | 0.467558 | 0.275553 | 0.225986 | 67244 |
| unet / anomaly | 0.484768 | 0.353434 | 0.371576 | 36452 |
| unet_linear / anomaly | 0.486496 | 0.354670 | 0.375545 | 65852 |
| linear / anomaly | 0.482380 | 0.347204 | 0.327228 | 29400 |

| RMSE U/V global | F1 | F2 | F3 |
| --- | --- | --- | --- |
| E04 | 1.528 / 1.333 | 1.791 / 1.639 | 1.675 / 1.510 |
| unet | 1.525 / 1.333 | 1.821 / 1.622 | 1.679 / 1.498 |
| B | 1.477 / 1.301 | 1.738 / 1.579 | 1.600 / 1.435 |
| reference | 1.477 / 1.301 | 1.723 / 1.573 | 1.586 / 1.421 |
| integrated / anomaly | 1.631 / 1.385 | 1.852 / 1.694 | 1.872 / 1.660 |
| integrated / climatology | 1.636 / 1.386 | 1.898 / 1.739 | 1.947 / 1.697 |
| unet / anomaly | 1.629 / 1.387 | 1.845 / 1.696 | 1.887 / 1.660 |
| unet_linear / anomaly | 1.622 / 1.379 | 1.841 / 1.689 | 1.858 / 1.641 |
| linear / anomaly | 1.638 / 1.383 | 1.854 / 1.694 | 1.874 / 1.672 |

| Fold | RMSE integrado RH/T/U/V | RMSE intenso U/V | Δ Skill mezcla 25 % | IC95 % Δ | CPU integrado |
| --- | --- | --- | ---: | ---: | ---: |
| F1 | 8.120 / 0.967 / 1.631 / 1.385 | 3.327 / 2.462 | -0.004157 | [-0.005374, -0.002031] | 44.1 s |
| F2 | 12.368 / 1.227 / 1.852 / 1.694 | 3.707 / 3.481 | -0.010697 | [-0.013100, -0.008587] | 62.2 s |
| F3 | 12.571 / 1.092 / 1.872 / 1.660 | 3.725 / 2.891 | -0.012028 | [-0.018406, -0.005062] | 85.1 s |

| Fold | Δ FiLM frente a U-Net + lineal | Δ de quitar la rama lineal tras entrenar integrado | Normas L2 RH/T/U/V (rango entre lags) |
| --- | ---: | ---: | --- |
| F1 | -0.001652 | -0.003829 | 0.840–0.925 / 0.798–0.928 / 1.652–1.724 / 1.015–1.101 |
| F2 | -0.000909 | -0.002849 | 1.005–1.177 / 0.905–1.255 / 2.459–2.568 / 1.296–1.499 |
| F3 | -0.005274 | -0.009684 | 1.531–1.703 / 1.633–1.989 / 2.997–3.103 / 1.411–1.700 |

Estabilidad del mapa de coeficientes por variable mediante coseno RH/T/U/V. F1→F2 0.938 / 0.870 / 0.979 / 0.960 y F2→F3 0.401 / 0.767 / 0.971 / 0.928. Los valores comparan coeficientes en el espacio normalizado de cada fold.

Las comparaciones de arquitectura comparten contexto y dos épocas. E04 y la U-Net histórica sirven como referencias con mayor presupuesto. Quitar la rama tras el entrenamiento mide su contribución en el modelo acoplado y se interpreta junto con la ablación reajustada. La mezcla del 25 % usa un peso común predefinido, sin selección exterior.

| F1 integrado | Skill | RMSE U/V | Pérdida época 1 → 2 | CPU |
| --- | ---: | --- | --- | ---: |
| L00 | 0.484509 | 1.642 / 1.383 | 1.01185 → 0.96717 | 58.7 s |
| L01 | 0.484844 | 1.631 / 1.385 | 0.59952 → 0.58648 | 50.4 s |
| L01 + EMA 0.999 | 0.453158 | 1.738 / 1.508 | 0.59952 → 0.58648 | 36.7 s |
| L02 | 0.485016 | 1.628 / 1.385 | 0.59476 → 0.58181 | 35.6 s |
| L03 | 0.486293 | 1.622 / 1.383 | 0.59083 → 0.57860 | 35.4 s |

Las 20 ejecuciones acumularon 974.6 s de tiempo de ejecución en CPU. El pico de RAM medido en la matriz de pérdida fue 1635 MiB del proceso. CUDA no estuvo disponible. La estabilidad medida es entre cortes con una semilla, y la variación entre semillas queda pendiente. Las pruebas de recarga compararon el primer lote del checkpoint y recalcularon métricas de todo el archivo exterior. La línea A repitió los resultados por fold con igualdad de contenido, descontando tiempos. [Curvas](../../../.local-runs/phase08b-session12-rfpl1/curvas_l01.png) · [Config del piloto](../../../experiments/configs/rfpl_pilot.json) · [Config de pérdida](../../../experiments/configs/rfpl_loss.json) · [Manifiesto piloto](../../../.local-runs/phase08b-session12-rfpl1/artifact_sha256.json) · [Manifiesto de pérdida](../../../.local-runs/phase08b-session12-rfpl-loss2/artifact_sha256.json)

La U-Net con cabeza lineal sin FiLM obtiene el mayor Skill del piloto en cada fold. FiLM reduce el Skill frente a ese control en los tres. La cabeza lineal aporta bajo este presupuesto, pero las mezclas integradas con el ensemble pierden Skill. La reconstrucción con anomalía GFS supera a la climatología en la pareja integrada de los tres folds. L03 mejora L01 en +0.001449 en F1. EMA 0.999 pierde −0.031686 a dos épocas, un régimen corto para ese decaimiento. Las escalas de las pérdidas difieren y sus valores de entrenamiento se interpretan dentro de cada variante. Una primera ejecución de L03 falló por convertir timestamps desordenados tras mezclar minibatches. La repetición calcula los pesos sobre el prefijo cronológico antes de mezclar.

## Recomendación y pendientes

**Z06 es la primera opción para revisión de un próximo envío**, con UV8-UTC como respaldo y SK02 como candidato independiente. La ganancia de Z06 queda por debajo de +0.015. En desarrollo supera puntualmente al SK02 archivado por +0.001496 y +0.004346 en F2/F3, según los scores registrados. La decisión de producir y enviar corresponde al equipo, tras cotejar reglas, identidad remota y autorización. Mantener RFPL-Net en desarrollo. La señal lineal merece un control pareado con mayor presupuesto antes de evaluar más semillas o salidas temporales. Quedan pendientes la estabilidad por semilla, costo GPU y autorización de contexto futuro. El equipo conserva la fase 08B abierta. Pasaron las 20 pruebas del repositorio y se verificaron los SHA-256 de los CSV existentes de UV8-UTC y SK02.