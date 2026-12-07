# 08C · Sprint competitivo final

**08C abierta. M03 (0.49238 público) es la referencia competitiva y M02 (0.49212) la eficiente.** Faltan 0.00762 para 0.50. 0.53397 es una referencia histórica del líder. La posición y el máximo vigentes requieren el leaderboard autenticado.

## Auditoría y presupuesto

- Las bases oficiales v1.3 archivadas coinciden con el SHA-256 registrado y fijan el cierre de Kaggle y del formulario el **8 de diciembre de 2026 a las 23:59, hora Lima**. La consulta remota del sprint no pudo abrir las bases ni las pestañas autenticadas. La admisibilidad exige predicciones en Kaggle, repositorio público, aplicativo accesible o reproducible en local y video de hasta cinco minutos. El repositorio exige notebook reproducible de entrenamiento, pesos y reporte del producto. La distribución de climatologías y otros derivados requiere aclaración. [Bases oficiales](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view) · [Reglas y discrepancia de cupo](../08_final_evaluation.md#reglas-y-procedencia)
- Se recalcularon las 32 huellas de producción. El manifiesto cubre CSV, políticas, configuraciones, bundles, predicciones físicas e informes. Cotejo remoto de IDs, hashes y versión oficial de los datos pendiente. [Manifiesto](../../../.local-runs/phase08c-production/manifest.sha256) · [Política](../../../.local-runs/phase08c-production/policy.json) · [Resultados públicos](../../../experiments/submissions.json)
- M03 y M02 tienen validación local de unidades, orientación, rangos, finitud, redondeo e IDs. La revisión de notebooks encontró que el archivo de nombre oficial aún reproduce E16. El de 08C exporta A/B/C a partir de artefactos adjuntos y tiene paridad local archivada para A. Sigue pendiente una ejecución limpia del notebook de entrenamiento a CSV para la receta final y su prueba en Kaggle o Colab. [Notebook E16](../../../train/submission_notebook.ipynb) · [Notebook 08C](../../../train/kaggle_submission_phase08c.ipynb) · [Validaciones históricas](07_competitive_production.md#cierre-verificado-de-producción)
- CPU i7-8650U, ocho hilos lógicos, 132.1 GB disponibles en disco al inicio, PyTorch 2.15.0+cpu, CUDA no disponible y sin VRAM CUDA medible. La revisión previa identificó Intel UHD 620. Sin Python de entrenamiento activo al empezar. A las 12:33 del 6 de diciembre quedaban 59 h 26 min hasta el cierre documentado.
- C03 CPU histórico, cuatro hilos: F2 1.611 s selección (30 épocas, 53.7 s/época) y 1.516 s tramo exterior (25 épocas, 60.6 s/época incluidos evaluación y guardado). F3 2.373 s selección (79.1 s/época) y 3.070 s tramo exterior (26 épocas, 118.1 s/época). Reajuste definitivo de C03/C02: 4.646,76/3.839,58 s, aproximadamente 2 h 21 min en conjunto. [C03 F2](../../../.local-runs/phase08c-C03-F2-cpu-s0/F2.json) · [C03 F3](../../../.local-runs/phase08c-C03-F3-cpu-s0/F3.json) · [Producción](07_competitive_production.md#cierre-verificado-de-producción)
- Límite del sprint: 20 h de nuevos entrenamientos, una corrida grande a la vez, con reserva de al menos 12 h antes del cierre para producción, notebook, verificación y entrega. Presupuestar al menos 1.3 h de CPU para un reemplazo C03 de costo equivalente reutilizando SK02, C02 y Z06; al menos 2.4 h si se reajustan ambos RAL. Estas cifras son de entrenamiento. El replay completo del núcleo SK02 y la exportación requieren tiempo adicional. Un REF01 definitivo necesita una medición propia.

## Consolidación de los planes y correcciones del informe estratégico

La sesión 09 priorizaba reutilizar corridas y medir capacidad y complementariedad. El sprint de capacidad, semillas y cabeza local añadía H01 y un cribado de mayor capacidad. Se unificaron en una matriz de cinco pesos con dos familias, un único cotejo de MS2, un diagnóstico espacial y dos contrastes prioritarios. El informe externo propone combinar cabeza, rasgos meteorológicos, multihorizonte, 50 épocas y EMA. Sus cambios se mantienen como factores aislados. Se cotejaron sus propuestas con la sesión 08 y con el alcance de ambos planes descrito para este sprint.

1. SK02 incluye modelos neuronales y estadísticos.
2. El 25 % mide la familia RAL externa. El peso neuronal total incluye miembros internos de SK02 y varía por canal y UTC.
3. C03-S mejora +0.004315 individual en F2/F3. Su sustitución pierde −0.001476 en M02 y −0.000813 en M03. [Pareados](../../../.local-runs/phase08c-session8-C03-S-substitution/F2-F3.json)
4. F3 y el leaderboard son muestras distintas. La similitud de Skill deja abierta la generalización y F2/F3 son periodos de desarrollo reutilizados.
5. El exceso de suavizado requiere relacionar amplitud con coespectro y error por escala.
6. El ancho puede duplicar ambos ejes de canales de una convolución, cuadruplicando los pesos de esa capa. Contar el modelo completo.
7. El resultado negativo de V corresponde al operador evaluado. Su transferencia fina fue −0.008362/−0.012381 en F2/F3. [Sesión 08](08_low_cost_predictive_optimization.md#operador-regional-v)
8. Las cifras de otros equipos quedan sin verificación independiente de evidencia y reglas. El sprint usa código, ajustes y predicciones propios.
9. Las ganancias pronosticadas por el informe son especulativas. La decisión de entrega usa métricas medidas.

## Recuperación

| Corrida | Última época registrada | Estado |
| --- | ---: | --- |
| C03 L03 F2 | 8 | Selección interrumpida, solo curva |
| C03 L03 F3 | 4 | Selección interrumpida, solo curva |
| C03 EMA F2 | 4 | Selección interrumpida antes del calentamiento, cero actualizaciones EMA |
| C03-MLP | 4 pasos | Sonda CPU completa, 643.762 parámetros; requiere selección y reajuste completos |

Los tres directorios de L03/EMA carecen de checkpoint, estado del optimizador y salida exterior. Las curvas no permiten recuperar predicciones ni medir sustitución, viento intenso o IC. Un reinicio sería un ajuste completo. EMA F3 queda condicionado a la señal exterior de F2. [Protocolo y sonda MLP](08_low_cost_predictive_optimization.md#estado-de-entrenamiento-y-candidato)

## Arquitectura

H00 es C03 original, con 643.776 parámetros. Para cada píxel y variable, la salida normalizada suma la cabeza CNN, la suma de coeficientes por lag multiplicados por la anomalía GFS normalizada e interpolada, y un intercepto por variable. La formulación B vuelve a sumar la climatología WRF al desnormalizar. La cabeza CNN acaba en capas 1×1 inicializadas a cero. El coeficiente central empieza en σ_GFS/σ_residual y el resto en cero. El intercepto empieza en −μ_residual/σ_residual. La rama local aporta 29.400 pendientes entrenables y cuatro interceptos.

H01 usa la misma función inicial y los mismos parámetros entrenables. Fija esos valores iniciales como anclas reconstruibles desde el bundle e inicia a cero los coeficientes e interceptos adicionales. AdamW contrae los incrementos hacia la interpolación inicial. En H00 contrae los parámetros completos hacia cero. Se verificó reconstrucción exacta, gradientes equivalentes en los parámetros locales al inicio y las 24 pruebas. F3 usa semilla 0, L01, batch 16, mismos prefijos y OneCycle de 30 épocas con selección 25–30. [Config](../../../experiments/configs/phase08c_h01.json) · [Prueba](../../../tests/test_ral.py) · [H01 F3](../../../.local-runs/phase08c-sprint-H01-F3/selection_curve.jsonl)

RAL-C03 de ancho 64 instancia 2.363.392 parámetros (3,67× el ancho 32), con la misma topología y campo receptivo. La U-Net fina de ancho 64 ofrecería un control sin atención, con implementación y costo exactos pendientes. REF01 es la única referencia de alta capacidad priorizada. Tiene implementación causal y sonda real de 4.552.116 parámetros, 7.07 veces C03; agrega profundidad, FiLM global, dilatación regional y varias salidas. C03 ya tiene acceso al dominio GFS por atención cruzada. La diferencia es cómo combina ese contexto global con la ruta convolucional fina, no simplemente el alcance espacial. REF01 también cambia lags, pérdida, regularización y política; su resultado mediría una receta completa. Sonda F2 CPU de 5.08–10.12 s por actualización después de la primera, 1.487 MiB pico histórico. Proyección F3 a la mediana de la sonda: 4.2 h selección y hasta 5.0 h reajuste, más inferencia. [Configuración](../../../experiments/configs/phase08c_ref01.json) · [Sonda y arquitectura](02_reference_reproduction.md#sonda-y-ejecución-portable)

Multihorizonte aislado, C03-MLP, semillas adicionales y modelo integrado quedan detrás del cribado prioritario. Conservar las exclusiones regionales, estacionales y de OOF. Insolación geométrica requiere un contraste propio con datos oficiales; lapse rate requiere orografía admisible de GFS. DTR futuro y medias multidiarias siguen condicionados. A02 estadístico mostró señal local previa; A02 como baseline neuronal perdió −0.007357 en F2 frente a S02. [Historial A02](../../DECISIONS.md#d050--a02-residual-en-f2-y-continuidad-de-08b)

## MS2 y peso fijo RAL

A 25 %, el promedio por familia reproduce bit a bit la expresión agrupada de MS2 en F2 y F3. Sumar las cuatro contribuciones una a una cambia el orden de redondeo float32, con diferencia máxima de 0.00006104 en ambos folds. El mismo clipping y Z06 conservaron las métricas archivadas. MS2 obtiene 0.459043 agregado frente a 0.459092 de M03, Δ −0.000048 con IC95 % de tres días [−0.000661, +0.000659]. Requiere cuatro inferencias RAL frente a dos. Se reutiliza el resultado de MS2.

| Semillas | Peso RAL | F2 | F3 | Agregado | Δ vs. M03 | IC95 % 3 días |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0 | 0.25 | .443813 | .491022 | .459092 | .000000 | [.000000, .000000] |
| 0 y 1 | 0.25 | .443176 | .492230 | .459043 | −.000048 | [−.000661, +.000659] |
| 0 | 0.35 | .444513 | .491715 | .459787 | +.000696 | [+.000239, +.001111] |
| 0 y 1 | 0.35 | .443837 | .493844 | .460005 | +.000913 | [−.000057, +.001853] |
| 0 | 0.50 | .444053 | .490388 | .459051 | −.000040 | [−.001183, +.000955] |
| 0 y 1 | 0.50 | .443555 | .494358 | .459972 | +.000880 | [−.000664, +.002215] |
| 0 | 0.75 | .439272 | .481952 | .453108 | −.005983 | [−.008448, −.003766] |
| 0 y 1 | 0.75 | .439691 | .490118 | .455988 | −.003104 | [−.005268, −.001175] |
| 0 | 1.00 | .429587 | .466087 | .441445 | −.017646 | [−.021927, −.013863] |
| 0 y 1 | 1.00 | .431663 | .479670 | .447192 | −.011900 | [−.014619, −.009521] |

Ranking agregado de las variantes superiores a M03: media al 35 %, media al 50 % y semilla 0 al 35 %. Solo semilla 0 al 35 % combina ganancias en ambos folds e IC positivo; su delta queda bajo +0.002. La media al 50 % pierde F2 y encabeza F3, dos periodos de desarrollo reutilizados. No se aprendieron pesos. Todos los pesos merecen estado exploratorio. Los informes incluyen RMSE por canal, viento intenso P90 calculado dentro del prefijo y bootstrap pareado de 1/3/5 días. El diagnóstico más la matriz tomaron 66.9 s, con H01 concurrente. [F2](../../../.local-runs/phase08c-sprint-diagnostics-v2/F2.json) · [F3](../../../.local-runs/phase08c-sprint-diagnostics-v2/F3.json) · [Agregado](../../../.local-runs/phase08c-sprint-diagnostics-v2/F2-F3.json) · [Evaluador](../../../experiments/phase08c_sprint.py)

## Diagnóstico espacial

FFT bidimensional ortonormal float64 por hora y canal sobre la grilla 70×35, con media de dominio separada y cuatro bandas de frecuencia radial en ciclos/celda: (0, 1/16), [1/16, 1/8), [1/8, 1/4) y ≥1/4. Cada salida incluye potencia de predicción, WRF y error, coespectro y coespectro normalizado. Se cotejaron el cierre de Parseval y la identidad potencia de error = potencia predicha + potencia WRF − 2 coespectro. La primera ejecución reveló cancelación numérica en el modo medio de T con float32; el recálculo float64 cerró ambas identidades. El tratamiento periódico de borde limita la interpretación de bandas finas.

| M03 fuera de 00 UTC | RH | T | U | V |
| --- | --- | --- | --- | --- |
| Potencia predicha / WRF, escalas ≤8 celdas, F2/F3 | .530/.713 | .913/.905 | .459/.457 | .467/.544 |
| Fracción de MSE en esas escalas, F2/F3 | .231/.192 | .295/.321 | .341/.400 | .305/.340 |
| Coespectro normalizado, banda 4–8 celdas, F2/F3 | .688/.800 | .959/.968 | .620/.693 | .666/.735 |

Fuera de las 00 UTC hay déficit de amplitud en U/V a escalas cortas, pero C02 y C03 dan más potencia en esa banda con menor coespectro normalizado y peor error total. El multiplicador retrospectivo de mínimo MSE en esas escalas, calculado como coespectro / potencia predicha, es 0,914/1,003 para U y 0,955/0,968 para V en F2/F3. Está cerca de uno pese al déficit de potencia. Amplificar hasta igualar la varianza WRF aumentaría el MSE en estos cortes. La contribución específica de desplazamientos sigue abierta. A las 00 UTC Z06 alcanza una relación de potencia U/V de .931/.866 en F2 y 1.112/.996 en F3. C03 excede la potencia WRF de U por factores 2.291/2.956 y reduce su coespectro relativo. Los errores regional y local RQ-02 de M03 quedan por debajo de SK02, C02 y C03 en los cuatro canales y ambos folds. Por ejemplo, RMSE local de U/V de M03 es 1.423/1.285 m/s en F2 y 1.317/1.170 en F3. Priorizar detalle con correspondencia espacial y mantener la evaluación por régimen. [Regional/local F2](../../../.local-runs/phase08c-session8-diagnostics-verified/F2.json) · [F3](../../../.local-runs/phase08c-session8-diagnostics-verified/F3.json)

## Recomendación y estado

Mantener M03 para la selección manual de entrega, con M02 como referencia eficiente. Ninguna variante con evaluación exterior completa en el sprint supera la puerta competitiva. H01 sigue en cribado F3 y REF01 carece de métricas exteriores. Los informes definitivos de nuevos modelos requieren sustitución en M02/M03 y confirmación F2 antes de pedir autorización para el reajuste sobre 2.935 horas. El objetivo de 0.50 permanece abierto.

La auditoría independiente verificó de nuevo 646.800 filas y 264 timestamps de M03/M02, todos los IDs en orden de plantilla y únicos, 2.450 celdas por UTC oficial, valores finitos, RH en rango y precisión de tres decimales. SHA-256 M03: `646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd`. M02: `a70a1fcbc93816138abb0410e7e7f5c72a7f72228dd456be074812bc68398463`. RAM física 17.05 GB, con 2.30 GB libres durante el diagnóstico concurrente. [Auditoría](../../../.local-runs/phase08c-sprint-audit.json)

HEAD `697dcf8`. 08C en revisión. Requisitos de publicación, cotejo autenticado, notebook final y producto pendientes. El holdout final de junio y test quedaron fuera de selección. Las cuatro huellas de entrada coinciden con la copia local fijada por el proyecto.

La continuación local espera a que termine H01 para medirlo con el evaluador de sustituciones. El cribado habilita F2 cuando la sustitución M03 en F3 alcanza Δ ≥ +0.002 e IC95 % de tres días positivo. La sonda REF01 de F3 medirá el costo antes de comprometer el ajuste completo. Los reinicios de L03 y EMA quedan sujetos al presupuesto de la cola. EMA F3 requiere Δ M03 favorable en F2 con IC95 % de tres días positivo. La cola registra cada ejecución, resultado o descarte por presupuesto y usa CPU de forma secuencial. [Bitácora](../../../.local-runs/phase08c-sprint-continuation.jsonl)

Después de aislar la configuración H01, la ruta de inferencia de producción recargó C02 y C03 con sus políticas congeladas y reprodujo los campos archivados para las 264 horas. Diferencia absoluta máxima C02 0 y C03 0.00003052 con dos hilos CPU, dentro de la tolerancia 0.0002. Este cotejo cubre los campos físicos RAL. La reproducción de entrenamiento y exportación de M03 en una sesión limpia de Kaggle o Colab sigue pendiente. [Replay](../../../.local-runs/phase08c-sprint-bundle-replay.json)

Corte de seguimiento. H01 completó 8 de 30 épocas de selección interna en aproximadamente 20 minutos desde el arranque. Este avance sirve para planificar cómputo. Skill exterior e IC siguen pendientes. La cola y el registro de resultados exteriores están activos localmente. La promoción requiere los tres criterios de la puerta y autorización separada de producción.
Seguimiento del 6 de diciembre. H01 F3 continúa en selección, con 16 de 30 épocas registradas. Reproducción independiente en memoria: los IDs y los 2.587.200 valores de cada CSV congelado coincidieron exactamente tras aplicar el clipping final de RH y redondear a tres decimales. Se reutilizaron los campos físicos archivados y el bundle Z06. Duración 31,2 s. [Paridad](../../../.local-runs/phase08c-sprint-archived-row-replay.json)

## REF01 en Kaggle y recarga local

El [notebook privado de desarrollo](../../../train/kaggle_ref01_development.ipynb) incorpora el código propio y verifica la identidad de los NPZ oficiales. Ejecuta sonda GPU, selecciona y reajusta F3 con la política REF01 existente y deja un ZIP con pesos EMA, preprocesamiento, manifiesto SHA-256, curvas y métricas. F2 requiere señal previa en F3. La ejecución real depende del acceso autenticado y de una GPU disponible en Kaggle. La corrida CPU puede servir de respaldo hasta obtener un resultado GPU íntegro.

Extraer el ZIP privado bajo .local-runs/. Desde la raíz, con el entorno del proyecto:

~~~powershell
$env:PYTHONPATH = (Resolve-Path src).Path
$bundle = ".local-runs/phase08c-REF01-F3-cuda-s0"
.venv/Scripts/python.exe experiments/phase08c_ref01_replay.py $bundle
.venv/Scripts/python.exe experiments/phase08c_session8.py --fold F3 --variant-dir $bundle --out .local-runs/phase08c-REF01-F3-cuda-paired
~~~

El primer comando verifica hashes y compara inferencia CPU desde los pesos con el archivo exterior GPU. FP32 CPU y BF16 CUDA pueden producir diferencias numéricas. El segundo reutiliza la predicción archivada para medir sustitución en M02/M03 con los controles locales y Z06. Las 2.935 horas de producción siguen sujetas a la puerta competitiva y a autorización separada.

## Trabajo concurrente con REF01 en Kaggle

El equipo confirmó que REF01 entrena en Kaggle. Se interrumpió deliberadamente el duplicado CPU tras 17 épocas internas y se conservó su curva. La cola inició C03 L03 F2 desde cero; después corre L03 F3 y EMA F2. EMA F3 mantiene la condición de señal pareada favorable en F2. H01 terminó F3: sustitución M03 −0.000110, IC95 % de tres días [−0.000654, +0.000584], fuera de confirmación. [Bitácora de desarrollo](../../../.local-runs/phase08c-sprint-continuation.jsonl)

El notebook de exportación oficial ejecutó sus celdas en un proceso limpio con las rutas locales y las referencias de revisión archivadas. La reconstrucción de M03 desde bundles produjo 646.800 filas y el mismo SHA-256 del CSV congelado, 646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd. [Validación de replay](../../../.local-runs/phase08c-sprint-m03-notebook-replay/validation-B.json)

El [notebook de reconstrucción desde datos oficiales](../../../train/m03_training_reproduction.ipynb) reajusta las cuatro redes base, W01/W02 y C02/C03, reconstruye los estadísticos, SK02 y Z06 y reporta igualdad o diferencia frente al CSV congelado. Usa un directorio privado nuevo. La suma de los costos CPU archivados ronda 16,6 h y W02 explica 12,8 h. La ejecución de prueba está en cola tras los contrastes de desarrollo y requiere una ventana libre de 20 h antes de la reserva de entrega. El cotejo autenticado de Rules, ID de envío y permiso de redistribución sigue pendiente. [Bitácora de reconstrucción](../../../.local-runs/phase08c-sprint-m03-rebuild-status.jsonl)

## REF01 F3 · Kaggle

El paquete Tesla T4 pasó el manifiesto SHA-256 y la recarga CPU. El Skill CPU fue 0.451176166 frente a 0.451176169 archivado. Máximos absolutos RH/T/U/V entre ambos dispositivos: 0.0000725 / 0.0000305 / 0.0000224 / 0.0000157. Selección 50 épocas en 1.759,8 s; reajuste elegido de 50 épocas con evaluación y guardado en 1.915,1 s. Total 3.674,8 s (61,25 min), pico 932 MB de VRAM asignada por PyTorch. [Corrida](../../../.local-runs/phase08c-REF01-F3-cuda-s0/F3.json)

| Contraste F3 | Skill | Δ | IC95 % 3 días |
| --- | ---: | ---: | --- |
| REF01 vs C03 | .451176 | +.009029 | [+.000962, +.023121] |
| M02 con REF01 vs M02 | .492539 | +.002278 | [+.000135, +.005394] |
| M03 con REF01 vs M03 | .492452 | +.001430 | [+.000367, +.002967] |

Z06 se conservó. En M03, RMSE RH/T/U/V con REF01 fue 9.248/0.865/1.549/1.394. En viento intenso, V mejora de 2.066 a 2.053 m/s y U sube de 2.840 a 2.844 m/s. M02 con REF01 supera al M03 congelado por +0.001516 en F3. La puerta predeclarada para abrir F2 requiere +0.002 en la sustitución M03; REF01 queda exploratorio. La mejora individual y la sustitución en M02 justifican conservar los pesos y el resultado para revisión. [Pareados con RMSE, viento e IC de 1/3/5 días](../../../.local-runs/phase08c-REF01-F3-cuda-paired/F3.json)

L03 completó F2/F3: M03 pierde −0.000494 agregado con IC95 % de tres días [−0.001179, +0.000119], y M02 pierde −0.001257. Se conserva L01 y queda cerrada la búsqueda ampliada de pérdida en este sprint. EMA F2 sigue activa. [Pareados L03](../../../.local-runs/phase08c-sprint-L03-F2-F3-paired/F2-F3.json)

## Resultados exteriores de la continuación

| Contraste | Δ M03 | IC95 % 3 días | Estado |
| --- | ---: | --- | --- |
| [phase08c-sprint-H01-F3-paired / F3](../../../.local-runs/phase08c-sprint-H01-F3-paired/F3.json) | -0.000110 | [-0.000654, +0.000584] | Exploratorio |
| [phase08c-sprint-EMA-F2-paired / F2](../../../.local-runs/phase08c-sprint-EMA-F2-paired/F2.json) | -0.000261 | [-0.000507, +0.000001] | Exploratorio |
| [phase08c-sprint-EMA-F2-raw-paired / F2](../../../.local-runs/phase08c-sprint-EMA-F2-raw-paired/F2.json) | -0.000449 | [-0.000596, -0.000299] | Exploratorio |
| [phase08c-sprint-L03-F2-F3-paired / F2-F3](../../../.local-runs/phase08c-sprint-L03-F2-F3-paired/F2-F3.json) | -0.000494 | [-0.001179, +0.000119] | Exploratorio |

| Corrida completa | Skill individual | Selección s | Reajuste exterior s |
| --- | ---: | ---: | ---: |
| [H01/F3](../../../.local-runs/phase08c-sprint-H01-F3/F3.json) | 0.436502 | 4083.0 | 4063.2 |
| [L03/F2](../../../.local-runs/phase08c-sprint-L03-F2/F2.json) | 0.390425 | 1801.3 | 1713.8 |
| [L03/F3](../../../.local-runs/phase08c-sprint-L03-F3/F3.json) | 0.447120 | 2584.3 | 2691.5 |
| [EMA/F2](../../../.local-runs/phase08c-sprint-EMA-F2/F2.json) | 0.421328 | 1819.4 | 1802.5 |

Mantener M03 para la selección manual con la evidencia exterior disponible.
Último evento de la cola: continuation_complete. [Bitácora](../../../.local-runs/phase08c-sprint-continuation.jsonl)

## REF01 · Confirmación exploratoria F2

F2 completó en Tesla T4 en 42,30 min, con época 50 seleccionada y 927 MB de VRAM pico. El manifiesto SHA-256 pasó. La recarga CPU obtuvo Skill 0.400444373 frente a 0.400444372 del archivo CUDA. [Corrida F2](../../../.local-runs/phase08c-REF01-F2-cuda-s0/F2.json)

| Contraste | Δ F2 | Δ F3 | Δ agregado | IC95 % agregado, 3 días |
| --- | ---: | ---: | ---: | --- |
| REF01 individual vs C03 | −.011559 | +.009029 | −.005000 | [−.014017, +.004322] |
| Sustitución en M02 | −.001997 | +.002278 | −.000651 | [−.002425, +.001160] |
| Sustitución en M03 | −.000652 | +.001430 | +.000005 | [−.000845, +.000889] |

Z06 y los pesos exteriores se mantuvieron. En viento intenso, sustituir en M03 subió V de 3.046 a 3.057 m/s en F2 y bajó de 2.066 a 2.053 m/s en F3. REF01 queda exploratorio por inversión entre folds e incremento agregado insuficiente. Se conserva M03. EMA F2 perdió −0.000261 en M03 y no abrió F3. La reconstrucción M03 desde cero se detuvo por indicación del equipo, con los artefactos parciales conservados. [F2](../../../.local-runs/phase08c-REF01-F2-F3-cuda-paired/F2.json) · [F3](../../../.local-runs/phase08c-REF01-F2-F3-cuda-paired/F3.json) · [Agregado](../../../.local-runs/phase08c-REF01-F2-F3-cuda-paired/F2-F3.json)


La [consolidación de entrega](10_delivery_consolidation.md) registra la decisión posterior, el diagnóstico espacial y el checklist vigente.

## Notebook de desarrollo C03-MLP

El [notebook privado de Kaggle](../../../train/kaggle_c03_mlp_development.ipynb) incorpora código propio, valida los NPZ oficiales y ejecuta primero F3 con semilla 0, lote 16 y L01. Permite repetir C03 en la misma GPU para controlar diferencias de dispositivo. El ZIP de salida contiene predicciones exteriores y el bundle, con instrucciones de sustitución local dentro de M03. F2 sigue sujeto al cribado de F3. La sonda de integración con cuatro pasos F3 pasó en CPU (643.762 parámetros). El ajuste completo y la ejecución CUDA en Kaggle están pendientes.

**Resultado posterior, 7 de diciembre.** F3 completó en Tesla T4 con BF16, época 26 seleccionada y 15.47 min de entrenamiento. Se verificó el manifiesto y se evaluó el reemplazo preservando Z06. C03-MLP individual marcó 0.441431 (Δ vs. C03 −0.000716). M02 con MLP marcó 0.492610 (Δ +0.002349, IC95 % de tres días [−0.000356, +0.004542]) y M03 con MLP 0.492105 (Δ +0.001082, IC [−0.000264, +0.002166]). En M03 bajó el RMSE de RH por 0.148 puntos porcentuales y subieron ligeramente T/U/V. La señal de complementariedad es exploratoria y queda por debajo de la puerta M03 para abrir F2. C03 archivado usó CPU; para aislar arquitectura queda pendiente un control C03 en el mismo dispositivo y precisión. [Pareados F3](../../../.local-runs/phase08c-C03-mlp-F3-cuda-paired/F3.json)

**F2 exploratorio archivado.** Se recibió el bundle F2 ya entrenado en Tesla T4/BF16, semilla 0, lote 16 y L01. Seleccionó época 25 y tomó 10.33 min. Se verificaron ambos manifiestos. Z06 y los pesos de las mezclas se conservaron.

| Contraste | Δ F2 | Δ F3 | Δ agregado | IC95 % agregado, 3 días |
| --- | ---: | ---: | ---: | --- |
| C03-MLP vs. C03 | +0.004615 | −0.000716 | +0.002954 | [−0.002942, +0.008576] |
| Sustitución en M02 | +0.002294 | +0.002349 | +0.002337 | [+0.000795, +0.003665] |
| Sustitución en M03 | +0.001132 | +0.001082 | +0.001131 | [+0.000346, +0.001773] |

La ganancia de RH se conserva en las dos mezclas y ambos folds. M02 con MLP obtiene 0.460512 agregado frente a 0.459092 de M03 congelado, una diferencia descriptiva de +0.001420. Su Δ de +0.002337 corresponde exclusivamente a M02. El contraste predeclarado sobre M03 no supera +0.002. Ambos bundles quedan como evidencia de desarrollo y M03 sigue para entrega. [F2](../../../.local-runs/phase08c-C03-mlp-F2-F3-cuda-paired/F2.json) · [Agregado](../../../.local-runs/phase08c-C03-mlp-F2-F3-cuda-paired/F2-F3.json)

**M02 con MLP frente a M03 congelado.** El pareado directo sobre las mismas horas y celdas obtuvo +0.001311 en F2, +0.001587 en F3 y +0.001421 agregado, con IC95 % de tres días [+0.000057, +0.002385]. El intervalo agregado es apenas positivo y F3 cruza cero. RH explica la mayor reducción de RMSE agregado (0.115 puntos porcentuales), mientras V empeora en 0.00206 m/s. Se conservan la puerta de promoción y M03 para entrega. [Pareado directo](../../../.local-runs/phase08c-C03-mlp-vs-M03/F2-F3.json)

Para aislar el efecto de atención, reutilizar el notebook privado con `VARIANT = "C03"` y `FOLD = "F3"`, en Tesla T4 con BF16. Repetir el control en F2 con `FOLD = "F2"` si se completa la comparación de ambos bloques. Los ZIP esperados son `phase08c-C03-F3-cuda-s0.zip` y `phase08c-C03-F2-cuda-s0.zip`. Mantener las predicciones MLP existentes. Evaluar miembro individual y sustitución en M02 con la misma composición y hora 00 UTC. Esta comparación arquitectónica sigue pendiente.

**Control GPU F3 cotejado.** Se verificaron ambos manifiestos, hashes de fuentes, configuración, política de entrenamiento, timestamps y métricas individuales. C03 en T4/BF16 obtuvo 0.447292. Frente a este control, C03-MLP pierde −0.005861 individual (IC95 % de tres días [−0.018869, +0.004594]), gana +0.001726 dentro de M02 ([−0.000558, +0.003915]) y +0.000890 dentro de M03 ([−0.000220, +0.001939]). Las composiciones y Z06 son idénticos dentro de cada pareado. La señal de RH persiste en M02 (−0.263 puntos de RMSE). El efecto total de Skill sigue siendo exploratorio y M03 se conserva para entrega. El control GPU F2 queda pendiente. [Pareado GPU F3](../../../.local-runs/phase08c-C03-mlp-vs-C03-cuda-F3/F3.json)
