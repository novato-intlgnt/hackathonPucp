# Fase 02 — EDA y data cleaning

**Estado: APROBADA TÉCNICAMENTE PARA LOS RESULTADOS DESCRIPTIVOS.**

## Dependencias
01

## Objetivo y alcance
Analizar distribuciones y relaciones meteorológicas, huecos, residuos y cambio temporal. Decidir limpieza caso por caso.

## Criterio de aceptación
EDA reproducible, decisiones de limpieza con evidencia, originales intactos y tests.

## Guías
Consultar [contexto](../PROJECT_CONTEXT.md), [contrato](../DATA_CONTRACT.md) y [validación](../VALIDATION.md) según corresponda.

## 6. Línea de acción P0: auditoría, EDA y data cleaning

### 6.1. Inventario y auditoría reproducible

**Primera tarea de Codex.** Inventariar archivos disponibles y configuración. Verificar claves, shapes, dtype, tamaños, checksums, orden de variables, coordenadas finitas y monótonas, correspondencia X/Y/times, rangos de índices y cobertura temporal. Detectar NaN, Inf, valores constantes, duplicados y conflictos de timestamp; identificar si afectan entradas, targets o DEM. Comparar IDs del sample contra el conjunto esperado. Crear reporte con conteos por variable, tiempo y localización; no modificar aún los datos.

Entregables sugeridos: `train/01_data_audit.ipynb`, módulo de auditoría reutilizable, `data/reports/data_quality.json` y reporte de discontinuidades (local, no publicar datos derivados sin revisión). Añadir tests con arrays sintéticos y tests de integración con NPZ cuando existan.

### 6.2. Definir cortes antes de análisis que influyan en decisiones

Separar cronológicamente desarrollo y holdout final. No elegir hiperparámetros ni reglas de limpieza usando el holdout. EDA detallado de targets de desarrollo; auditoría estructural del resto permitida sin ajustar parámetros. Inspección descriptiva del X test para compatibilidad/calidad, sin ajustar normalización ni modelos sobre él. No usar Y validación/test para features de inferencia. El corte original de junio ya fue concebido como validación del starter; si se consultaron repetidamente sus métricas, declarar que no constituye holdout completamente virgen.

### 6.3. EDA orientado a hipótesis

Generar `train/02_eda.ipynb` y un informe de conclusiones verificables. Para cada hallazgo especificar pregunta, método, periodo, figura/estadístico, interpretación, limitación y decisión recomendada.

| Análisis | Qué se busca | Decisión posible |
|---|---|---|
| Distribuciones y percentiles RH/T/U/V de X e Y | Unidades, extremos, sesgos, dispersiones | Normalización, calidad, loss |
| Mapas GFS/WRF/DEM alineados | Orientación y diferencia espacial real | Interpolación correcta |
| Huecos, autocorrelación y diferencias temporales | Persistencia y dependencia de lags | Ventana/máscara, CNN vs ConvLSTM |
| Hora UTC/local, mes y altitud | Ciclo diario, deriva temporal | Climatología, features cíclicas |
| T vs DEM y elevación relativa por hora/periodo | Gradiente térmico efectivo, inversiones, incertidumbre | Baseline físico fijo/adaptativo |
| RH vs T y vapor derivado | Relaciones y rangos, saturación | Head termodinámico o clipping condicionado |
| U/V, velocidad/dirección, relieve | Canalización y sesgos espaciales | Features dinámicas y decoder |
| Residuos de climatología/interpolación | Error por variable, hora, elevación y región | Baseline y prioridades de mejora |
| Estabilidad de relaciones entre folds | Generalización y cambios estacionales | Descartar reglas frágiles |

Usar mapas con coordenadas, histogramas, curvas por hora, scatter/hexbin y estadísticas robustas; no tratar millones de píxeles correlacionados como muestras independientes. El gradiente T–DEM horizontal observado no es un gradiente vertical atmosférico medido; interpretarlo como relación efectiva, controlar hora y geografía. Analizar errores de viento y humedad además de T: U y V representan conjuntamente la mitad de los términos de la métrica.

### 6.4. Política de limpieza basada en evidencia

La limpieza no significa eliminar outliers automáticamente. No crear etiquetas WRF de horas inexistentes. Mantener extremos meteorológicos válidos; verificar antes de corregir unidades o rangos. Documentar cada regla, conteo afectado, motivo, antes/después y reversibilidad. No eliminar casos de validación difíciles para aumentar score.

- Ordenar timestamps junto con X e Y; no ordenar arrays por separado. Duplicados idénticos solo tras comprobación; conflictos requieren investigación, no elección silenciosa.
- NaN/Inf en inputs: investigar patrón, evaluar imputación causal/espacial basada en entrenamiento y máscaras si son necesarios. En targets, no imputar como verdad; si es inevitable usar máscara de loss, registrar cobertura y no comparar una métrica incompleta como equivalente oficial. Fallar explícitamente ante datos irrecuperables de evaluación.
- RH: contar valores fuera de [0,100] por fuente/variable/hora. La supersaturación y convenciones del modelo pueden producir RH>100. Solo si los targets están acotados, probar clipping de salida: proyección sobre el intervalo no incrementa el error cuadrático para objetivos dentro de él. No recortar targets por defecto. Verificar min/max y frecuencia por fold.
- Temperatura: conservar Kelvin internamente, comprobar coherencia de magnitudes. Viento: conservar componentes con signo y unidades; velocidad derivada `sqrt(U²+V²)`. No aplicar clipping arbitrario a extremos.
- DEM: revisar celdas faltantes, bordes, orientación y resolución. No traer topografía externa.
- No normalizar antes del split ni ajustar reglas sobre test. Guardar transformaciones y configuración por fold.

Puerta de avance P0: contrato de datos confirmado, calidad documentada, decisiones de limpieza justificadas, cortes congelados y EDA con conclusiones accionables. Si no se dispone de NPZ, detener conclusiones cuantitativas y marcar tareas pendientes.


## Ejecución A02

El cierre técnico de fase 01 fue autorizado para estructura y reproducibilidad. Se reutilizaron sus funciones de inventario SHA-256, cortes, cobertura y agrupación por hashes. A02 contrasta tres hipótesis descriptivas: repetición aislada de WRF con GFS variable, huecos que afectan contexto y residuos con estructura temporal/topográfica. Se trabajó sobre 2.599 horas reales del 18/02 al 15/06/2024 UTC. El NPZ comprimido de train se descomprime antes de seleccionar por índice. El holdout y test solo aportaron timestamps y hashes a A02. Las conclusiones meteorológicas emplean D0 y la sensibilidad de marzo se reporta por separado. Las validaciones F1–F3 siguen siendo de desarrollo. El holdout coincide con el corte del starter, cuya exposición histórica a métricas no se pudo certificar.

### Reproducción y artefactos

Desde la raíz, ejecutar [02_eda.ipynb](../../train/02_eda.ipynb) con el entorno del repositorio o la CLI con un destino nuevo:

```powershell
$env:PYTHONPATH = 'src'
.venv/Scripts/python.exe -m hackathonpucp.eda data .local-runs/phase02-reproduction
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

El módulo [eda.py](../../src/hackathonpucp/eda.py) comprueba los hashes de entradas antes y después y rechaza un directorio de salida existente. Cada ejecución del notebook crea un subdirectorio propio en `.local-runs/`. La copia ejecutada local se encuentra en `.local-runs/phase02-jupyter/02_eda.final.executed.ipynb`; el informe de referencia está en `.local-runs/phase02-notebook-20261201T062959036653Z/`.

| Archivo local | Evidencia |
|---|---|
| `report.json` | Hashes, versiones, huecos y ventanas por partición, pares exactos y bloques, continuidad por transición UTC, estadísticas por fuente, hora, mes y elevación, residuos y sensibilidad de máscaras |
| `target_masks_development.npz` | Timestamps de desarrollo y cinco vectores booleanos alineados |
| `spatial_development.npz` | Coordenadas, DEM, media y dispersión por celda, recuentos RH 0/100, sesgo y RMS residual |
| `duplicacion.png` | RMS espacial de incrementos horarios del 9 al 13 de marzo |
| `distribuciones.png` | Histogramas GFS nativo/WRF y perfiles UTC GFS interpolado/WRF |
| `mapas.png` | Promedios en coordenadas WRF y sesgos frecuentes por variable |
| `gradientes.png` | Medianas y bandas P05–P95 por hora y elevación; residuo térmico medio vs DEM |
| `humedad_viento.png` | Mapas RH=0/100 y frecuencias de procedencia del viento sin calmas |

### Duplicación WRF

En desarrollo hubo exactamente 24 pares WRF de campos completos, con un bloque de 24 horas a desfase +24 h. Cada canal tuvo los mismos 24 pares, sin otros grupos ni bloques. Se cotejaron los bytes dentro de cada grupo SHA-256. GFS de desarrollo tuvo cero grupos tanto multicanal como por canal. La revisión estructural A01 de train/test completo había hallado los mismos 24 pares WRF multicanal y ningún campo GFS completo repetido.

| Diagnóstico | RH (pp) | T (K) | U (m/s) | V (m/s) |
|---|---:|---:|---:|---:|
| RMS del cambio GFS nativo 11 − 10, mismas 24 horas UTC | 6,77 | 1,08 | 0,63 | 0,60 |
| RMS WRF − GFS interpolado, 10/03 | 12,67 | 3,34 | 2,78 | 2,25 |
| RMS WRF − GFS interpolado, 11/03 | 15,79 | 3,54 | 2,76 | 2,23 |
| RMS del cambio residual 11 − 10 | 5,63 | 0,87 | 0,61 | 0,46 |
| Mediana de RMS WRF a 24 h en las otras 2.469 parejas | 10,59 | 1,12 | 2,15 | 1,80 |

La malla GFS cambia en los 24 pares; al ser WRF idéntico, el cambio del residuo depende enteramente de GFS interpolado. El sesgo RH sube de +5,45 a +9,29 pp el día 11, mientras U y V tienen RMS ligeramente menor. Por ello, el residuo no identifica inequívocamente qué día corresponde al campo WRF.

La continuidad dentro de ambos días WRF reproduce exactamente las mismas transiciones. Al cruzar 10/03, 11/03 y 12/03 a las 00 UTC, los RMS WRF de U son 2,65, 3,13 y 2,99 m/s. El del 11 está en el percentil 99,3 de las transiciones horarias generales fuera del episodio y en el 90,7 frente a otras 97 transiciones a las 00 UTC. La mediana habitual de U a esa hora es 2,62 m/s y la de V es 2,66 m/s, frente a 1,02 y 0,80 m/s a las 12 UTC. Los saltos de medianoche aparecen también fuera del incidente y deben compararse por hora. El bloque idéntico señala una anomalía compatible con un problema de asociación, procesamiento o generación. La causa y la fecha de origen quedan abiertas hasta cotejar tiempos válidos, inicialización y salidas WRF originales.

| Máscara | Targets válidos en desarrollo | GFS válido | Alcance |
|---|---:|---:|---|
| D0 | 2.599 | 2.599 | Control original |
| D1 | 2.575 | 2.599 | Excluye WRF del 11/03 |
| D2 | 2.575 | 2.599 | Excluye WRF del 10/03 |
| D3 | 2.551 | 2.599 | Excluye WRF de ambos días |

D1/D2 excluyen 0,92% de desarrollo y D3 1,85%. La sensibilidad descriptiva del RMS RH global queda entre 14,38 y 14,41 pp. Los denominadores cambian por máscara, por lo que esta tabla no permite seleccionar tratamientos. Las máscaras solo afectan supervisión candidata y conservan contexto GFS. Evaluar posteriormente las cuatro con el mismo conjunto de validación, varios folds y errores por variable. El incidente está en ajuste de F1, F2 y F3.

### Cobertura y contexto temporal

Train tiene 13 huecos internos y 281 horas faltantes: cuatro huecos de 1 h, tres de 2 h, dos de 3 h, dos de 24 h, uno de 96 h y uno de 121 h. Los largos empiezan el 20/03 a las 23 UTC (121 h), 24/04 a las 00 (96 h), 31/05 y 22/06 a las 00 (24 h cada uno). Test tiene un hueco de 24 h el 31/07. El 01/07 está entre particiones y se excluye del conteo interno. El JSON registra ambos extremos faltantes, duración y horas vecinas de cada hueco.

| Longitud (horas, incluye t) | Desarrollo completas / incompletas | Train completas / incompletas | Test completas / incompletas |
|---:|---:|---:|---:|
| 1 | 2599 / 0 | 2935 / 0 | 792 / 0 |
| 3 | 2574 / 25 | 2908 / 27 | 788 / 4 |
| 6 | 2538 / 61 | 2869 / 66 | 782 / 10 |
| 12 | 2466 / 133 | 2791 / 144 | 770 / 22 |
| 24 | 2334 / 265 | 2647 / 288 | 746 / 46 |

Las ventanas son retrospectivas y se anclan en horas observadas, sin cruzar de train a test. A 3 h el starter repite el campo actual 37 veces en train, 34 en desarrollo y 6 en test. La opción anterior al lag solicitado carece de historia en tres posiciones iniciales por partición y llega a 121 h de antigüedad en train. Ante ausencias inducidas aisladas en desarrollo, el anterior a una hora tuvo RMS GFS de 4,60 pp, 0,96 K, 0,54 y 0,45 m/s frente a 8,24 pp, 1,77 K, 0,89 y 0,74 m/s del starter en lag 2 (2.566 comparaciones). En lag 1 ambos métodos fueron casi iguales. Ese control no representa los huecos largos. Una máscara de disponibilidad y edad conserva la información de ausencia; mantener el starter como control y comparar anterior de edad limitada en E06. Los targets ausentes siguen ausentes.

### Distribuciones, meteorología y residuos

Valores de desarrollo P05 / mediana / P95, en unidades del contrato:

| Variable | GFS nativo | WRF | GFS interpolado al dominio WRF |
|---|---|---|---|
| RH | 49 / 84 / 98 | 36,34 / 77,59 / 100 | 44,99 / 78,71 / 93,06 |
| T | 275,85 / 290,35 / 298,75 | 274,81 / 282,36 / 293,49 | 274,80 / 282,30 / 293,13 |
| U | −3,30 / −0,40 / 2,79 | −5,52 / −0,15 / 4,28 | −2,51 / −0,28 / 3,17 |
| V | −1,89 / 0,40 / 5,91 | −4,45 / −0,29 / 3,66 | −1,72 / −0,14 / 2,07 |

- **RH.** Cero puntos fuera de [0,100] en desarrollo. Hay 568.242 puntos WRF a 100% (8,92%), 3.302 GFS nativo (0,57%) y ninguno interpolado. WRF tiene cuatro ceros en tres celdas entre 4.995 y 5.187 m. En los tres casos con un vecino temporal casi nulo, el mínimo de los vecinos espaciales va de 0,0006 a 3,49%; en el cuarto, la misma celda marca 25,04% y 10,28% en las horas vecinas. Son extremos aislados con contexto heterogéneo. Falta la convención original WRF para distinguir saturación, redondeo, diagnóstico y anomalía de procesamiento. El JSON localiza ceros y cuantifica saturación por hora, mes, fold y elevación.
- **Ciclo y deriva.** T media WRF marca 280,07 K a las 11 UTC (06 Lima) y 286,39 K a las 18 UTC (13 Lima). RH media mensual pasa de 81,16% en marzo a 55,67% en la primera mitad de junio. RH=100 cae de 10,51% en F1 a 5,23% en F2 y 2,41% en F3. Meses parciales y huecos afectan comparabilidad.
- **Persistencia.** Pearson de anomalías respecto a la media de cada celda, calculado con parejas separadas por un lag exacto. WRF a 1 h da 0,92 / 0,89 / 0,80 / 0,77 en RH/T/U/V y a 24 h 0,78 / 0,90 / 0,60 / 0,58. El ciclo diario permanece en estas anomalías. Hay señal para comparar ventanas y hora UTC. La persistencia por sí sola no justifica recurrencia.
- **Viento.** WRF alcanza 26,90 m/s con P95 de 7,34, frente a 11,68 y 6,58 en GFS nativo y 8,42 y 3,84 en GFS interpolado. U–V presenta correlaciones de +0,17 en WRF, −0,15 en GFS nativo y +0,64 en GFS interpolado. La dirección se calcula como procedencia a partir de U/V, excluyendo velocidades <0,5 m/s de los sectores. NE domina en ambas fuentes nativas bajo ese umbral de calma, con sectores GFS nativo y WRF sobre dominios distintos. Elevación y velocidad media espacial WRF correlacionan +0,20. Magnitud de pendiente y velocidad media dan −0,005; U y pendiente hacia este, +0,068; V y pendiente hacia norte, +0,071. Estos agregados aportan evidencia débil de relación lineal y no diagnostican canalización en eventos particulares.
- **Interpolación.** Bilineal sin extrapolación, con orden de latitudes GFS invertido junto con su eje de datos y puntos físicos WRF como destino. El RMS residual global es 14,39 pp, 3,49 K, 2,43 y 2,34 m/s. El sesgo global es −0,05 pp, +0,15 K, −0,22 y −0,32 m/s. Los mapas muestran estructura espacial pese a medias pequeñas. El RMS de RH varía 12,10 → 14,55 → 17,71 pp en F1–F3. Son diagnósticos descriptivos del control sin ajuste. GFS nativo cubre un área más amplia y falta su orografía nativa para atribuir diferencias a elevación.
- **Temperatura y relieve.** Se ajustó una pendiente espacial T–DEM por hora. Mediana global −4,22 K/km, P05/P95 −4,68/−3,42 y mediana −4,11 tras retirar tendencias lineales en latitud/longitud. Por banda <2, 2–4 y ≥4 km, medianas −3,10, −4,15 y −5,42. En <2 km hubo 580 horas con pendiente positiva y la mediana varió de −3,10 a −0,18 al controlar ubicación. En ≥4 km la mediana horaria va de −6,77 (17 UTC) a −2,05 (00 UTC) y las mitades húmeda/seca dan −5,20/−6,11. El residuo térmico tiene mediana de pendiente +1,89, −1,34 y −2,94 K/km por banda. La pendiente describe un patrón horizontal empírico. La sensibilidad a geografía impide identificar un gradiente atmosférico vertical o inversiones medidas.
- **Temperatura y humedad.** La media de r espacial horario entre T y RH es −0,42 y entre T y presión de vapor derivada de RH y T es +0,79. La segunda relación incorpora T por construcción mediante la aproximación sobre agua líquida. La definición de saturación WRF y el comportamiento bajo congelación siguen abiertos. Comparar formulaciones directas y termodinámicas solo con validación temporal y control simple.

### Decisiones de limpieza para revisión

| Evidencia y magnitud | Posibles causas | Tratamiento, riesgo y decisión provisional | Futura validación |
|---|---|---|---|
| 24 pares WRF idénticos, GFS distinto | Asociación temporal, copia durante procesamiento o generación | D0 conserva el incidente. D1/D2 pueden retirar el día correcto. D3 pierde ambos. Conservar D0 como control y las cuatro máscaras como candidatas | Cotejar archivos de origen; evaluar mismo conjunto F1–F3 |
| 281 h faltantes en train, 24 en test; 265 ventanas de 24 h incompletas en desarrollo | Ausencia en origen, selección horaria o procesamiento | Mantener tiempos explícitos. Repetir t confunde persistencia y disponibilidad. El anterior puede ser obsoleto. Descartar ventanas reduce cobertura. Comparar máscara y edad, sin crear WRF | E06 con huecos naturales y artificiales, misma cobertura de evaluación |
| RH WRF 4 ceros y 8,92% a 100; nada fuera de rango en desarrollo | Diagnóstico, saturación, redondeo, extremos o artefacto | Conservar targets. Clipping de predicción es una variante futura; puede ocultar problemas de calibración o depender de la convención objetivo | Verificar convenciones WRF; E02 por fold y estrato de saturación |
| WRF hasta 26,90 m/s y T de 259,14–302,42 K | Variabilidad de alta resolución, relieve o artefactos raros | Conservar unidades, signos y colas. Quitar extremos estadísticos sesga eventos; pérdidas robustas pueden reducir sensibilidad a extremos reales | Comparar error por cola con control, inspeccionar persistencia y vecindad |
| Saltos de medianoche y asociación geográfica solo contractual | Ciclos de inicialización/salida o régimen diario; georreferenciación aproximada | Preservar saltos y usar coordenadas oficiales locales; una corrección sin metadatos podría borrar señal física | Cotejar ciclo WRF y georreferenciación de origen; reproducir orientación y límites en fase 03 |

### Aceptación y traspaso

Se produjeron tablas, gráficos y máscaras reejecutables para la copia auditada. Se verificaron los hashes de entrada antes/después, la correspondencia temporal de las máscaras, los conteos de huecos y la interpolación con un plano sintético. Cinco pruebas unitarias incluyen las tres heredadas. A02 es descriptivo y no registra score de modelos. La hipótesis de un único gradiente universal queda debilitada y las hipótesis de rendimiento quedan pendientes. Ver [hipótesis](../research/HYPOTHESES.md#evidencia-descriptiva-a02).

Tras revisión y autorización, fase 03 puede formalizar cortes, máscaras de disponibilidad y validez WRF, interpolación y pruebas de límites, y preparar controles de climatología, interpolación y residuo con ajuste por fold. Para la fase física, comparar primero gradiente fijo con alternativas adaptativas sencillas. La regresión simbólica requiere antes señal residual estable y ventaja frente a controles simples. Siguen abiertos procedencia y versión oficial de NPZ, bases y reglas completas de Kaggle, 5 vs 10 envíos diarios y el pareado físico/geográfico independiente. El holdout queda reservado.

### Cotejo para la aprobación técnica

El 2026-12-01 se reprodujo A02 con la CLI documentada y destino local nuevo `.local-runs/phase03-eda-reproduction`. El `report.json` coincidió byte a byte con el informe producido por el notebook (SHA-256 `44c254a964d4cd11fb0bb5a51833e0465de49ca3f15dcb0754b6de64b675c99f`). Las cinco pruebas previas pasaron y los cuatro hashes de entrada coinciden con A01. El usuario aprobó los resultados descriptivos sujetos a estas comprobaciones y autorizó exclusivamente la [fase 03](03_data_pipeline.md).
