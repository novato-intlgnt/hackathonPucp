# 08B · Sesión 13 — Capacidad completa y atención cruzada

**Fase abierta · Desarrollo cronológico · Producto aplazado.** UV8-UTC conserva **0.47867** público confirmado. **0.47994** sigue pendiente de conciliación. [Índice](../08b_competitive_optimization.md)

## Evidencia de la sesión 12

Z06 mejora el Skill en **+0.001350 / +0.002030 / +0.005717** en F1–F3. Los tres intervalos pareados son positivos. El suavizado externo de U/V empeoró en los tres cortes y elevó el error de viento intenso. La calibración beta externa empeoró en los tres cortes. La beta reajustada con cortes previos tampoco mostró transferencia. Los análogos causales de detalle dieron resultados mixtos.

La U-Net con cabeza lineal mejoró a la U-Net de control en los tres cortes. RFPL integrada quedó por debajo de U-Net con cabeza lineal. Fueron pilotos de **dos épocas y ancho 8**. La reconstrucción residual sobre el baseline de anomalías superó a la climatología en el presupuesto probado. En F1, L03 ganó **+0.001449** sobre L01. EMA 0.999 perdió a dos épocas y su efecto en entrenamientos largos sigue abierto. [Resultados de sesión 12](12_regional_film_pixel_linear.md#b--rfpl-net)

## Comparación técnica

| Enfoque | Diseño | Evidencia y límites |
| --- | --- | --- |
| Ensamble propio | Mezcla ponderada por hora UTC, especialización U/V y corrector Ridge independiente a 00 UTC | UV8-UTC confirmado en público. Z06 y SK02 + Z06 tienen evidencia de desarrollo. |
| U-Net regional con cabeza lineal | Encoder GFS regional, proyección geográfica, embedding WRF, FiLM y coeficientes por lag, variable y píxel. RMSE normalizado y 50 épocas, hasta 14 semillas. | Comparación declarada de una semilla, 0.437 regional y 0.452 lineal. Público declarado de 0.50501 en v12 y 0.51063 tras correcciones. |
| U-Net con atención cruzada | Encoder GFS nativo, U-Net de tres niveles, embedding geográfico, atención espacial y temporal opcionales. 162 consultas WRF y 221 posiciones GFS. | El mejor individuo declarado usa post-norm. Ensamble de 18 redes con pesos por variable. El informe del 28 de noviembre declara 0.3884 local y 0.3931 en horas oficiales. 0.48–0.49 público es una estimación. |

Los valores locales corresponden a objetivos, ventanas, denominadores y particiones distintos. La reconstrucción retrospectiva puede entrenar con etiquetas posteriores al corte y responder a una pregunta de interpolación temporal. La evaluación de periodos futuros exige que etiquetas, climatología, normalización, PCA, screening y selección se ajusten dentro del prefijo. Seleccionar pesos y puntuarlos sobre los mismos folds estima rendimiento aparente. La selección de transformaciones queda dentro de desarrollo, con test reservado para inferencia autorizada.

Se contrastaron la definición del modelo, sus scripts de ajuste y mezcla, la configuración del ensamble, informes y dos notebooks locales. Se fijaron revisiones y huellas en un registro privado de procedencia. La implementación usa lógica propia y datos oficiales de la copia local. Los metadatos consultados no acreditan licencia de reutilización. [Protocolo](../../VALIDATION.md)

## Z06 y combinación predefinida

Cada ajuste Ridge usa exclusivamente filas de 00 UTC del prefijo, λ=1 e intercepto libre. Entradas por píxel WRF de 16 valores GFS de las cuatro esquinas y cuatro bilineales. Se sustituye RH/T/U/V a las 00 UTC y se conserva el resto. La combinación usa Z06 a 00 UTC y el reemplazo SK02 en las demás horas. F1 compara contra B auxiliar. F2/F3 comparan contra UV8-UTC archivado.

| Fold | Skill SK02 | Skill Z06 | Skill SK02 + Z06 | Δ combinación vs. referencia e IC95 % | Δ combinación vs. Z06 e IC95 % | RMSE U/V combinado |
| --- | ---: | ---: | ---: | --- | --- | --- |
| F1 | 0.531020 | 0.532115 | 0.532324 | +0.001560 [0.001244, 0.001969] | +0.000209 [0.000062, 0.000339] | 1.469 / 1.297 |
| F2 | 0.436688 | 0.438184 | 0.438530 | +0.002376 [0.001971, 0.002795] | +0.000346 [0.000188, 0.000474] | 1.718 / 1.567 |
| F3 | 0.478635 | 0.482981 | 0.483821 | +0.006556 [0.005689, 0.007423] | +0.000839 [0.000552, 0.001024] | 1.571 / 1.409 |

Bootstrap pareado de tres días UTC. Las ganancias conjuntas medidas difieren de la suma de ganancias aisladas. Se reprodujo exactamente el Skill de Z06 de sesión 12. Una segunda ejecución produjo JSON idénticos byte a byte en los tres cortes. El registro local conserva el contraste adicional frente a SK02. [Resultados F1](../../../.local-runs/phase08b-session13-z06/F1.json) · [F2](../../../.local-runs/phase08b-session13-z06/F2.json) · [F3](../../../.local-runs/phase08b-session13-z06/F3.json)

**Producción bloqueada.** Sigue pendiente autorización del equipo para Z06 y cotejo autenticado de reglas y datos. Las bases v1.3 archivadas limitan Kaggle a los datos oficiales. Los CSV existentes y el registro de envíos se preservan. Se recomienda revisar primero Z06 como reemplazo acotado, y considerar la combinación para revisión aparte por su ganancia incremental pequeña. Una vez autorizada la producción, desde la raíz y con `src` en `PYTHONPATH`:

```text
python experiments/phase08b_z06.py --base .local-runs/phase08b-production-v2/output/submission_phase08b_UV8_UTC.csv --out .local-runs/phase08b-production-z06 --authorization REFERENCIA_DEL_ACUERDO
```

El comando verifica SHA-256 de insumos y UV8-UTC. Ajusta con las 00 UTC de las 2.935 horas del train oficial completo y usa Kelvin, %, m/s y el orden sur→norte/oeste→este. Valida columnas `id,RH,T,U,V`, identidad y orden de IDs, 646.800 filas, 264 instantes, 2.450 celdas por instante, finitud, RH [0,100], temperatura en Kelvin y tres decimales. La recarga coteja la precisión y exige igualdad textual fuera de 00 UTC. Para repetir desde cero se usa otro directorio y se cotejan los SHA-256 de ambos CSV. Estas validaciones de producción quedan pendientes del permiso. [Reglas y procedencia](../08_final_evaluation.md#reglas-y-procedencia)

## Ablaciones a ancho 32

| Variante | Cambio | Parámetros | Estado |
| --- | --- | ---: | --- |
| R10 | U-Net propia, ancho 32/64/128 | 526.772 | Prioritaria |
| R11 | R10 + cabeza lineal por píxel | 556.172 | Prioritaria |
| R12 | R11 + encoder nativo y proyección de rasgos | 567.276 | Prioritaria |
| R13 | R12 + FiLM global condicionado por GFS y UTC | 578.460 | Posterior |
| R14 | R12 + atención cruzada WRF→GFS | 605.196 | Prioritaria |
| R14-control | R12 + MLP por token, con residual y LayerNorm | 604.925 | Control de capacidad |
| R15 | R12 + FiLM y atención cruzada | 616.380 | Condicionada al beneficio separado de R13 y R14 |

Todas comparten la misma entrada causal de tres posiciones, disponibilidad y edad de GFS, reloj UTC, cuatro canales de relieve oficial, embedding WRF y baseline residual de anomalías. La cabeza lineal aporta 29.400 coeficientes y se inicializa en cero. R12 incorpora 11.104 parámetros de proyección y codificación regional. En R14, la pérdida de resolución WRF es 70×35 → 35×18 → 18×9. Las consultas son 162×128. Las claves y valores son 221×16 antes de la proyección a 128. Se codifican las coordenadas en consultas y claves y se emplean cuatro cabezas de 32 dimensiones con un residual y LayerNorm posterior. El control de atención difiere en 271 parámetros, y el efecto de la rama lineal se mide mediante la ablación reajustada R10 y la eliminación posterior en R11.

La hipótesis es que la rama local aprende un operador estable y el contexto regional aporta información espacial adicional. El runner guarda curvas internas, RMSE RH/T/U/V, viento intenso P90 del prefijo, error por UTC y cuartil de elevación, costo y pico de VRAM. La comparación pareada incluye el control arquitectónico indicado, la referencia y Z06 cuando los archivos privados están disponibles, además de mezcla fija con 25 % de red. Guarda RMS de la contribución lineal, la ablación posterior, coeficientes convertidos mediante σ del residuo / σ de GFS y la atención media de cada consulta sobre el GFS. Los mapas de atención son diagnósticos de la red. Comparar mapas lineales entre cortes/semillas en unidades físicas antes de interpretar estabilidad o abrir una penalización espacial. La regularización según DEM queda como hipótesis separada.

## Reproducción CPU y criterio de avance

El plan de ejecución usa CPU y FP32. El equipo local tiene un Intel i7‑8650U y PyTorch 2.15.0+cpu. Se mantuvieron ancho 32, 25–30 épocas y protocolo cronológico. Se fijaron cuatro hilos y batch 16. Pasaron 21 pruebas, incluidas forma, normalización de atención y gradientes finitos a ancho 32 sobre entradas sintéticas.

El perfil R14/F2 completó cuatro actualizaciones con datos de ajuste interno. Tras el primer lote, cada actualización tomó entre 0,54 y 0,58 s, con pico del proceso de 736 MiB y 79 lotes por época interna. El perfil mide factibilidad y deja R10/F2 como primer entrenamiento completo. [Perfil CPU](../../../.local-runs/phase08b-session13-cpu-probe-r14-f2/probe.json)

Desde la raíz, con `train.npz` y `static.npz` oficiales en `data/`, ejecutar en PowerShell:

```powershell
$env:PYTHONPATH = 'src'
.venv/Scripts/python.exe experiments/phase08b_session13.py --device cpu --variant R14 --fold F2 --probe --out .local-runs/phase08b-session13-cpu-probe-r14-f2
.venv/Scripts/python.exe experiments/phase08b_session13.py --device cpu --variant R10 --fold F2 --out .local-runs/phase08b-session13-cpu-r10-f2-s0-retry
if ($LASTEXITCODE -eq 0) {
    .venv/Scripts/python.exe experiments/phase08b_session13.py --device cpu --variant R11 --fold F2 --out .local-runs/phase08b-session13-cpu-r11-f2-s0 --against .local-runs/phase08b-session13-cpu-r10-f2-s0-retry
}
```

Cada intento requiere un directorio nuevo. El guardado de progreso es incremental.

Para cotejar localmente las referencias privadas después del entrenamiento, ejecutar `python experiments/phase08b_session13.py --fold F2 --prediction /ruta/privada/F2-R11-s0/outer.npz --out .local-runs/phase08b-session13-compare-r11-f2`.

Mantener batch y dispositivo al comparar. AdamW, OneCycle de 30 épocas, semilla 0, L01 y recorte de gradiente a 1. Selección interna entre épocas 25–30, seguida de nuevo ajuste con el prefijo exterior completo a la época elegida y la misma política programada a 30. El runner escribe las curvas conforme completa cada época. Los denominadores fijos son 25.360 / 2.0652 / 2.6776 / 2.0876 y la máscara oficial usa 00, 03, …, 21 UTC con 2.450 celdas. El holdout final permanece reservado.

Priorizar F2/F3 para R10, R11, R12 y R14. Comparar R14 con R12 y con el control de capacidad si aparece una ventaja. Confirmar finalistas en F1 y, si el presupuesto lo permite, en tres semillas. Reportar media, desviación, promedio de semillas y mezclas fijas con UV8-UTC y Z06. Tras elegir arquitectura, comparar L01 con L03, cuya recencia va de 1 a 3 y duplica el peso de horas oficiales. Comparar Skill, RMSE y viento, cada curva de pérdida en su propia escala. EMA requiere calentamiento y registro de actualizaciones en una corrida larga. Extender a 50 épocas solo si las curvas internas muestran margen.

### Resultados completos en CPU

| Fold | Variante | Épocas de reajuste | Skill exterior | RMSE RH/T/U/V | Δ frente a UV8-UTC e IC95 % | Tiempo total |
| --- | --- | ---: | ---: | --- | --- | ---: |
| F2 | R10 | 27 | 0.409534 | 10.171 / 1.050 / 1.795 / 1.632 | −0.026620 [−0.032412, −0.020588] | 54,3 min |
| F2 | R11 | 27 | 0.408136 | 10.196 / 1.051 / 1.807 / 1.632 | −0.028017 [−0.033384, −0.022013] | 56,8 min |

R10 queda también por debajo de Z06 (−0.028650). El RMSE de viento intenso U/V es 3.385 / 3.161 m/s. La mezcla fija de 25 % de R10 registra Skill 0.436566 y Δ +0.000412 con IC95 % [−0.000864, +0.001870]. Es un contraste de desarrollo con los campos archivados y conserva casos de RH fuera de rango. El pico de RAM de R10 fue 865 MiB. La recarga reprodujo las métricas con 585.550 pares por canal. [Informe R10/F2](../../../.local-runs/phase08b-session13-cpu-r10-f2-s0-retry/F2.json)

R11 frente a R10 da **−0.001398** (IC95 % [−0.003579, +0.000917]). La ablación posterior, quitando la cabeza del R11 ya ajustado, baja a 0.403928 (−0.004208, IC95 % [−0.006322, −0.002512]). La rama contribuye dentro de R11 y el contraste reajustado aún carece de evidencia de mejora. La contribución RMS es 1.177 / 0.216 / 0.273 / 0.240 en unidades físicas RH/T/U/V. El RMSE U/V intenso de R11 es 3.383 / 3.168 m/s. R11 pierde −0.030048 frente a Z06. La mezcla con 25 % de R11 da 0.436700 y Δ +0.000547 (IC95 % [−0.000637, +0.001843]) frente a UV8-UTC. El pico de RAM fue 869 MiB. [Informe R11/F2](../../../.local-runs/phase08b-session13-cpu-r11-f2-s0/F2.json)

El primer intento de R10 se detuvo al guardar la segunda época. Se corrigió el guardado incremental y ambas corridas completaron. Se conserva UV8-UTC como referencia de producción. Pendientes R12–R15, confirmación de otros folds, estabilidad de coeficientes y variabilidad entre semillas. Las metas son superar 0.50 público, acercarse a 0.51063 y competir por las primeras posiciones. Las ganancias locales comparables de +0.015 y +0.030 sirven para decidir prioridad. [Curvas CPU](../../../.local-runs/phase08b-session13-cpu-f2-curves.png)

## Disponibilidad y líneas aplazadas

La validez indica qué hora representa un campo. La emisión indica cuándo se generó el pronóstico, el horizonte es validez menos emisión y la disponibilidad depende de cuándo llegó el dato al punto de inferencia. Los NPZ locales dan validez. Quedan pendientes procedencia, reglas y metadatos de ciclos, lead time y publicación. T00 conserva el contexto causal. Con autorización, contrastar por separado T01 (lags causales), T02 (t−3 a t+3), T03 (lags extendidos hasta t+3) y T04 (resúmenes temporales). Un candidato para reconstrucción Kaggle requiere evaluación aparte antes de usarlo en operación causal.

Quedan aplazados suavizado U/V en UV8-UTC, calibración beta, análogos de campo completo, ventanas semanales indiscriminadas, ConvLSTM, boosting, PySR, más correcciones lineales del error común, cabeza física completa y transformers temporales grandes. Suavizado y análogos de detalle pueden revisarse si una arquitectura nueva cambia la estructura del error.
