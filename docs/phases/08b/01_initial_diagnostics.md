# Fase 08B — Optimización competitiva

**Primera sesión aprobada técnicamente. Segunda sesión sujeta a revisión del equipo.**

## Respaldo competitivo

E16 50/50 obtuvo **0.45773 de Skill público** según el resultado comunicado por el usuario. La referencia observada fue 0.53397, 0.52636, 0.52185 y 0.52134 para los primeros cuatro puestos. La brecha con el primero fue **0.07624**. El resultado y la procedencia están en el registro de envíos. El ID, fecha, score privado y cotejo del archivo remoto siguen pendientes. Las metas de 0.54 y 0.55+ son orientativas.

Se copiaron y cotejaron las 43 entradas del manifiesto 08, incluidos ambos bundles definitivos, configuración, notebook, CSV, registro previo e informes. La copia se encuentra en `.local-runs/phase08b-02/e16-frozen/`. El SHA-256 del CSV canónico es `2f6ed73eeba2932707ddd9d3dbcc8ea95af3e243cdd5f9b92f424a85f581829e`. Se mantienen las rutas originales. [Inventario de fase 08](../08_final_evaluation.md#artefactos-congelados) · [Registro de envíos](../../../experiments/submissions.json)

## Protocolo de la primera sesión

- Hipótesis. La curva histórica permite decidir qué aislar al extender E04, los modelos espaciales aportan errores complementarios y un predictor global puede aprovechar el residuo estructurado del baseline de anomalías de peso 1.
- F1–F3 se mantienen como referencias históricas con sus checkpoints previamente seleccionados en cada fold. El corte I1 ajusta antes del 16 de marzo y mide del 16 al 31 de marzo UTC, con 642 horas de ajuste y 88 oficiales de validación. I1 es un control retrospectivo adicional dentro del desarrollo, con baseline estadístico como referencia. La corrida decodificó únicamente las etiquetas de las primeras 2.599 horas y dejó intactos los artefactos originales. El tramo final del 16 al 30 de junio ya fue abierto en fase 08 y queda fuera de los ajustes y evaluaciones nuevas.
- Se cotejan los hashes de train y estáticos contra A01 y los originales de los bundles contra sus informes históricos. La identidad con la descarga oficial requiere acceso autenticado. Se aplica §7d de las bases v1.3. Solo intervienen entradas locales de la competencia y no se usa GFS de horas futuras. [Bases v1.3 y verificaciones pendientes](../08_final_evaluation.md#reglas-y-procedencia)
- El evaluador común reporta Skill con denominadores fijos, RMSE, MAE, sesgo y cobertura en horas oficiales y a todas las horas. Los intervalos de ΔSkill son pareados, con bloques de 1 y 3 días, 2.000 réplicas y semilla 0. El umbral de viento intenso es P90 de velocidad WRF de ajuste, con P50 como mínimo para medir dirección. También se registra RMSE de velocidad, dirección y U/V fuerte, correlaciones, tiempos, parámetros, bytes y pico de memoria del proceso. La comparación histórica usa campos crudos. El clipping de RH del CSV canónico se mantiene en la exportación.
- Para priorizar un candidato se exige cobertura completa y se busca +0.015 frente a E16 en comparación pareada, con +0.030 como prioridad alta. Se valora estabilidad por periodo y semilla. Una variante de menor mejora puede mantenerse como miembro si reduce errores de forma complementaria. Los resultados locales son exploratorios y el leaderboard queda como referencia externa.

### Reproducción

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests
.venv/Scripts/python.exe experiments/phase08b.py --out .local-runs/phase08b-repeat --freeze-source .local-runs/phase08b-02/e16-frozen
```

[Runner](../../../experiments/phase08b.py) · [Configuración](../../../experiments/configs/phase08b.json) · [Registro de experimentos](../../../experiments/registry.csv)

Pasaron 20 pruebas unitarias y los autocontroles sintéticos de EOF frente a SVD y Ridge dual frente a primal. La segunda corrida reprodujo exactamente curvas, métricas comunes, EOF y correlaciones, con cobertura completa. Añadió el IC pareado frente al baseline para I1. Los 43 hashes de la copia congelada se cotejaron de nuevo y el registro incorpora 53 filas. La primera tentativa se detuvo antes de evaluar por una comparación que exigía igualdad con todo el inventario histórico de entradas. Se corrigió el cotejo para exigir los SHA-256 de las dos entradas usadas por 08B.

## A. Curvas reales de E04 y E16

| Fold | E04, época máxima local | Skill local máximo → época 25 | Calibrado, época máxima local | Skill local máximo → época 25 |
|---|---:|---:|---:|---:|
| F1 | 16 | 0.13844 → 0.13479 | 20 | 0.14315 → 0.13787 |
| F2 | 16 | 0.24446 → 0.23599 | 16 | 0.24247 → 0.23466 |
| F3 | 14 | 0.38440 → 0.37734 | 14 | 0.38482 → 0.38038 |

E16 combina dos redes entrenadas por separado. Sus archivos no contienen una trayectoria de validación del promedio por época. La fase 08 ajustó los miembros hasta la época 16 de un OneCycleLR planificado para 25. Hay trazas de pérdida y tiempo para desarrollo y reajuste completo, sin validación por época. En reajuste completo, la mediana de pérdida registrada de las primeras cinco a las últimas cinco épocas pasa de 0.810 a 0.549 en E04 y de 0.832 a 0.564 en el calibrado.

En desarrollo histórico, el descenso de pérdida del último lote junto con los máximos de validación antes del final es compatible con deterioro tardío. La pérdida del último lote es ruidosa y no separa sobreajuste de cambios inducidos por OneCycleLR. Tampoco se puede inferir un techo de capacidad, porque las curvas mantienen anchura y regularización. E04 histórico carece de Skill oficial por época. Su Skill oficial se reprodujo en el checkpoint guardado. Para el calibrado, el máximo oficial se observó en las épocas 20/16/14 y cayó de 0.521551/0.422725/0.450204 a 0.519046/0.415297/0.445144 en la última. La comparación controlada con presupuestos mayores queda para el siguiente bloque neuronal. [Curvas y configuraciones locales](../../../.local-runs/phase08b-03/curves.json)

## E. Ensembles de bundles existentes

Medias uniformes predefinidas. Cada trío contiene E04 y calibrado más la red indicada. Los cuatro miembros incluyen las dos variantes espaciales.

| Modelo | F1 | F2 | F3 | ΔSkill frente a E16, F1/F2/F3 |
|---|---:|---:|---:|---|
| E04 | 0.517374 | 0.424472 | 0.450068 | −0.007808 / −0.006398 / −0.012485 |
| E16 | 0.525182 | 0.430870 | 0.462553 | 0 / 0 / 0 |
| Trío con dilatada | 0.527412 | 0.430859 | 0.466616 | +0.002230 / −0.000011 / +0.004063 |
| Trío con U-Net | 0.527796 | 0.434299 | 0.467321 | +0.002614 / +0.003429 / +0.004768 |
| Cuatro miembros | 0.528633 | 0.433459 | 0.468752 | +0.003451 / +0.002589 / +0.006199 |

Los límites inferiores del IC95 % de 3 días del trío U-Net son +0.00190/+0.00236/+0.00321. Los de cuatro miembros son +0.00262/+0.00095/+0.00433. La mezcla de cuatro baja los RMSE U/V de viento intenso en F1 de 2.821/2.246 a 2.794/2.232 m/s y en F3 de 3.026/2.192 a 3.002/2.159 m/s. En F2 pasa de 3.349/3.106 a 3.353/3.106. U-Net sola tiene menos Skill que E16 en los tres cortes y mejora el promedio cuando se agrega. Se conserva su bundle como candidato complementario. El trío con U-Net usa 455.138 parámetros y ≈4.68 MB de archivos. Cuatro miembros usan 599.094 parámetros y ≈6.22 MB. E16 usa 287.912 y ≈3.06 MB. Los IC condicionan las predicciones y la selección histórica de checkpoints de semilla 0. Los dos promedios superan a E16 en los tres cortes y quedan por debajo de +0.015. [F1](../../../.local-runs/phase08b-03/F1.json) · [F2](../../../.local-runs/phase08b-03/F2.json) · [F3](../../../.local-runs/phase08b-03/F3.json)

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

Ridge EOF supera Ridge residual de rango completo en los cuatro cortes y queda a −0.04739/−0.03581/−0.02959 de E16 en F1–F3. En viento intenso de F3 baja U/V de 3.026/2.192 a 2.912/2.103 m/s. Kernel residual mejora el baseline en los cuatro cortes y supera al control EOF solo en F1 e I1. En I1 gana +0.03105 al baseline, con IC95 % de 3 días [0.01409, 0.04537]. La variante directa RBF retrocede especialmente en F2 y F3. Se conservan los controles residuales para medir complementariedad y se aplaza ampliar Kernel Ridge. [Resultados I1](../../../.local-runs/phase08b-03/I1.json)

## Presupuesto y próxima matriz

La primera corrida completa tardó 82.3 s sumando los cuatro cortes, con pico del proceso de 1.86 GB y CPU de cuatro hilos. EOF consumió 0.47–4.74 s por corte y el armado de features más resolución de los dos kernels 0.10–0.66 s. Medianas históricas de E04 de 26.0/42.4/32.5 s por época en F1/F2/F3 implican ≈22 min para 50 épocas F1 y ≈84 min para 50 épocas en los tres cortes. Son extrapolaciones de corridas históricas con carga variable. El benchmark de fase 08 de E16 midió 31.4 ms para batch 1 y 577.2 ms para batch 32 en CPU. El entorno local usa PyTorch CPU y no detectó CUDA. Medir 1–2 épocas completas por arquitectura en el dispositivo objetivo antes de presupuestar GPU, especialmente para ConvLSTM de 12 horas y 64 canales. [Benchmark E16](../../../.local-runs/phase08/benchmark/E16.json)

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

