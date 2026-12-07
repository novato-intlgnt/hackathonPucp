# Protocolo experimental

## 11. Evaluación común y criterios de selección

Propuesta de ventanas expansivas (ajustar si la auditoría revela problemas):

| Fold | Train | Validación |
|---|---|---|
| F1 | 18 feb–31 mar | abril |
| F2 | 18 feb–30 abr | mayo |
| F3 | 18 feb–31 may | 1–15 junio |
| Final | 18 feb–15 junio | 16–30 junio |

No split aleatorio por píxeles u horas. Shuffle de batches de train es válido. Usar validaciones de desarrollo para seleccionar epochs, hiperparámetros, features, expresiones y pesos de ensemble. Congelar selección antes de evaluar holdout. Evitar seleccionar un checkpoint mirando el holdout. Tras seleccionar configuración, reentrenar con todo train oficial y número de épocas/protocolo fijado en desarrollo, recalculando estadísticas solo sobre train oficial. Generar test sin Y. Si se emplea un ensemble, congelar pesos previamente.

Métricas: Skill Score oficial en las ocho horas UTC, RMSE por variable, score relativo a climatología local, MAE y sesgo por variable, error por elevación/hora/periodo, frecuencia de violaciones físicas, estabilidad entre folds y semillas. Reportar también all-hours como diagnóstico separado. Para eficiencia: parámetros, tamaño completo del artefacto, RAM/VRAM, tiempo de entrenamiento, búsqueda simbólica, latencia de preprocesamiento+modelo+postproceso (CPU/GPU, warmup, sincronización GPU, batch fijo, mediana y percentiles). Ejecutar pocas semillas inicialmente y al menos tres para finalistas si el presupuesto lo permite. Estimar incertidumbre con bootstrap por bloques de días/horas, no por píxeles independientes; reconocer tamaño temporal limitado.

Criterios: priorizar score y estabilidad temporal. Mantener el componente si mejora de forma consistente o conserva precisión dentro de una tolerancia previamente definida y reduce costo de manera útil; documentar tradeoffs. No confundir mejora de interpretabilidad con mejora de score. No aceptar mejoras exclusivas de train o leaderboard público. Si no supera control simple, conservar control. Mantener siempre un candidato reproducible listo para entrega.

### 11.1. Matriz mínima de experimentos y dependencias

| ID | Experimento | Control | Prioridad |
|---|---|---|---|
| E00 | Starter original, reproducción | Documentación | P0 |
| E01 | Métricas oficiales + all-hours | Mismas predicciones E00 | P0 |
| E02 | Clipping RH si rango objetivo lo permite | E00 sin clipping | P1 |
| E03 | Baselines climatología/interpolación/anomalías/Ridge | Comparación mutua | P0 |
| E04 | CNN con mejor baseline estadístico | CNN original | P1 |
| E05 | Loss alternativas | Misma CNN y baseline | P1 |
| E06 | Ventanas/máscaras según EDA | Ventana original | P1 |
| E07 | Features topográficas por grupos | DEM original | P1 |
| E08 | Baseline térmico fijo/calibrado + residual | Baseline estadístico | P1 |
| E09 | U-Net residual ligera | Mejor CNN comparable | P2 |
| E10 | ConvLSTM residual | Mejor CNN comparable | P2 |
| E11 | RH-T termodinámico | Heads directos | P2 |
| E12 | Gradiente paramétrico adaptativo | Gradiente fijo | P2 |
| E13 | Gradiente simbólico | E12 | P3 |
| E14 | Regresión simbólica de residuos | Mejor físico + control simple | P3 |
| E15 | Destilación y red reducida | Teacher y estudiante sin S | P3 |
| E16 | Ensemble | Mejor individual | P2 |

P0 imprescindible; P1 núcleo; P2 según tiempo/evidencia; P3 investigación. No ejecutar todo automáticamente. Si no hay mejora en B3, no avanzar con C1 por obligación; elegir otro problema respaldado por EDA. Si el starter optimizado ya es superior, conservarlo.

### 11.2. Extensión 06B

E16 y los calibradores residuales RH ajustan en F1 para evaluar F2 y en F1–F2 para evaluar F3. La mezcla fija 50/50 se evalúa desde F1. Los checkpoints históricos se eligieron en el fold de validación y los intervalos se interpretan condicionados a esa selección. Comparar con E04 peso 1 en las mismas horas y celdas y reportar costo completo. Las arquitecturas espaciales conservan la ventana original y 25 épocas. ConvLSTM requiere una CNN de control con la misma política temporal. El estrato de saturación WRF es retrospectivo. Los calibradores solo reciben características de inferencia. [Protocolo 06B](phases/06b_neural_extension.md)

### 11.3. Fase 07

Comparar E16 contra cuatro variantes fijas con los bundles existentes. Distinguir selección exploratoria en F1–F3 de validación independiente. Para probabilidades y correcciones, ajustar en folds anteriores y usar WRF solo como etiqueta o referencia de ajuste y evaluación. Reportar Brier y fiabilidad por separado de los errores de campo. Evaluar cada modificación respecto de E16 y del control individual, con falsos positivos, sesgo en saturación, U/V y costo. Los IC95 % pareados por bloques están condicionados a los checkpoints y calibradores. Mantener el holdout reservado. E11 exige verificar el diagnóstico de RH antes de entrenar. [Protocolo y resultados](phases/07_symbolic_support.md)

### 11.4. Fase 08

Selección cerrada antes de decodificar etiquetas finales. E16 sin correcciones contra E00 común y E04 peso 1. Ajustar exclusivamente el prefijo de 2.599 horas y comprobar recarga exacta. La puerta fija evalúa cobertura, ventaja puntual sobre ambos controles, IC pareado de tres días frente a E04 y Skill all-hours. El CSV aplica clipping RH después del promedio. El ajuste sobre 2.935 horas y el exportador se reservan para el candidato que cumpla la puerta. [Configuración y procedimiento](phases/08_final_evaluation.md)

El criterio quedó aprobado en D027. E16 50/50 definitivo conserva E04 peso 1 y E00 común como referencias. La comparación se limita a 336 horas de junio, 112 oficiales y semilla 0. Los IC pareados no estiman variación por semilla ni generalización estacional. Las métricas corresponden a los modelos de 2.599 horas. El reajuste de 2.935 horas incorpora el tramo de junio y queda respaldado para la entrega por controles de procedencia, paridad de sondas y regeneración del CSV. El holdout y el leaderboard quedan excluidos de nuevas decisiones de selección o hiperparámetros. [D027](DECISIONS.md#d027--aprobación-predictiva-y-congelación-de-e16) · [Evidencia y cobertura](phases/08_final_evaluation.md)

### 11.5. Fase 08B

F1–F3 preservan comparabilidad histórica, condicionada a los checkpoints seleccionados en cada fold. I1 es un corte retrospectivo adicional con ajuste antes de 2024-03-16 y validación hasta 2024-04-01 exclusivo. El tramo final de junio queda fuera de las decisiones nuevas. Se fija un bloque interno en cada prefijo para ajuste de hiperparámetros y selección de épocas. La evaluación se realiza en el bloque exterior. Las medias de tres y cuatro usan pesos uniformes fijados de antemano. EOF, centrado, escalas y coeficientes se ajustan en el prefijo correspondiente. La proyección de WRF de evaluación mide la reconstrucción ideal y el error de predicción de coeficientes. Los predictores globales reciben GFS causal oficial y hora UTC. [Protocolo, resultados y matriz](phases/08b_competitive_optimization.md)

En la segunda sesión, el promedio completo de E16, ensemble de cuatro, Ridge EOF64 y Kernel Ridge residual usa cuatro pesos de 0.25. El control U/V usa esos pesos solo para viento y conserva RH/T de E16. Los pares fijan pesos de 0.50 para cada predictor de viento. Los experimentos neuronales usan validación interna con fechas explícitas en su configuración y evalúan en el corte exterior. Se comparan Ridge pareado en el prefijo reducido, baselines y referencias archivadas con sus prefijos históricos. El brazo histórico E04 evalúa épocas fijas y su trayectoria se conserva como diagnóstico de reproducción. [Protocolo y resultados](phases/08b/02_heterogeneous_ensembles.md#segunda-sesión)

## Reajuste cronológico en 08B

Separar tramo interno del candidato y fold exterior. Ajustar preprocesamiento y pesos en el tramo anterior al interno, seleccionar exclusivamente con el interno y congelar configuración, semilla y época. Reentrenar desde cero con todo el prefijo exterior y refitar climatologías, escalas, EOF y residuos. Una política OneCycle conserva su horizonte nominal y recalcula los pasos con el nuevo tamaño de ajuste. Evaluar una vez sobre F1–F3. Los resultados históricos y los de prefijo reducido conservan su procedencia.

Las ventanas causales de 3, 6 y 12 horas comparten objetivos, cobertura y cortes. Los lags exactos ausentes llevan máscara y valores neutros. Las diferencias consecutivas requieren ambos lags. Comparar U/V por RMSE global y contribución normalizada al Skill. Para Skill total, evaluar U/V con RH/T fijo de E16 reajustado, reemplazo completo y mezcla 50/50. Diagnosticar por hora UTC y viento fuerte con umbrales del prefijo. Usar bootstrap pareado de uno y tres días y semillas 1 y 2 para finalistas. Junio final y test quedan fuera de la selección. [Protocolo y matriz](phases/08b/03_vector_specialization.md#tercera-sesión--reajuste-cronológico-viento-y-ventanas-causales)

En la cuarta sesión, A/B/C preservan sus pesos. B-Ridge30 y C-Ridge30 sustituyen únicamente el Ridge de 0.10 × n por el Ridge de 0.30 × n seleccionado internamente. Medir su incremento frente a B y C respectivamente y conservar como referencia E16 reajustado. Comparar cada reemplazo de viento a 50 % y 100 % con la base correspondiente E16 o C. Para atribución usar RH/T idénticos y contrastar W01 con E04, W02 y W03 con W01, TC06/12 con el contexto anterior y CL03/06 con TC de igual ventana. Reportar parámetros para separar diferencias de capacidad y contexto. Son candidatos importantes los incrementos superiores a +0.015 frente al mejor control comparable. Por encima de +0.030 pasan a prioridad alta. Confirmar finalistas en tres semillas. [Cuarta sesión](phases/08b/04_temporal_models.md#cuarta-sesión--confirmación-vectorial-y-optimización-competitiva)

## Transferencia temporal de ensembles en 08B

Comparar D00–D03 sobre las mismas horas y celdas de B con predicciones físicas antes de clipping y redondeo. Seleccionar D04 solo con complementariedad de un mismo brazo temporal en los tres cortes. Ajustar cuatro pesos vectoriales independientes sobre el simplex con MSE normalizado por el error de B en cada fold y regularización hacia B. Para F2 usar F1 y para F3 usar F1/F2 con el mismo peso por fold de ajuste. Reportar Skill oficial, RMSE y bootstrap pareado de uno y tres días. Los tres folds son cortes históricos de desarrollo reutilizados. Junio reservado y test se mantienen fuera. [Quinta sesión](phases/08b/05_ensemble_optimization.md#quinta-sesión--selección-competitiva-y-ensembles)

## Sexta sesión de 08B

Los contrastes primarios usan B con fechas y celdas oficiales idénticas. Viento intenso se define con el percentil 90 de rapidez WRF en el prefijo de cada corte. El bootstrap pareado usa bloques de uno y tres días. La media de Skill entre folds es descriptiva. Para la transferencia, las matrices de segundos momentos se calculan en unidades físicas, se normalizan por el MSE de B por variable y se promedian por fold de ajuste. Cada vector tiene pesos no negativos, suma uno y penalización L2 de 0.10 hacia B. La ampliación solo agrega W01/W02 a U/V con peso previo cero. La estabilidad se mide como cambio L1 de los pesos entre destinos F2 y F3.

La climatología adaptativa pondera GFS, WRF y estadísticas residuales con la misma ventana o vida media, medida desde el inicio del bloque exterior. El piloto boosting fija tres regresores residuales RH/U/V, 96 celdas de ajuste por instante con semilla 0 y 200 iteraciones. Evalúa todas las horas oficiales y todas sus celdas. El brazo individual usa T de anomalías y las mezclas con B conservan su T. Se mantienen el holdout de junio y test fuera de estas decisiones. [Evidencia](phases/08b/06_adaptive_weights.md#sexta-sesión)

El piloto de regímenes se habilitó tras observar IC95 % positivos en F2 y F3 con pesos constantes que incluyen W01/W02 en U/V. Prueba ejes separados de hora UTC en bandas de seis horas, intensidad GFS con cortes de 2 y 5 m/s y terciles de elevación del DEM. Se requieren 24 instantes y 10.000 pares instante-celda por grupo en cada fold de ajuste. Se usa penalización 0.50 hacia los pesos constantes y se conservan esos pesos para grupos con cobertura insuficiente. El contraste principal de este piloto es contra la mezcla constante ampliada y se conserva B como referencia. Los resultados son exploratorios sobre los mismos folds de desarrollo.

## Producción de sexta sesión

Antes de entrenar los dos especialistas definitivos, se inicia una confirmación acotada en F3 con semillas 1 y 2. Se usan las épocas internas ya fijadas, el prefijo exterior de 2.239 horas, los demás miembros congelados y las mezclas históricas de F3, ajustadas en F1/F2. El criterio acotado es ΔSkill sobre B positivo con IC95 % de tres días que excluya cero. Este contraste varía exclusivamente los miembros W01/W02 y conserva la condición de desarrollo reutilizado.

El ajuste de mezclas de producción usa F1–F3 con igual peso, predicciones exteriores verificadas y estadísticas en unidades físicas. El entrenamiento definitivo utiliza train oficial completo, incluso el tramo final de junio, con política congelada antes de cargar predictores de test. La validación test es técnica y se apoya en plantilla oficial, cobertura, paridad de recarga y SHA-256. [Producción](phases/08b/06_adaptive_weights.md#producción-de-submissions-de-sexta-sesión)

## Séptima sesión de 08B

F1–F3 son desarrollo reutilizado (903, 1.520 y 2.239 horas de ajuste). Mantener D0, cobertura, orientación, unidades, horas oficiales y denominadores. Junio final y test quedan excluidos. La climatología usa tiempo UTC real, pesos de igual hora y fallback al promedio de igual hora del prefijo si la ventana reciente queda vacía. Informar N efectivo por hora como concentración de pesos.

Ridge y Kernel conservan hiperparámetros de producción y recalculan objetivos residuales y EOF por prefijo. E04 conserva selección interna a 25 épocas y reajuste desde cero a la época elegida. La pérdida ponderada normaliza por la suma de pesos del lote e informa también el cociente global por época. Las mezclas UV8-UTC reutilizan los pesos transferidos de F1 a F2 y de F1/F2 a F3. El piloto causal comparte ventana inicial de 14 días, excluye ambos extremos de cada duplicado WRF del ajuste pareado y congela la referencia exterior. [Informe](phases/08b/07_seasonal_adaptation.md#séptima-sesión--adaptación-estacional)

E04 conserva como entrada GFS bruto con normalización del prefijo. La anomalía GFS cambia dentro del baseline adaptativo y las escalas se recalculan con los nuevos residuos. Comparar Skill físico entre brazos. La MSE residual normalizada de dos baselines usa escalas distintas.

### 08B · Octava sesión

Se conservan las 207/239/120 horas oficiales de F1–F3, D0 y los denominadores oficiales. Bandas de horizonte semiabiertas desde el corte cronológico. Los huecos se miden contra la malla UTC de tres horas dentro de cada ventana de evaluación. Bootstrap pareado de uno y tres días, con bloques truncados al llegar a discontinuidades o al final de la muestra. Los intervalos de bandas pequeñas comparten fold y se interpretan descriptivamente. B es el control explícito en F1. UV8-UTC se evalúa en F2 con políticas de F1 y en F3 con políticas de F1/F2.

TH selecciona sobre RH/T en el tramo interno y reajusta desde la misma semilla con horizonte OneCycle conservado. La evaluación exterior sustituye U/V por los valores archivados de E04. Los controles GFS separan por hora UTC ventanas estrictamente anteriores de 3, 7 y 14 días. Exigen calentamiento de la ventana completa, al menos la mitad de sus días redondeada hacia arriba y una observación de hasta 48 h de edad. Con historial insuficiente se asigna componente lenta cero. Las climatologías y coeficientes se ajustan en el prefijo. El control unitario coteja reconstrucción con A00 antes de puntuar.

En desarrollo se excluyen holdout final y test. SK02 de producción usa el entrenamiento oficial completo y test exclusivamente para exportar con pesos y política congelados. Sus artefactos quedan privados.

A02 se contrasta también contra una pendiente por variable compartida entre las escalas. Así se mide el incremento por separación temporal después de controlar el reescalado. GFS reciente de desarrollo interviene en la ventana solo tras su timestamp. La traslación a producción queda bloqueada hasta verificar reglas y cobertura operativa.

### 08B · Décima sesión

F1–F3 conservan los cortes, D0, la cobertura oficial y los denominadores fijos. Ajuste de error firmado solo en F1 → F2 y F1/F2 → F3. B es referencia en F1 y UV8-UTC cronológico en F2/F3. C00–C03 mantienen RH/U/V idénticos. Se usa bootstrap pareado de tres días y se compara la anomalía también contra intercepto. Ridge fijo con seis miembros en RH/T y ocho en U/V, contraste contra cero, ablaciones aditivas y Skill reconstruido. Se conserva la reconstrucción regional/local a tolerancia numérica y se exige transferencia favorable antes de entrenar. Nueva ablación neuronal, si procede, con selección interna, reajuste y orden F3 → F2 → F1. 00 UTC cubre horas intermedias y saltos con lag exacto. El holdout final y test quedan reservados. [Protocolo y resultados](phases/08b/10_common_error_multiscale.md)


### 08B · Sesión 12

- F1 usa B como referencia auxiliar. F2/F3 usan UV8-UTC exterior. Mantener timestamps, 2.450 celdas por hora y supervisión D0. WRF del holdout de junio queda reservado. Cada ajuste usa estrictamente su prefijo. La selección adaptativa requiere corte interno y reajuste completo.
- Z00/Z02 son controles de las sustituciones Ridge Z05/Z06. Las pruebas de suavizado y β fijo usan parámetros externos predeclarados. El β ajustado aprende sobre cortes estrictamente anteriores. Los análogos causales usan lags exactos y conservan la referencia si faltan. Reportar cobertura íntegra, Skill, RMSE y sesgo por variable, medianoche, distribución espacial, P90 de viento y diferencias pareadas con bloques de tres días.
- RFPL con salida central separa el efecto de climatología frente a residual sobre anomalía GFS. Fijar presupuesto por semilla para contrastar rama lineal y FiLM. Las comparaciones históricas E04, U-Net, B y UV8-UTC registran un presupuesto distinto. Estimar estabilidad con tres semillas solo para candidatos prometedores. Documentar fuentes, unidades, lags efectivos, configuración congelada, hashes y checkpoint. Una evaluación multihorizonte deberá enmascarar targets fuera del prefijo y declarar si la mezcla requiere el ancla t+1. [Sesión 12](phases/08b/12_regional_film_pixel_linear.md)

### 08B · Sesión 13

Selección cronológica interna entre épocas 25–30 y reajuste desde inicialización sobre el prefijo completo. L01, semilla común, ancho 32 y contexto causal. Skill con denominadores fijos y máscara oficial. IC95 % pareados en bloques de tres días UTC. Priorizar F2/F3, confirmar F1 y medir tres semillas de finalistas cuando el presupuesto lo permita. [Matriz, controles y comandos](phases/08b/13_regional_cross_attention.md)


### 08C ? RAL-Net

Conservar F1?F3 de desarrollo con 207/239/120 horas oficiales y 2.450 celdas. Selecci?n interna por Skill oficial entre ?pocas 25 y 30. Reajustar pesos, estado del optimizador, clima y escalas en todo el prefijo exterior a la ?poca seleccionada. Los vecinos auxiliares se localizan por validez exacta en el prefijo autorizado. Evaluar la salida central. El holdout final de junio permanece reservado.

Contrastar C02/C03 primero en F2/F3. Usar los controles hist?ricos con hashes, fechas y cobertura cotejados y declarar cambios de arquitectura, ventana, p?rdida, precisi?n y presupuesto. Para atribuci?n usar configuraciones bajo la misma pol?tica y comparar con un solo factor alterado. Emplear intervalos pareados por bloques de tres d?as UTC y denominadores fijos. Si hay un finalista, confirmar en F1 y tres semillas. Las sondas sirven para verificar forma, gradiente, costo y precisi?n de ejecuci?n. [Matriz y diagn?sticos](phases/08c/01_architecture_redesign.md)

### 08C · Operadores meteorológicos

F1–F3 se usan como desarrollo conocido. La segunda mitad de mayo y la primera de junio ya informaron decisiones. F4, si se usa, compara horizontes con orígenes equivalentes. Mantener junio 16–30 y test reservados. Ajustar escalas, bases, umbrales y penalizaciones dentro del prefijo. Aplicar D0 y denominadores oficiales. Agregar desde SSE y conteo por canal y remuestrear días emparejados en bloques de uno, tres y cinco días. F3 tiene pocos episodios. La puerta competitiva exige ΔSkill agregado ≥ +0.002, ganancia puntual en ambos bloques de desarrollo e IC95 % de tres días con límite inferior positivo. Para U/V, congelar RH/T y medir viento intenso con umbral de prefijo. Para eficiencia, fijar margen absoluto 0.002 antes de puntuar EF01/EF02 y medir costo comparable. [Controles y resultados](phases/08c/04_operators_and_consolidation.md)

### 08C · Reconstrucción regional-local

Congelar D0 y F1–F3. Aplicar Z06 después de mezclar, cotejar fechas, 00 UTC y clipping final, y distinguir B + Z06 en F1. Comparar EF01/EF02 con E04 por recarga y bootstrap de 1/3/5 días, y medir batch 1 con el mismo hardware, FP32, cuatro hilos y calentamiento. No inferioridad requiere límite inferior agregado de tres días > −0.002, aumento de RMSE intenso ≤ 1 % relativo por canal U/V y por fold, y ahorro real medido. RG00 compara A/B/C contra GFS en los grupos ocupados de RQ-02. El ajuste y la selección usan exclusivamente el prefijo. Reportar métricas regionales, 24 km, UTC, viento intenso, costo y término cruzado al levantar los errores a WRF. [Detalle](phases/08c/05_regional_local_reconstruction.md)

### 08C · Pérdida, EMA y operador V

Reusar D0/F2/F3 y la política C03 original. Evaluar sustitución a 25 % en M02 y 12.5 % en M03, con clipping y Z06 al final. Publicar RMSE RH/T/U/V, viento intenso con umbrales del prefijo, IC pareados 1/3/5 días y agregación desde SSE. El diagnóstico V aprende dos pesos acotados con rapidez GFS y el umbral fijado dentro del prefijo. Medir transferencia fina manteniendo Z06 en 00 UTC. Se conservan las puertas competitiva y de no inferioridad de 08C. [Sesión 08](phases/08c/08_low_cost_predictive_optimization.md)

### 08C · Sprint competitivo final

F2/F3 para pesos fijos; F3 y confirmación F2 para modelos nuevos. Mantener D0, Z06, Δ agregado +0.002, mejora en ambos folds e IC95 % de tres días positivo. Holdout de junio y test reservados. [Matriz](phases/08c/09_final_competitive_sprint.md)


### 08C · Consolidación

Se conserva cribado F3, confirmación F2, delta Skill agregado mínimo +0.002, signo positivo en ambos folds e IC95 % temporal pareado de tres días con límite inferior positivo. Los folds reutilizados son de desarrollo y el holdout final queda reservado. El diagnóstico de traslaciones usa recorte común, soporte conjunto y ajuste F2 anterior a F3 para la regla de flujo. WRF contemporáneo queda reservado al oracle retrospectivo. [Resultados](phases/08c/10_delivery_consolidation.md)
