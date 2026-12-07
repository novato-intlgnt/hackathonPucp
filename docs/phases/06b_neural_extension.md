# Fase 06B — Extensión selectiva

**TECHNICAL_COMPLETE.** E16 50/50 aprobado como candidato de desarrollo tras cotejo. E04 peso 1 sigue como referencia individual. E00 común es el control histórico. [D022](../DECISIONS.md#d022--aprobación-de-06b-y-apertura-de-07)

## Preguntas y controles

- **E16.** Errores parcialmente complementarios pueden mejorar Skill sin reentrenar. Comparar E04, E04 calibrado, media fija y mezcla convexa por canal. En F2 ajustar solo con F1 y en F3 solo con F1 y F2. Se estima el peso del calibrado por mínimos cuadrados globales en horas oficiales, recortado a [0,1]. F1 solo admite controles individuales y mezcla fija.
- **E04 dilatada y E09.** Probar campo receptivo y multiescala con 25 épocas, D0, semilla 0, ventana original, MSE normalizada y selección local histórica. Comparar con E04 en los mismos folds. Si se ejecuta E10, comparar con su CNN temporal en los mismos lags exactos y máscara para identificar el efecto recurrente.
- **Preparación RH.** Medir detección de saturación WRF desde RH predicha y GFS interpolado. Este estrato WRF se usa retrospectivamente. Comparar RH cruda, clipping, sesgo constante y desplazamiento por intervalos de RH predicha, aplicados antes de clipping. Los desplazamientos se ajustan con residuos oficiales de los mismos folds anteriores de E16. Verificar si la mejora global de RH viene acompañada de menor subestimación al saturar.

La promoción exige mejora temporal consistente frente a E04, revisión de U/V en viento fuerte, cobertura completa, paridad de bundles y costo de inferencia defendible. La prueba de latencia utiliza CPU con cuatro hilos, un caso por fold, 5 calentamientos y 30 mediciones, con contexto, preprocesamiento, modelo y combinación. El p90 de velocidad WRF se ajusta dentro del entrenamiento de cada fold. Incertidumbre pareada con 2.000 réplicas por días UTC y bloques de hasta tres días. El holdout final se excluye antes de preparar ventanas, estadísticas y evaluación.

Los checkpoints archivados se seleccionaron con el criterio histórico en su validación. Sus predicciones son fuera del ajuste de pesos neuronales, pero conservan dependencia de esa selección. Los ajustes de mezcla y RH quedan congelados antes del fold evaluado. Los intervalos están condicionados a los checkpoints y no capturan ni su selección ni la variabilidad entre semillas.

## Reproducción

```powershell
$env:PYTHONPATH = 'src'
$env:OMP_NUM_THREADS = '4'
$env:MKL_NUM_THREADS = '4'
$python = '.venv/Scripts/python.exe'
foreach ($architecture in 'dilated','unet') {
    foreach ($fold in 'F1','F2','F3') {
        & $python -m hackathonpucp.starter_eval data ".local-runs/phase06b-$architecture-$fold" $fold --processing common --baseline anomaly --architecture $architecture --epochs 25 --seed 0
        if ($LASTEXITCODE -ne 0) { throw "Training failed for $architecture / $fold" }
    }
}
& $python experiments/phase06b.py data .local-runs .local-runs/phase06b-ensemble-verified
& $python experiments/phase06b.py data .local-runs .local-runs/phase06b-architectures --architectures dilated unet
& $python experiments/phase06b_report.py .local-runs/phase06b-ensemble-verified .local-runs/phase06b-architectures
```

Usar rutas de salida nuevas en cualquier repetición. Los JSON por fold conservan configuración efectiva de combinación, hashes, métricas, estratos e incertidumbre. Las trazas por época y el entorno de entrenamiento quedan en cada bundle local. [Registro experimental](../../experiments/registry.csv)

## Procedencia

El cotejo local usa train y static de A01. Kaggle Rules y Data no devolvieron contenido accesible en esta revisión. El vínculo entre los hashes locales y la versión oficial y los permisos de distribución quedan pendientes antes de etapas finales. [Auditoría local](01_data_audit.md#procedencia-discrepancias-y-revisión-pendiente) · [Kaggle Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Kaggle Data](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/data)

## E16 — Resultados de combinación

| Fold | E04 | Calibrado | 50/50 | Peso por canal | ΔSkill 50/50 frente a E04, IC95 % 3 días |
|---|---:|---:|---:|---:|---|
| F1 | 0,517374 | 0,521551 | **0,525182** | — | +0,007808 [+0,00652; +0,00866] |
| F2 | 0,424472 | 0,422725 | **0,430870** | 0,429498 | +0,006398 [+0,00521; +0,00775] |
| F3 | 0,450068 | 0,450204 | **0,462553** | 0,462256 | +0,012485 [+0,00914; +0,01497] |

Los pesos aprendidos del calibrado en orden RH/T/U/V fueron 0,338/0,778/0,614/0,579 en F2 y 0,454/0,545/0,490/0,555 en F3. Sus IC del ΔSkill a tres días frente a E04 también son positivos, pero el promedio fijo gana en ambos periodos. La correlación de errores RH/T/U/V fue 0,943/0,951/0,956/0,958 en F1, 0,940/0,937/0,954/0,962 en F2 y 0,884/0,907/0,924/0,932 en F3. La complementariedad es visible pese a la alta correlación, especialmente para RH en F3. El promedio fijo baja el RMSE de las cuatro variables en los tres folds con cobertura completa.

| Fold | RMSE 50/50 RH/T/U/V | RMSE U/V fuerte E04 → 50/50 | Sesgo RH/T/U/V 50/50 |
|---|---|---|---|
| F1 | 7,602 / 0,833 / 1,503 / 1,325 | 2,811 / 2,262 → 2,821 / 2,246 | +0,282 / +0,055 / −0,102 / −0,057 |
| F2 | 9,710 / 0,995 / 1,732 / 1,596 | 3,404 / 3,108 → 3,349 / 3,106 | +0,883 / +0,028 / −0,127 / −0,061 |
| F3 | 9,767 / 0,932 / 1,645 / 1,459 | 3,092 / 2,210 → 3,026 / 2,192 | +0,150 / +0,148 / −0,033 / +0,004 |

El conjunto contiene 287.912 parámetros y sus dos bundles ocupan 3,06–3,07 MB. Reutiliza ambos pesos completos. Sin entrenamiento concurrente, su latencia CPU p50/p95 fue 12,02/15,31 ms en F1, 13,08/16,15 ms en F2 y 18,95/38,86 ms en F3. En el mismo banco E04 obtuvo medianas de 5,81–6,72 ms con 1,53 MB. Estos costos de un caso por fold permiten conservar E16 como candidato de desarrollo y E04 como alternativa de menor costo. El RMSE de velocidad fuerte bajó en los tres folds, con aumento de 0,010 m/s en RMSE U fuerte de F1. Los JSON incluyen Skill de todas las horas, MAE, cobertura y RMSE de dirección. Las recargas independientes de E16 reprodujeron exactamente métricas y percentiles bootstrap en todos los brazos. El costo marginal de los cuatro pesos aprendidos es el de cuatro escalares.

## Preparación para fase 07 — Humedad

La prevalencia de saturación WRF cae de 9,76 % en F1 a 5,04 % en F2 y 2,32 % en F3. Con E04 RH ≥ 90 %, precisión/recobrado son 29/83 %, 27/70 % y 35/73 %. Con RH ≥ 95 % son 44/56 %, 44/45 % y 52/45 %. GFS interpolado ≥ 90 % obtiene 22/41 %, 17/38 % y 17/46 %. Hay señal disponible al predecir y sigue habiendo muchos falsos positivos. La saturación WRF es una etiqueta retrospectiva.

Como control probabilístico, estimar la fracción saturada dentro de cada intervalo de RH predicha en los folds anteriores mejoró Brier frente a la prevalencia histórica constante. En F2 fue 0,03731 frente a 0,05009 y en F3 0,01595 frente a 0,02505. Esto mide predicción del evento. Los controles siguientes evalúan un objetivo diferente, el error de RH en puntos porcentuales.

| Variante | Sesgo en saturación F1/F2/F3, puntos RH | ΔSkill vs E04 F2/F3 |
|---|---|---|
| E04 crudo | −5,10 / −7,79 / −6,87 | — |
| E16 50/50 | −4,97 / −7,56 / −6,72 | +0,006398 / +0,012485 |
| E04 clipping | −5,46 / −7,99 / −7,25 | +0,000042 / +0,000035 |
| E04 desplazamiento constante | — / −8,24 / −7,71 | +0,000214 / +0,000075 |
| E04 desplazamientos por intervalo | — / −9,10 / −8,55 | −0,000163 / +0,000012 |

Los dos calibradores aprendidos agravan la subestimación en saturación frente a clipping, y sus IC del ΔSkill a tres días frente a E04 incluyen cero. El ajuste global minimiza errores dominados por celdas no saturadas. Las diferencias de prevalencia y el solapamiento entre saturación y celdas húmedas controlan la interpretación.

**Presión de vapor.** Prueba algebraica sobre RH/T del WRF y predicciones E04. Con temperatura `t = T − 273,15` en °C, `e_s = 611,2 exp(17,67 t / (t + 243,5))` Pa sobre agua líquida y `e = (RH/100) e_s`. La inversión recupera RH WRF dentro de tolerancia numérica. Entre 259,3 y 301,7 K, `e_s` fue positivo y finito. El RMSE descriptivo de `e` derivado tras clipping fue 84,2/109,0/111,9 Pa. Un 0,81/0,87/2,39 % de T WRF evaluada queda bajo 273,15 K. La fórmula presupone saturación respecto de agua y falta confirmar la convención de WRF y GFS, incluidos hielo y posible clipping previo. Los ceros de RH en desarrollo requieren una política explícita si se usa logaritmo. Para un cabezal futuro, distinguir vapor no negativo de vapor estrictamente positivo, proteger la división por `e_s` y verificar coherencia y error RH tras reconstrucción. El cambio de coordenadas es reversible y la prueba algebraica no aporta evidencia de mejora predictiva. [Bolton, 1980](https://journals.ametsoc.org/view/journals/mwre/108/7/1520-0493_1980_108_1046_tcoept_2_0_co_2.xml)

**Recomendación para revisión.** Comparar la probabilidad por intervalos con una calibración logística pequeña que añade T predicha, RH/T GFS y hora UTC. Usar esa probabilidad para un ajuste RH acotado y compararlo con clipping y los desplazamientos probados. Ajustar solo con predicciones de folds anteriores, exigir mejora en sesgo saturado, revisar falsas alarmas y preservar RMSE global y Skill. Después de confirmar la convención de saturación, E11 puede comparar un cabezal `(e,T)` con uno directo `(RH,T)` de capacidad semejante. La evidencia deja sin prioridad repetir E08, PySR y destilación simbólica.

## Confirmación de arquitecturas

| Variante | Fold | Época | Skill oficial | ΔSkill e IC95 % 3 días vs E04 | U/V fuerte | Entrenamiento (s) | CPU p50/p95 ms |
|---|---|---:|---:|---|---|---:|---|
| CNN dilatada | F1 | 20 | 0,520404 | +0,003030 [+0,00044; +0,00614] | 2,793 / 2,245 | 452,9 | 6,07 / 7,57 |
| CNN dilatada | F2 | 16 | 0,416233 | −0,008240 [−0,01420; −0,00263] | 3,390 / 3,112 | 936,1 | 7,63 / 9,71 |
| CNN dilatada | F3 | 16 | 0,449822 | −0,000246 [−0,00523; +0,00606] | 3,056 / 2,256 | 1.434,9 | 6,52 / 7,76 |
| U-Net ligera | F1 | 20 | 0,518752 | +0,001378 [−0,00230; +0,00570] | 2,801 / 2,257 | 720,2 | 7,85 / 10,41 |
| U-Net ligera | F2 | 17 | 0,421454 | −0,003018 [−0,00724; +0,00174] | 3,403 / 3,167 | 1.134,2 | 6,95 / 9,78 |
| U-Net ligera | F3 | 13 | 0,447392 | −0,002676 [−0,01015; +0,00509] | 3,047 / 2,155 | 1.150,7 | 8,24 / 9,84 |

Las seis corridas completaron 25 épocas y reprodujeron métricas oficiales y all-hours tras recarga independiente, con cobertura completa. La CNN dilatada conserva 143.956 parámetros y ≈1,53 MB. U-Net tiene 167.226 parámetros y ≈1,62 MB. En F3, U-Net mejora ambas componentes en viento fuerte aunque empeora el RMSE global de U/V. Las dos variantes mejoran Skill en F1 y pierden en F2/F3, con pérdida de la dilatada en F2 respaldada por el IC. La comparación se limita a semilla 0 y a las configuraciones evaluadas.

**Convergencia.** E04 eligió las épocas 16/16/14 en F1–F3. Dilatada eligió 20/16/16 y U-Net 20/17/13. Ambas variantes alcanzaron más tarde su mejor Skill local en F1. En F2, la dilatada superó el Skill local de E04 en la época 12 (0,2222 vs 0,2184), y terminó por debajo (0,2280 vs 0,2360). En F3, las tres redes terminaron por debajo de su mejor Skill local. Las trazas están en `.local-runs/phase06b-<arquitectura>-<fold>/epochs.jsonl` y la figura en `.local-runs/phase06b-architectures/curvas.png`. La pérdida registrada corresponde al último lote de cada época. Parte del entrenamiento fue concurrente y sus tiempos no aíslan el costo de cada arquitectura.

## Decisión propuesta al cerrar 06B

Proponer E16 50/50 como candidato de 06B por mejora en F1–F3 y costo medido de 3,07 MB y mediana CPU inferior a 19 ms en los casos medidos. Conservar E04 peso 1 como referencia individual y E00 común como control histórico. ConvLSTM y CNN temporal se mantienen en QUICK por prioridad de cómputo. E05 en F3 y el decoder especializado se aplazan por alcance selectivo. Permanecen reservados el holdout final y la autorización de fase 07. [D021](../DECISIONS.md#d021--candidatura-de-06b-para-revisión)

El cotejo de fase 07 reprodujo las métricas de los bundles, la detección y el Brier, y verificó que E16 gana en Skill y reduce el RMSE de las cuatro variables en F1–F3. La mejora observada corresponde a combinar predicciones neuronales parcialmente complementarias. [Cotejo posterior](07_symbolic_support.md)
