# 08C · Sesión 02 — Selección y referencia causal

**08C abierta · Desarrollo F2/F3 · Revisión del equipo pendiente.**

La decisión posterior D060 abre RAL-Lite con C03-S como corrección documentada. REF01 sigue como referencia de alta fidelidad y posible profesor. [Protocolo RAL-Lite](03_ral_lite.md)

La hipótesis de selección es que la ventana 25–30 perjudicó a C03. Se acepta como resultado exploratorio si el reajuste con selección 1–30 mejora Skill exterior frente a C03 con cobertura idéntica y contraste pareado. La hipótesis integrada es que una referencia de escala y entrenamiento cercanos al modelo lineal externo puede producir una mejora individual o complementariedad. Se compara contra E04, U-Net, C02, C03, C03-S, UV8-UTC y SK02 + Z06. El contraste integrado cambia varios factores. F2 y F3 ya informaron las hipótesis. Test y el holdout del 16–30 de junio quedan reservados.

## Auditoría de arquitectura

Se leyeron directamente los dos notebooks de Los Proyectados y `modelo.py`, `train/exp.py`, los comandos de entrenamiento y `models/ensamble.json` de BurrosMX. Para E04/U-Net se usan los reajustes archivados de 08B. [Auditoría y hashes de los notebooks](01_architecture_redesign.md#referencias-y-reglas) · [Configuración C02/C03](../../../experiments/configs/phase08c.json) · [Detalle de referencia lineal](../08b/12_regional_film_pixel_linear.md#auditoría-de-referencia)

| Dimensión | E04 | U-Net histórica | C02 | C03 | Los Proyectados lineal | BurrosMX `full_e_xattn_post` |
| --- | --- | --- | --- | --- | --- | --- |
| Entrada GFS | −2, −1, 0 y reloj UTC en encoder starter | Igual que E04 | −2, −1, 0, anomalías nativas, máscara/edad, UTC, DEM, pendientes, coordenadas | Igual que C02 | −24, −12, −5 a +3. Anomalías, GFS absoluto en t, diagnóstico de viento, medias móviles, clima WRF, relieve, insolación y screening en vista fina | −3 a +3, diez canales por lag (4 originales, presión de vapor, rocío y 4 medias centradas ±12 h), reloj UTC y base interpolada. La media puede abarcar hasta t+15 |
| Capacidad | 143.956 parámetros, encoder 64 y CNN fina | 167.226, encoder 64 y decoder 32/62/34, una reducción | 617.040, 32/64/128 y encoder regional 16 | 643.776, misma escala | 4.632.548 en caso base 83/56 canales, ancho 64/128/256, tres reducciones, cuello 256, subidas transpuestas | 5.359.604 por conteo de capas, ancho 96/192/384, encoder regional 96, dos reducciones y subidas bilineales |
| Contexto regional | Proyección de encoder GFS | Igual que E04 | Mapa georreferenciado más vector 16 para FiLM | Mapa georreferenciado y atención WRF 162 × GFS 221, cuatro cabezas, posiciones por coordenadas y post-norm | Mapa regional 16 con dilatación y proyección, encoder global 64, MLP y FiLM 128 tras segunda normalización | Mapa nativo proyectado, KV 96→384, posiciones aprendidas, ocho cabezas, residual post-norm |
| Geografía y salida | DEM y embedding starter 8, cabeza conjunta t | Hereda E04, skip fino, cabeza conjunta t | Embedding 8, cabezas RH/T y U/V, salida t, coeficientes por hora relativa, variable y píxel | Igual que C02 | Embedding 8, cabezas RH/T y U/V, t−1/t/t+1, coeficientes de cinco lags inicializados a cero | Embedding 8, cabeza conjunta para t, especialización por pesos de pérdida en otros miembros |
| Reconstrucción | Clima WRF + anomalía GFS interpolada + residual | Igual que E04 | Clima WRF + operador inicializado como anomalía interpolada + residual neuronal | Igual que C02 | Clima WRF horario + anomalía neuronal y lineal | Interpolación GFS con sesgo de 30 días + anomalía neuronal |
| Pérdida y pesos | MSE residual normalizada | Igual que E04 | L01, RMSE físico por denominador oficial, pesos uniformes | Igual que C02 | RMSE físico normalizado, recencia 1–3, doble peso de horas oficiales, horizontes 0.25/1/0.25 | `metric`, pesos 1/1/1/1, sin repetición del tramo reciente en este miembro |
| Ajuste y selección | AdamW LR .002, WD .0001, OneCycle nominal 25, batch 32, semilla 0, sin dropout ni EMA. Épocas 19/16 para F2/F3 | Igual que E04 | AdamW LR .002, WD .01, OneCycle 30 y pct .15, batch 16, dropout .05, semilla 0, EMA apagada. 29/25 | Misma política, 25/26 | AdamW LR .002, WD .01, OneCycle 50 y pct .15, batch 32, dropout .05, ruido .03, EMA .999 desde el primer batch. Snapshots pares desde 16. Hasta 14 semillas FULL | AdamW LR .002, WD .0001, OneCycle 15, batch 32, dropout 0, AMP fp16, SWA desde época 8, semilla 0 para este miembro |
| Ramas inactivas y posproceso | Sin FiLM, atención, cabeza lineal o mezcla temporal | Igual que E04 | Atención y salidas auxiliares apagadas, clipping RH | FiLM, control MLP y horizontes auxiliares apagados, clipping RH | `lineal_fis` es candidato separado de v12, sin rama cruzada/larga en `lineal`. LightGBM, anom30, dry, suavizado de objetivos y mezcla con envíos previos apagados por defecto. El sistema público añade snapshots, semillas, mezcla temporal U/V y correcciones | `full_e_xattn_post` tiene autoatención espacial y temporal apagadas. `full_e_tattn_xattn` activa temporal completa, pre-norm y 5.389.044 parámetros por conteo. En el ensamble archivado ambos tienen peso exclusivo en V, dentro de una combinación por variable |

§7c de las bases archivadas restringe compartir código y predicciones entre equipos. §7d limita los datos de Kaggle a los oficiales. Las raíces de las revisiones inspeccionadas carecen de un archivo de licencia. Se implementó código propio y se conservaron splits propios. El chequeo web de Rules no devolvió acceso autenticado. El NPZ trae la validez del campo y carece de hora de emisión y disponibilidad. REF02 y la combinación con predicciones vecinas quedan bloqueados hasta confirmar procedencia y autorización. [Reglas y contrato](../../DATA_CONTRACT.md) · [Bases oficiales](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view)

## Mezclas con 08B

Se reprodujeron métricas archivadas, timestamps y cobertura oficial de 2.450 celdas por hora, con 239 horas en F2 y 120 en F3. El Skill usa denominadores 25.360 / 2.0652 / 2.6776 / 2.0876 para RH/T/U/V. Se aplicó Ridge Z06 al final, solo a 00 UTC. Los intervalos son bootstrap pareado por bloques de tres días. Las mezclas de 08C/01 partían de UV8-UTC. En esta prueba se mezcló desde SK02 y todas las variantes comparten la salida a 00 UTC.

| Fold | M00 | M01 · 25 % C02 | M02 · 25 % C03 | M03 · 12,5 % de cada uno |
| --- | ---: | ---: | ---: | ---: |
| F2 · Skill | 0.438530 | 0.442988 | 0.442808 | 0.443790 |
| F2 · Δ e IC95 % | — | +0.004458 [0.002959, 0.006097] | +0.004278 [0.002878, 0.005809] | +0.005260 [0.004055, 0.006573] |
| F3 · Skill | 0.483821 | 0.488999 | 0.490253 | 0.491014 |
| F3 · Δ e IC95 % | — | +0.005179 [0.001717, 0.007789] | +0.006432 [0.003171, 0.009515] | +0.007194 [0.003942, 0.009760] |

M03 obtuvo el mayor Skill exploratorio en ambos folds y redujo el RMSE de las cuatro variables frente a M00 en cada uno. La reducción de RH fue 0.1995/0.2294 puntos porcentuales en F2/F3, y la de U fue 0.0057/0.0193 m/s. Se mantiene UV8-UTC como respaldo público 0.47867 y SK02 + Z06 como candidato de desarrollo. M03 merece revisión antes de una confirmación en folds restantes. El estudio carece de evidencia de transferencia al leaderboard. [F2](../../../.local-runs/phase08c-session2-mixes/F2.json) · [F3](../../../.local-runs/phase08c-session2-mixes/F3.json)

## Selección de épocas

| Fold | Modelo | Selección 25–30 | Máximo 1–30 | Δ interno |
| --- | --- | ---: | ---: | ---: |
| F2 | C02 | 29 · 0.528217 | 13 · 0.540233 | +0.012015 |
| F2 | C03 | 25 · 0.529402 | 13 · 0.539422 | +0.010020 |
| F3 | C02 | 25 · 0.462954 | 13 · 0.478671 | +0.015717 |
| F3 | C03 | 26 · 0.461752 | 15 · 0.473013 | +0.011261 |

C03-S cambia solo la ventana de elegibilidad. El runner exige la misma configuración relevante, hashes de modelo y pipeline, versión de PyTorch y trayectoria completa concordante entre JSON y JSONL. Reajusta desde cero hasta 13/15 sobre todo el prefijo con OneCycle nominal de 30. Las curvas completas de las cuatro corridas están enlazadas en los informes de mezclas y en 08C/01. [Config C03-S](../../../experiments/configs/phase08c_c03s.json)

| Fold | E04 | U-Net | C02 | C03 | C03-S | UV8-UTC | SK02 + Z06 | REF01 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F2 | 0.412843 | 0.410452 | 0.410696 | 0.412003 | 0.413785 | 0.436154 | 0.438530 | Pendiente |
| F3 | 0.439685 | 0.446017 | 0.435477 | 0.442147 | 0.451628 | 0.477264 | 0.483821 | Pendiente |

C03-S/F2 completó 13 épocas en 21,84 min. Las pérdidas de las 13 épocas coinciden exactamente con el prefijo de la curva de reajuste C03. El incremento exterior frente a C03 es **+0.001781**, IC95 % [−0.001301, +0.005029], y queda **−0.022369** frente a UV8-UTC. La diferencia interna fue +0.010020. La corrida F2 cargó el runner antes de incorporar los diagnósticos exclusivos de REF01. El hash del runner que guardó al cierre apunta al archivo actualizado. La trayectoria de reajuste verifica la paridad de la ruta C03. [Informe F2](../../../.local-runs/phase08c-C03-S-F2-cpu-s0/F2.json) · [Par con C03](../../../.local-runs/phase08c-C03-S-F2-cpu-s0/vs-C03.json)

C03-S/F3 completó 15 épocas en 35,95 min. Las 15 pérdidas coincidieron exactamente con el prefijo de C03. Ganó **+0.009481** frente a C03, IC95 % [+0.007022, +0.012508], y quedó **−0.025636** frente a UV8-UTC. La diferencia interna fue +0.011261. Frente a C03 bajó el RMSE de RH/T/U/V en 0.3773/0.0181/0.0071/0.0243 en sus respectivas unidades. La ventana antigua explica parte del déficit medido en F3. En F2 el efecto exterior sigue inconcluyente. [Informe F3](../../../.local-runs/phase08c-C03-S-F3-cpu-s0/F3.json) · [Par con C03](../../../.local-runs/phase08c-C03-S-F3-cpu-s0/vs-C03.json)

| Fold | Mezcla con Z06 al final | Skill | Δ frente a M00 e IC95 % |
| --- | --- | ---: | ---: |
| F2 | 75 % SK02 + 25 % C03-S | 0.440630 | +0.002100 [0.000969, 0.003370] |
| F2 | 75 % SK02 + 12,5 % C02 + 12,5 % C03-S | 0.442630 | +0.004100 [0.002960, 0.005308] |
| F3 | 75 % SK02 + 25 % C03-S | 0.490276 | +0.006456 [0.004047, 0.008627] |
| F3 | 75 % SK02 + 12,5 % C02 + 12,5 % C03-S | 0.490943 | +0.007122 [0.004392, 0.009318] |

En F2, el reajuste temprano reduce el RMSE de U en 0.0205 m/s y aumenta el de RH en 0.0630 puntos porcentuales. Las dos mezclas con C03-S ganan a M00 en ambos folds. En F2 quedan por debajo de sus contrapartes con C03, y en F3 el mayor Skill individual deja las mezclas prácticamente a la par. M03 conserva el mayor Skill observado de ambos folds. [Pares y mezclas F2](../../../.local-runs/phase08c-session2-c03s-F2/F2.json) · [Pares y mezclas F3](../../../.local-runs/phase08c-session2-c03s-F3/F3.json)

## REF01

La red propia usa ancho 64/128/256, tres reducciones, cuello de 256, subidas aprendidas, padding replicado, mapa nativo de 16 canales, vector global de 64 proyectado a FiLM 128, embedding de ocho canales y dos cabezas. Reconstruye anomalías respecto a climatología WRF de cada hora objetivo. El operador lineal cero por píxel usa −3, −1 y 0 para los tres horizontes. El ruido 0.03 se genera una vez en GFS nativo y se propaga por la misma proyección georreferenciada. Los huecos tienen máscara de coincidencia y edad; una observación anterior por hasta una hora puede suplir el lag. Las etiquetas de t+1 supervisan solamente dentro del prefijo. La inferencia competitiva usa el centro.

Se conservan 50 épocas nominales, AdamW, OneCycle, batch 32, dropout .05, una semilla y EMA .999 desde la primera actualización, con cero épocas de calentamiento. El calentamiento del LR ocupa el 15 % del OneCycle. Selección por Skill central EMA a lo largo de las 50 épocas. Se guardan métricas centrales internas crudas y EMA por época, métricas exteriores por horizonte y pesos, cobertura de las máscaras y número de actualizaciones EMA. El refit usa el mismo horizonte nominal.

Las diferencias explícitas incluyen lags causales, tres coeficientes temporales disponibles en la rama lineal, SiLU/GroupNorm(4) en los bloques compartidos propios, relieve y coordenadas del pipeline, sin el banco externo de features meteorológicas derivadas ni su screening. Se mantuvieron climatología del prefijo, D0, splits propios y una predicción central por caso. Los scores externos también incluyen decisiones de selección, integración de snapshots, semillas y posprocesamientos distintos. [Config REF01](../../../experiments/configs/phase08c_ref01.json) · [Red](../../../src/hackathonpucp/ref01.py)

### Sonda y ejecución portable

F2, CPU FP32, cuatro hilos, batch 32, datos oficiales cotejados. Cuatro actualizaciones con forward, backward, recorte con validación de gradientes y pasos AdamW/OneCycle. **4.552.116 parámetros**, 1.487 MiB de RAM pico y 5,08–10,12 s en las tres actualizaciones tras la primera, con otra corrida CPU concurrente. Pérdida final de sonda 0.933342. A la mediana de 5,10 s/actualización, F2 proyecta 2,8 h de selección y hasta 3,4 h de reajuste (2.000 y hasta 2.400 pasos). F3 proyecta 4,2 h y hasta 5,0 h (2.950 y hasta 3.500 pasos). Falta sumar inferencia. La medición no establece estabilidad de largo plazo ni Skill. El entorno local reporta Intel UHD 620 y PyTorch 2.15.0+cpu. CUDA y VRAM quedan por medir. [Sonda](../../../.local-runs/phase08c-REF01-F2-cpu-probe-v3/probe.json)

Durante la revisión de dimensiones se conservaron dos sondas de implementación. La inicial tenía subidas bilineales y canales de decoder más anchos (5.680.948 parámetros). La segunda ya tenía subidas aprendidas y un encoder regional aún incompleto (4.416.660). Ambas hicieron cuatro actualizaciones para verificar el runner. El presupuesto de referencia corresponde a la tercera medición. [Primera sonda](../../../.local-runs/phase08c-REF01-F2-cpu-probe/probe.json) · [Segunda sonda](../../../.local-runs/phase08c-REF01-F2-cpu-probe-final/probe.json)

La alternativa local DirectML tiene una sonda histórica con la CNN starter y datos sintéticos. Usó `grid_sample` en CPU y quedó en 1,192/0,733 s tras el primer paso frente a 0,770/0,734 s en CPU. Esa prueba deja sin validar una aceleración para REF01. Se preparó la ruta CUDA y queda pendiente medirla en un dispositivo compatible. [Sonda histórica](../../../.local-runs/directml-probe.py)

En un entorno GPU autorizado con el repositorio propio disponible y los NPZ oficiales montados, ejecutar desde la raíz. Usar un directorio privado escribible distinto por corrida. Primero perfilar batch 32. CUDA usa BF16 si el dispositivo lo admite, y FP32 en otro caso. Kaggle sería una opción si el equipo dispone de acceso al acelerador y al dataset.

```bash
export PYTHONPATH=src
python experiments/phase08c_ref01.py --variant REF01 --fold F2 --device cuda --batch 32 --loss L03 --data "$COMPETITION_DATA" --probe --out "$RUNS/ref01-f2-probe"
python experiments/phase08c_ref01.py --variant REF01 --fold F2 --device cuda --batch 32 --loss L03 --data "$COMPETITION_DATA" --out "$RUNS/phase08c-REF01-F2-cuda-s0"
python experiments/phase08c_ref01.py --variant REF01 --fold F3 --device cuda --batch 32 --loss L03 --data "$COMPETITION_DATA" --out "$RUNS/phase08c-REF01-F3-cuda-s0"
```

Con los controles y resultados privados disponibles en el entorno de evaluación, usar `experiments/phase08c_session2.py --extra C03-S --ref01 F2_RUN F3_RUN --out NUEVO_DIRECTORIO` para obtener los contrastes individuales y mezclas sin repetir el entrenamiento. Pasaron 24 pruebas unitarias y una integración sintética con selección, EMA, refit, hueco horario, archivo auxiliar y paridad de la predicción central.

La prioridad competitiva es medir REF01 con el presupuesto completo. Si mejora Skill individual o la mezcla, confirmar en folds restantes y tres semillas, medir correlación de errores y ganancia marginal antes de sumar atención cruzada o contribuciones propias. Si queda por debajo, revisar sensibilidad a la selección, cobertura, entradas, escala y regularización antes de las ablaciones. El diagnóstico actual identifica un efecto de selección exterior en F3 y complementariedad en ambos folds. C03-S conserva un déficit individual frente a UV8-UTC en ambos cortes. La contribución causal de FiLM, cross-attention y del operador lineal sigue abierta. La corrida REF01 de 50 épocas queda por ejecutar en GPU, sin Skill exterior ni mezcla REF01 disponibles.
