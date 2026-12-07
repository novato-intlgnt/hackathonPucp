# 08C · Sesión 08 — Consolidación pública y optimización predictiva de bajo costo

**08C abierta · M03 referencia competitiva · M02 referencia eficiente · Producto aplazado.**

## Resultado público y referencias congeladas

La captura comunicada por el usuario acredita los nombres y puntuaciones públicos. Los SHA-256 corresponden a los CSV locales. ID, identidad criptográfica remota y cotejo autenticado de Rules, Data y Evaluation siguen pendientes. La aceptación técnica en Kaggle no acredita conformidad completa.

| CSV | Referencia | Skill público | SHA-256 local |
| --- | --- | ---: | --- |
| `submission_phase08c_A_SK02_Z06.csv` | M00 · SK02 + Z06 | 0.48539 | `63732c1fa84ea4df39733240760f1d782a71f9b0b04b876b8be709f092d05c1d` |
| `submission_phase08c_C_M02.csv` | M02 · 75 % SK02 + 25 % C03 original, luego Z06 | 0.49212 | `a70a1fcbc93816138abb0410e7e7f5c72a7f72228dd456be074812bc68398463` |
| `submission_phase08c_B_M03.csv` | M03 · 75 % SK02 + 12,5 % C02 + 12,5 % C03 original, luego Z06 | 0.49238 | `646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd` |

SK02 conserva 0.47994 y UV8-UTC 0.47867. A mejora +0.00545 frente a SK02. M02 y M03 ganan +0.00673 y +0.00699 frente a A. M03 mejora +0.00026 frente a M02, +0.01244 frente a SK02 y +0.03465 frente a E16. Faltan **0.00762** para 0.50. Los pesos permanecen congelados. [Conciliación de producción](07_competitive_production.md#cierre-verificado-de-producción) · [Registro público](../../../experiments/submissions.json)

## Frontera observada de precisión y costo

CPU residente, batch 1, FP32, cuatro hilos, 96 consultas por variante y régimen. El perfil histórico F2/F3 mide replay de desarrollo. El entrenamiento corresponde a los reajustes definitivos y los bytes a los bundles RAL adicionales.

| Referencia | Público | F2 p50 / p95 ms | F3 p50 / p95 ms | Parámetros RAL adicionales | Bytes RAL | Reajuste RAL s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M00 | 0.48539 | 107.93 / 126.01 | 151.33 / 166.11 | 0 | 0 | 0 |
| M02 | 0.49212 | 128.59 / 152.93 | 185.03 / 203.11 | 643776 | 3576260 | 4646.76 |
| M03 | 0.49238 | 149.07 / 171.43 | 225.08 / 240.86 | 1260816 | 7046012 | 8486.34 |
| Z06 compartido 00 UTC | — | 1.31 / 1.42 | 1.35 / 1.41 | — | — | 0.35 |

M02 recupera **96.3 %** de la ganancia pública de M03 sobre A y reduce **48.9 %** los parámetros RAL adicionales. Su p50 total fuera de 00 UTC baja **13.7 % / 17.8 %** en el replay pareado. La diferencia pública de 0.00026 no establece equivalencia estadística. El perfil registra 1.51 s de preparación conjunta. Los picos RAM de reajuste C03/C02 son 1125400576 / 1125826560 bytes. Las mediciones archivadas de inferencia física de producción fueron 6.19 / 3.72 s por miembro en el recorrido completo. El replay de producción mide el tramo RAL y Z06 por separado. [Perfil](../../../.local-runs/phase08c-session5-batch1.json) · [Costos de producción](07_competitive_production.md#cierre-verificado-de-producción)

### Costo medido con bundles definitivos

Replay batch 1 con 96 consultas por régimen, CPU de cuatro hilos y entrenamiento concurrente. El tramo medido fuera de 00 UTC cubre solo los RAL adicionales. RSS es el proceso del perfil, incluido el contexto GFS y los archivos de referencia cargados. La latencia total histórica del stack se conserva en la tabla anterior.

| Tramo | Total p50/p95 ms | Preprocesamiento p50/p95 ms | RSS bytes |
| --- | ---: | ---: | ---: |
| C03 | 175.48 / 296.43 | 6.41 / 10.32 | 293720064 |
| C02 + C03 | 258.09 / 511.17 | 12.59 / 17.69 | 310321152 |
| Z06 | 4.88 / 7.04 | incluido | — |

Cada RAL reprodujo las predicciones físicas archivadas en los casos muestreados con tolerancia absoluta de 0.0002. Z06 ocupa 2039148 bytes. Falta RSS para el stack completo. [Perfil de producción](../../../.local-runs/phase08c-session8-production-profile.json)

## Contrastes de desarrollo

Usar solo F2/F3 cronológicos, D0 y denominadores oficiales. Mantener 00 UTC separado y Z06 al final en las mezclas. Puerta competitiva: ΔSkill agregado ≥ +0.002, ganancia en ambos folds y límite inferior positivo del IC95 % pareado de tres días. Para eficiencia: límite inferior > −0.002, deterioro de viento intenso ≤ 1 % por canal y fold y ahorro medido. Bootstrap de 1/3/5 días. Test y leaderboard quedan fuera de selección.

- **Complementariedad.** El diagnóstico reutiliza E04, U-Net, W01/W02, Ridge EOF, Kernel SK02, C02, C03, C03-S y las mezclas congeladas. Mide RMSE RH/T/U/V, correlación y producto medio de errores frente a SK02, descomposición por grupos RQ-02, UTC, viento intenso y aporte marginal pareado. El análisis previo encontró contribuciones de ambos bloques para C02/C03 y de U/V para W01/W02. MS2 perdió −0.000048 frente a MS0 en el agregado y duplica forwards RAL. EF01/EF02 fallaron la puerta de eficiencia. [Sesión 06](06_regional_predictability_and_selection.md)
- **L01/L03.** C03 se elige porque es el miembro común de M02/M03, tiene controles F2/F3 con la política exacta y permite medir reemplazo sin otro forward. Conservar semilla 0, tres lags, baseline original, batch 16, AdamW, OneCycle 30 y selección por Skill interno en épocas 25–30. L03 pondera el RMSE físico normalizado con recencia lineal 1–3 y factor dos en las horas oficiales. Probar los componentes por separado solo si L03 aporta.
- **EMA.** Decay 0.999, comenzar tras cinco épocas de calentamiento, registrar pasos y evaluar pesos ordinarios y EMA internamente. La política EMA selecciona su época elegible por Skill interno y contrasta ambos estados con el mismo número de pasos. Mantener ambos estados en el reajuste para comparación. Verificar sustitución en mezcla con el mismo costo de inferencia.
- **Operador V.** Calibrar dentro del prefijo un peso constante regularizado y una compuerta de dos pesos acotados [0,1], según la mediana de rapidez GFS. Comparar climatología UTC y Ridge directo como controles. Preservar Z06 a 00 UTC al evaluar la transferencia fina, sustituyendo la media regional V del stack y conservando el residual local. RG00 obtiene RMSE V clima **1.089 / 1.153** y Ridge **1.390 / 1.241** en F2/F3 sobre todas las horas oficiales. [RG00](06_regional_predictability_and_selection.md#rg00--cuánto-aporta-gfs-contemporáneo)
- **Controles condicionados.** C03-mlp ya está definido en la configuración. Compararlo con C03 con la misma política y medir parámetros, Skill, sustitución y latencia cuando el presupuesto lo permita. RG02 requiere evidencia de V regional transferible y un peso auxiliar fijado antes del ensayo. El piloto multihorizonte usa t−1/t+1, 0.25 por salida, objetivos enmascarados fuera del prefijo y solo t en inferencia. REF01 sigue como referencia de alta capacidad sujeta a GPU y presupuesto. PySR requiere relaciones estables y útiles.


## Complementariedad medida en desarrollo

| Contraste | Δ F2 | Δ F3 | Δ agregado | IC95 % agregado, 3 días |
| --- | ---: | ---: | ---: | --- |
| M02-M00 | +0.004253 | +0.006422 | +0.004930 | [+0.003407, +0.006406] |
| M03-M02 | +0.000983 | +0.000762 | +0.000917 | [+0.000095, +0.001688] |
| C02-RH-T | +0.001423 | +0.001417 | +0.001423 | [+0.000980, +0.001784] |
| C02-U-V | +0.000620 | +0.000885 | +0.000702 | [+0.000251, +0.001200] |
| C03-RH-T | +0.001368 | +0.001532 | +0.001419 | [+0.001078, +0.001793] |
| C03-U-V | +0.000448 | +0.001337 | +0.000725 | [+0.000254, +0.001176] |

Los contrastes por canal conservan Z06 y comparan M03 con la omisión del miembro y la renormalización en el bloque indicado. C03 aporta en ambos bloques, con mayor Δ agregado en RH/T y una contribución U/V cercana a RH/T en F3. C02 aporta especialmente en RH/T. La correlación de error de C03 con SK02 fuera de 00 UTC es 0.885/0.908/0.922/0.929 en F2 para RH/T/U/V. C03-S tiene mayor Skill individual y mayor correlación con SK02 en F2. Skill individual y diversidad deben evaluarse juntos. Los JSON incluyen RMSE físicos, producto medio de errores, viento intenso, UTC y separación regional/local con término cruzado menor de 1e-10. [F2](../../../.local-runs/phase08c-session8-diagnostics-verified/F2.json) · [F3](../../../.local-runs/phase08c-session8-diagnostics-verified/F3.json) · [Pareados](../../../.local-runs/phase08c-session8-diagnostics-verified/F2-F3.json)

### Sustitución de C03 por C03-S

Con los pesos originales, C03-S mejora **+0.004315** en Skill individual agregado, IC95 % **[+0.001445, +0.007356]**. La sustitución pierde **−0.001476** en M02, IC **[−0.002276, −0.000722]**, y **−0.000813** en M03, IC **[−0.001206, −0.000446]**. La mayor pérdida se concentra en F2. Conservar C03 original en ambas mezclas. [Comparaciones pareadas](../../../.local-runs/phase08c-session8-C03-S-substitution/F2-F3.json)

## Operador regional V

| Brazo | RMSE regional fuera de 00 UTC F2/F3 | RMSE intenso F2/F3 | ΔSkill fino vs. M03 F2/F3 |
| --- | ---: | ---: | ---: |
| climate | 1.146 / 1.203 | 1.675 / 1.935 | -0.010772 / -0.020863 |
| ridge | 1.434 / 1.266 | 1.915 / 1.423 | -0.026722 / -0.028016 |
| constant | 1.112 / 1.076 | 1.643 / 1.664 | -0.008499 / -0.012716 |
| adaptive | 1.110 / 1.070 | 1.640 / 1.644 | -0.008362 / -0.012381 |

Los pesos constante/baja rapidez/alta rapidez fueron 0.154/0.124/0.177 en F2 y 0.240/0.183/0.270 en F3. La mezcla adaptativa mejora MSE regional frente a climatología con IC95 % de tres días **[+0.0645, +0.1052] / [+0.1856, +0.4156]**. Su ventaja puntual frente a la mezcla constante es pequeña. En viento intenso F3, el Ridge directo sigue por delante. El híbrido regional pierde Skill fino frente a M03 en ambos folds, con IC95 % **[−0.009623, −0.007370] / [−0.016449, −0.008237]**. El ajuste y predicción regional por lote tomaron 1.37 / 1.76 s en la corrida verificada, sin aislar latencia de consulta. Z06 quedó intacto en la prueba fina. Mantener RG02 condicionado y RG03 aplazado.

## Estado de entrenamiento y candidato

C03 L03 F2/F3 y EMA L01 F2 iniciados en CPU con directorios independientes. El evaluador de sustituciones queda en espera de los JSON exteriores para calcular los pareados de L03 y de los pesos ordinarios y EMA en M02/M03. Los resultados y costos de reajuste siguen pendientes. Se preservan M03 y M02 para uso competitivo y eficiente. El siguiente candidato de investigación es una sustitución directa de C03 bajo la puerta de desarrollo. C03-mlp pasó cuatro actualizaciones CPU en F2 y tiene 643762 parámetros frente a 643776 de C03. La sonda confirma capacidad comparable. Skill exterior, complementariedad y latencia pareada del MLP quedan pendientes. Multihorizonte, REF01 y supervisión regional conservan su prioridad condicionada. [Sonda MLP](../../../.local-runs/phase08c-session8-C03-MLP-probe/probe.json)

Se verificaron 24 pruebas unitarias, los cuatro hashes de entrada, 32 hashes del manifiesto, las curvas de ambos miembros y la reconstrucción independiente de las filas definitivas. 08C permanece abierta para revisión.
