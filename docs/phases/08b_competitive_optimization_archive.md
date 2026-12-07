# Fase 08B — Optimización competitiva

**Primera sesión aprobada técnicamente. Segunda sesión sujeta a revisión del equipo.**

## Respaldo competitivo

E16 50/50 obtuvo **0.45773 de Skill público** según el resultado comunicado por el usuario. La referencia observada fue 0.53397, 0.52636, 0.52185 y 0.52134 para los primeros cuatro puestos. La brecha con el primero fue **0.07624**. El resultado y la procedencia están en el registro de envíos. El ID, fecha, score privado y cotejo del archivo remoto siguen pendientes. Las metas de 0.54 y 0.55+ son orientativas.

Se copiaron y cotejaron las 43 entradas del manifiesto 08, incluidos ambos bundles definitivos, configuración, notebook, CSV, registro previo e informes. La copia se encuentra en `.local-runs/phase08b-02/e16-frozen/`. El SHA-256 del CSV canónico es `2f6ed73eeba2932707ddd9d3dbcc8ea95af3e243cdd5f9b92f424a85f581829e`. Se mantienen las rutas originales. [Inventario de fase 08](08_final_evaluation.md#artefactos-congelados) · [Registro de envíos](../../experiments/submissions.json)

## Protocolo de la primera sesión

- Hipótesis. La curva histórica permite decidir qué aislar al extender E04, los modelos espaciales aportan errores complementarios y un predictor global puede aprovechar el residuo estructurado del baseline de anomalías de peso 1.
- F1–F3 se mantienen como referencias históricas con sus checkpoints previamente seleccionados en cada fold. El corte I1 ajusta antes del 16 de marzo y mide del 16 al 31 de marzo UTC, con 642 horas de ajuste y 88 oficiales de validación. I1 es un control retrospectivo adicional dentro del desarrollo, con baseline estadístico como referencia. La corrida decodificó únicamente las etiquetas de las primeras 2.599 horas y dejó intactos los artefactos originales. El tramo final del 16 al 30 de junio ya fue abierto en fase 08 y queda fuera de los ajustes y evaluaciones nuevas.
- Se cotejan los hashes de train y estáticos contra A01 y los originales de los bundles contra sus informes históricos. La identidad con la descarga oficial requiere acceso autenticado. Se aplica §7d de las bases v1.3. Solo intervienen entradas locales de la competencia y no se usa GFS de horas futuras. [Bases v1.3 y verificaciones pendientes](08_final_evaluation.md#reglas-y-procedencia)
- El evaluador común reporta Skill con denominadores fijos, RMSE, MAE, sesgo y cobertura en horas oficiales y a todas las horas. Los intervalos de ΔSkill son pareados, con bloques de 1 y 3 días, 2.000 réplicas y semilla 0. El umbral de viento intenso es P90 de velocidad WRF de ajuste, con P50 como mínimo para medir dirección. También se registra RMSE de velocidad, dirección y U/V fuerte, correlaciones, tiempos, parámetros, bytes y pico de memoria del proceso. La comparación histórica usa campos crudos. El clipping de RH del CSV canónico se mantiene en la exportación.
- Para priorizar un candidato se exige cobertura completa y se busca +0.015 frente a E16 en comparación pareada, con +0.030 como prioridad alta. Se valora estabilidad por periodo y semilla. Una variante de menor mejora puede mantenerse como miembro si reduce errores de forma complementaria. Los resultados locales son exploratorios y el leaderboard queda como referencia externa.

### Reproducción

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests
.venv/Scripts/python.exe experiments/phase08b.py --out .local-runs/phase08b-repeat --freeze-source .local-runs/phase08b-02/e16-frozen
```

[Runner](../../experiments/phase08b.py) · [Configuración](../../experiments/configs/phase08b.json) · [Registro de experimentos](../../experiments/registry.csv)

Pasaron 20 pruebas unitarias y los autocontroles sintéticos de EOF frente a SVD y Ridge dual frente a primal. La segunda corrida reprodujo exactamente curvas, métricas comunes, EOF y correlaciones, con cobertura completa. Añadió el IC pareado frente al baseline para I1. Los 43 hashes de la copia congelada se cotejaron de nuevo y el registro incorpora 53 filas. La primera tentativa se detuvo antes de evaluar por una comparación que exigía igualdad con todo el inventario histórico de entradas. Se corrigió el cotejo para exigir los SHA-256 de las dos entradas usadas por 08B.

## A. Curvas reales de E04 y E16

| Fold | E04, época máxima local | Skill local máximo → época 25 | Calibrado, época máxima local | Skill local máximo → época 25 |
|---|---:|---:|---:|---:|
| F1 | 16 | 0.13844 → 0.13479 | 20 | 0.14315 → 0.13787 |
| F2 | 16 | 0.24446 → 0.23599 | 16 | 0.24247 → 0.23466 |
| F3 | 14 | 0.38440 → 0.37734 | 14 | 0.38482 → 0.38038 |

E16 combina dos redes entrenadas por separado. Sus archivos no contienen una trayectoria de validación del promedio por época. La fase 08 ajustó los miembros hasta la época 16 de un OneCycleLR planificado para 25. Hay trazas de pérdida y tiempo para desarrollo y reajuste completo, sin validación por época. En reajuste completo, la mediana de pérdida registrada de las primeras cinco a las últimas cinco épocas pasa de 0.810 a 0.549 en E04 y de 0.832 a 0.564 en el calibrado.

En desarrollo histórico, el descenso de pérdida del último lote junto con los máximos de validación antes del final es compatible con deterioro tardío. La pérdida del último lote es ruidosa y no separa sobreajuste de cambios inducidos por OneCycleLR. Tampoco se puede inferir un techo de capacidad, porque las curvas mantienen anchura y regularización. E04 histórico carece de Skill oficial por época. Su Skill oficial se reprodujo en el checkpoint guardado. Para el calibrado, el máximo oficial se observó en las épocas 20/16/14 y cayó de 0.521551/0.422725/0.450204 a 0.519046/0.415297/0.445144 en la última. La comparación controlada con presupuestos mayores queda para el siguiente bloque neuronal. [Curvas y configuraciones locales](../../.local-runs/phase08b-03/curves.json)

## E. Ensembles de bundles existentes

Medias uniformes predefinidas. Cada trío contiene E04 y calibrado más la red indicada. Los cuatro miembros incluyen las dos variantes espaciales.

| Modelo | F1 | F2 | F3 | ΔSkill frente a E16, F1/F2/F3 |
|---|---:|---:|---:|---|
| E04 | 0.517374 | 0.424472 | 0.450068 | −0.007808 / −0.006398 / −0.012485 |
| E16 | 0.525182 | 0.430870 | 0.462553 | 0 / 0 / 0 |
| Trío con dilatada | 0.527412 | 0.430859 | 0.466616 | +0.002230 / −0.000011 / +0.004063 |
| Trío con U-Net | 0.527796 | 0.434299 | 0.467321 | +0.002614 / +0.003429 / +0.004768 |
| Cuatro miembros | 0.528633 | 0.433459 | 0.468752 | +0.003451 / +0.002589 / +0.006199 |

Los límites inferiores del IC95 % de 3 días del trío U-Net son +0.00190/+0.00236/+0.00321. Los de cuatro miembros son +0.00262/+0.00095/+0.00433. La mezcla de cuatro baja los RMSE U/V de viento intenso en F1 de 2.821/2.246 a 2.794/2.232 m/s y en F3 de 3.026/2.192 a 3.002/2.159 m/s. En F2 pasa de 3.349/3.106 a 3.353/3.106. U-Net sola tiene menos Skill que E16 en los tres cortes y mejora el promedio cuando se agrega. Se conserva su bundle como candidato complementario. El trío con U-Net usa 455.138 parámetros y ≈4.68 MB de archivos. Cuatro miembros usan 599.094 parámetros y ≈6.22 MB. E16 usa 287.912 y ≈3.06 MB. Los IC condicionan las predicciones y la selección histórica de checkpoints de semilla 0. Los dos promedios superan a E16 en los tres cortes y quedan por debajo de +0.015. [F1](../../.local-runs/phase08b-03/F1.json) · [F2](../../.local-runs/phase08b-03/F2.json) · [F3](../../.local-runs/phase08b-03/F3.json)

## B. EOF y regresión global

Los EOF se ajustan sobre WRF menos el baseline de anomalías. Se centra cada píxel y se escala cada variable con la desviación de su residuo centrado en ajuste. En EOF UV esto iguala la contribución de varianza de U y V al ajuste. Se invierte el escalado para medir m/s. Se calculan 8, 16, 32, 64, 128 y 256 componentes, por separado para RH/T/U/V y en conjunto para UV. La proyección de WRF verdadero de validación mide error ideal de reconstrucción y queda fuera del camino predictivo.

| Componentes UV | Varianza explicada en train F1/F2/F3 | RMSE ideal U/V F1 | F2 | F3 |
|---:|---|---|---|---|
| 8 | 43.5% / 38.4% / 38.1% | 1.385/1.222 | 1.604/1.551 | 1.451/1.314 |
| 16 | 53.3% / 48.4% / 48.3% | 1.299/1.154 | 1.508/1.468 | 1.342/1.225 |
| 32 | 64.5% / 59.7% / 59.6% | 1.186/1.063 | 1.381/1.363 | 1.182/1.091 |
| 64 | 75.9% / 71.6% / 71.1% | 1.056/0.941 | 1.217/1.189 | 1.050/0.953 |
| 128 | 86.3% / 82.5% / 81.6% | 0.926/0.816 | 1.065/1.030 | 0.889/0.794 |
| 256 | 94.3% / 91.4% / 90.3% | 0.783/0.686 | 0.900/0.862 | 0.724/0.642 |

Con 64 componentes individuales, el RMSE ideal por fold (F1/F2/F3) es RH 3.969/4.379/4.017 puntos porcentuales, T 0.462/0.531/0.462 K, U 0.908/1.037/0.910 m/s y V 0.839/1.083/0.840 m/s. Al comparar UV conjunto con 64 modos frente a 64 por canal se duplican los coeficientes del control individual. La comparación de igual dimensión total usa 128 conjuntos frente a 64+64. Por ejemplo, en F3 pasa de 0.910/0.840 a 0.889/0.794 m/s. El informe local contiene las seis filas de cada variable y el corte I1. La representación compacta deja margen teórico y la predictibilidad de sus coeficientes requiere evidencia.

Los controles reciben todo el dominio nativo GFS, tres horas causales exactas, indicadores de disponibilidad y seno/coseno UTC. Las posiciones faltantes son cero tras normalizar en ajuste. Se fijaron sin búsqueda `α = 0.1 n` para Ridge y `α = 0.01 n`, `γ = 1/d` para RBF. Se predicen campos directos y residuos. El control de bajo rango predice 64 coeficientes del EOF de los cuatro residuos normalizados y reconstruye en unidades físicas.

| Control | F1 | F2 | F3 | I1 |
|---|---:|---:|---:|---:|
| Baseline estadístico | 0.478502 | 0.344642 | 0.315717 | 0.401465 |
| Ridge directo | 0.440441 | 0.356378 | 0.409830 | 0.349166 |
| Ridge residual | 0.458678 | 0.380053 | 0.421705 | 0.355722 |
| Ridge residual EOF64 | 0.477791 | 0.395059 | 0.432963 | 0.377281 |
| Kernel Ridge directo | 0.439965 | 0.284363 | 0.196127 | 0.369263 |
| Kernel Ridge residual | 0.502388 | 0.379659 | 0.414215 | 0.432517 |

Ridge EOF supera Ridge residual de rango completo en los cuatro cortes y queda a −0.04739/−0.03581/−0.02959 de E16 en F1–F3. En viento intenso de F3 baja U/V de 3.026/2.192 a 2.912/2.103 m/s. Kernel residual mejora el baseline en los cuatro cortes y supera al control EOF solo en F1 e I1. En I1 gana +0.03105 al baseline, con IC95 % de 3 días [0.01409, 0.04537]. La variante directa RBF retrocede especialmente en F2 y F3. Se conservan los controles residuales para medir complementariedad y se aplaza ampliar Kernel Ridge. [Resultados I1](../../.local-runs/phase08b-03/I1.json)

## Presupuesto y próxima matriz

La primera corrida completa tardó 82.3 s sumando los cuatro cortes, con pico del proceso de 1.86 GB y CPU de cuatro hilos. EOF consumió 0.47–4.74 s por corte y el armado de features más resolución de los dos kernels 0.10–0.66 s. Medianas históricas de E04 de 26.0/42.4/32.5 s por época en F1/F2/F3 implican ≈22 min para 50 épocas F1 y ≈84 min para 50 épocas en los tres cortes. Son extrapolaciones de corridas históricas con carga variable. El benchmark de fase 08 de E16 midió 31.4 ms para batch 1 y 577.2 ms para batch 32 en CPU. El entorno local usa PyTorch CPU y no detectó CUDA. Medir 1–2 épocas completas por arquitectura en el dispositivo objetivo antes de presupuestar GPU, especialmente para ConvLSTM de 12 horas y 64 canales. [Benchmark E16](../../.local-runs/phase08/benchmark/E16.json)

| Orden | Línea e hipótesis | Comparación y control | Puerta |
|---|---|---|---|
| 1 | A. Duración y optimización | E04 histórico 25 OneCycle como referencia. Reproducir trayectoria y registrar posiciones 16/25/50 con plan común y estados del optimizador. Continuar desde 25 con tasa de cola predefinida. Comparar por separado un OneCycle de horizonte 50 y registrar su época 25 para medir el efecto del scheduler. Igual anchura, pérdida, batch, seed, regularización y datos. | Iniciar F1 semilla 0. Registrar pérdida media de época en ajuste, LR y Skill oficial, seleccionar con corte interno. Confirmar F2/F3 si aparece señal útil o mejora en viento. |
| 2 | B. EOF neuronal y DeepESD | Comparar Ridge EOF, MLP y encoder CNN con el mismo EOF. Empezar rank 64 y contrastar 128 si el diagnóstico de compresión lo justifica. DeepESD usa encoder convolucional sobre dominio completo y decoder denso o factorizado. Control con decoder convolucional local, mismo presupuesto de parámetros y regularización. | Evaluar reconstrucción de campo en unidades físicas y ganancia sobre Ridge, E04 y E16. El techo ideal no habilita por sí solo la promoción. |
| 3 | D. Especialización U/V | Comparar red multisalida y cabezal U/V con normalización vectorial común. Ablacionar pendientes del DEM en dos escalas, su proyección a favor y transversal al viento GFS, y pérdidas de velocidad y dirección de forma incremental. En calma, reducir o enmascarar el término angular con umbral fijado en ajuste. | Priorizar mejora de U/V oficial, viento intenso y ángulo, y cotejar Skill final al combinar con RH/T de E16. |
| 4 | B/E. Híbrido global-local | Comparar baseline + CNN, baseline + EOF y baseline + EOF + CNN. Congelar la rama global para la primera ablación. Entrenar la rama local sobre residuos de predicciones globales temporales fuera de ajuste en prefijos crecientes. Reajustar la rama global en el prefijo completo, y evaluar los tres con mismos splits y cobertura efectiva, incluido el control CNN ajustado al mismo subconjunto local. | Exigir mejora pareada frente a ambos componentes y medir por variable y periodo cuánto añade cada rama. |
| 5 | C. Contexto espacio-temporal | Comparar ConvLSTM y CNN temporal con 3/6/12 horas causales, máscaras de disponibilidad y 32 canales iniciales. Escalar a 64 si tiempos y memoria lo permiten. Usar las mismas entradas y horizonte actual en ambos. | Parear ventanas por dato disponible y reportar costo, Skill y viento. GFS futuro requiere reglas, disponibilidad y emisión verificados. |
| 6 | A/E. Capacidad, estabilidad y mezcla | Variar una condición por vez: ancho, profundidad, pérdida normalizada por denominadores oficiales, decay, EMA y selección por Skill oficial en validación interna. Comparar tres semillas de finalistas cuando alcance el presupuesto. Para nuevos pesos de mezcla, ajustar en cortes anteriores y reportar en un bloque distinto. | Medir estabilidad y costo en F1–F3. Mantener miembros complementarios si la mezcla aporta una mejora respaldada. |

QUICK verifica formas, máscaras, finitud y recarga. Para cribar rendimiento, usar un presupuesto de 25 épocas y revisar en 15 y 25. Antes de 25, interrumpir por fallos, OOM o presupuesto excedido, con registro del motivo. A las 25, extender hasta 50 si aún mejora el Skill interno o hay señal consistente por variable. Mantener la política fija durante la evaluación y reservar un bloque interno de cada prefijo para hiperparámetros y checkpoints, sin ajustar sobre el bloque que informa la mejora. Los candidatos pueden usar GPU verificada con datos permitidos. La matriz queda pendiente de revisión del equipo.

## Referencias para la matriz

- Carhuancho et al. usaron tres tiempos GFS t−2, t−1 y t sobre 17×13, una rama estática de elevación y capas ConvLSTM. Fusionaron ramas y produjeron RH/T/U/V en 70×35 para t, t+1 y t+2 mediante una salida convolucional 3D. Evaluaron grupos a partir de 15 variables y destacaron G2 de cuatro variables. La matriz del reto adapta esa idea a las entradas oficiales, ventanas 3/6/12, objetivo residual a t y control CNN con el mismo contexto. La reproducción del artículo implicaría su arquitectura, su configuración de múltiples horizontes y sus datos y particiones originales. [Artículo](https://www.sciencedirect.com/science/article/pii/S2666544125000395) · [Texto depositado por un autor](https://www.researchgate.net/publication/393680269_Generating_High-Resolution_Climate_Data_in_the_Andes_using_Artificial_Intelligence_A_Lightweight_Alternative_to_the_WRF_Model)
- DeepESD aporta el precedente de extraer patrones de escala sinóptica con convoluciones y mapear la representación a las celdas de salida. El reto adapta el decoder al campo WRF de cuatro variables con un presupuesto comparable de parámetros. [Baño-Medina et al.](https://gmd.copernicus.org/articles/15/6747/2022/index.html)
- TerraWind modela relaciones viento–terreno y entre estaciones, con U/V como objetivos continuos. Se traslada la formulación vectorial y se usan solo celdas y terreno oficial. [TerraWind](https://agupubs.onlinelibrary.wiley.com/doi/abs/10.1029/2024GL112124)
- TCWDM combina un módulo de aumento de resolución con otro de terreno. Motiva una ablación de fusión topográfica ligera y sin transferencia de pesos. [TCWDM](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2024JH000147)
- Direction-Informed incorpora normalización por magnitud, pérdida direccional y derivadas del terreno. Se propone ensayar esos elementos de forma separada con el DEM y U/V oficiales, sin imponer ecuaciones que requieran variables ausentes. [Direction-Informed Deep Learning](https://agupubs.onlinelibrary.wiley.com/doi/abs/10.1029/2025EA004991)

## Segunda sesión

El equipo aprobó técnicamente la primera sesión y autorizó las pruebas de desarrollo de 08B. E16 sigue como respaldo, con Skill público comunicado de 0.45773. Se verificaron de nuevo las 43 entradas del respaldo local. La media uniforme de los cuatro bundles mejora +0.00408 en promedio y sus IC95 % de bloques de tres días son positivos en F1–F3. La magnitud deja abierta la brecha competitiva. Las curvas históricas muestran deterioro tardío, con atribución aún indeterminada entre sobreajuste, scheduler y capacidad. Los 128 EOF conjuntos U/V explican más del 80 % en los tres prefijos históricos. Ridge EOF64 supera a Ridge residual completo en los cuatro cortes y destaca en viento intenso de F3. Kernel Ridge residual supera al baseline estadístico en los cuatro cortes. Ambos quedan debajo de E16 en F1–F3. La reconstrucción ideal usa las proyecciones de WRF real y mide solo la capacidad de representación.

### Controles cronológicos y configuraciones

En F1, F2 y F3 se reserva para seleccionar checkpoints el tramo cronológico que empieza el día 16 del mes anterior al corte exterior. I1 usa el tramo interno del 1 al 15 de marzo y sigue siendo retrospectivo. El ajuste de EOF, climatologías, escalas y residuos termina antes de la validación interna. Las métricas exteriores usan el checkpoint elegido por Skill oficial interno. Los controles Ridge pareados usan el mismo subconjunto que el modelo neuronal. Las referencias archivadas conservan su prefijo histórico completo. E04 histórico se reproduce por separado con prefijo completo y 25 épocas fijas, para cotejar la trayectoria antigua. Los extremos fijos de los E04 controlados permiten comparar las políticas a igual subconjunto, además de la selección interna.

Los modelos globales usan GFS nativo completo, tres horas causales exactas, máscaras y seno/coseno UTC. MLP usa una capa densa con GELU. CNN usa dos convoluciones de 24 y 16 canales con stride 2 y un cabezal denso que mezcla posiciones. La primera matriz usa latente 128, rangos 64 y 128, y evalúa EOF de RH/T/U/V y EOF conjunto U/V. El cabezal U/V completa RH/T con el baseline en su evaluación individual. La prueba de mezcla usa RH/T de E16. La pérdida de coeficientes divide cada modo por su desviación de ajuste, dando mayor peso relativo a modos de menor varianza. La pérdida de campo reconstruye el residuo en unidades físicas y normaliza cada variable por el denominador fijo de Skill. Sus gradientes ponderan el subespacio EOF de forma distinta. La proyección de etiquetas exteriores sirve para medir error ideal y error de coeficientes. La predicción solo recibe GFS, máscara y hora.

DeepESD original usa tres convoluciones de 50, 25 y 10 canales para temperatura, con un canal final para precipitación. La salida densa por punto terrestre parametriza distribuciones diarias gaussiana y Bernoulli–gamma, respectivamente. El piloto usa dos convoluciones, un decoder denso de rango 12 aprendido con MSE residual y salida horaria determinista RH/T/U/V. El control local comparte entradas, objetivos, regularización y rango de parámetros. Sus tres convoluciones nativas y la interpolación geográfica limitan el campo receptivo. E04 responde a una pregunta adicional y conserva su preprocesamiento histórico. [Baño-Medina et al.](https://gmd.copernicus.org/articles/15/6747/2022/index.html) · [Configuración](../../experiments/configs/phase08b_neural.json)

### Entorno y reproducción

Intel Core i7-8650U, Intel UHD Graphics 620, PyTorch 2.15.0+cpu, Python 3.15.2, cuatro hilos de cómputo y uno de interoperabilidad. CUDA no está disponible y `nvidia-smi` no está instalado. La muestra de memoria del host fue 15.88 GiB físicos y 4.06 GiB disponibles. Se midió una época completa de perfil antes del cribado. El pico se refiere a RAM del proceso. [Perfiles locales](../../.local-runs/)

| Arquitectura F1 | Parámetros | Ajuste de una época (s) | Con validación (s) | Pico RAM (GB) |
|---|---:|---:|---:|---:|
| MLP EOF64 | 348480 | 0.09 | 0.20 | 0.82 |
| CNN EOF64 | 56072 | 0.13 | 0.24 | 0.80 |
| DeepESD | 176764 | 0.16 | 0.28 | 0.82 |
| CNN local pareada | 174092 | 4.33 | 5.12 | 0.75 |
| E04 | 143956 | 9.94 | 11.75 | 0.85 |

Los perfiles local y E04 incluyen la carga concurrente observada. Los segundos por época en corridas completas se informan por separado y varían con la carga.

En una GPU compatible, incluido un notebook privado de Kaggle autorizado para esos datos, usar el PyTorch con CUDA del entorno y verificar `torch.cuda.is_available()`. Ejecutar desde la raíz con `PYTHONPATH=src` en Linux, `--device cuda`, `--data` apuntando solo a los NPZ oficiales y `--out` en un directorio nuevo de trabajo privado. Por ejemplo, en Kaggle usar `/kaggle/working/phase08b-f1-cnn64` como salida. Medir primero `--benchmark` en ese dispositivo. La matriz puede ejecutarse con el PyTorch y NumPy del entorno sin instalar el paquete del repositorio. Se registran dispositivo, versión CUDA, pico VRAM y tiempos. La paridad Windows/Kaggle queda pendiente de medición.

```bash
PYTHONPATH=src python experiments/phase08b_neural.py --model cnn --fold F1 --rank 64 --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/phase08b-f1-cnn64-profile --benchmark
PYTHONPATH=src python experiments/phase08b_neural.py --model cnn --fold F1 --rank 64 --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/phase08b-f1-cnn64
```

```powershell
.venv/Scripts/python.exe experiments/phase08b.py --blend-only --out .local-runs/phase08b-s2-blends
.venv/Scripts/python.exe experiments/phase08b_neural.py --model mlp --fold F1 --rank 64 --out .local-runs/repeat-f1-mlp
.venv/Scripts/python.exe experiments/phase08b_neural.py --model cnn --fold F1 --rank 128 --uv --out .local-runs/repeat-f1-uv
.venv/Scripts/python.exe experiments/phase08b_neural.py --model mlp --loss field --out .local-runs/repeat-f1-field
.venv/Scripts/python.exe experiments/phase08b_neural.py --model e04 --historical --out .local-runs/repeat-e04-historical
.venv/Scripts/python.exe experiments/phase08b_neural.py --model e04 --policy tail --epochs 50 --out .local-runs/repeat-e04-tail
.venv/Scripts/python.exe experiments/phase08b_neural.py --model e04 --policy cycle50 --epochs 50 --out .local-runs/repeat-e04-cycle50
```

La política de cola encadena 25 épocas OneCycleLR de E04 y continúa desde el mismo estado de AdamW con LR fijo de 0.0001. El tercer brazo planifica OneCycleLR para 50 desde la inicialización. La comparación controlada comparte semilla 0, batch 32, ancho 64, pérdida MSE, optimizador y datos. Se guardan pesos, optimizador y scheduler en épocas 25 y 50 cuando se alcanzan.

### Complementariedad fija de controles

El control `fixed_full` promedia E16, ensemble de cuatro, Ridge EOF64 y Kernel Ridge residual con 25 % cada uno. El mismo promedio aplicado solo a U/V conserva RH/T de E16. Los controles por pares usan 50 % por miembro en U/V. Los pesos se fijaron antes de ejecutar.

| Mezcla | Skill F1 | Skill F2 | Skill F3 | ΔSkill medio vs. E16 |
|---|---:|---:|---:|---:|
| E16 | 0.525182 | 0.430870 | 0.462553 | 0 |
| Cuatro bundles | 0.528633 | 0.433459 | 0.468752 | +0.00408 |
| Promedio fijo completo | 0.530740 | 0.433061 | 0.477067 | +0.00742 |
| Promedio fijo U/V | 0.530177 | 0.434137 | 0.470364 | +0.00536 |
| U/V E16 + cuatro bundles | 0.526918 | 0.431688 | 0.464784 | +0.00160 |
| U/V E16 + Ridge EOF64 | 0.525923 | 0.432251 | 0.468679 | +0.00275 |
| U/V E16 + Kernel residual | 0.527778 | 0.430674 | 0.463511 | +0.00112 |

El IC95 % de tres días para el promedio fijo U/V tiene límites inferiores de +0.00336/+0.00176/+0.00592. El del promedio completo cruza cero en F2. El RMSE U/V del promedio fijo baja a 1.475/1.305, 1.722/1.577 y 1.601/1.429 m/s en F1–F3, frente a 1.503/1.325, 1.732/1.596 y 1.645/1.459 de E16. En viento intenso, el mejor par U/V de F3 de esta matriz incluye a Ridge EOF64 y baja de 3.026/2.192 a 2.875/2.057 m/s. Su IC en Skill incluye cero en F1 y F2. Kernel residual empeora viento intenso de F2 y F3 cuando reemplaza la mitad del viento de E16. La correlación de errores U/V con E16 varía entre 0.817 y 0.871 para Ridge EOF, 0.893 y 0.948 para Kernel y 0.989 y 0.994 para el ensemble de cuatro. [F1](../../.local-runs/phase08b-s2-blends/F1.json) · [F2](../../.local-runs/phase08b-s2-blends/F2.json) · [F3](../../.local-runs/phase08b-s2-blends/F3.json)

### Reproducción E04 de 25 épocas

En el prefijo histórico F1 se reprodujeron exactamente los cuatro RMSE de todas las horas de la época 25 tras recargar el checkpoint en otro proceso. Los RMSE RH/T/U/V son 8.002927, 0.881198, 1.590692 y 1.379091. El chequeo cubrió pesos, presencia del estado de AdamW y número de pasos del scheduler. El Skill oficial alcanzó 0.51924 en la época 20 y terminó en 0.51746 en la época 25 fijada de antemano. La curva se usa como diagnóstico de reproducción. [Cotejo](../../.local-runs/phase08b-s2-e04-historical/verification.json) · [Trayectoria](../../.local-runs/phase08b-s2-e04-historical/epochs.jsonl)

En el prefijo controlado F1, el brazo OneCycle 25 más cola fija conserva AdamW y cambia a LR 0.0001 en la época 26. La pérdida media de ajuste baja de 0.56549 a 0.54301 entre las épocas 25 y 50. En ese intervalo el Skill interno va de 0.44252 a 0.44165 y el exterior de 0.50347 a 0.50332. Su máximo interno ocurre en la época 14 (0.44509). El checkpoint seleccionado allí obtiene 0.49530 fuera del prefijo. Este control mide la prolongación bajo la política de cola fijada, con un cambio exterior de −0.00015. No se infiere una ventaja por más épocas. La corrida tardó 879 s y usó 1.03 GB de RAM. [Trayectoria y LR](../../.local-runs/phase08b-s2-e04-tail/epochs.jsonl) · [Evaluación](../../.local-runs/phase08b-s2-e04-tail/report.json)

OneCycle planificado para 50 alcanzó su máximo interno en la época 20 (0.44882), con Skill exterior de 0.50395 al recargar ese checkpoint. En las épocas fijas 25 y 50 obtuvo 0.50333 y 0.50079 en el exterior. Su Skill interno cayó de 0.44643 a 0.44052 mientras la pérdida media bajó de 0.59198 a 0.47272. Frente a OneCycle 25 más cola, el cambio de horizonte mejora el checkpoint elegido por validación interna en +0.00865, pero cambia el Skill exterior −0.00015 en la época 25 y −0.00253 en la época 50. En viento intenso, el checkpoint seleccionado de OneCycle 50 obtiene 3.062/2.342 m/s frente a 2.914/2.292 de la cola fija. El efecto depende de la política de selección y la variable. Las curvas apoyan deterioro tardío, con capacidad sin aislar y evidencia de optimización limitada a F1 semilla 0. OneCycle 50 tardó 533 s y usó 1.07 GB de RAM. La carga concurrente fue menor que durante la cola fija. Se recargaron los cuatro estados 25/50 y se cotejaron los pasos de scheduler y los estados de AdamW. [Curvas E04](../../.local-runs/phase08b-s2-review/curvas-e04.png) · [Trayectoria OneCycle 50](../../.local-runs/phase08b-s2-e04-cycle50/epochs.jsonl) · [Evaluación](../../.local-runs/phase08b-s2-e04-cycle50/report.json)

### Cribado neuronal y controles pareados

Skill oficial exterior, semilla 0, latente 128 y presupuesto de 25 épocas. Los prefijos reducidos tienen 642, 1.262, 1.880 y 288 horas para F1, F2, F3 e I1. Las referencias archivadas de E04 y E16 (sección E) usan los prefijos completos. I1 se solapa con la validación interna de F1 y es un control retrospectivo. [Curvas internas](../../.local-runs/phase08b-s2-review/curvas-neuronales.png) · [Registro y JSON por corrida](../../experiments/registry.csv)

| Modelo | F1 | F2 | F3 | I1 |
|---|---:|---:|---:|---:|
| Baseline estadístico pareado | 0.46864 | 0.33211 | 0.27869 | 0.37602 |
| Ridge residual completo pareado | 0.41987 | 0.32969 | 0.34259 | 0.32149 |
| Ridge EOF64 RH/T/U/V pareado | 0.43945 | 0.35144 | 0.36157 | 0.33433 |
| Ridge EOF128 RH/T/U/V pareado | 0.42935 | 0.34155 | 0.35396 | 0.32471 |
| Ridge EOF64 U/V pareado | 0.44906 | 0.32382 | 0.29407 | 0.36691 |
| Ridge EOF128 U/V pareado | 0.44243 | 0.31820 | 0.28823 | 0.35964 |
| MLP EOF64, pérdida de coeficientes | 0.47419 | 0.34153 | 0.37085 | 0.40531 |
| MLP EOF128, pérdida de coeficientes | 0.47205 | 0.33422 | 0.28188 | 0.37673 |
| CNN EOF64 | 0.47911 | 0.36919 | 0.36713 | 0.41678 |
| CNN EOF128 | 0.47902 | 0.36329 | 0.37023 | 0.41232 |
| CNN EOF64 U/V | 0.48021 | 0.34005 | 0.31359 | 0.40051 |
| CNN EOF128 U/V | 0.48044 | 0.33999 | 0.31294 | 0.40083 |
| MLP EOF64, pérdida de campo | 0.48882 | 0.36724 | 0.40122 | 0.42062 |
| DeepESD piloto | 0.48085 | 0.34808 | 0.37798 | 0.40394 |
| CNN local pareada | 0.49213 | 0.37208 | 0.36700 | 0.41194 |

La pérdida de campo mejora al MLP de coeficientes con 64 modos en los cuatro cortes. En F3, pasa de 0.37085 a 0.40122 y reduce ambos RMSE de viento. El salto de 64 a 128 mejora la reconstrucción ideal, pero el MLP de coeficientes pierde en los cuatro cortes y cae a 0.28188 en F3. La CNN de 128 gana solo en F3 frente a la de 64. En F1 el latente 256 cambia el Skill de CNN EOF64 de 0.47911 a 0.48069 y el MLP con pérdida de campo de 0.48882 a 0.48974. El presupuesto extra aporta poco en ese corte. [CNN latente 256](../../.local-runs/phase08b-s2-F1-cnn-64-w256/report.json) · [MLP latente 256](../../.local-runs/phase08b-s2-F1-mlp-field-w256/report.json)

En la CNN EOF64 de semilla 0, la pérdida de ajuste cae entre la primera y la última época en todos los cortes. Los máximos internos están en épocas 7/5/7/8 y el Skill interno baja 0.03758/0.02117/0.03908/0.02807 desde esos máximos hasta 25. El patrón, bajo LR constante, es compatible con sobreajuste de esos modelos. La prueba de ancho y el comportamiento desigual del rango EOF dejan la atribución de límites de capacidad abierta.

| CNN EOF64 | Skill semilla 0 | Skill semilla 1 | Skill semilla 2 | Épocas seleccionadas 0/1/2 |
|---|---:|---:|---:|---|
| F1 | 0.47911 | 0.48022 | 0.48120 | 7/7/5 |
| F2 | 0.36919 | 0.36160 | 0.35917 | 5/4/4 |
| F3 | 0.36713 | 0.34695 | 0.36609 | 7/7/5 |
| I1 | 0.41678 | 0.40437 | 0.40137 | 8/9/10 |

El MLP EOF64 de coeficientes obtiene 0.47419/0.47629/0.47704 en F1 en épocas 24/18/20. F3 es el más sensible a la semilla en CNN EOF64 y contiene una corrida que queda por debajo de Ridge EOF64 pareado. Los resultados U/V, DeepESD y pérdida de campo usan semilla 0.

| Corte MLP EOF64 campo | Época | RMSE ideal U/V | RMSE real U/V | RMSE intenso U/V | RMSE coeficientes agregado |
|---|---:|---:|---:|---:|---:|
| F1 | 16 | 1.234/1.091 | 1.574/1.369 | 3.059/2.373 | 7.701 |
| F2 | 20 | 1.441/1.352 | 1.829/1.667 | 3.471/3.276 | 10.259 |
| F3 | 25 | 1.240/1.154 | 1.759/1.621 | 3.104/2.286 | 9.982 |
| I1 | 18 | 1.404/1.320 | 1.703/1.533 | 3.429/2.580 | 8.127 |

Los RMSE de campo están en m/s. Los errores de coeficientes se desestandarizan a la escala EOF del fold y se agregan como raíz de la media de sus cuadrados. Los informes conservan RMSE ideal y predictivo por variable, error por modo, sesgo, dirección, viento intenso, cobertura y tiempos. La separación entre ideal y real sigue siendo sustancial. La CNN U/V mezclada 50/50 con viento E16 baja el Skill en los tres cortes a 0.52471/0.42849/0.46128 con 64 modos. La variante de 128 obtiene 0.52486/0.42803/0.46004. En F2, el IC de tres días de 128 es negativo. [F1 MLP campo](../../.local-runs/phase08b-s2-F1-mlp-field/report.json) · [F2 MLP campo](../../.local-runs/phase08b-s2-F2-mlp-field/report.json) · [F3 MLP campo](../../.local-runs/phase08b-s2-F3-mlp-field/report.json) · [I1 MLP campo](../../.local-runs/phase08b-s2-I1-mlp-field/report.json) · [Mezclas neuronales](../../.local-runs/phase08b-s2-uv-mix/)

DeepESD supera a Ridge residual completo en los cuatro cortes y a la CNN local pareada en F3. En F3 reduce el RMSE U/V intenso de 3.414/2.860 a 3.096/2.422 m/s frente a la CNN local, pero el MLP EOF64 con pérdida de campo tiene más Skill y menor error V intenso. En F1 y F2 DeepESD pierde Skill frente a la CNN local. En I1 ambos quedan por debajo de CNN EOF64 y MLP EOF64 con pérdida de campo. El efecto global sobre viento depende del corte. El contexto global permite una corrección competitiva dentro del prefijo reducido, mientras E04 y E16 históricos siguen por delante en F1–F3.

El MLP EOF64 con pérdida de campo alcanzó su máximo interno en la época 25 de F3. Se amplió a 50 con la misma política. La época seleccionada pasó a 26 y el Skill interno máximo de 0.47230 a 0.47278. El Skill exterior bajó de 0.40122 a 0.39929 a pesar del pequeño aumento interno. No se promueve la extensión. [Curva de 50 épocas](../../.local-runs/phase08b-s2-F3-mlp-field-50/epochs.jsonl) · [Evaluación](../../.local-runs/phase08b-s2-F3-mlp-field-50/report.json)

Los picos de RAM en el cribado fueron 0.71–1.28 GB para MLP, 0.71–1.25 GB para CNN EOF, 0.67–1.17 GB para DeepESD y 0.69–1.26 GB para el control local. Las medianas con validación variaron por tamaño de corte y carga concurrente. En F1 fueron 0.31 s para MLP EOF64, 0.42 s para CNN EOF64, 1.19 s para DeepESD y 5.16 s para la CNN local. En F3 fueron 2.24, 3.68, 6.82 y 13.89 s, respectivamente. Los tiempos y tamaños de cada corrida están en el registro y los JSON.

### Piloto global-local en F3

La mejora de Ridge EOF64 en viento intenso de F3 motivó un piloto retrospectivo de `Y_pred = B_stat + R_global + R_local`. Se añaden solo correcciones U/V. La rama global utiliza Ridge EOF64 de los cuatro residuos y conserva sus dos salidas de viento. La rama local de 23.490 parámetros recibe GFS causal, máscaras y hora. Se ajusta sobre `WRF − B_stat − R_global` con pronósticos de tres prefijos crecientes. El control local usa `WRF − B_stat` de esos mismos prefijos y comparte filas, arquitectura, escala, optimizador y semilla.

Los prefijos terminan el 15 de marzo, 15 de abril y 30 de abril, y producen 620, 258 y 360 horas fuera de ajuste. La rama local ajusta sobre esas 1.238 horas efectivas. Se compara una rama global reajustada con 1.880 horas previas al bloque interno y un control global con las 1.238 horas efectivas. Los checkpoints locales se eligen en la validación interna F3. [Configuración](../../experiments/configs/phase08b_neural.json) · [Resultados, curvas y costo](../../.local-runs/phase08b-s2-F3-hybrid/report.json)

| Control F3 | Skill oficial | RMSE U/V (m/s) | RMSE intenso U/V (m/s) |
|---|---:|---|---|
| Baseline | 0.27869 | 1.972/1.769 | 3.940/3.318 |
| Global con prefijo completo | 0.29517 | 1.887/1.698 | 3.111/2.319 |
| Global con subconjunto efectivo | 0.29901 | 1.986/1.720 | 3.350/2.393 |
| Local con errores de baseline | 0.29551 | 1.885/1.697 | 3.473/2.796 |
| Global-local | 0.29697 | 1.865/1.700 | 3.144/2.296 |

El híbrido mejora +0.00180 al global de prefijo completo, con IC95 % de tres días [0.00026, 0.00297]. El intervalo frente al local incluye cero [-0.01099, 0.01258] y el Skill queda por debajo del global ajustado al subconjunto efectivo. El viento U intenso empeora frente al global de prefijo completo mientras V intenso mejora. El máximo interno del híbrido fue en la época 1 de las 25 ejecutadas. El global reajustado difiere del global temporal en las mismas filas de ajuste con RMSE U/V de 0.976/0.865 m/s y sesgo de +0.084/−0.043 m/s. Esta diferencia cuantifica el desajuste que enfrenta la rama local entre entrenamiento y uso. La corrida duró 229 s con 1.52 GB RAM, incluidos 38 s de preparación. El perfil de una época midió 4.65 s para el control local y 4.53 s para el híbrido.

```powershell
.venv/Scripts/python.exe experiments/phase08b_neural_mix.py --out .local-runs/repeat-uv-mix
.venv/Scripts/python.exe experiments/phase08b_hybrid.py --benchmark --out .local-runs/repeat-hybrid-bench
.venv/Scripts/python.exe experiments/phase08b_hybrid.py --out .local-runs/repeat-f3-hybrid
```

La reproducción de las mezclas neuronales requiere las salidas U/V de ambas dimensiones en los directorios F1–F3 registrados. Los artefactos y las predicciones quedan en el espacio local.

### Revisión del equipo

1. Conservar E16 como respaldo y llevar el promedio fijo U/V a una confirmación temporal. Es la mezcla estadística con IC positivo en los tres cortes que preserva RH/T. Las ganancias actuales quedan por debajo de los objetivos competitivos +0.015 y +0.030.
2. Priorizar un cabezal de viento con pérdida sobre campo y usar Ridge EOF64 como control de viento intenso. El MLP de campo aporta evidencia a favor del objetivo físico. La CNN especializada en coeficientes pierde al mezclar con E16, por lo que el objetivo y el modo de entrenamiento son las siguientes variables que interesa aislar.
3. Mantener el híbrido como piloto. Para volver a probarlo, exigir mejora pareada frente a local y global bajo el mismo subconjunto efectivo y medir el cambio entre pronósticos temporales y reajustados. El primer piloto favorece exprimir el control global antes de aumentar capacidad local.
4. Evaluar ConvLSTM con una CNN temporal de ventanas causales, máscaras y horizonte idénticos si el perfil GPU permite un cribado comparable. Los modelos de esta sesión demuestran señal global y sensibilidad al corte, pero no identifican la contribución recurrente. La evaluación queda en 08B para revisión técnica.

Pasaron 20 pruebas unitarias, autocontroles sintéticos de EOF, Ridge y reconstrucción, y el cotejo de los 43 hashes del respaldo E16. El registro añade 113 entradas de corridas, métricas por control, endpoints y perfiles. Junio final y test quedaron fuera de estas mediciones. Sin envíos nuevos a Kaggle.
## Tercera sesión — Reajuste cronológico, viento y ventanas causales

La segunda sesión queda aprobada técnicamente. Se localizaron los archivos de configuración y de resultados de las 113 entradas registradas y se cotejaron las 43 entradas SHA-256 de la copia congelada. E16 50/50 conserva el envío con Skill público comunicado de **0.45773**. El cotejo autenticado de Kaggle sigue pendiente. [Respaldo local](../../.local-runs/phase08b-03/e16-frozen/freeze.sha256)

La mezcla heterogénea completa ganó **+0.00742** de Skill medio frente al E16 histórico. La especializada en U/V ganó **+0.00536** y sus IC95 % pareados, con bloques de tres días, fueron positivos en F1, F2 y F3. Ridge EOF presentó errores menos correlacionados con E16. Estos incrementos quedan por debajo de +0.015 y +0.030. [Resultados por fold](#complementariedad-fija-de-controles)

La trayectoria E04 a 50 épocas carece de ventaja consistente. Cambiar el horizonte de OneCycleLR cambia qué checkpoint se selecciona. La pérdida de campo benefició al MLP EOF64 en los cuatro cortes. Pasar a 128 modos dio resultados mixtos y perjudicó al MLP de coeficientes. DeepESD obtuvo resultados mixtos y el piloto global-local quedó por debajo de uno de sus controles globales. Las redes nuevas de sesión 2 usaron prefijos reducidos y las referencias históricas prefijos completos. El tamaño de ajuste impide atribuir las diferencias exteriores solo a la arquitectura. [Curvas, resultados negativos y tamaños](#segunda-sesión)

### Protocolo de reajuste

El runner usa los tramos internos ya establecidos. Los tamaños reducido/completo son 642/903, 1262/1520 y 1880/2239 para F1–F3. E04/W00, calibrado, dilatado y U-Net mantienen configuración fija y seleccionan época por Skill oficial interno, con presupuesto OneCycle de 25 épocas. Los modelos de viento seleccionan por la contribución oficial normalizada de U/V, equivalente a maximizar Skill con RH/T fijos. En el reajuste se regeneran las escalas, climatologías, residuos y bases EOF con todo el prefijo exterior. Se reinician pesos y optimizador, conservando la semilla, la época elegida y el horizonte nominal de 25 épocas para recalcular OneCycleLR según los nuevos pasos por época. El MLP usa LR constante y pérdida de campo. Ridge EOF64 prueba 0.03, 0.10 y 0.30 por fila en el tramo interno. Ridge fijo 0.10 y Kernel residual fijo 0.01 preservan la definición de A–C. Se calculan métricas exteriores después de congelar decisiones. Las etiquetas exteriores quedan fuera de la API de reajuste.

| Combinación | E04 | Calibrado | Dilatada | U-Net | Ridge EOF64 | Kernel |
|---|---:|---:|---:|---:|---:|---:|
| E16 | 50 % | 50 % | 0 % | 0 % | 0 % | 0 % |
| A, cuatro redes | 25 % | 25 % | 25 % | 25 % | 0 % | 0 % |
| B, completa | 18.75 % | 18.75 % | 6.25 % | 6.25 % | 25 % | 25 % |
| C, RH/T | 50 % | 50 % | 0 % | 0 % | 0 % | 0 % |
| C, U/V | 18.75 % | 18.75 % | 6.25 % | 6.25 % | 25 % | 25 % |

Cada combinación reutiliza una predicción por red y corte. El runner coteja fechas, forma, hashes, fold y semilla antes de mezclar. Registra RMSE global U/V, velocidad, dirección, viento fuerte con P90 del prefijo, Skill agregado y bootstrap pareado de uno y tres días contra el E16 reajustado. Los candidatos especializados se puntúan con RH/T del baseline y, en el análisis de mezcla, con RH/T de E16 y reemplazo U/V de 50 % o 100 %.

### Viento y recurrencia

W01 usa el encoder E04, el mismo ancho del decoder y una última proyección exclusiva U/V. W02 pondera los residuos en campo físico por los denominadores oficiales. W03 usa MSE sobre el residuo centrado por componente con una escala cuadrática común U/V. W01–W03 tienen 143.826 parámetros, frente a 143.956 de W00. Las pérdidas alternativas prueban rapidez, ángulo ponderado por rapidez y RMSE normalizado con estabilizadores en calma. Su evaluación queda después del control W02.

TC03/06/12 y CL03/06 reciben campos GFS causales, diferencia entre lags contiguos disponibles, antigüedad en horas respecto al objetivo, máscara exacta y seno/coseno UTC. Las ventanas usan sellos horarios y conservan todas las horas objetivo. La CNN concatena lags. La ConvLSTM actualiza el estado solo con un registro disponible y dispone de 32 canales ocultos. La proyección espacial y el decoder de viento son comunes. La ausencia de un lag se codifica explícitamente, incluso tras huecos de varios días.

Carhuancho et al. usan una rama meteorológica con varias ConvLSTM2D, normalización por lotes y sobremuestreo progresivo, más una CNN de elevación. Fusionan ambas ramas, aplican recurrencia adicional y generan cuatro variables para tres instantes con Conv3D. Esta adaptación usa una celda recurrente en la grilla GFS, proyección geográfica E04 y una salida residual U/V en un solo instante. Sirve para aislar la recurrencia frente a la CNN temporal con las mismas entradas. [Artículo, sección 4 y figura 4](https://doi.org/10.1016/j.aiig.2025.100143)

### Ejecución en GPU

PyTorch local 2.15.0+cpu, CUDA no disponible. En Kaggle privado, ejecutar desde una copia del repositorio con la rama actual de experimentos y apuntar a los NPZ oficiales adjuntos. El runner soporta GPU y limita el desarrollo a 2.599 etiquetas previas al holdout. Usar una carpeta nueva por semilla. Los perfiles son de una época de ajuste y solo sirven para dimensionar recursos. El presupuesto completo de selección sigue siendo 25 épocas.

```bash
export PYTHONPATH=src
python experiments/phase08b_refit.py --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/08b-profile --benchmark --models E04 W02 TC03 TC06 CL03 CL06
python experiments/phase08b_refit.py --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/08b-s3 --models E04 calibrated W01 W02 W03 TC03 TC06 TC12 CL03 CL06 --folds F1 F2 F3
python experiments/phase08b_refit.py --device cuda --data "$COMPETITION_DATA" --out /kaggle/working/08b-s3 --models dilated unet ridge_eof kernel_residual ridge_selected MLP64 --folds F1 F2 F3 --mix
```

Comparar primero W01–W03 y W00 a capacidad pareja. Confirmar en F1–F3 y con semillas adicionales cualquier candidato que supere el mejor control comparable. Evaluar luego el aporte temporal frente a W02 y la recurrencia frente a TC a igual ventana. Tras identificar el mejor predictor de viento, queda pendiente aislar DEM, elevación relativa por escala, pendientes físicas y proyecciones longitudinal/transversal. Las proyecciones describen la geometría del relieve respecto al viento GFS y se neutralizan cerca de calma. La evaluación de relieve corriente arriba y el piloto tabular quedan sujetos al presupuesto. E16 es el único candidato aprobado para el ajuste con 2.935 horas y conserva su notebook y configuración congelados. Junio final y test quedan fuera de la selección.

### Resultados de desarrollo disponibles

| Fold | MLP reducido sesión 2 | MLP reducido pareado | MLP reajustado | Ridge fijo | Ridge seleccionado | Kernel fijo |
|---|---:|---:|---:|---:|---:|---:|
| F1 | 0.48882 | 0.48806 | 0.50607 | 0.47779 | 0.49433 | 0.50239 |
| F2 | 0.36724 | 0.36784 | 0.39220 | 0.39506 | 0.40661 | 0.37966 |
| F3 | 0.40122 | 0.38655 | 0.44636 | 0.43296 | 0.43991 | 0.41422 |

El control reducido pareado usa el mismo runner, semilla y época congelada y recibe GFS previo al fold para armar ventanas, incluso en el tramo interno. La evaluación de la sesión 2 empleó otra secuencia de batches. [Control reproducible](../../.local-runs/phase08b-s3/matched.py)

Ridge seleccionó 0.30 en los tres tramos internos. IC95 % de tres días para el cambio frente a Ridge fijo 0.10: F1 [+0.01414, +0.02015], F2 [+0.00916, +0.01424], F3 [+0.00419, +0.00988]. El resultado mide el efecto de regularización a igual prefijo. [Bootstrap](../../.local-runs/phase08b-s3/ridge-paired.json)

| Perfil F1 | Parámetros | Ajuste por época (s) | Pico RAM del proceso (GB) |
|---|---:|---:|---:|
| CL03 | 205010 | 25.48 | 0.912 |
| CL06 | 205010 | 31.26 | 0.912 |
| E04 | 143956 | 21.76 | 0.800 |
| TC03 | 154194 | 16.86 | 0.810 |
| TC06 | 171474 | 16.52 | 0.841 |
| TC12 | 206034 | 17.36 | 0.912 |
| W01 | 143826 | 20.73 | 0.800 |
| W02 | 143826 | 18.40 | 0.800 |
| W03 | 143826 | 17.41 | 0.800 |

Estos perfiles incluyen carga concurrente y el pico de proceso puede arrastrar modelos previos. En F1, solo las 25 épocas de selección proyectan cerca de 7–13 minutos por modelo espacial a este ritmo. El reajuste añade trabajo sobre 903 horas y F2/F3 tienen prefijos mayores. El perfil de recurrencia mide costo, sin estimar su Skill exterior.

[Curvas MLP por fold](../../.local-runs/phase08b-s3/curvas-mlp64.png) · [Selección y reajuste locales](../../.local-runs/phase08b-s3/) · [Perfiles CPU](../../.local-runs/phase08b-s3-profile/)

En F1, el MLP reajustado obtuvo RMSE U/V de 1.527/1.331 m/s frente a 1.528/1.333 m/s de E04 reajustado. El Skill agregado quedó por debajo de E04, con IC95 % de tres días [-0.01460, -0.00209]. [Comparación pareada](../../.local-runs/phase08b-s3/F1/paired-vs-e04.json)

- F1 E04: época 18, Skill 0.51533, RMSE U/V 1.528/1.333 m/s. [Resultado](../../.local-runs/phase08b-s3/F1/E04/report.json)
- F1 W02: época 22, Skill 0.50211, RMSE U/V 1.502/1.322 m/s. [Resultado](../../.local-runs/phase08b-s3/F1/W02/report.json)
- F1 TC03 estaba en curso al redactar esta tabla. La cuarta sesión cotejó el reajuste y las predicciones exteriores guardados. [Resultados de la cuarta sesión](#cuarta-sesión--confirmación-vectorial-y-optimización-competitiva)

#### W02 en F1 con RH/T de E04

| Combinación | Skill | RMSE U/V (m/s) | RMSE rapidez (m/s) | RMSE dirección (°) | RMSE U/V intenso (m/s) | IC95 % ΔSkill |
|---|---:|---|---:|---:|---|---|
| E04 | 0.51533 | 1.528/1.333 | 1.360 | 33.52 | 2.799/2.276 | Referencia |
| W02 peso 0.5 | 0.52108 | 1.496/1.310 | 1.336 | 32.72 | 2.743/2.242 | [+0.00480, +0.00673] |
| W02 peso 1.0 | 0.51913 | 1.502/1.322 | 1.331 | 32.75 | 2.722/2.241 | [+0.00242, +0.00557] |

Los IC95 % usan bloques de tres días y comparan con E04 reajustado. El diagnóstico angular restringe velocidad observada al menos a la mediana de ajuste y excluye calma. [Diagnósticos completos](../../.local-runs/phase08b-s3/F1/wind-vs-e04.json) · [Curvas E04 y W02](../../.local-runs/phase08b-s3/curvas-viento-f1.png)

#### W02 en F1 con RH/T de E16

| Combinación | Skill | RMSE U/V (m/s) | RMSE rapidez (m/s) | RMSE dirección (°) | RMSE U/V intenso (m/s) | IC95 % ΔSkill |
|---|---:|---|---:|---:|---|---|
| E16 | 0.52136 | 1.514/1.321 | 1.352 | 33.33 | 2.808/2.273 | Referencia |
| W02 peso 0.5 | 0.52512 | 1.492/1.307 | 1.333 | 32.65 | 2.750/2.243 | [+0.00272, +0.00470] |
| W02 peso 1.0 | 0.52242 | 1.502/1.322 | 1.331 | 32.75 | 2.722/2.241 | [-0.00055, +0.00283] |

Los IC95 % usan bloques de tres días y comparan con E16 reajustado. El diagnóstico angular restringe velocidad observada al menos a la mediana de ajuste y excluye calma. [Diagnósticos completos](../../.local-runs/phase08b-s3/F1/wind-vs-e16.json) · [Curvas E04 y W02](../../.local-runs/phase08b-s3/curvas-viento-f1.png)
## Producción privada de B y C

Política congelada antes del entrenamiento. Dilatada usa la mediana de las épocas históricas 20/16/16 (16). U-Net usa la mediana de 20/17/13 (17). Se conserva OneCycleLR con horizonte de 25 épocas calculado sobre los lotes de 2.935 horas y se detiene al guardar el checkpoint fijado. Ambas conservan D0, ventana starter, ancho 64, anomalía peso uno, MSE normalizada, AdamW, lote 32 y semilla 0. Desarrollo 06B aporta las épocas. Junio final se usa solo como parte del ajuste definitivo. Test aporta únicamente predictores para inferencia.

Los seis miembros tienen igual orden RH, T, U, V y reconstruyen NHWC en unidades físicas. B pondera 0.1875 / 0.1875 / 0.0625 / 0.0625 / 0.25 / 0.25 en el orden E04, calibrado, dilatada, U-Net, Ridge EOF64, Kernel residual. C conserva RH/T de E16 y U/V de B. Los estadísticos usan el dominio oficial 17 × 13, 2.657 predictores con tres lags causales exactos, tres máscaras y seno/coseno UTC. Ridge usa 64 EOF y 0.10 × n. Kernel usa 0.01 × n y RBF con gamma 1/2657. Se regeneraron residuos, climatologías y EOF sobre las 2.935 horas. [Configuración congelada](../../experiments/configs/phase08b_production.json)

### Evidencia de desarrollo

| Protocolo | E16 | B | C |
|---|---:|---:|---:|
| Histórico F1 | 0.525182 | 0.530740 | 0.530177 |
| Histórico F2 | 0.430870 | 0.433061 | 0.434137 |
| Histórico F3 | 0.462553 | 0.477067 | 0.470364 |
| Reajuste cronológico F1 | 0.521357 | 0.530765 | 0.527205 |

En el protocolo histórico B gana +0.00742 de media y C +0.00536. En el reajuste comparable F1, B gana +0.009408 (IC95 % de tres días [+0.005960, +0.013380]) y C gana +0.005848 ([+0.003833, +0.007476]). Faltan los controles completos de F2–F3 para extender esa comparación. Los checkpoints de producción carecen de evaluación etiquetada. [Mezclas históricas](#complementariedad-fija-de-controles) · [Reajuste F1](../../.local-runs/phase08b-s3/F1/mixtures.json)

### Ejecución y entrega privada

1. Importar el notebook en Kaggle, adjuntar la competencia y seleccionar GPU si está disponible. Mantener la sesión privada. El notebook lleva el código y la configuración y no necesita Internet ni clonar el repositorio.
2. Fijar `MODE = "train"` y `CANDIDATE = "B"`. Si se dispone de los bundles E16 autorizados en una ruta accesible, fijar `FROZEN_E16` a su carpeta padre que contiene `E04/` y `calibrated/`. Sin esa ruta, train reproduce ambos miembros desde los datos oficiales y las diferencias de dispositivo pueden cambiar los pesos. Para recargar usar `MODE = "inference"` y `BUNDLES` con los artefactos ya ajustados. Usar una carpeta de salida nueva en cada ejecución.
3. Ejecutar todas las celdas. Ambos CSV, el informe y el manifiesto se guardan en `/kaggle/working/phase08b-output/`. `/kaggle/working/submission.csv` corresponde a `CANDIDATE`. Los bundles nuevos quedan en `/kaggle/working/phase08b-bundles/`.
4. Para repetir en local desde la raíz, con PowerShell:

```powershell
$env:PYTHONPATH = "src;experiments"
.venv/Scripts/python.exe experiments/phase08b_production.py --data data --bundles .local-runs/phase08b-production/bundles --frozen-e16 .local-runs/phase08/full --out .local-runs/phase08b-production/repeat --mode inference --candidate B
```

El modo train permite ajustar las redes si faltan. Tras un ajuste interrumpido, usar otra carpeta de bundles para el miembro sin informe de entrenamiento, conservando los completos. La tolerancia absoluta de recarga en el mismo entorno es 0.0005 unidades físicas en las sondas y 0.000501 en el CSV frente a la predicción completa. CPU/GPU y versiones de bibliotecas pueden cambiar pesos, bases EOF y redondeos.

Las bases v1.3 locales cotejadas exigen usar datos oficiales y una entrega reproducible. La consulta pública de Kaggle Rules y Data no devolvió contenido verificable. Sigue pendiente confirmar con acceso autenticado el cupo activo (cinco frente a diez), el cotejo externo de la versión de datos y el permiso para distribuir estadísticas derivadas. El material restringido se mantiene local. [Notebook](../../train/kaggle_submission_phase08b.ipynb) · [Runner](../../experiments/phase08b_production.py) · [Reglas y procedencia](08_final_evaluation.md#reglas-y-procedencia)

### Validación de producción local

B y C quedan preparados para envío. La ejecución de inferencia del notebook embebido se verificó en un proceso local limpio, sin importar el repositorio. Pasaron 20 pruebas, la prueba sintética de orientación y cobertura, y la validación real de ambos CSV. Cada archivo tiene 646.800 filas en 264 instantes de 2.450 celdas y sigue los IDs de la plantilla. No hay NaN ni infinitos. C conserva RH/T de E16 congelado exactamente a tres decimales y B/C tienen U/V idénticos. Se cotejaron de forma independiente todos los hashes del manifiesto. No hubo envíos ni publicación de artefactos.

| Candidato | SHA-256 |
|---|---|
| B | `a10ef842d234f038b7936f3417a09fcc21cf64f0a1b17e6a6dbc6504583a9def` |
| C | `7684d284cc5721382661469bd20b220a209dad45721896ec1b083066855e4d7a` |

Costo de ajuste CPU. Dilatada 815.3 s, U-Net 901.8 s y estadísticos 12.4 s. La desviación máxima observada en las sondas de recarga fue 0.000336 unidades físicas. E16 se leyó de su respaldo definitivo y los cuatro archivos de entrada coinciden con A01.

El efecto de cada miembro es el RMS del cambio en las horas oficiales al sustituir solo su predicción por la mezcla, con su peso fijo. Mide contribución efectiva en test sin etiquetas.

| Miembro | B RH / T / U / V | C RH / T / U / V |
|---|---:|---:|
| E04 | 0.6813 / 0.0638 / 0.0982 / 0.0826 | 1.0070 / 0.0985 / 0.0982 / 0.0826 |
| calibrated | 0.6339 / 0.0708 / 0.0943 / 0.0932 | 1.0070 / 0.0985 / 0.0943 / 0.0932 |
| dilated | 0.2188 / 0.0210 / 0.0356 / 0.0327 | 0.0000 / 0.0000 / 0.0356 / 0.0327 |
| unet | 0.2649 / 0.0231 / 0.0451 / 0.0384 | 0.0000 / 0.0000 / 0.0451 / 0.0384 |
| ridge_eof | 1.0591 / 0.0971 / 0.1656 / 0.1496 | 0.0000 / 0.0000 / 0.1656 / 0.1496 |
| kernel_residual | 1.0848 / 0.1107 / 0.1558 / 0.1326 | 0.0000 / 0.0000 / 0.1558 / 0.1326 |

[Informe estructural](../../.local-runs/phase08b-production/output/validation.json) · [Manifiesto](../../.local-runs/phase08b-production/output/manifest.sha256) · [Cotejo independiente](../../.local-runs/phase08b-production/independent_verification.json) · [CSV B](../../.local-runs/phase08b-production/output/submission_phase08b_B.csv) · [CSV C](../../.local-runs/phase08b-production/output/submission_phase08b_C.csv)

## Cuarta sesión — Confirmación vectorial y optimización competitiva

### Revisión aprobada y controles

Se aprueba técnicamente la tercera sesión. El reajuste completo mejora el Skill del MLP EOF64 respecto al control reducido pareado en +0.01801, +0.02436 y +0.05981 en F1–F3. El MLP reajustado todavía no demuestra superioridad sobre E16 histórico. Ridge seleccionó 0.30 × n en los tres tramos internos y mejoró sobre 0.10 × n con IC95 % positivos en cada fold. W02 al 50 % con viento de E04 alcanzó 0.52108 en F1. Con viento de E16 reajustado alcanzó 0.52512, +0.00376 sobre E16. La señal inicial de W02 se limita a F1 y quedan por completar las comparaciones W01/W03. Al cierre del informe anterior, TC03 figuraba incompleto y ConvLSTM solo tenía perfiles publicados. La revisión de artefactos encontró predicciones exteriores F1 para TC03, CL03 y W01. [Resultados previos](#resultados-de-desarrollo-disponibles) · [Decisión](../DECISIONS.md#d035--aprobación-técnica-de-la-tercera-sesión-08b)

Presupuesto por red de 25 épocas en el tramo interno y reajuste desde cero con la mejor época congelada. Semilla 0 para la matriz inicial. Los hashes de entradas coinciden con A01. El runner reutiliza predicciones exteriores completas tras validar fold, semilla, cortes, tamaños de lote, horizonte y hashes. Conserva los reportes con nombres distintos. Los NPZ A01 quedan sujetos al cotejo autenticado de Kaggle. PyTorch 2.15.0+cpu informa CUDA indisponible. Las comparaciones de desarrollo excluyen las 336 horas del holdout de junio y usan datos causales.

### Mezclas reajustadas en F1

| Variante | Skill | Δ frente a E16 | RMSE RH/T/U/V | RMSE U/V intenso | Correlación U/V con E16 |
|---|---:|---:|---|---|---|
| E16 | 0.521357 | 0 | 7.855/0.840/1.514/1.321 | 2.808/2.273 | 1/1 |
| A | 0.526437 | +0.005080 | 7.660/0.836/1.501/1.309 | 2.783/2.232 | 0.994/0.993 |
| B | 0.530765 | +0.009408 | 7.365/0.850/1.477/1.301 | 2.785/2.251 | 0.970/0.975 |
| C | 0.527205 | +0.005848 | 7.855/0.840/1.477/1.301 | 2.785/2.251 | 0.970/0.975 |
| B-Ridge30 | 0.530826 | +0.009470 | 7.352/0.851/1.478/1.300 | 2.799/2.253 | 0.973/0.977 |
| C-Ridge30 | 0.527247 | +0.005890 | 7.855/0.840/1.478/1.300 | 2.799/2.253 | 0.973/0.977 |

La sustitución de Ridge en B da +0.000062 con IC95 % de tres días [−0.000264, +0.000638]. En C da +0.000043 [−0.000201, +0.000290]. El cambio aumenta la correlación de error U/V con E16 y empeora ambos componentes en viento intenso. La ganancia individual de Ridge no confirma una ganancia de ensemble. B y C conservan IC95 % positivos frente a E16 en F1. La magnitud de las ganancias observadas queda por debajo de +0.015. [RMSE, viento, correlaciones y bootstrap de uno y tres días](../../.local-runs/phase08b-s3/F1/mixtures-session4.json)

### Viento y temporal en F1

Todas las combinaciones conservan RH/T de E16 reajustado. Se indica el Skill con viento base de E16 o de C y se mantienen todas las horas y celdas oficiales.

| Predictor U/V | E16 50 % | E16 100 % | C 50 % | C 100 % | RMSE U/V puro | Rapidez pura | Dirección pura | U/V intenso puro |
|---|---:|---:|---:|---:|---|---:|---:|---|
| W01 | 0.525218 | 0.522468 | 0.528813 | 0.522468 | 1.498/1.324 | 1.331 | 32.72° | 2.732/2.231 |
| W02 | 0.525120 | 0.522419 | 0.528703 | 0.522419 | 1.502/1.322 | 1.331 | 32.75° | 2.722/2.241 |
| W03 | 0.524459 | 0.521092 | 0.527853 | 0.521092 | 1.507/1.329 | 1.329 | 32.83° | 2.702/2.239 |
| TC03 | 0.525336 | 0.521586 | 0.528407 | 0.521586 | 1.510/1.322 | 1.332 | 32.99° | 2.720/2.218 |
| TC06 | 0.526203 | 0.520167 | 0.529179 | 0.520167 | 1.510/1.334 | 1.336 | 33.46° | 2.793/2.259 |
| TC12 | 0.525946 | 0.516486 | 0.528508 | 0.516486 | 1.527/1.352 | 1.345 | 33.39° | 2.718/2.257 |
| CL03 | 0.525076 | 0.521063 | 0.527938 | 0.521063 | 1.496/1.338 | 1.342 | 33.16° | 2.784/2.249 |
| CL06 | 0.525200 | 0.520471 | 0.527987 | 0.520471 | 1.505/1.335 | 1.354 | 33.47° | 2.827/2.298 |

Con RH/T fijos, W01 sube +0.003847 sobre U/V de E04 [IC95 % de tres días +0.002361, +0.005513]. W02 frente a W01 da −0.000049 [−0.000381, +0.000490]. W03 cae −0.001376 frente a W01 [−0.001959, −0.000413], aunque reduce el RMSE de U intenso. Con C, W01 y W02 al 50 % dan +0.001608 y +0.001498, con límites inferiores +0.000112 y +0.000062. W03 da +0.000648 [−0.000841, +0.002200]. Los tres reemplazos completos caen por debajo de C. TC03 mejora RMSE de viento intenso frente a W02, con ΔSkill al 100 % de −0.000832 [−0.003370, +0.000452]. CL03 frente a TC03 da −0.000523 [−0.001719, +0.001421]. CL03 y TC03 comparten entradas y máscara, con 205.010 y 154.194 parámetros respectivamente. El contraste mide el cambio conjunto del encoder y su capacidad. [Diagnósticos pareados](../../.local-runs/phase08b-s3/F1/mixtures-session4-W03.json)

TC06 empeora el reemplazo completo frente a TC03 en −0.001419 [−0.004581, +0.002429] y sube ambos RMSE en viento intenso. Al 50 % mejora C +0.001974 [+0.000863, +0.003118]. Es la mayor ganancia sobre C entre los reemplazos F1 disponibles, con Skill inferior al de B. Al ampliar el contexto de 3 a 6 horas, la CNN concatena más entradas y los parámetros suben de 154.194 a 171.474. [Diagnósticos con TC06](../../.local-runs/phase08b-s3/F1/mixtures-session4-TC06.json)

TC12 pierde −0.003681 respecto de TC06 en reemplazo completo [−0.005977, −0.000852]. Al 50 % mejora C +0.001304, con IC de tres días [+0.000002, +0.002741] y un IC de un día que cruza cero. Tiene 206.034 parámetros. En F1, el incremento de ventana de 6 a 12 horas empeora el RMSE U/V global y reduce el RMSE de U intenso. [Diagnósticos con TC12](../../.local-runs/phase08b-s3/F1/mixtures-session4-TC12.json)

CL06 se seleccionó tras 25 épocas y se reajustó hasta la época 22. En reemplazo completo mejora a TC06 por +0.000304 [−0.001729, +0.002734], con 205.010 frente a 171.474 parámetros y las mismas entradas temporales. Sube ambos RMSE en viento intenso. Como miembro de C al 50 % aporta +0.000783, frente a +0.001974 de TC06. F1 deja abierta la contribución de la recurrencia y el efecto de capacidad. [Diagnósticos con CL06](../../.local-runs/phase08b-s3/F1/mixtures-session4-CL06.json)

| F1, semilla 0 | Época | Selección (s) | Reajuste (s) | Pico RAM del proceso (GB) |
|---|---:|---:|---:|---:|
| E04 | 18 | 486.0 | 413.7 | 0.911 |
| Calibrado | 18 | 443.7 | 403.3 | 0.913 |
| Dilatada | 19 | 607.2 | 511.3 | 0.918 |
| U-Net | 19 | 481.1 | 628.9 | 0.918 |
| W01 | 22 | 739.0 | 298.8 | 0.918 |
| W02 | 22 | 475.7 | 487.1 | 0.932 |
| W03 | 21 | 475.4 | 462.6 | 0.931 |
| TC03 | 21 | 430.4 | 548.9 | 0.972 |
| TC06 | 20 | 466.5 | 420.2 | 0.951 |
| TC12 | 21 | 459.7 | 442.8 | 1.048 |
| CL03 | 25 | 629.3 | 574.6 | 0.972 |
| CL06 | 22 | 613.4 | 628.0 | 1.048 |

El pico de RAM corresponde al proceso y puede incluir ejecuciones previas. Los JSON guardan épocas, configuración, costos y cobertura. Los cinco controles F1 hallados durante el cotejo conservan su procedencia original, incluida la ausencia de hash de código en algunos de sus JSON de configuración.

Las semillas 0/1/2 disponibles para CNN EOF64 en F1 son 0.47911/0.48022/0.48120 y en F3 0.36713/0.34695/0.36609. Corresponden al cribado de prefijo reducido de la segunda sesión. Las mezclas y los controles vectoriales de prefijo completo de esta tabla usan semilla 0. [Resultados multisemilla archivados](#cribado-neuronal-y-controles-pareados)

### Resultados exteriores de W02 en F2 y F3

| Fold | Época | Horas ajuste/exterior | Celdas oficiales por variable | Skill crudo | RMSE U/V | Rapidez | Dirección | U/V intenso | Selección/reajuste (s) | Pico RAM (GB) |
|---|---:|---|---:|---:|---|---:|---:|---|---|---:|
| F2 | 17 | 1.520/719 | 585.550 | 0.370107 | 1.737/1.595 | 1.626 | 39.45° | 3.326/3.108 | 760.8/651.1 | 1.120 |
| F3 | 14 | 2.239/360 | 294.000 | 0.367027 | 1.638/1.474 | 1.527 | 31.81° | 2.967/2.092 | 1203.4/734.2 | 1.124 |

El Skill crudo incluye RH/T del baseline de anomalía. La confirmación de F3 con RH/T de E16 y sus reemplazos de 50/100 % depende de los controles reajustados. Los dos cortes conservan cobertura oficial completa. [Reporte F2](../../.local-runs/phase08b-s3/F2/W02/report.json) · [Reporte F3](../../.local-runs/phase08b-s3/F3/W02/report.json)

| F2 con RH/T de E04 reajustado | Skill | ΔSkill vs E04 | IC95 % de 3 días | RMSE U/V | U/V intenso |
|---|---:|---:|---|---|---|
| E04 | 0.412843 | 0 | Referencia | 1.791/1.639 | 3.345/3.185 |
| W02 al 50 % | 0.423344 | +0.010501 | [+0.007708, +0.013767] | 1.738/1.593 | 3.312/3.129 |
| W02 al 100 % | 0.423131 | +0.010288 | [+0.005642, +0.015618] | 1.737/1.595 | 3.326/3.108 |

W02 al 50 % repite la ventaja frente a E04 reajustado observada en F1. En F2 el RMSE de rapidez baja de 1.645 a 1.623 m/s y el angular de 40.71° a 39.45°. El resultado corresponde al control E04. El contraste con E16 y C depende de los otros miembros. [Comparación pareada F2](../../.local-runs/phase08b-s3/F2/W02-paired-E04-session4.json)

TC03 también completó F2. Seleccionó la época 17 en 780.9 s y se reajustó en 569.7 s, con 1.074 GB de pico de proceso. Obtuvo Skill crudo de 0.367112, RMSE U/V de 1.761/1.602 m/s, RMSE de rapidez de 1.652 m/s, dirección de 39.73° y U/V intenso de 3.416/3.154 m/s. Conserva la cobertura oficial de W02. [Reporte TC03 F2](../../.local-runs/phase08b-s3/F2/TC03/report.json)

| F2 con RH/T de E16 reajustado | Skill | ΔSkill vs E16 | IC95 % de 3 días | RMSE U/V | U/V intenso |
|---|---:|---:|---|---|---|
| E16 | 0.423204 | 0 | Referencia | 1.779/1.609 | 3.331/3.118 |
| W02 al 50 % | 0.430385 | +0.007181 | [+0.004939, +0.009665] | 1.736/1.583 | 3.309/3.098 |
| W02 al 100 % | 0.428777 | +0.005573 | [+0.001838, +0.009644] | 1.737/1.595 | 3.326/3.108 |
| TC03 al 50 % | 0.429460 | +0.006256 | [+0.004028, +0.008633] | 1.743/1.585 | 3.352/3.121 |
| TC03 al 100 % | 0.425782 | +0.002578 | [−0.001052, +0.005999] | 1.761/1.602 | 3.416/3.154 |

W02 al 50 % mejora E16 reajustado en F1 y F2 con IC95 % positivos en ambos, con incrementos inferiores a +0.015. TC03 al 100 % pierde −0.002995 frente a W02 al 100 % en F2 [−0.005052, −0.000827]. Para los controles de E16 en F2, E04 seleccionó época 19 con 749.8/675.1 s de selección/reajuste y 1.056 GB de pico. Calibrado seleccionó época 18 con 767.2/617.3 s y 1.063 GB. [Comparaciones F2](../../.local-runs/phase08b-s3/F2/mixtures-session4-E04-calibrated.json)

TC06 completó F2 y perdió −0.005120 frente a TC03 con reemplazo completo [−0.006818, −0.003032]. Con mezcla al 50 % alcanzó 0.426544, +0.003340 sobre E16 y por debajo de TC03 y W02. El RMSE U/V puro fue 1.785/1.625 m/s y el intenso 3.415/3.105 m/s. El RMSE de rapidez fue 1.627 m/s y el de dirección 41.12°. Se eligió la época 13, con 728.8/444.9 s de selección/reajuste y pico de 1.152 GB. [Diagnósticos TC06 F2](../../.local-runs/phase08b-s3/F2/mixtures-session4-TC06.json)

### Ejecución restante y criterio de envío

Prioridad de cómputo: W02 F2/F3, E04/calibrado para E16 comparable, W01/W03 y TC/CL. Después se cierran A–C y Ridge30 con dilatada/U-Net F2/F3. Topografía y pérdida vectorial quedan condicionadas a un control especializado favorable en desarrollo. CL12 y 64 canales, multihorizonte y boosting quedan sujetos a la evidencia temporal y al presupuesto. Las tres semillas se reservan a finalistas. Las pruebas se hacen con el mismo lote de 32 y las fechas de `phase08b_neural.json`.

```powershell
$runner = "experiments/phase08b_refit.py"
$runs = ".local-runs/phase08b-s3"
python $runner --out $runs --models W02 --folds F2 F3
python $runner --out $runs --models E04 calibrated --folds F2 F3
python $runner --out $runs --models W01 W03 --folds F1 F2 F3
python $runner --out $runs --models TC03 TC06 TC12 CL03 CL06 --folds F1 F2 F3
python $runner --out $runs --models dilated unet ridge_eof ridge_selected kernel_residual --folds F1 F2 F3
python $runner --out $runs --folds F1 F2 F3 --mix --mix-report mixtures-session4-complete.json
```

Para reproducir en GPU verificada, usar un directorio independiente y añadir `--device cuda`. Si una corrida queda parcial, conservar su carpeta y volver a ajustar el miembro en una raíz separada. Cada NPZ contiene las predicciones por miembro en unidades físicas y los timestamps. [Runner](../../experiments/phase08b_refit.py) · [Configuración](../../experiments/configs/phase08b_neural.json)

La evaluación conjunta genera un orden por media de Skill en F1–F3 y marca la diferencia frente a E16 y al mejor candidato congelado entre A/B/C/E16 disponible en los tres folds. Los reportes por fold preservan los intervalos y diagnósticos pareados. La media es un resumen de desarrollo, sin inferencia sobre junio ni sobre el leaderboard.

Orden exploratorio en F1 por Skill. B-Ridge30 0.530826, B 0.530765, C con TC06 al 50 % 0.529179, C con W01 al 50 % 0.528813 y C con W02 al 50 % 0.528703. El primer incremento competitivo de +0.015 queda fuera de las ganancias observadas. B es el mejor CSV ya preparado, seguido de C. E16 conserva el respaldo y el único Skill público comunicado. Para el siguiente envío, elegir B tras el cotejo autenticado del cupo y de la distribución de derivados. C queda como candidato independiente. Reservar un nuevo CSV Ridge30 para evidencia pareada favorable en varios folds. Los tres SHA-256 del CSV local coinciden con sus valores congelados.

Estado de ejecución local. W02 tiene predicciones exteriores en F1–F3 y comparaciones pareadas con E04 y E16 en F1/F2. A/B/C, W01–W03, TC03/06/12 y CL03/06 tienen comparaciones F1. TC03 y TC06 completaron F2. E04 F3 y TC12 F2 están en CPU. La cola incluye los controles espaciales y de viento, las ventanas restantes, el reporte conjunto y su registro. Los resultados de F2/F3 que dependen de esos miembros siguen pendientes. La fase continúa en revisión y el producto queda aplazado.

## Quinta sesión — Selección competitiva y ensembles

### Revisión aprobada y envío manual

Se aprueba la cuarta sesión. B y C se generaron y validaron localmente con 646.800 filas cada uno. El notebook autónomo pasó inferencia local limpia. La ejecución integral en Kaggle sigue pendiente de acreditación. E16, B y C conservan CSV, bundles, configuraciones y hashes independientes. B y C tienen campos de Kaggle vacíos hasta recibir evidencia real del usuario. E16 conserva el 0.45773 comunicado, con identidad remota pendiente de cotejo.

| Candidato | CSV local | SHA-256 |
|---|---|---|
| B | `.local-runs/phase08b-production/output/submission_phase08b_B.csv` | `a10ef842d234f038b7936f3417a09fcc21cf64f0a1b17e6a6dbc6504583a9def` |
| C | `.local-runs/phase08b-production/output/submission_phase08b_C.csv` | `7684d284cc5721382661469bd20b220a209dad45721896ec1b083066855e4d7a` |
| E16 | `.local-runs/phase08/submission/submission.csv` | `2f6ed73eeba2932707ddd9d3dbcc8ea95af3e243cdd5f9b92f424a85f581829e` |

Antes del envío manual, cotejar cada CSV mediante `Get-FileHash -Algorithm SHA256 <ruta-del-CSV>` y contrastar la cobertura, plantilla y finitud de B/C con `.local-runs/phase08b-production/output/validation.json`. Confirmar cupo y reglas en la sesión autenticada de la competencia. Enviar B primero por su ventaja F1 y reservar C como segundo candidato. Registrar en `experiments/submissions.json` el candidato, hash, fecha UTC, ID y cualquier puntuación efectivamente comunicada. Mantener E16 de respaldo. El leaderboard se reserva para acreditar resultados de candidatos fijados.

### Evidencia exterior pareada

Se cotejaron las corridas completas de la raíz `.local-runs/phase08b-s3` mediante configuración, semilla 0, particiones exactas, hashes A01, forma, finitud y reproducción de RMSE archivados. Los JSON de esta sesión guardan SHA-256 de cada configuración, reporte y predicción cotejados. Algunos artefactos antiguos carecen del hash del código de entrenamiento en origen. Los hashes de los NPZ exteriores calculados ahora fijan la versión evaluada.

| Control o variante | F1 | F2 | F3 |
|---|---:|---:|---:|
| E16 reajustado | 0.521357 | 0.423204 | 0.456602 |
| A reajustado | 0.526437 | Pendiente | Pendiente |
| B reajustado / D00 | 0.530765 | Pendiente | Pendiente |
| C reajustado | 0.527205 | Pendiente | Pendiente |
| E16 con W02 al 50 % en U/V | 0.525120 | 0.430385 | 0.462911 |
| D01 | 0.532263 | Pendiente | Pendiente |
| D02 | 0.532373 | Pendiente | Pendiente |
| D03 | 0.532452 | Pendiente | Pendiente |

F1 tiene 207 horas oficiales, F2 239 y F3 120. Cada hora cubre 2.450 celdas. B gana +0.009408 sobre E16 comparable en F1, IC95 % de tres días [+0.005960, +0.013380]. Ridge30 solo añade +0.000062 sobre B [−0.000264, +0.000638]. En F1, el orden de los CSV preparados es B, C, E16. El promedio F1–F3 de E16 reajustado es 0.467054 y el de E16 con W02 al 50 % es 0.472805. La comparación de los CSV preparados en los tres folds requiere dilatada y U-Net de F2/F3. El contraste de W02 contra E16 en F3 queda medido. Contra B queda pendiente.

| Diferencia de Skill (RH/T fijos en comparaciones de viento) | F1 | F2 | F3 |
|---|---|---|---|
| W01 − E04 | +0.003847 [+0.002361, +0.005513] | +0.009225 [+0.005048, +0.013826] | +0.007663 [+0.004339, +0.008985] |
| W02 − W01 | −0.000049 [−0.000381, +0.000490] | +0.001063 [−0.000045, +0.002138] | +0.000121 [−0.000831, +0.000929] |
| W03 − W01 | −0.001376 [−0.001959, −0.000413] | −0.003275 [−0.004233, −0.002284] | Pendiente |
| E16 con W02 al 50 % − E16 | +0.003763 [+0.002725, +0.004703] | +0.007181 [+0.004939, +0.009665] | +0.006309 [+0.004358, +0.007698] |

IC95 % por bloques pareados de tres días. W01 aporta evidencia favorable de especialización U/V. W02 sigue sin ventaja concluyente frente a W01, aunque complementa a E16 en los tres folds. TC06 − TC03 es −0.001419 en F1 y −0.005120 en F2. TC12 − TC06 es −0.003681 y −0.006779. TC03 − W02 es −0.003027 en F3 [−0.005343, +0.001740]. CL03 − TC03 y CL06 − TC06 tienen IC que incluyen cero en F1/F2. Las ventanas extendidas carecen de mejora consistente y ConvLSTM no demuestra superioridad frente a la CNN temporal en F1. Faltan los controles temporales y recurrentes indicados en el JSON de F3.

### Mezclas con B y pesos por variable

D01 mezcla B/W02 al 50 % solo en U/V, D02 B/W01 al 50 %, y D03 fija B/W01/W02 en 50/25/25. RH/T provienen de B. Los incrementos de F1 frente a B son +0.001498 [+0.000062, +0.002940], +0.001608 [+0.000112, +0.003025] y +0.001687 [+0.000230, +0.003114]. El cribado de TC03 y TC06 al 50 % en U/V de B da +0.001202 y +0.001974 en F1. D04 solo se considera si el mismo brazo muestra IC95 % pareado de tres días por encima de cero en F1–F3. Los incrementos observados siguen por debajo de +0.015. Se preservan B y los pesos de producción.

El ajuste convexo estima un vector de pesos no negativos y de suma uno para cada variable sobre los seis miembros de B. Minimiza MSE en horas oficiales, normalizado por el MSE de B por variable y promediado por igual entre folds de ajuste, con penalización cuadrática de 0.10 hacia B. Protocolo F1 → F2 y F1/F2 → F3, con Skill oficial, RMSE e intervalos pareados sobre exactamente las mismas horas y celdas de B. Son cortes históricos de desarrollo reutilizados. Junio reservado y test quedan fuera. La optimización pasó dos casos sintéticos.

| Pesos ajustados en F1 para evaluar F2 | E04 | Calibrado | Dilatada | U-Net | Ridge EOF | Kernel residual |
|---|---:|---:|---:|---:|---:|---:|
| RH | 0.116286 | 0.115356 | 0.108296 | 0.200014 | 0.168821 | 0.291227 |
| T | 0.160583 | 0.361530 | 0.156031 | 0.128938 | 0.156899 | 0.036019 |
| U | 0.156139 | 0.188860 | 0.107030 | 0.112450 | 0.221193 | 0.214328 |
| V | 0.187181 | 0.181389 | 0.115452 | 0.124880 | 0.175891 | 0.215207 |

El ajuste F1 está disponible con precisión completa. Transferencia a F2, ajuste F1/F2 y evaluación F3 siguen pendientes de los miembros espaciales. El gating por régimen espera evidencia de transferencia. [Pesos y procedencia](../../.local-runs/phase08b-s3/session5-weights-f1.json)

### Piloto de análogos y presupuesto

Ocho vecinos predefinidos sobre GFS estandarizado con el prefijo. Comparar media uniforme, pesos inversos a distancia, PCA de 16 componentes ajustada en el prefijo y distancia restringida a la misma hora UTC. Se predice el campo WRF de los vecinos sobre la malla completa y se puntúan las horas oficiales. Los ajustes de cada biblioteca preceden al bloque exterior.

| Skill | F1 | F2 | F3 |
|---|---:|---:|---:|
| Climatología | 0.439569 | 0.242239 | 0.063001 |
| Climatología + anomalías | 0.478502 | 0.344642 | 0.315717 |
| Análogos uniformes | 0.430660 | 0.298203 | 0.314626 |
| Análogos por distancia | 0.430919 | 0.298421 | 0.316526 |
| Análogos PCA | 0.428547 | 0.290808 | 0.308327 |
| Análogos a la misma hora | 0.472946 | 0.312663 | 0.299009 |

La única diferencia puntual positiva sobre anomalías es +0.000809 en F3 para distancia, IC95 % [−0.017981, +0.020993]. En F1, la mejor mezcla de análogos con B da 0.529238 y pierde −0.001526 [−0.008174, +0.003436]. El piloto queda como control estadístico. No acredita complementariedad ni justifica una CNN residual.

El primer reporte completo de controles disponibles y análogos tomó 80,8 s en CPU. El ajuste de dilatada F2 inició a aproximadamente 20–26 s por época de selección. Aún requiere el reajuste y después U-Net F2 y ambos modelos F3. Los miembros TC06 y W03 de F3 tienen artefactos parciales. Las nuevas ablaciones topográficas y boosting quedan pendientes por prioridad de cómputo. El entorno activo carece de CUDA, LightGBM y CatBoost. Primera ablación prevista con elevación relativa en dos escalas, seguida por pendientes físicas E–O/N–S y proyecciones longitudinal/transversal con calma neutralizada. Estas proyecciones son covariables geométricas. El piloto boosting sigue previsto para residuales RH y U/V con datos oficiales y muestreo de ajuste reproducible. Las semillas adicionales se reservan para finalistas. Fase 09 sigue aplazada.

[Runner](../../experiments/phase08b_session5.py) · [Evidencia local inicial](../../.local-runs/phase08b-s3/session5-pilot.json) · [Submissions](../../experiments/submissions.json)

La matriz espacial quedó iniciada en CPU. Al completar los cuatro miembros, el evaluador en cola escribe `.local-runs/phase08b-s3/session5-comparable.json`. Se cotejaron en lectura los 43 hashes de la copia congelada de E16 y los 31 del manifiesto de producción B/C.

## Sexta sesión

La revisión del equipo aprueba la quinta sesión en D039. La fase 08B sigue abierta.

### Comparación exterior contra B

| Candidato | F1 | F2 | F3 | Media descriptiva |
| --- | ---: | ---: | ---: | ---: |
| E16 | 0.521357 | 0.423204 | 0.456602 | 0.467054 |
| A | 0.526437 | 0.426313 | 0.461068 | 0.471273 |
| B | 0.530765 | 0.430883 | 0.471527 | 0.477725 |
| C | 0.527205 | 0.430608 | 0.465647 | 0.474487 |
| B-Ridge30 | 0.530826 | 0.430208 | 0.469419 | 0.476818 |
| C-Ridge30 | 0.527247 | 0.430545 | 0.464887 | 0.474226 |
| D01 | 0.532263 | 0.433889 | 0.473385 | 0.479846 |
| D02 | 0.532373 | 0.433084 | 0.473299 | 0.479585 |
| D03 | 0.532452 | 0.433733 | 0.473675 | 0.479953 |

RH/T/U/V en unidades físicas. U/V intenso usa el P90 de rapidez WRF de ajuste. IC95 % pareado de tres días; el JSON incluye también el intervalo de un día.

| Fold y candidato | RMSE RH/T/U/V | RMSE U/V intenso | Δ Skill vs B | IC95 % |
| --- | --- | --- | ---: | --- |
| F1 E16 | 7.8554 / 0.8396 / 1.5140 / 1.3211 | 2.8076 / 2.2726 | -0.009408 | -0.013380 / -0.005960 |
| F1 A | 7.6596 / 0.8355 / 1.5009 / 1.3091 | 2.7831 / 2.2318 | -0.004327 | -0.008169 / -0.001106 |
| F1 B | 7.3647 / 0.8501 / 1.4766 / 1.3014 | 2.7854 / 2.2511 | — | — |
| F1 C | 7.8554 / 0.8396 / 1.4766 / 1.3014 | 2.7854 / 2.2511 | -0.003560 | -0.006690 / -0.001299 |
| F1 B-Ridge30 | 7.3517 / 0.8510 / 1.4777 / 1.3003 | 2.7985 / 2.2532 | +0.000062 | -0.000264 / 0.000638 |
| F1 C-Ridge30 | 7.8554 / 0.8396 / 1.4777 / 1.3003 | 2.7985 / 2.2532 | -0.003517 | -0.006587 / -0.001261 |
| F1 D01 | 7.3647 / 0.8501 / 1.4684 / 1.2954 | 2.7299 / 2.2298 | +0.001498 | 0.000062 / 0.002940 |
| F1 D02 | 7.3647 / 0.8501 / 1.4668 / 1.2957 | 2.7353 / 2.2239 | +0.001608 | 0.000112 / 0.003025 |
| F1 D03 | 7.3647 / 0.8501 / 1.4670 / 1.2949 | 2.7321 / 2.2262 | +0.001687 | 0.000230 / 0.003114 |
| F2 E16 | 9.8266 / 1.0007 / 1.7792 / 1.6089 | 3.3309 / 3.1182 | -0.007678 | -0.010990 / -0.004748 |
| F2 A | 9.7316 / 0.9923 / 1.7766 / 1.6012 | 3.3299 / 3.1053 | -0.004570 | -0.006836 / -0.002314 |
| F2 B | 9.7522 / 1.0045 / 1.7376 / 1.5795 | 3.3487 / 3.1053 | — | — |
| F2 C | 9.8266 / 1.0007 / 1.7376 / 1.5795 | 3.3487 / 3.1053 | -0.000274 | -0.002450 / 0.001756 |
| F2 B-Ridge30 | 9.7701 / 1.0081 / 1.7378 / 1.5799 | 3.3457 / 3.1080 | -0.000675 | -0.001083 / -0.000272 |
| F2 C-Ridge30 | 9.8266 / 1.0007 / 1.7378 / 1.5799 | 3.3457 / 3.1080 | -0.000338 | -0.002610 / 0.001766 |
| F2 D01 | 9.7522 / 1.0045 / 1.7169 / 1.5705 | 3.3182 / 3.0948 | +0.003007 | 0.001694 / 0.004364 |
| F2 D02 | 9.7522 / 1.0045 / 1.7257 / 1.5704 | 3.3428 / 3.1090 | +0.002201 | 0.001266 / 0.003170 |
| F2 D03 | 9.7522 / 1.0045 / 1.7201 / 1.5693 | 3.3294 / 3.1008 | +0.002850 | 0.001728 / 0.004004 |
| F2 B-variable | 9.7649 / 0.9791 / 1.7386 / 1.5805 | 3.3418 / 3.1069 | +0.002738 | 0.001917 / 0.003619 |
| F2 B-variable-UV8 | 9.7649 / 0.9791 / 1.7253 / 1.5736 | 3.3374 / 3.1043 | +0.004799 | 0.003729 / 0.005990 |
| F3 E16 | 10.1225 / 0.9363 / 1.6411 / 1.4784 | 2.9494 / 2.1767 | -0.014925 | -0.019803 / -0.010694 |
| F3 A | 10.1107 / 0.9320 / 1.6261 / 1.4581 | 2.9501 / 2.1169 | -0.010459 | -0.014157 / -0.006500 |
| F3 B | 9.7922 / 0.9146 / 1.6005 / 1.4346 | 2.9343 / 2.1299 | — | — |
| F3 C | 10.1225 / 0.9363 / 1.6005 / 1.4346 | 2.9343 / 2.1299 | -0.005880 | -0.009642 / -0.003343 |
| F3 B-Ridge30 | 9.8586 / 0.9203 / 1.6025 / 1.4393 | 2.9429 / 2.1389 | -0.002108 | -0.002630 / -0.001669 |
| F3 C-Ridge30 | 10.1225 / 0.9363 / 1.6025 / 1.4393 | 2.9429 / 2.1389 | -0.006640 | -0.010190 / -0.004140 |
| F3 D01 | 9.7922 / 0.9146 / 1.5906 / 1.4267 | 2.9169 / 2.0737 | +0.001858 | -0.000016 / 0.003106 |
| F3 D02 | 9.7922 / 0.9146 / 1.5886 / 1.4290 | 2.9012 / 2.0718 | +0.001772 | -0.000552 / 0.003447 |
| F3 D03 | 9.7922 / 0.9146 / 1.5878 / 1.4265 | 2.9070 / 2.0711 | +0.002148 | -0.000001 / 0.003646 |
| F3 B-variable | 9.6757 / 0.9037 / 1.6006 / 1.4321 | 2.9396 / 2.1123 | +0.002751 | -0.000258 / 0.005083 |
| F3 B-variable-UV8 | 9.6757 / 0.9037 / 1.5876 / 1.4230 | 2.9169 / 2.0829 | +0.005053 | 0.000990 / 0.008097 |

### Transferencia de pesos

Pesos en el orden E04, calibrado, dilatada, U-Net, Ridge EOF64, Kernel residual. La versión U/V ampliada agrega W01 y W02 al final. Mantiene los pesos de RH/T de la versión de seis miembros. Los segundos momentos crudos de los errores y los hashes de las predicciones exteriores figuran en el JSON.

| Destino | Variable | Pesos |
| --- | --- | --- |
| F2 | RH | 0.1163 / 0.1154 / 0.1083 / 0.2000 / 0.1688 / 0.2912 |
| F2 | T | 0.1606 / 0.3615 / 0.1560 / 0.1289 / 0.1569 / 0.0360 |
| F2 | U | 0.1561 / 0.1889 / 0.1070 / 0.1125 / 0.2212 / 0.2143 |
| F2 | V | 0.1872 / 0.1814 / 0.1155 / 0.1249 / 0.1759 / 0.2152 |
| F2 | U + viento | 0.1055 / 0.1365 / 0.0570 / 0.0700 / 0.2036 / 0.1965 / 0.1247 / 0.1061 |
| F2 | V + viento | 0.1518 / 0.1451 / 0.0787 / 0.0909 / 0.1636 / 0.1978 / 0.0865 / 0.0855 |

F2 · UV8 frente a B-variable: +0.002061, IC95 % de tres días [0.001336 / 0.002858].

F2 · UV8 frente a D03: +0.001949, IC95 % de tres días [0.001080 / 0.002820].
| F3 | RH | 0.0846 / 0.1939 / 0.1455 / 0.1910 / 0.2799 / 0.1051 |
| F3 | T | 0.1550 / 0.3309 / 0.1506 / 0.1240 / 0.2395 / 0.0000 |
| F3 | U | 0.1990 / 0.1679 / 0.0568 / 0.1118 / 0.2197 / 0.2448 |
| F3 | V | 0.1620 / 0.2179 / 0.0716 / 0.1362 / 0.2269 / 0.1853 |
| F3 | U + viento | 0.1420 / 0.1150 / 0.0099 / 0.0677 / 0.1974 / 0.2092 / 0.1095 / 0.1493 |
| F3 | V + viento | 0.1233 / 0.1771 / 0.0363 / 0.0973 / 0.2100 / 0.1534 / 0.1004 / 0.1021 |

F3 · UV8 frente a B-variable: +0.002301, IC95 % de tres días [0.001168 / 0.003130].

F3 · UV8 frente a D03: +0.002905, IC95 % de tres días [0.000850 / 0.004804].

Cambio L1 de F2 a F3 (weights): 0.4537 / 0.1653 / 0.1466 / 0.1979.

Cambio L1 de F2 a F3 (wind_weights): 0.1847 / 0.2306.

| Fold / variable | Similaridad de errores B–W01 | B–W02 | W01–W02 |
| --- | ---: | ---: | ---: |
| F1 U | 0.9446 | 0.9445 | 0.9939 |
| F1 V | 0.9484 | 0.9507 | 0.9921 |
| F2 U | 0.9565 | 0.9534 | 0.9896 |
| F2 V | 0.9609 | 0.9577 | 0.9885 |
| F3 U | 0.9294 | 0.9293 | 0.9829 |
| F3 V | 0.9258 | 0.9252 | 0.9856 |

La similaridad es el segundo momento cruzado dividido por la media cuadrática de ambos errores. Incluye el sesgo y es adimensional. Valores altos entre W01 y W02 indican predicciones redundantes entre especialistas. El beneficio frente a B se confirma con las mezclas pareadas.

### Pesos por régimen

El piloto se habilitó tras confirmar la mezcla constante de ocho miembros en U/V. Bandas UTC de seis horas, viento GFS de 0–2/2–5/≥5 m/s y terciles de elevación, con ejes independientes. Se aplicó penalización 0.50 hacia la mezcla constante y un mínimo de 24 instantes y 10.000 pares instante-celda por grupo y fold.

| Fold / régimen | Skill | Δ contra pesos constantes | IC95 % de tres días | Δ contra B |
| --- | ---: | ---: | --- | ---: |
| F2 utc | 0.436154 | +0.000472 | 0.000292 / 0.000673 | +0.005271 |
| F2 wind | 0.435898 | +0.000216 | 0.000104 / 0.000340 | +0.005015 |
| F2 elevation | 0.436171 | +0.000489 | 0.000251 / 0.000741 | +0.005289 |
| F3 utc | 0.477264 | +0.000685 | 0.000125 / 0.001091 | +0.005737 |
| F3 wind | 0.476847 | +0.000268 | -0.000163 / 0.000565 | +0.005320 |
| F3 elevation | 0.476250 | -0.000330 | -0.000764 / 0.000003 | +0.004723 |

Las bandas UTC aportan en ambos destinos y quedan por debajo de +0.001 frente a los pesos constantes. El viento solo ajustó dos grupos con cobertura suficiente y su IC de F3 cruza cero. La elevación pierde en F3. Los resultados son exploratorios sobre los mismos cortes de desarrollo.

[Pesos y contrastes por régimen](../../.local-runs/phase08b-s3/session6-regimes.json)

### Climatología adaptativa

| Diseño | Skill F1 / F2 / F3 | Δ vs original | IC95 % de tres días F1 / F2 / F3 |
| --- | --- | --- | --- |
| original | 0.478502 / 0.344642 / 0.315717 | — | — |
| days30 | 0.484950 / 0.367277 / 0.399272 | +0.006448 / +0.022634 / +0.083555 | [-0.004270 / 0.016823] · [0.017294 / 0.027221] · [0.060173 / 0.102513] |
| days60 | 0.478502 / 0.352723 / 0.360625 | +0.000000 / +0.008080 / +0.044908 | [0.000000 / 0.000000] · [0.004521 / 0.011365] · [0.037338 / 0.049591] |
| half15 | 0.482571 / 0.365569 / 0.396744 | +0.004069 / +0.020927 / +0.081027 | [0.000997 / 0.006957] · [0.016110 / 0.025052] · [0.062951 / 0.095380] |
| half30 | 0.482440 / 0.358165 / 0.370560 | +0.003938 / +0.013522 / +0.054843 | [0.002051 / 0.005743] · [0.010976 / 0.015675] · [0.045885 / 0.061580] |
| half60 | 0.480948 / 0.352153 / 0.346391 | +0.002446 / +0.007511 / +0.030674 | [0.001372 / 0.003433] · [0.006223 / 0.008587] · [0.026533 / 0.033612] |

Las ventanas recientes se recomputaron desde el prefijo de ajuste. La vida media de 15 días mejora el control en los tres cortes; 30 días es la mejor ventana reciente en F2/F3. El contraste mide el baseline de anomalías y queda pendiente el reajuste de un predictor residual.

### Piloto de boosting

LightGBM 4.7.0 en Python 3.15.2. El destino aislado contiene SciPy 1.18.1 y Narwhals 2.30.0. Tres regresores independientes, 54 predictores, 200 iteraciones y 96 celdas por instante de ajuste. T proviene de anomalías en el brazo individual y de B en las mezclas.

Instalación autorizada y reproducción del piloto en PowerShell.

```powershell
uv pip install --no-deps --target .local-runs/phase08b-boost-env --python .venv/Scripts/python.exe lightgbm==4.7.0 narwhals==2.30.0 scipy==1.18.1
$env:PYTHONPATH = (Resolve-Path .local-runs/phase08b-boost-env).Path
.venv/Scripts/python.exe experiments/phase08b_session5.py --runs .local-runs/phase08b-s3 --out .local-runs/phase08b-s3/session6-reproduction.json --pilots climate terrain boost regimes
```

| Fold / candidato | Skill | Δ vs B | RMSE RH/T/U/V | IC95 % de tres días |
| --- | ---: | ---: | --- | --- |
| F1 Boost-RHUV+anomalyT | 0.496798 | -0.033967 | 7.9563 / 0.9765 / 1.5574 / 1.3457 | — |
| F1 Boost-B-0.25 | 0.531747 | +0.000983 | 7.2814 / 0.8501 / 1.4773 / 1.2996 | 0.000152 / 0.001600 |
| F1 Boost-B-0.5 | 0.528877 | -0.001888 | 7.3569 / 0.8501 / 1.4913 / 1.3064 | -0.003760 / -0.000313 |
| F1 Boost-B-1 | 0.512095 | -0.018670 | 7.9563 / 0.8501 / 1.5574 / 1.3457 | -0.023328 / -0.013676 |
| F1 Boost-B-RH | 0.524933 | -0.005832 | 7.9563 / 0.8501 / 1.4766 / 1.3014 | -0.008554 / -0.002953 |
| F1 Boost-B-U | 0.523222 | -0.007543 | 7.3647 / 0.8501 / 1.5574 / 1.3014 | -0.009251 / -0.006112 |
| F1 Boost-B-V | 0.525470 | -0.005295 | 7.3647 / 0.8501 / 1.4766 / 1.3457 | -0.007193 / -0.003320 |
| F2 Boost-RHUV+anomalyT | 0.367253 | -0.063630 | 11.3220 / 1.2624 / 1.8134 / 1.6617 | — |
| F2 Boost-B-0.25 | 0.428596 | -0.002286 | 9.9484 / 1.0045 / 1.7341 / 1.5851 | -0.003252 / -0.001434 |
| F2 Boost-B-0.5 | 0.422293 | -0.008590 | 10.2846 / 1.0045 / 1.7458 / 1.6010 | -0.010531 / -0.006890 |
| F2 Boost-B-1 | 0.398482 | -0.032400 | 11.3220 / 1.0045 / 1.8134 / 1.6617 | -0.036441 / -0.028921 |
| F2 Boost-B-RH | 0.415408 | -0.015475 | 11.3220 / 1.0045 / 1.7376 / 1.5795 | -0.018698 / -0.012794 |
| F2 Boost-B-U | 0.423803 | -0.007079 | 9.7522 / 1.0045 / 1.8134 / 1.5795 | -0.009208 / -0.005048 |
| F2 Boost-B-V | 0.421037 | -0.009846 | 9.7522 / 1.0045 / 1.7376 / 1.6617 | -0.011897 / -0.008261 |
| F3 Boost-RHUV+anomalyT | 0.394399 | -0.077128 | 10.3257 / 1.2654 / 1.7383 / 1.5727 | — |
| F3 Boost-B-0.25 | 0.472049 | +0.000523 | 9.6230 / 0.9146 / 1.6037 / 1.4416 | -0.001608 / 0.002351 |
| F3 Boost-B-0.5 | 0.466252 | -0.005275 | 9.6590 / 0.9146 / 1.6285 / 1.4677 | -0.009504 / -0.001627 |
| F3 Boost-B-1 | 0.436859 | -0.034667 | 10.3257 / 0.9146 / 1.7383 / 1.5727 | -0.043091 / -0.027588 |
| F3 Boost-B-RH | 0.466267 | -0.005260 | 10.3257 / 0.9146 / 1.6005 / 1.4346 | -0.012392 / 0.000240 |
| F3 Boost-B-U | 0.458659 | -0.012868 | 9.7922 / 0.9146 / 1.7383 / 1.4346 | -0.016418 / -0.009503 |
| F3 Boost-B-V | 0.454988 | -0.016539 | 9.7922 / 0.9146 / 1.6005 / 1.5727 | -0.023570 / -0.010276 |

F1 usó 86,688 filas de ajuste, 63.0 s y 1.07 GiB de pico del proceso. [JSON](../../.local-runs/phase08b-s3/session6-boost-F1.json)
F2 usó 145,920 filas de ajuste, 82.4 s y 1.13 GiB de pico del proceso. [JSON](../../.local-runs/phase08b-s3/session6-boost-F2.json)
F3 usó 214,944 filas de ajuste, 48.7 s y 1.06 GiB de pico del proceso. [JSON](../../.local-runs/phase08b-s3/session6-boost-F3.json)

El 25 % aporta +0.000983 en F1 y pierde −0.002286 en F2. RH, U y V por separado degradan B en F1–F3. En F3 el 25 % aporta +0.000523 con IC95 % que cruza cero. Mantener el piloto como evidencia de diversidad insuficiente.

### Ablación topográfica sobre W01

Corrección lineal cronológica de los errores exteriores de W01 con RH/T fijos de E16. Cada fold de ajuste pesa igual, la penalización es 0.10 y se neutralizan las proyecciones con viento GFS inferior a 0.5 m/s. Elevación relativa usa vecindarios de 5×5 y 11×11 celdas.

| Fold y candidato | Skill | Δ sobre el brazo anterior | IC95 % de tres días |
| --- | ---: | ---: | --- |
| F2 Topo-DEM-W01 | 0.427714 | — | — |
| F2 Topo-reference-W02 | 0.428777 | +0.001063 | -0.000045 / 0.002138 |
| F2 Topo-relative | 0.427812 | +0.000098 | 0.000069 / 0.000130 |
| F2 Topo-slopes | 0.427746 | -0.000066 | -0.000095 / -0.000043 |
| F2 Topo-direction | 0.427800 | +0.000054 | 0.000039 / 0.000071 |
| F3 Topo-DEM-W01 | 0.457278 | — | — |
| F3 Topo-reference-W02 | 0.457399 | +0.000121 | -0.000831 / 0.000929 |
| F3 Topo-relative | 0.457022 | -0.000256 | -0.000561 / -0.000029 |
| F3 Topo-slopes | 0.456984 | -0.000037 | -0.000134 / 0.000079 |
| F3 Topo-direction | 0.456883 | -0.000101 | -0.000183 / -0.000045 |

Elevación relativa aporta +0.000098 en F2 y pierde −0.000256 en F3. Las proyecciones pierden −0.000395 frente a W01 en F3. W02 queda por delante de todos los brazos topográficos en F2 y F3. Los contrastes directos frente a W01 y W02, RMSE de viento intenso e intervalos están disponibles en el JSON.

[Ablaciones topográficas](../../.local-runs/phase08b-s3/session6-terrain.json)

### Costos y procedencia

| Fold | Miembro | Selección s | Reajuste s | Época |
| --- | --- | ---: | ---: | ---: |
| F1 | dilated | 607.2 | 511.3 | 19 |
| F1 | unet | 481.1 | 628.9 | 19 |
| F2 | dilated | 551.6 | 453.1 | 19 |
| F2 | unet | 536.7 | 456.3 | 19 |
| F3 | dilated | 759.5 | 554.5 | 16 |
| F3 | unet | 878.5 | 568.2 | 16 |

Tiempo del evaluador 52.3 s. Climatología: 34.6 s para las variantes. Los hashes de los CSV E16, B y C coinciden con el registro. Sin nuevos scores de Kaggle.

La cola original de U-Net F3 se interrumpió tras diez épocas del reajuste, sin checkpoint. La recuperación rehace únicamente el reajuste con la selección interna de 16 épocas. La configuración y trazas originales y de recuperación se conservan por separado. [Selección](../../.local-runs/phase08b-s3/F3/unet/selection.json) · [Recuperación](../../.local-runs/phase08b-s3/F3/unet/session6-refit-recovery/config.json)

### Siguiente submission y líneas abiertas

D03 encabeza la media descriptiva de candidatos fijos, con +0.002228 sobre B. El IC95 % de F3 cruza marginalmente cero en D01–D03. La mezcla variable con W01/W02 mejora B +0.004799 en F2 y +0.005053 en F3 con IC95 % positivos. La magnitud queda por debajo de +0.015. B sigue como el primer CSV preparado, seguido de C, con E16 como respaldo. Conservar D03 y la mezcla U/V ampliada para confirmación con semillas adicionales antes de congelar otro candidato.

La validación de instalación y el piloto usan un destino local aislado. El entorno base carece de LightGBM y CatBoost. No se encontró rueda de CatBoost para CPython 3.15. [LightGBM](https://pypi.org/project/lightgbm/4.7.0/) · [SciPy](https://pypi.org/project/scipy/) · [CatBoost](https://pypi.org/project/catboost/)

El piloto de relieve mide correcciones estadísticas de W01. La especialización RH/T queda sujeta al presupuesto.

[Comparación](../../.local-runs/phase08b-s3/session5-comparable.json) · [Climatología](../../.local-runs/phase08b-s3/session6-interim.json) · [Evaluador](../../experiments/phase08b_session5.py) · [Pilotos](../../experiments/phase08b_session6.py)

## Producción de submissions de sexta sesión

El equipo tokenPanik comunicó Skill público **0.47272**, puesto **58**, y un incremento de **+0.01499** desde el 0.45773 informado para E16. El resultado nuevo corresponde al equipo. La atribución a un candidato queda pendiente del nombre del archivo, ID de envío y SHA-256.

### Evidencia histórica

| Candidato comparable | Skill F1 | Skill F2 | Skill F3 | ΔSkill sobre B F1 / F2 / F3 |
| --- | ---: | ---: | ---: | --- |
| B | 0.530765 | 0.430883 | 0.471527 | — |
| B-variable-UV8 | — | 0.435682 | 0.476580 | — / +0.004799 / +0.005053 |
| B-variable-UV8-UTC | — | 0.436154 | 0.477264 | — / +0.005271 / +0.005737 |
| D03 | 0.532452 | 0.433733 | 0.473675 | +0.001687 / +0.002850 / +0.002148 |

F2 transfiere pesos de F1 y F3 transfiere pesos de F1/F2. Los tres cortes son de desarrollo reutilizado. Los resultados miden los reajustes exteriores, previos a clipping. El test de los candidatos definitivos carece de etiquetas disponibles. [Comparación](../../.local-runs/phase08b-s3/session5-comparable.json) · [Bandas UTC](../../.local-runs/phase08b-s3/session6-regimes.json)

### Política congelada

- UV8 ajusta en las horas oficiales de F1–F3 con el mismo peso por fold y el MSE de B como normalizador por variable. La penalización hacia B es 0.10. RH/T usa seis miembros y U/V añade W01/W02. Los archivos guardan los coeficientes completos.
- UTC conserva las bandas 00–05, 06–11, 12–17 y 18–23 UTC. Usa penalización 0.50 hacia UV8 y requiere 24 instantes y 10.000 pares instante-celda por grupo en cada fold de ajuste. UV8 es el fallback. Los cuatro grupos cumplieron el mínimo.
- D03 preserva RH/T de B y combina U/V al 50 % de B, 25 % de W01 y 25 % de W02.
- W01 y W02 usan la mediana de 22, 17 y 14 épocas seleccionadas internamente en desarrollo. Mantienen el horizonte OneCycle de 25 épocas, lote 32, AdamW, semilla 0, ventana starter, DEM y objetivo evaluado. Se usa train oficial completo para los checkpoints definitivos. Junio final queda fuera del ajuste de mezclas y la selección de épocas. W01 minimiza MSE de residuos normalizados. W02 minimiza MSE de U/V en unidades físicas escalado por los denominadores de referencia. Se reprodujo exactamente la pérdida de su primera época exterior en F3 con semilla 0 (0.5251579360271893). [Cotejo](../../.local-runs/phase08b-production-v2/W02-loss-parity-F3.jsonl)
- El B definitivo reutiliza E04/calibrado/dilatada/U-Net en épocas 16/16/16/17 con la política histórica. Las épocas de los reajustes F1, F2 y F3 fueron 18/18/19/19, 19/18/19/19 y 16/16/16/16. La producción histórica baraja los índices en sitio con NumPy global; el reajuste exterior aplica permutaciones independientes con Generator. También cambia la longitud del prefijo y con ello la cantidad de pasos de OneCycle. Ridge y Kernel conservan rango/alphas y usan estadísticas de train completo. Estas diferencias limitan la extrapolación de los resultados comparables a los bundles definitivos.

[Pesos y configuración](../../experiments/configs/phase08b_production_v2.json) · [Notebook](../../train/kaggle_submission_phase08b_v2.ipynb)

### Reglas y cuota

Las bases v1.3 exigen datos oficiales para ajuste e inferencia y coincidencia exacta del nombre del equipo. Los insumos locales coinciden con los SHA-256 de A01. El PDF oficial del reto documenta diez envíos diarios y dos selecciones finales. El registro inicial indicaba cinco. El límite activo y el saldo del equipo requieren acceso autenticado a Kaggle. La consulta pública de Rules no permitió verificarlos. Los derivados y CSV se mantienen locales. [Bases locales](../../.local-runs/phase08/official/Bases_Hackathon_IA_PUCP_2026.pdf) · [Cotejo anterior](08_final_evaluation.md#reglas-y-procedencia) · [Kaggle Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules)

### Confirmación acotada en F3

Se mantuvieron los seis miembros de B y los coeficientes históricos ajustados en F1/F2. W01 y W02 se reajustaron en 2.239 horas a 14 épocas fijas. El criterio es IC95 % de tres días positivo contra B en las tres semillas. La prueba caracteriza sensibilidad de los especialistas en F3. Los pesos de producción usan los tres folds.

| Semilla | Candidato | Skill | ΔSkill vs B | IC95 % de tres días |
| --- | --- | ---: | ---: | --- |
| 0 | UV8 | 0.476580 | +0.005053 | [+0.000990, +0.008097] |
| 0 | UV8_UTC | 0.477264 | +0.005737 | [+0.001142, +0.009182] |
| 0 | D03 | 0.473675 | +0.002148 | [-0.000001, +0.003646] |
| 1 | UV8 | 0.477081 | +0.005554 | [+0.002419, +0.007957] |
| 1 | UV8_UTC | 0.477883 | +0.006356 | [+0.002906, +0.008948] |
| 1 | D03 | 0.473988 | +0.002461 | [+0.000872, +0.003758] |
| 2 | UV8 | 0.477122 | +0.005595 | [+0.002206, +0.008095] |
| 2 | UV8_UTC | 0.477827 | +0.006300 | [+0.002584, +0.009033] |
| 2 | D03 | 0.473563 | +0.002036 | [+0.000634, +0.002797] |

[Diagnósticos y hashes de semillas](../../.local-runs/phase08b-production-v2/stability-F3-3seeds.json)

### Validación de producción

| Candidato | Evidencia de estabilidad F3 | SHA-256 del CSV |
| --- | --- | --- |
| B-variable-UV8 | confirmed_across_3_seeds_on_F3 | `8b723ae8769d49bde39909197b018dbf54c249cacc50e38321675117ccd245f4` |
| B-variable-UV8-UTC | confirmed_across_3_seeds_on_F3 | `96b36333494290ddcbd8574bade0a6d732360b79bbc056e07fa76f822810019c` |
| D03 | exploratory | `f836f73eca9ac96da14efb5773f5dbfe1f823e997054d73c097e145903129ad3` |

W01 y W02 registraron 1186.3 s y 45970.6 s de reloj de pared en CPU. El reloj de W02 incluye pausas largas del equipo y no mide tiempo activo de cómputo. Cada CSV cubre 646.800 IDs, 264 instantes y 2.450 celdas por instante. Se comprobó el orden de la plantilla, unicidad, finitud, RH dentro de 0–100, Kelvin, viento en m/s, orientación WRF y tres decimales. El notebook aislado regeneró los tres hashes. RH/T de D03 coincide a tres decimales con el B congelado. E16, B y C mantienen los hashes registrados. Se registraron pesos y perturbaciones por miembro. UV8 conserva prioridad por la transferencia histórica y por la política más simple que UTC. El cupo autenticado y la identidad del envío público siguen pendientes.

[Validación](../../.local-runs/phase08b-production-v2/output/validation.json) · [Manifiesto](../../.local-runs/phase08b-production-v2/output/manifest.sha256) · [Recarga independiente](../../.local-runs/phase08b-production-v2/independent_verification.json) · [Pesos](../../.local-runs/phase08b-production-v2/output/weights_and_config.json) · [W01](../../.local-runs/phase08b-production-v2/bundles/W01) · [W02](../../.local-runs/phase08b-production-v2/bundles/W02) · [UV8](../../.local-runs/phase08b-production-v2/output/submission_phase08b_UV8.csv) · [UV8_UTC](../../.local-runs/phase08b-production-v2/output/submission_phase08b_UV8_UTC.csv) · [D03](../../.local-runs/phase08b-production-v2/output/submission_phase08b_D03.csv)

## Séptima sesión — Adaptación estacional

| Candidato público | Archivo | Skill |
| --- | --- | ---: |
| UV8-UTC | submission_phase08b_UV8_UTC.csv | 0.47867 |
| UV8 | submission_phase08b_UV8.csv | 0.47812 |
| D03 | submission_phase08b_D03.csv | 0.47412 |
| Candidato pendiente de identificar | — | 0.47272 |
| E16 original | submission.csv de fase 08 | 0.45773 |

UV8-UTC es referencia y respaldo. Gana +0.02094 frente a E16 y queda a 0.05530 del líder histórico de 0.53397. Se conserva el orden de desarrollo D03 < UV8 < UV8-UTC. El incremento de UTC sobre UV8 fue +0.000578 local y +0.000550 público. La coincidencia apoya la transferencia cronológica en este contraste. Objetivos orientativos >0.50, >0.534 y ≥0.55. [Registro público](../../experiments/submissions.json)

### Baselines y cambio de distribución

| Candidato | F1 | F2 | F3 |
| --- | ---: | ---: | ---: |
| Original | 0.478502 | 0.344642 | 0.315717 |
| days30 | 0.484950 | 0.367277 | 0.399272 |
| half15 | 0.482571 | 0.365569 | 0.396744 |
| SR00 | 0.477791 | 0.395059 | 0.432963 |
| SR01 | 0.477115 | 0.395426 | 0.434679 |
| SR02 | 0.477672 | 0.396365 | 0.435642 |
| SK00 | 0.502388 | 0.379659 | 0.414215 |
| SK01 | 0.501753 | 0.379238 | 0.422014 |
| SK02 | 0.502661 | 0.381019 | 0.422803 |

Paridad de RMSE oficial en los nueve resultados históricos de climatología. days30 aporta +0.006448/+0.022634/+0.083555. IC95 % de tres días [−0.00427,+0.01682], [+0.01729,+0.02722], [+0.06017,+0.10251]. half15 aporta +0.004069/+0.020927/+0.081027 y sus tres IC son positivos. N efectivo por UTC de half15 25.25–28.11, 32.14–35.03, 37.64–39.26. days30 cuenta 21–25, 24–26 y 28–29 muestras por hora. N efectivo mide concentración.

Aportes aditivos RH/T/U/V de days30 +0.007336/+0.008362/+0.002301/+0.004636 en F2 y +0.027952/+0.026162/+0.010776/+0.018665 en F3. RH/T explican 69 % y 65 % respectivamente. En F3 el sesgo RH baja de +8.19 a +5.23 puntos, y el térmico de −0.135 a −0.021 K. Cambia también la varianza residual. La amplitud horaria WRF de abril a junio de desarrollo sube de 17.67 a 23.31 puntos RH y de 6.11 a 8.03 K. La amplitud U baja de 1.21 a 1.08 m/s. La causa física queda abierta.

El diagnóstico estratifica por mes, UTC y terciles del DEM oficial. Incluye cuantiles, anomalías WRF respecto al prefijo F1, saturación diagnóstica RH ≥95, viento fuerte según p90 del ajuste, dirección por octantes excluyendo calma <0.5 m/s y dispersión espacial. Los informes por fold incluyen Skill oficial y all-hours, RMSE, MAE, sesgo, cobertura, RH fuera de rango, error por UTC/elevación y bootstrap. [Distribución](../../.local-runs/phase08b-session7/distribution.json) · [F1](../../.local-runs/phase08b-session7/F1.json) · [F2](../../.local-runs/phase08b-session7/F2.json) · [F3](../../.local-runs/phase08b-session7/F3.json) · [Referencias days60, half30 y half60](../../.local-runs/phase08b-s3/session6-interim.json)

### Modelos estadísticos y ensembles

SR usa Ridge EOF64 con alpha 0.10n. SK usa Kernel Ridge 0.01n, gamma inverso de la dimensión. Sufijos 00, 01, 02 corresponden a original, days30 y half15. SK02 gana +0.008588 en F3 sobre SK00 (IC [+0.00591,+0.01105]). SR02 gana +0.002678 en F3 con IC que cruza cero. En F1 SR02 pierde −0.000113. SK02 F3 tiene RMSE RH/T/U/V 11.7245/1.0284/1.6937/1.4946 y sesgo +4.7978/−0.0928/−0.0566/−0.0455. Los controles originales se reutilizaron con paridad de fechas y RMSE. La ablación Ridge 0.30n se reporta abajo.

Sustituir Kernel por SK02 en UV8-UTC gana +0.000535 en F2 (IC [+0.000344,+0.000683]) y +0.001371 en F3 (IC [+0.001086,+0.001533]). SK01 aporta +0.000482 y +0.001607. Añadir 25 % de SR02 gana +0.001007 y +0.001320, con ambos IC cruzando cero. Las pruebas incluyen matrices Q, sesgos, correlaciones, adiciones 25/50 % y sustituciones controladas en B, UV8 y UV8-UTC. E04 sirve de control adicional. UV8 y UTC tienen evidencia transferida en F2/F3. Umbrales orientativos de ganancia +0.001 marginal, +0.005 pequeña, +0.010 relevante, +0.015 prioritaria, +0.030 competitiva y +0.050 de gran magnitud. Mantener UV8-UTC para el próximo envío y conservar SK02 como ablación. [Mezclas](../../.local-runs/phase08b-session7-ensembles)

### Piloto causal y matriz neuronal

Piloto causal con calentamiento de 14 días, 48 instantes WRF duplicados excluidos y media residual ajustada sobre el mismo subconjunto en ambos brazos. La referencia exterior se congela y es común, para medir el efecto de cambiar los residuos de entrenamiento. days30 causal cambia el Skill en −0.002172/+0.001613/+0.017531. half15 cambia −0.001708/+0.002018/+0.016705. IC95 % de F3 [+0.008480,+0.023231] y [+0.008778,+0.021666], respectivamente. La caída en F1 tiene IC negativos en ambos brazos y limita la generalización. S05/S06 neuronales siguen condicionados a la evidencia principal. [Piloto](../../.local-runs/phase08b-session7-causal)

S00 reutiliza E04 reajustado. Se prioriza F3 para S02/S03/S04/S01 por costo CPU y por la divergencia observada. Selección interna con E04 a 25 épocas, semilla 0, lote 32, AdamW y OneCycle. Cada brazo debe completar el reajuste antes de reportar resultados exteriores. Viento, RH/T, semillas y ampliación de pesos quedan condicionados. [Control S00](../../.local-runs/phase08b-s3) · [Curvas nuevas](../../.local-runs/phase08b-session7-neural/F3) · [Ejecutor](../../experiments/phase08b_session7.py)

S00 conserva Skill exterior 0.515330/0.412843/0.439685 en F1–F3. En la selección interna de F3, S02 alcanza 0.484890 a la época 20 frente a 0.475472 de S00 a la época 16. Tiempo de selección medido de S02 940.6 s en CPU, 143.956 parámetros y pico RAM del proceso 1.13 GB. La diferencia de +0.009418 es interna. [Curvas internas](../../.local-runs/phase08b-session7-neural/F3/curvas-internas-S00-S02.png) · [Selección S02](../../.local-runs/phase08b-session7-neural/F3/S02/selection.json)

**S02 exterior F3: 0.455502, +0.015817 vs S00 (IC95 % de tres días [+0.007371,+0.020577]).** RMSE RH/T/U/V 9.8892/0.9512/1.6480/1.4862 y sesgo −0.9016/+0.0888/−0.0557/−0.0446. Cobertura 120 horas oficiales completas y 1.878 valores RH fuera de rango antes de clipping. El reajuste tomó 1.017,8 s en CPU y 1,20 GB de pico del proceso. La señal alcanza el umbral prioritario frente a E04 en F3. Se inició el contraste de S02 en F2/F1. [Reajuste S02](../../.local-runs/phase08b-session7-neural/F3/S02/refit.json) · [Curva de reajuste](../../.local-runs/phase08b-session7-neural/F3/S02/refit.jsonl)

El Skill all-hours de S02 F3 es 0.440083. Aportes oficiales RH/T/U/V de +0.006905/+0.003513/+0.002551/+0.002848. RH y T explican 66 % de la mejora total y ambas componentes de viento también aportan. En viento fuerte, S02 tiene RMSE de rapidez 2.835 m/s y de ángulo 23.21°. El resultado orienta la especialización termodinámica si se confirma en otro fold.

**S02 exterior F2: 0.412142, −0.000701 vs S00 (IC95 % [−0.004250,+0.002664]).** La ligera ventaja interna no se trasladó al reajuste. RMSE RH/T/U/V 10.1565/1.0507/1.7708/1.6301. Sesgo +0.6447/−0.0637/−0.1444/−0.0234. Reajuste a 19 épocas en 728.1 s de CPU. [Reajuste S02 F2](../../.local-runs/phase08b-session7-neural/F2/S02/refit.json)

**S02 exterior F1: 0.518569, +0.003240 vs S00 (IC95 % [+0.001845,+0.005086]).** RMSE RH/T/U/V 7.9810/0.8525/1.5090/1.3250. Sesgo −0.1315/−0.0687/−0.0305/+0.0007. Reajuste a 18 épocas en 355.4 s CPU. S02 mejora dos de tres folds, con efecto prioritario solo en F3. [Reajuste S02 F1](../../.local-runs/phase08b-session7-neural/F1/S02/refit.json)

En F3, UV8-UTC + 25 % de S02 obtiene 0.481727 (+0.004463, IC95 % [+0.001017,+0.007108]). Sustituir E04 por S02 con los mismos pesos UTC obtiene 0.480492 (+0.003228, IC [+0.001817,+0.004153]). Añadir 50 % obtiene +0.002252 con IC que cruza cero. Se verificó paridad de UV8-UTC con los pesos históricos de F1/F2. Conservar la adición de 25 % y la sustitución para el mismo contraste en F2. La ventaja competitiva sigue pendiente de transferencia y semillas adicionales. [Mezclas fijas con S02](../../.local-runs/phase08b-session7-neural/F3/S02-UV8-UTC.json)

En F2, añadir S02 al 25 % cambia −0.001567 (IC95 % [−0.002315,−0.000889]). Al 50 % cambia −0.006146 (IC [−0.007788,−0.004642]). Sustituir E04 cambia −0.000171 (IC [−0.000590,+0.000195]). Mantener UV8-UTC sin reemplazo. Las pruebas de S02 muestran complementariedad dependiente del fold. [Mezclas F2 y matriz Q](../../.local-runs/phase08b-session7-neural-mixes/F2.json)

La pérdida half15 concentra el 48.5 %, 44.8 % y 50.5 % del peso de reajuste en los últimos 15 días de F1–F3. El N efectivo de reajuste es 668.3/834.0/935.8 horas. En F3 la mediana del peso es 0.0905 y el mínimo 0.00818. Estas cifras describen el calendario de ponderación. La evidencia de efecto predictivo y estabilidad del gradiente queda en los contrastes S00/S04 y S02/S03. [Calendario](../../.local-runs/phase08b-session7/weighted-loss-schedule.json)

En selección interna de F3, S03 seleccionó época 16 con Skill 0.484956, casi igual a S02 (0.484890). En época 25, MSE ponderada global 0.47833 y MSE uniforme 0.61283. El máximo de norma de gradiente durante las 25 épocas fue 3.437 y en la última fue 0.592. Selección en 1.209,4 s CPU. El contraste exterior figura abajo. S02 en F2 seleccionó época 19 (0.543995 vs 0.540446 de S00 interno). [Curvas S03](../../.local-runs/phase08b-session7-neural/F3/S03/selection.jsonl) · [Selección S02 F2](../../.local-runs/phase08b-session7-neural/F2/S02/selection.json)

**S03 exterior F3: 0.443772, −0.011730 vs S02** (IC95 % [−0.018951,−0.003144]). Frente a S00 suma +0.004087, con IC [−0.000962,+0.008087]. La ponderación half15 empeoró la generalización al añadirla al baseline half15. RMSE RH/T/U/V 10.3789/0.9789/1.6782/1.4925 y sesgo +1.9998/+0.0470/−0.0075/−0.1132. Reajuste de 16 épocas en 934.5 s CPU y pico RAM 1.20 GB. S04 mide la ponderación con baseline original y conserva su contraste pendiente. [Reajuste S03](../../.local-runs/phase08b-session7-neural/F3/S03/refit.json) · [Contraste S03/S02](../../.local-runs/phase08b-session7-neural/F3/S03-vs-S02.json)

[Curvas de pérdida y gradiente S03](../../.local-runs/phase08b-session7-neural/F3/S03/curvas-ponderacion.png)

**S04 exterior F3: 0.438621, −0.001063 vs S00** (IC95 % [−0.012385,+0.009055]). S03 supera S04 por +0.005150 con IC [−0.007763,+0.016623]. RMSE RH/T/U/V de S04 9.7862/0.9935/1.7223/1.5351 y sesgo +0.9071/+0.0650/−0.0250/−0.0586. La selección interna de 16 épocas se recuperó tras el reinicio y se reutilizó sin repetirla. Reajuste medido de 866.7 s en CPU. En su última época, MSE ponderada global 0.54608, uniforme 0.68034, máximo de norma del gradiente 0.852. La prueba de ponderación half15 carece de ganancia exterior demostrada en ambos baselines. [Reajuste S04](../../.local-runs/phase08b-session7-recovery/F3/S04/refit.json) · [Contraste S03/S04](../../.local-runs/phase08b-session7-neural/F3/S03-vs-S04.json)

**S01 exterior F3: 0.452047, +0.012362 vs S00** (IC95 % [+0.002507,+0.018582]). RMSE RH/T/U/V 10.1327/0.9464/1.6746/1.4793 y sesgo −1.3312/+0.1440/−0.1181/−0.0639. Selección interna 0.479015, época 20. Selección y reajuste en 1.068,0 y 615,9 s, respectivamente, con pico de reajuste 1.20 GB. S02 mantiene el mejor Skill de la matriz F3. Se inició el contraste de S01 en F1/F2 por superar +0.010 en F3. [Reajuste S01](../../.local-runs/phase08b-session7-neural/F3/S01/refit.json) · [Matriz de contrastes F3](../../.local-runs/phase08b-session7-neural-comparisons/F3.json)

En F3, añadir S01 al 25 % a UV8-UTC gana +0.005234 (IC95 % [+0.001001,+0.008291]). Sustituir E04 aporta +0.003557 (IC [+0.001760,+0.004687]) y añadir S01 al 50 % da +0.002662 con IC que cruza cero. Se conserva el mismo contraste para F2. [Mezclas S01 y momentos de error](../../.local-runs/phase08b-session7-neural-mixes-S01/F3.json) · [Curvas reales de la matriz F3](../../.local-runs/phase08b-session7-neural/F3/curvas-matriz-F3.png)

Etapa estadística 18.4/28.0/27.1 s de pared por fold y pico de proceso hasta 1.47 GB. En CPU con entrenamiento concurrente, diez lotes de 32 horas de F3 tras calentamiento dan p50/p95 de 879/1.016 ms para SR02 y 907/989 ms para SK02. Incluyen preparación de características, solución y decodificación con la representación residual ya ajustada. El alcance excluye carga de bundles y latencia de ensemble. PyTorch 2.15.0+cpu, CUDA indisponible. Quedan pendientes latencia neuronal y tamaño de nuevos bundles definitivos. Se usaron solo los cortes de desarrollo. 08B permanece abierta y los ensayos estadísticos no demuestran una mejora de magnitud competitiva. [Latencia](../../.local-runs/phase08b-session7-latency/F3.json) · [Hipótesis](../research/HYPOTHESES.md#08b--hipótesis-estacionales)

### Ablaciones y descomposición adicionales

Ridge 0.30n mejora el control original SR00 en +0.016541/+0.011549/+0.006950. A igual alpha 0.30n, half15 cambia el Skill en −0.000104/+0.001501/+0.003325 y el IC excluye cero solo en F2. days30 cambia −0.000693/+0.000207/+0.002243, con IC que cruzan cero en los tres cortes. La mejora de regularización se mide aparte del efecto estacional. [Ridge 0.30n](../../.local-runs/phase08b-session7-ridge30)

La primera ablación recalculó el control 0.30n que ya estaba archivado. Se verificó igualdad exacta de Skill en los tres folds y el ejecutor ahora carga el control histórico con verificación de alpha y timestamps.

En F2, el descenso del MSE de RH con days30 se descompone en 2.80 por reducción de sesgo cuadrático y 15.34 por reducción de varianza. En F3 son 39.63 y 38.81. En T la varianza explica 0.156 de 0.170 K² en F2 y 0.482 de 0.500 K² en F3.

En el tercil bajo de elevación, days30 reduce RMSE RH/T en 1.695 puntos/0.158 K en F2 y 6.139 puntos/0.453 K en F3. En F3 reduce RMSE de U/V fuerte de 3.834/3.102 a 3.560/2.473 m/s. El diagnóstico adicional desglosa rapidez, ángulo y periodo. [Rapidez, dirección y periodo](../../.local-runs/phase08b-session7-diagnostics)

### Reproducción privada

Ejecutar con el Python de `.venv` desde la raíz. Usar un destino local nuevo en cada invocación. Los comparadores históricos requieren los archivos de la sexta sesión.

```powershell
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-mix --ensembles-from .local-runs/phase08b-session7-repro
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-causal --causal
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-ridge30 --ridge30
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-diag --diagnostics-from .local-runs/phase08b-session7-repro
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-latency --latency
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session7-repro-neural --neural S02 S03 S04 S01 --fold F3
```

Verificación técnica: 20 pruebas de unittest, chequeo sintético de hueco, fallback y N efectivo, cotejo SHA-256 de los insumos de desarrollo y los tres CSV públicos. El protocolo conserva el horizonte OneCycle. Se interrumpe por pérdidas o gradientes no finitos, y la decisión de confirmar un brazo usa toda su trayectoria y reajuste, sin descartar arquitecturas con dos épocas.

Perfil de la arquitectura E04: p50/p95 de 488/635 ms para 32 horas, con entradas preparadas, decodificación half15 y entrenamiento concurrente en CPU. La prueba usó pesos sin ajustar para medir el costo computacional de la arquitectura. La estimación del costo de añadir S02 requiere sumar su ejecución al ensemble y cotejar de extremo a extremo. [Perfil de arquitectura](../../.local-runs/phase08b-session7-latency/E04-architecture-F3.json)

En F1, B + 25 % de S02 gana +0.001357 (IC95 % [+0.000655,+0.001883]). Sustituir E04 en B gana +0.000329 (IC [+0.000097,+0.000617]). La mezcla al 50 % da −0.000263 y su IC cruza cero. UV8-UTC se compara solo en F2/F3 bajo transferencia cronológica. [Mezclas F1](../../.local-runs/phase08b-session7-neural-mixes-F1/F1.json)

Inventario de UV8-UTC congelado: 129.49 MB sumando los siete directorios de bundles existentes, de los cuales 119.55 MB pertenecen al bundle estadístico y 3.57 MB a los seis archivos neuronales de pesos. Tamaños medidos en disco, con metadatos locales incluidos en el total. Los candidatos adaptativos de desarrollo aún carecen de bundle de producción.

Por antigüedad del corte de reajuste en F3, S02 frente a S00 gana +0.02720, +0.01419 y +0.00477 en los tramos de 0–5, 5–10 y 10–15 días. S03 frente a S02 pierde −0.02491, −0.00619 y −0.00133 en esos tramos. Las diferencias describen tres intervalos del mismo fold. [Skill y RMSE por tramo](../../.local-runs/phase08b-session7-neural/F3/forecast-age.json)

### Confirmación y recomendación de séptima sesión

| Candidato | F1 | F2 | F3 |
| --- | ---: | ---: | ---: |
| S00 · E04 original | 0.515330 | 0.412843 | 0.439685 |
| S01 · days30 | 0.516073 | 0.404613 | 0.452047 |
| S02 · half15 | 0.518569 | 0.412142 | 0.455502 |
| S03 · half15 y pérdida ponderada | — | — | 0.443772 |
| S04 · original y pérdida ponderada | — | — | 0.438621 |

S01 quedó +0.000744 en F1 (IC95 % [−0.001570,+0.002936]) y −0.008230 en F2 (IC [−0.011371,−0.005663]). Reajustes a 18/19 épocas en 362.1/403.1 s de CPU. En F2, añadir S01 al 25 % resta −0.002666 a UV8-UTC (IC [−0.003692,−0.001789]), y sustituir E04 resta −0.000565 (IC [−0.000960,−0.000223]). La mezcla al 50 % pierde −0.008896. [Reajuste F1](../../.local-runs/phase08b-session7-neural/F1/S01/refit.json) · [Reajuste F2](../../.local-runs/phase08b-session7-neural/F2/S01/refit.json) · [Mezclas F2](../../.local-runs/phase08b-session7-neural-mixes-S01-F2/F2.json)

La señal estacional es clara en el baseline y aprovechable por E04 en ciertos periodos. half15 es el mejor candidato individual de la matriz F3 y favorece también F1. Ambas mezclas neuronales invierten el signo entre F2 y F3. Kernel-half15 conserva una ganancia reproducida y marginal en el ensemble. La climatología causal estadística aporta una hipótesis prometedora para F3 y pierde en F1. Se mantienen pendientes las especializaciones vectorial y RH/T, S05/S06 neuronales, semillas adicionales y ampliación de pesos por falta de transferencia suficientemente estable. La matriz inicial se completó en CPU tras recuperar la selección de S04. F1–F3 son desarrollo reutilizado. El holdout final y test quedaron fuera. No se entrenaron variantes de producción ni se generaron envíos. **Recomendación: usar el UV8-UTC congelado.** La fase 08B sigue abierta para revisión.

## Octava sesión — Horizonte, especialización RH/T y anomalías GFS

La séptima sesión queda aprobada en [D046](../DECISIONS.md#d046--aprobación-técnica-de-la-séptima-sesión-08b). Los contrastes usan predicciones exteriores archivadas y los denominadores oficiales. F1–F3 son cortes reutilizados de desarrollo. B sustituye explícitamente a la referencia UV8-UTC en F1, donde aún falta una política de transferencia. PyTorch 2.15.0+cpu sin CUDA, ocho procesadores lógicos.

### Horizonte desde el corte

| Fold | 0–5 d | 5–10 d | 10–15 d | 15–20 d | 20–30 d |
| --- | ---: | ---: | ---: | ---: | ---: |
| F1 horas oficiales / programadas | 40/40 | 40/40 | 40/40 | 40/40 | 47/80 |
| F2 horas oficiales / programadas | 40/40 | 40/40 | 40/40 | 39/40 | 80/80 |
| F3 horas oficiales / programadas | 40/40 | 40/40 | 40/40 | 0/0 | 0/0 |
| F1 Δ S02 frente a E04 | −0.00158 | +0.00597 | +0.00174 | +0.00600 | +0.00441 |
| F2 Δ S02 frente a E04 | −0.00026 | +0.00362 | −0.00732 | −0.00640 | +0.00305 |
| F3 Δ S02 frente a E04 | +0.02720 | +0.01419 | +0.00477 | — | — |

F1 tiene 33 huecos oficiales entre 20 y 30 días y F2 uno entre 15 y 20 días. F3 termina al día 15. El descenso monótono de F3 carece de réplica en F1 y F2. En F2, los intervalos de tres días de 10–15 y 15–20 días son negativos y la diferencia vuelve a ser positiva entre 20 y 30 días, con IC que cruza cero. F1 conserva IC95 % positivo en 15–20 y 20–30 días. La matriz conserva RMSE y Skill de los baselines, E04, S01/S02, SK00–SK02 y mezclas en cada banda, fechas faltantes relativas al corte e IC95 % pareados de uno y tres días. Tiempo total 116.62 s. [Matriz y huecos](../../.local-runs/phase08b-session8/diagnostics.json) · [Gráfico por horizonte](../../.local-runs/phase08b-session8/horizonte-s02.png)

### Sustituciones fijas dentro del ensemble

| Sustitución | Δ F1 frente a B | Δ F2 frente a UV8-UTC | Δ F3 frente a UV8-UTC |
| --- | ---: | ---: | ---: |
| S02 solo RH | −0.000031 | +0.000026 | +0.001255 |
| S02 solo T | +0.000019 | −0.000382 | +0.000793 |
| S02 RH/T | −0.000012 | −0.000356 | +0.002048 |
| S02 U/V | +0.000341 | +0.000185 | +0.001180 |
| S02 completo | +0.000329 | −0.000171 | +0.003228 |
| Mezcla 25 % S02 en RH/T | +0.000568 | −0.001077 | +0.003542 |
| SK02 por Kernel | +0.000256 | +0.000535 | +0.001371 |

En F3 RH/T representa aproximadamente 63 % de la ganancia al sustituir E04 por S02. U/V aporta en F1 y F3, con IC95 % positivos, y es inconcluyente en F2. Por eso se mantienen los pesos de viento de UV8-UTC para producción. RH/T cambia de signo entre F2 y F3 con IC de tres días que excluyen cero. SK02 da IC95 % [+0.000344,+0.000683] en F2 y [+0.001086,+0.001533] en F3. UV8-UTC local obtiene 0.436154 y 0.477264; su sustitución SK02 obtiene 0.436688 y 0.478635. Para el próximo envío manual, SK02 es el único candidato nuevo preparado y UV8-UTC de 0.47867 sigue como respaldo público confirmado. La matriz completa incluye S01 y las mezclas fijas al 25 % y 50 %. [Ablaciones y ranking de desarrollo](../../.local-runs/phase08b-session8/diagnostics.json)

### Producción privada UV8-UTC-SK02

Bases v1.3 archivadas y SHA-256 verificado. Se ajustó solo Kernel residual half15 con 2.935 horas oficiales, RBF con gamma inverso de la dimensión y regularización 0.01 por fila. El reloj de la vida media usa como ancla la hora siguiente al último entrenamiento. Se conservaron los siete miembros, bandas UTC, pesos congelados, interpolación y clipping. El control UV8-UTC conservó su SHA-256. Ajuste 6.09 s, ejecución 61.71 s en CPU. CSV validado con 646.800 IDs, 264 UTC, 2.450 celdas por UTC, orientación WRF, columnas oficiales, finitud, rangos y orden de plantilla. La recarga independiente reprodujo el hash del candidato. El candidato queda pendiente de envío manual y sin score público.

[CSV](../../.local-runs/phase08b-production-sk02/submission_phase08b_UV8_UTC_SK02.csv) · [Configuración](../../.local-runs/phase08b-production-sk02/policy.json) · [Validación](../../.local-runs/phase08b-production-sk02/validation.json) · [Recarga](../../.local-runs/phase08b-production-sk02-reload/validation.json) · [Notebook](../../train/kaggle_submission_phase08b_sk02.ipynb)

La disponibilidad operativa y el permiso de usar GFS histórico en inferencia multiescala siguen pendientes. La consulta pública de Rules/Data no mostró contenido verificable. Los experimentos de anomalías quedan en desarrollo.

El CSV se reprodujo también ejecutando el código incrustado del notebook en un proceso Python limpio, con un nuevo ajuste de SK02. Los tres CSV comparten SHA-256 `9abac62500cb114f76f3f4c960e5d75fe2c6535c425fc4c3fc12a96188da10cc`. Rangos exportados: RH 0–100 %, T 263.459–299.647 K, U −15.956–10.598 m/s y V −15.841–10.577 m/s. [Validación del notebook](../../.local-runs/phase08b-production-sk02-notebook/validation.json)

Los huecos oficiales abarcan del 24 al 27 de abril completos y el 28 de abril a las 15 UTC en F1, y el 17 de mayo a las 06 UTC en F2. Las ocho horas del 31 de mayo también faltan en F2 y caen fuera de los tramos solicitados.

| Candidato | F2 | F3 | Media F2/F3 |
| --- | ---: | ---: | ---: |
| UV8-UTC + 25 % S01 solo en RH/T | 0.435023 | 0.481456 | 0.458240 |
| UV8-UTC con E04 sustituido por S02 | 0.435983 | 0.480492 | 0.458238 |
| UV8-UTC con E04 sustituido por S01 | 0.435588 | 0.480821 | 0.458204 |
| UV8-UTC + 25 % S02 completo | 0.434587 | 0.481727 | 0.458157 |
| UV8-UTC + 25 % S01 completo | 0.433487 | 0.482498 | 0.457992 |
| UV8-UTC-SK02 | 0.436688 | 0.478635 | 0.457662 |
| UV8-UTC | 0.436154 | 0.477264 | 0.456709 |

La media usa los dos folds con transferencia válida de UV8-UTC. Las cinco primeras variantes de la tabla empeoran F2. SK02 es el candidato preparado por su ganancia en ambos folds.

### Anomalías lentas y rápidas en desarrollo

La climatología horaria queda congelada por prefijo. La media lenta usa GFS estrictamente anterior de la misma hora UTC, con ventanas de 3, 7 y 14 días reales. Se exige calentamiento de ventana completa, al menos 2/4/7 observaciones respectivamente y una observación de hasta 48 h de edad. Con cobertura insuficiente se usa componente lenta cero. El detalle reporta cobertura por UTC, conteos, edades y RMS normalizado de cada componente. El control de coeficientes unitarios reprodujo A00 tras interpolar con tolerancia absoluta de 4e-5. La prueba sintética confirmó exclusión de la observación actual y fallback con huecos.

| Control | F1 | F2 | F3 |
| --- | ---: | ---: | ---: |
| A00 original | 0.478502 | 0.344642 | 0.315717 |
| A00 calibrado, un coeficiente por variable | 0.487242 | 0.350622 | 0.327744 |
| A01 · 3 d | 0.482905 | 0.349268 | 0.317332 |
| A01 · 7 d | 0.480918 | 0.348915 | 0.315353 |
| A01 · 14 d | 0.478285 | 0.348768 | 0.312803 |
| A02 · 3 d | 0.487557 | 0.352385 | 0.339309 |
| A02 · 7 d | 0.486229 | 0.351266 | 0.340953 |
| A02 · 14 d | 0.484762 | 0.351085 | 0.338787 |

Frente a A00 calibrado, A02 de 3 días gana +0.000315, +0.001763 y +0.011565. Sus IC95 % de tres días son [−0.002115,+0.001761], [+0.000614,+0.002833] y [+0.009542,+0.015100]. A02 de 7 y 14 días empeora F1 con IC negativos. A01 de 7 y 14 días cae en F3 frente a A00. A02 de 3 días supera days30 y half15 en F1 y queda por debajo de ambos en F2/F3. La separación añade información más allá del reescalado por variable en F2/F3. El diagnóstico tomó 119.68 s. [Coeficientes, cobertura, costos, RMSE e intervalos](../../.local-runs/phase08b-session8/multiscale-calibrated.json)

La réplica de tres días sobre half15 conserva el patrón. A02 obtiene 0.491315/0.372869/0.417072 en F1–F3. Frente a half15 calibrado con un coeficiente por variable gana +0.000394/+0.001565/+0.005496. IC95 % de tres días [−0.002321,+0.002037], [+0.000523,+0.002577] y [+0.003133,+0.009382], respectivamente. Persiste la señal incremental en F2/F3 y F1 sigue inconcluyente. Un piloto M02 de tres días es la siguiente comparación neuronal multiescala en desarrollo. A03 queda pendiente. La réplica tomó 75.10 s. [Réplica pareada con half15](../../.local-runs/phase08b-session8/multiscale-half15.json)

El soporte exterior de 3/7/14 días es 191/184/199 de 207 horas oficiales en F1, 239/230/239 de 239 en F2 y 120/120/120 en F3. En half15 a tres días, la reducción de RMSE RH frente a escala única es 0.02748/0.13487/0.40575 puntos porcentuales en F1–F3. En T es −0.00188/+0.00244/+0.01357 K. La señal termodinámica se concentra en RH.

### Especialización RH/T

TH00 es E04 archivado. TH01 conserva la ventana y el encoder E04 y ajusta una cabeza RH/T. TH02 conserva la misma red con baseline half15. Se ajustan escalas en el prefijo, se selecciona por Skill RH/T en el tramo interno y se reajusta desde la semilla inicial con pérdida uniforme y el mismo horizonte OneCycle. El contraste exterior usa U/V de TH00.

TH01 F1 registra Skill 0.515507, Δ +0.000177 frente a TH00, IC95 % de tres días [−0.001349,+0.001401]. RMSE RH/T de 7.89550 puntos porcentuales y 0.86204 K. Sesgos −0.31320 puntos porcentuales y −0.03301 K. Se seleccionó época 14. Selección 384.85 s, reajuste 295.23 s, 143,826 parámetros. [Métricas y costo](../../.local-runs/phase08b-session8-thermo/F1/TH01/refit.json) · [Selección](../../.local-runs/phase08b-session8-thermo/F1/TH01/selection.jsonl) · [Reajuste](../../.local-runs/phase08b-session8-thermo/F1/TH01/refit.jsonl)

TH02 F1 registra Skill 0.515511 y Δ +0.000005 frente a TH01. IC95 % de un día [−0.001771,+0.001784] y de tres días [−0.000989,+0.002042]. RMSE RH/T de 7.89115 puntos porcentuales y 0.86236 K. Sesgos −0.21158 puntos porcentuales y −0.05695 K. La frecuencia de RH ≥95 % es 10.65 % en TH01 y 12.11 % en TH02. Con viento de B, TH01 y TH02 obtienen 0.524090 y 0.524095 frente a B 0.530765. Ambos IC95 % de tres días quedan bajo cero. El cambio de baseline carece de ganancia demostrada en este fold. TH02 seleccionó época 18. Selección 429.51 s y reajuste 360.53 s, con 143,826 parámetros. [RMSE, sesgos, saturación, UTC, elevación, horizonte, correlación y costos](../../.local-runs/phase08b-session8/thermo-F1-members.json) · [Curvas F1](../../.local-runs/phase08b-session8-thermo/F1/curvas.png)

TH01 F3 alcanza 0.444713, Δ +0.005028 frente a TH00 con U/V fijos. IC95 % de un día [−0.000919,+0.010964] y de tres días [−0.002531,+0.010412]. RMSE RH/T de 10.26081 puntos y 0.96551 K. Sesgo de +0.49147 puntos y +0.00874 K. RH ≥95 % en 1.98 % de las celdas oficiales. Con el viento de UV8-UTC, TH01 puntúa 0.463647 frente a 0.477264 del ensemble completo, Δ −0.013617 (IC95 % de tres días [−0.016627,−0.011053]). Selección a época 18 en 1153.31 s y reajuste en 824.58 s. [Métricas, cobertura y costos](../../.local-runs/phase08b-session8/thermo-F3-TH01.json) · [Curvas F3](../../.local-runs/phase08b-session8-thermo/F3/curvas.png)

TH02 F3 obtiene 0.449540, Δ +0.004827 frente a TH01 con U/V fijos. IC95 % de un día [+0.002578,+0.006966] y de tres días [+0.002024,+0.006855]. Frente a TH01, el RMSE RH baja de 10.26081 a 9.73038 puntos y T pasa de 0.96551 a 0.96883 K. Sesgos +0.42924 puntos y +0.03365 K. La saturación RH ≥95 % permanece en 1.98 %. TH02 con U/V de UV8-UTC alcanza 0.468474, Δ −0.008790 frente al ensemble completo con IC95 % de tres días [−0.013257,−0.005640]. TH02 seleccionó época 18 en 1077.96 s y reajustó en 572.26 s. El cambio de baseline ayuda a RH en F3 y resulta inconcluyente en F1. Las dos cabezas especializadas quedan por debajo del ensemble al conservar su viento. [Métricas, horizonte y correlaciones con los miembros](../../.local-runs/phase08b-session8/thermo-F3.json) · [Curvas F3](../../.local-runs/phase08b-session8-thermo/F3/curvas.png)

### Piloto neuronal M02

El control M00 reutiliza E04. M02 conserva la ventana starter, incorpora al primer convolucional cuatro mapas de anomalía lenta de tres días y estima su escala con el prefijo. Los pesos nuevos arrancan en cero. El resto de la inicialización coincide con E04. Aumenta 2.304 parámetros (143.956 → 146.260). El autocontrol reprodujo la salida inicial de E04 y verificó gradientes en los canales adicionales. Una época sintética comprobó también el runner de M02 y TH. Estas pruebas son funcionales y no producen Skill de desarrollo.

M02 terminó F2 con Skill 0.403747 frente a 0.412843 de M00, Δ −0.009096. IC95 % de un día [−0.014348,−0.003573] y de tres días [−0.016491,−0.001337]. Frente a M00, el RMSE cambió +0.0562 puntos en RH y +0.0302 K en T. La selección usó 25 épocas y eligió la 13 en 700.12 s. El reajuste tomó 418.29 s. Los costos son tiempos de pared en CPU con ejecuciones concurrentes. El incremento estadístico de A02 queda documentado y M02 no justifica ampliar a M01 ni M03. [Métricas y costos](../../.local-runs/phase08b-session8/m02-F2.json) · [Curvas F2](../../.local-runs/phase08b-session8/curvas-m02-F2.png)

### S06 · Pareado causal en F1

El control comparte los mismos ejemplos, clima congelado, encoder, OneCycle y semilla. Solo cambia la referencia para calcular los residuos de ajuste. El calentamiento de 14 días y la eliminación de 48 horas duplicadas dejan 258/519 horas de selección/reajuste en F1 y 1.496/1.855 en F3. Ambos controles mantienen las horas exteriores completas. El RMS entre la referencia causal y la congelada de reajuste es 3.30 puntos de RH y 0.248 K en F1, frente a 7.61 puntos de RH y 0.770 K en F3. El sesgo de referencia RH causal menos congelada es +1.40/+3.41 puntos, respectivamente. Este desajuste existe en el preprocesamiento. Se contrasta su efecto neuronal en F1. El autocontrol sintético verificó la exclusión de etiquetas presentes y futuras, la selección interna y el reajuste pareado. [Preflight F1 y F3](../../.local-runs/phase08b-session8/s06-preflight.json) · [Runner](../../experiments/phase08b_s06.py)

F1 S06 obtiene 0.479682 frente al control congelado 0.513497 con 207 horas oficiales idénticas. Δ −0.033815, IC95 % de un día [−0.045075,−0.022948] y de tres días [−0.040089,−0.023427]. Sube el RMSE en las cuatro variables. RH pasa de 7.83595 a 8.33469 puntos y T de 0.87457 a 0.96848 K. El control elige 22 épocas y S06 elige 1. Selección y reajuste toman 195.61/268.03 s para el control y 182.19/16.38 s para S06. El resultado se interpreta dentro del subconjunto pareado. F3 queda pendiente en la matriz reducida y el piloto estadístico de la séptima sesión conserva su resultado. [Métricas F1](../../.local-runs/phase08b-session8-s06-run/F1/results.json) · [Curvas](../../.local-runs/phase08b-session8-s06-run/F1/curvas.png)

### Reproducción local

```powershell
.venv/Scripts/python.exe experiments/phase08b_session8.py --out .local-runs/phase08b-session8-repro/diagnostics.json
.venv/Scripts/python.exe experiments/phase08b_sk02.py --out .local-runs/phase08b-production-sk02-repro
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session8-thermo-repro --neural TH01 TH02 --fold F1
.venv/Scripts/python.exe experiments/phase08b_multiscale.py --out .local-runs/phase08b-session8-repro/multiscale.json
.venv/Scripts/python.exe experiments/phase08b_multiscale.py --confirm-half15 --out .local-runs/phase08b-session8-repro/multiscale-half15.json
.venv/Scripts/python.exe experiments/phase08b_session7.py --out .local-runs/phase08b-session8-m02-repro --neural M02 --fold F2
.venv/Scripts/python.exe experiments/phase08b_s06.py --out .local-runs/phase08b-session8-s06 --fold F1
.venv/Scripts/python.exe -m unittest discover -s tests
```

### Pendientes de revisión

Se completó la matriz reducida con TH01/TH02 en F1/F3, M02 en F2 y el pareado S06 en F1. Quedan pendientes TH en F2, S06 en F3 y la confirmación con semillas adicionales si un candidato neuronal muestra complementariedad. La diferencia entre climatologías causal y congelada merece contraste en F3 cuando haya cómputo. A03, M01/M03, los especialistas exclusivos de RH o T, el viento half15 y los selectores nuevos quedan aplazados. El riesgo operativo de GFS histórico sigue abierto. Las 20 pruebas y los autocontroles sintéticos de causalidad, redes y recarga pasaron. Se actualizó el grafo. La fase 08B sigue abierta.
