# Décima sesión — Predictibilidad del error común y aprendizaje espacial multiescala

**08B abierta.** La novena sesión queda aprobada técnicamente en D051. UV8-UTC conserva el mejor Skill público confirmado (0.47867) y sirve de respaldo competitivo. UV8-UTC-SK02 sigue generado, validado y pendiente de envío manual. [Índice](../08b_competitive_optimization.md) · [Registro de candidatos](../../../experiments/submissions.json)

## Evidencia aprobada de la sesión 09

- El mejor oracle retrospectivo F3 alcanza 0.492416. El oracle ampliado por variable y UTC gana +0.014753 en F3. La transferencia recupera cerca del 23 % del margen (+0.003454) y pierde −0.000081 en F2. El oracle acota la familia de predictores y pesos ensayada con ajuste en el corte evaluado.
- Las correlaciones de error de viento son altas. El cociente entre MSE común y MSE individual medio de U/V se mantiene en 90–93 %. RH/T muestran más coherencia regional. U/V conservan más error a escalas pequeñas.
- U presenta 77 celdas persistentemente difíciles. La estabilidad del sesgo espacial de U resulta insuficiente para aplicar correcciones fijas.
- 00 UTC presenta el menor RMSE de los cuatro canales de la referencia en F1–F3. TH02 al 25 % aporta poco y queda por debajo del criterio de continuación. A02 neuronal pierde −0.007357 frente a S02 en F2, pese a mejorar T. Sigue pendiente certificar la disponibilidad y autorización del GFS multidiario. [Evidencia y costos de sesión 09](09_predictive_ceiling.md)

## Diseño y controles

Se cotejan los SHA-256 locales de train/static y los 24 NPZ exteriores del núcleo con el manifiesto de producción y el de sesión 09. Se reproducen los Skill de las referencias archivadas. Se reutilizan predicciones y diagnósticos históricos. Las 207/239/120 horas oficiales de F1–F3 conservan sus 2.450 celdas por hora. El análisis horario usa también las horas no oficiales disponibles de esos mismos cortes. Se reservan el holdout final y test. F3 es cribado de desarrollo reutilizado.

- **Temperatura.** Error firmado predicción menos WRF. C00 original, C01 intercepto, C02 intercepto y anomalía T GFS y C03 añade cuatro bandas UTC de seis horas con pendiente común. Se estima por mínimos cuadrados. La climatología GFS por hora de validez se calcula en el prefijo de cada fold e interpola la anomalía al destino. Ajuste F1 → F2 y F1/F2 → F3 con igual peso por celda-hora. B aporta la referencia de ajuste F1, con mezcla fija de seis miembros. UV8-UTC usa pesos dependientes de variable y hora, y añade W01/W02 como miembros elegibles en viento. RH/U/V se cotejan exactamente. La calibración requiere RMSE T favorable con IC95 % positivo en ambos cortes y el efecto incremental de GFS se contrasta frente a C01.
- **Error común.** Media de seis errores de RH/T y ocho de U/V. Se incluyen E04 y su variante calibrada como miembros distintos, que pueden estar correlacionados. Se excluyen de RH/T las copias de E04 que heredan W01/W02. Se guardan MSE individuales, segundo momento cruzado E[eᵢeⱼ], covarianza centrada y error de referencia. El objetivo de ajuste es el error común. Se mide el resultado de aplicar esa misma corrección a la referencia como contraste de complementariedad.
- **Ridge.** Intercepto libre y penalización 0.10 sobre coeficientes estandarizados en el ajuste. Se fija antes de evaluar. El grupo base usa niveles GFS y anomalías interpolados al destino, tres indicadores UTC y DEM. Cada grupo derivado se añade al base por separado, y «Todos» combina los tres. WRF solo aporta etiquetas de error y baselines diagnósticos. R² usa la varianza exterior centrada. El contraste de MSE usa corrección cero y registra por separado 2E[eĉ] y E[ĉ²]. El bootstrap pareado usa 2.000 réplicas en bloques de tres días UTC, preserva horas y celdas dentro de cada día y corta los bloques en huecos de días.
- **Derivadas.** GFS nativo antes de interpolar, con x hacia el este e y hacia el norte. Se usan R cos(lat) Δlon y R Δlat en metros, diferencias centradas interiores y unilaterales en bordes. Divergencia horizontal ∂U/∂x + ∂V/∂y y vorticidad relativa vertical ∂V/∂x − ∂U/∂y en s⁻¹. Advección horizontal aproximada −U ∂q/∂x − V ∂q/∂y en K/s o puntos porcentuales/s. Los gradientes termodinámicos tienen unidades de campo/m. El DEM aporta pendientes m/m, altura relativa en m, y proyecciones U·∂z/∂x + V·∂z/∂y y −V·∂z/∂x + U·∂z/∂y en m/s. Estas proyecciones son rasgos topográficos. La divergencia cubre solo componentes horizontales. Las anomalías y los indicadores UTC son estadísticos.
- **Escalas.** Se repiten solo las medias de bloques solicitadas, con peso por número de celdas y bordes parciales. P usa un promedio separable centrado con borde reflejado, con medio peso en los extremos del núcleo para evitar desplazamiento de media celda. Tamaños 4 y 8, nominalmente 12 y 24 km. R regional = P(R), R local = R − P(R). Se comprueba el cierre a 10⁻¹⁰. Se filtran también los predictores por componente, se ajusta cada componente por separado y se suman sus correcciones antes de puntuar. Se registra el término cruzado regional–local. La energía que queda al promediar describe coherencia, y su predictibilidad se estima con la evaluación cronológica.
- **Puerta neuronal.** Exigir que una escala mejore de forma pareada el error regional y el Skill reconstruido en F2 y F3. Si abre, cribar una única variante E04 en F3 con selección interna, reajuste, presupuesto igual y lambda congelado. Luego F2 y F1 si se confirma. La arquitectura regional-local requiere además evidencia favorable de la pérdida auxiliar.

## Documentación de 00 UTC

Las bases v1.3 §7d restringen Kaggle a datos oficiales. El README y el contrato describen hora de validez UTC, orientación y resolución. La presentación técnica de PUCP documenta GFS y simulaciones WRF de 3 km para la Cordillera Blanca. Ninguna de las fuentes accesibles especifica para estos NPZ los ciclos WRF, lead times, timestamps de emisión, reinicios ni reglas de empalme. La pestaña Data de Kaggle no fue accesible desde la consulta. [Bases](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view) · [PUCP](https://encuentroici.pucp.edu.pe/event/geografia-y-medio-ambiente-aplicaciones-de-la-inteligencia-artificial/) · [Kaggle Data](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/data) · [Contrato](../../DATA_CONTRACT.md)

La comparación por hora usa RMSE, sesgo y dispersión espacial sobre horas observadas. Los saltos incluyen solo pares separados por una hora dentro del fold. Para 00 UTC se incluye una comparación 23→00 y 00→01 sobre los mismos tríos completos. El conteo esperado usa el intervalo completo del fold. El ciclo diurno y un cambio de corrida o empalme son hipótesis distintas. El diagnóstico histórico del bloque WRF repetido en marzo se conserva como antecedente. [EDA](../02_eda_cleaning.md)

## 1. Calibración de temperatura

RMSE y sesgo en K. La ganancia pareada es RMSE del control menos RMSE del candidato. F1 aporta el único ajuste exterior para F2. No existe un corte exterior anterior a F1 para puntuar C01–C03.

| Fold | Variante | RMSE T | Sesgo T | Ganancia vs C00 e IC95 % | IC95 % vs C01 |
| --- | --- | ---: | ---: | --- | --- |
| F1 | C00 · B | 0.85013 | −0.02165 | — | — |
| F2 | C00 | 0.97817 | −0.00973 | — | — |
| F2 | C01 | 0.97819 | +0.01192 | −0.00002 [−0.00085, +0.00084] | — |
| F2 | C02 | 1.01321 | +0.01409 | −0.03504 [−0.04351, −0.02688] | [−0.04327, −0.02713] |
| F2 | C03 | 1.01404 | +0.01457 | −0.03588 [−0.04433, −0.02766] | [−0.04392, −0.02806] |
| F3 | C00 | 0.90384 | +0.05364 | — | — |
| F3 | C01 | 0.90488 | +0.06891 | −0.00103 [−0.00289, +0.00043] | — |
| F3 | C02 | 0.90688 | +0.14283 | −0.00303 [−0.02082, +0.01172] | [−0.01777, +0.01147] |
| F3 | C03 | 0.90505 | +0.14903 | −0.00120 [−0.01720, +0.01130] | [−0.01434, +0.01089] |

| Ajuste | C01 intercepto | C02 intercepto / pendiente | C03 intercepto / pendiente | C03 incrementos 06 / 12 / 18 UTC |
| --- | ---: | --- | --- | --- |
| F1 | −0.02165 | +0.02314 / +0.21329 | +0.05527 / +0.22419 | +0.06131 / −0.02654 / −0.15408 |
| F1/F2 | −0.01526 | +0.00292 / +0.08440 | +0.01642 / +0.09162 | +0.02067 / +0.00692 / −0.07490 |

C02 pierde frente al intercepto en F2 y el control por UTC presenta la misma dirección. Las pendientes conservan signo, pero se reducen a cerca del 40 % al añadir F2. En F3 ambas pendientes casi triplican el sesgo cálido de C00. C01 es inconcluyente y los tres candidatos pierden Skill en estimación puntual en F2 y F3, con RH/U/V idénticos.

## 2. Error común y rasgos GFS/DEM

| Fold | MSE común / individual RH / T / U / V | Correlación mediana U / V |
| --- | --- | --- |
| F1 | 85.1 / 89.8 / 91.7 / 92.5 % | 0.942 / 0.941 |
| F2 | 86.9 / 88.5 / 92.0 / 93.1 % | 0.926 / 0.939 |
| F3 | 85.3 / 86.7 / 89.9 / 89.8 % | 0.911 / 0.898 |

La tabla resume el diagnóstico con seis miembros efectivos de RH/T. Los archivos guardan órdenes, sesgo y matrices separadas por variable. Al retirar las copias de E04, el cociente de RH/T cambia especialmente en F3, de 78/80 % en la sesión 09 a 85/87 % aquí. El diagnóstico de U/V conserva los mismos miembros.

| Predictores | R² común F2 RH / T / U / V | R² común F3 RH / T / U / V | ΔSkill F2 [IC95 %] | ΔSkill F3 [IC95 %] |
| --- | --- | --- | --- | --- |
| Base | −.007 / −.019 / +.013 / +.000 | +.053 / +.003 / −.040 / −.003 | +.000165 [−.001527, +.001872] | −.001716 [−.009486, +.003490] |
| + Termodinámica | −.003 / −.004 / +.014 / −.000 | +.060 / −.011 / −.041 / −.008 | +.001194 [−.000865, +.003274] | −.002692 [−.011956, +.003731] |
| + Cinemática viento | −.005 / −.013 / +.012 / +.003 | +.055 / −.004 / −.038 / −.010 | +.000813 [−.000968, +.002517] | −.002613 [−.011153, +.003317] |
| + Topografía | −.002 / −.005 / +.012 / +.007 | +.049 / −.001 / −.045 / −.013 | +.001790 [−.000236, +.003747] | −.003422 [−.012108, +.002699] |
| Todos | −.001 / +.003 / +.013 / +.006 | +.056 / −.012 / −.048 / −.018 | +.002302 [−.000062, +.004573] | −.004664 [−.014554, +.002579] |

Skill de referencia 0.436154 / 0.477264 en F2/F3. El modelo completo reconstruye 0.438456 / 0.472600. Reducción de MSE común de «Todos» frente a corrección cero, en unidades nativas al cuadrado.

| Variable | F2 [IC95 %] | F3 [IC95 %] |
| --- | --- | --- |
| RH | +1.2044 [+0.2126, +2.3681] | +9.4184 [−6.2124, +21.5498] |
| T | +0.0069 [−0.0092, +0.0257] | −0.0101 [−0.0600, +0.0410] |
| U | +0.0779 [+0.0416, +0.1224] | −0.1162 [−0.1684, −0.0796] |
| V | +0.0174 [+0.0066, +0.0301] | −0.0263 [−0.0592, −0.0017] |

En RH la corrección cero incorpora el sesgo del fold. Por eso se puede reducir MSE con R² negativo, como en F2. El mayor beneficio puntual agregado de las derivadas en F2 se revierte en F3. La reducción U frente a cero en F2 cambia de signo en F3 con IC95 % negativos en todos los grupos. Aplicar la corrección al ensemble conserva el mismo cambio de dirección entre folds en Skill. El JSON registra, además, R², reducciones de MSE e intervalos por grupo, sesgo, coeficientes físicos/estandarizados y términos del contraste de complementariedad.

## 3. Señal a 00 UTC

Valores RH/T/U/V. Las series completas cubren las 24 horas y guardan conteos, faltantes, RMSE, sesgo, dispersión espacial de cada campo y RMS de diferencias horarias exactas. La puntuación oficial se limita a las horas múltiplos de tres.

| Fold | Horas observadas / posibles | 00 UTC observadas / posibles | RMSE GFS → WRF a 00 UTC | RMSE climatología + anomalía a 00 UTC | RMSE referencia a 00 UTC |
| --- | --- | --- | --- | --- | --- |
| F1 | 617/720 | 26/30 | 7.62 / 2.34 / 0.32 / 0.29 | 3.63 / 0.26 / 0.24 / 0.19 | 3.77 / 0.28 / 0.44 / 0.33 |
| F2 | 719/744 | 30/31 | 8.64 / 2.43 / 0.36 / 0.31 | 5.78 / 0.45 / 0.28 / 0.21 | 5.05 / 0.37 / 0.43 / 0.37 |
| F3 | 360/360 | 15/15 | 10.17 / 2.44 / 0.37 / 0.32 | 8.14 / 0.41 / 0.29 / 0.24 | 7.37 / 0.53 / 0.55 / 0.50 |

00 UTC es el mínimo de los cuatro canales en GFS interpolado, baseline de anomalías y referencia en los tres cortes. La climatología simple tiene mínimos de T a 12 UTC en F1 y 23 UTC en F3. A las 00 UTC GFS y el baseline de anomalías ya superan a la referencia en U/V. El sesgo GFS-T a esa hora se mantiene entre −1.07 y −1.19 K. El sesgo RH de la referencia cambia de +0.67 a −0.38 y −1.46 puntos. La dispersión espacial y el sesgo por canal están tabulados para GFS, WRF, baselines y miembros.

| Fold | Tripletas 23–00–01 | Saltos U/V WRF 23→00 | WRF 00→01 | GFS 23→00 | GFS 00→01 |
| --- | ---: | --- | --- | --- | --- |
| F1 | 22 | 2.65 / 2.59 | 1.64 / 1.32 | 0.57 / 0.42 | 0.41 / 0.32 |
| F2 | 29 | 2.57 / 2.75 | 1.75 / 1.50 | 0.65 / 0.49 | 0.44 / 0.35 |
| F3 | 14 | 2.73 / 2.66 | 2.12 / 1.66 | 0.71 / 0.53 | 0.44 / 0.37 |

En viento, la caída del error GFS–WRF a 00 UTC coincide con un salto WRF 23→00 mayor que 00→01 y mucho mayor que el salto GFS. La señal reaparece en F3 con cobertura completa. Un cambio de régimen meteorológico y una regla de selección o empalme de salidas son hipótesis. Para distinguirlas hacen falta tiempos de emisión y validez, horizonte, ciclos e identificación de archivos WRF originales. La evidencia horaria también es compatible con el hallazgo de discontinuidades de la EDA. [EDA histórica](../02_eda_cleaning.md#cobertura-y-contexto-temporal)

## 4. Escala espacial

Porcentaje del MSE de celda que permanece tras promediar bloques del error común, RH/T/U/V. Una celda equivale a ≈2.99–3.01 km según coordenadas oficiales.

| Bloque | F1 | F2 | F3 |
| --- | --- | --- | --- |
| 1 | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| 2 | 85 / 86 / 85 / 84 | 88 / 86 / 86 / 86 | 91 / 84 / 84 / 84 |
| 4 | 69 / 71 / 61 / 61 | 73 / 66 / 62 / 62 | 79 / 67 / 57 / 61 |
| 8 | 50 / 54 / 35 / 35 | 54 / 46 / 35 / 36 | 65 / 47 / 31 / 35 |
| 16 | 31 / 35 / 17 / 18 | 32 / 20 / 16 / 14 | 49 / 30 / 14 / 15 |

| Escala | Fold | R² regional RH / T / U / V | R² local RH / T / U / V | ΔSkill reconstruido [IC95 %] |
| --- | --- | --- | --- | --- |
| 12 km | F2 | −.002 / +.004 / +.021 / +.010 | +.002 / +.002 / +.001 / +.001 | +.002579 [+.000177, +.004911] |
| 12 km | F3 | +.073 / −.018 / −.083 / −.031 | −.000 / +.001 / −.001 / −.001 | −.004607 [−.014617, +.002668] |
| 24 km | F2 | −.004 / +.008 / +.032 / +.013 | +.001 / +.003 / +.001 / +.002 | +.002685 [+.000292, +.005046] |
| 24 km | F3 | +.088 / −.020 / −.144 / −.051 | −.000 / +.001 / −.003 / −.001 | −.004612 [−.014904, +.002847] |

El regional de U/V mejora MSE en F2 y empeora en F3, con IC95 % de signo opuesto en ambas escalas. El local mantiene R² cerca de cero. La coherencia espacial de RH aumenta en F3 y su R² regional es positivo, aunque el IC95 % de la ganancia de MSE frente a corrección cero cruza cero. Hay contraste entre señal regional y local, con evidencia insuficiente de ganancia multivariable transferible.

Los mapas privados comparten escala cromática por canal y fold, y preservan la orientación sur→norte. Las matrices NPZ conservan RMSE y sesgos de referencia, común, regional, local y diagnósticos corregidos.

| Fold | Mapas |
| --- | --- |
| F1 | [RMSE](../../../.local-runs/phase08b-session10-report/F1-rmse.png) · [Sesgo](../../../.local-runs/phase08b-session10-report/F1-bias.png) · [Matrices](../../../.local-runs/phase08b-session10-report/F1-maps.npz) |
| F2 | [RMSE](../../../.local-runs/phase08b-session10-report/F2-rmse.png) · [Sesgo](../../../.local-runs/phase08b-session10-report/F2-bias.png) · [Matrices](../../../.local-runs/phase08b-session10-report/F2-maps.npz) |
| F3 | [RMSE](../../../.local-runs/phase08b-session10-report/F3-rmse.png) · [Sesgo](../../../.local-runs/phase08b-session10-report/F3-bias.png) · [Matrices](../../../.local-runs/phase08b-session10-report/F3-maps.npz) |

## 5. Decisión y costo

**Conservar UV8-UTC y SK02.** Se cotejaron sus CSV privados con los SHA-256 del registro. Queda pendiente la decisión manual de envío de SK02. El protocolo de transferencia no respalda promover C01–C03 ni un corrector común completo. MS00 queda como E04 archivado. MS01, MS02 y el modelo regional-local quedan aplazados por la falta de mejora espacial transferible. Cero épocas y cero GPU en esta sesión.

El siguiente contraste, antes de abrir una arquitectura, es adjudicar el origen de la señal de 00 UTC con metadatos de la organización. En paralelo, puede verificarse con un único contraste cronológico preespecificado si RH regional añade valor frente a corrección cero excluyendo 00 UTC y preservando el resto del ensemble. La señal RH de F3 es exploratoria y la decisión requiere revisión del equipo. Las demás líneas aplazadas de 08B conservan su estado. 08B sigue abierta.

La corrida exitosa tomó 115.60 s en CPU, con pico de 3.996 GB. F1/F2/F3 consumieron 36.35/50.36/26.57 s. El desglose por etapa está en JSON. El render final de seis mapas y su resumen tomó 25.54 s adicionales. Dos intentos interrumpidos por errores de evaluación quedan fuera de la cifra de la corrida exitosa. Pasaron las 20 pruebas existentes y los autocontroles de orientación, centrado espacial, reconstrucción y ajuste lineal. HEAD 697dcf8. Sin commit ni envío.

~~~powershell
$env:OPENBLAS_NUM_THREADS='4'
.venv/Scripts/python.exe experiments/phase08b_session10.py --out .local-runs/phase08b-session10-repro
.venv/Scripts/python.exe -m unittest discover -s tests
~~~

[Resultados completos](../../../.local-runs/phase08b-session10-report/results.json) · [Runner](../../../experiments/phase08b_session10.py) · [Registro](../../../experiments/registry.csv)
