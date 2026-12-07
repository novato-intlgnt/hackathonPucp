# Contrato de datos

Estado: auditado en la copia local, pendiente de revisión del equipo y cotejo de versión oficial. [Informe de calidad y hashes](phases/01_data_audit.md).

## 2. Especificación del reto según fuentes documentales

El README y la documentación del reto describen el formato esperado. Las bases oficiales v1.3 exigen datos oficiales tanto para entrenar como para predecir en Kaggle y disponen la entrega de pesos en el repositorio público. La versión oficial exacta de los NPZ, la fórmula en Kaggle y los permisos para distribuir estadísticas y climatologías derivadas quedan pendientes. [Cotejo de fase 08](phases/08_final_evaluation.md#reglas-y-procedencia)

Descarga desde la pestaña Data de Kaggle o, con credenciales configuradas localmente y aceptación de reglas:

```bash
kaggle competitions download -c hackathon-ia-pucp-2026
unzip hackathon-ia-pucp-2026.zip -d data/
```

No descargar ni redistribuir datos por otros medios sin autorización. Los tamaños indicados son los aproximados de la documentación.

| Archivo | Clave | Shape | Tipo / significado |
|---|---|---|---|
| `train.npz` (~110 MB) | `X` | `(2935,17,13,4)` | float32, GFS |
| | `Y` | `(2935,70,35,4)` | float32, WRF objetivo |
| | `times` | `(2935,)` | strings `YYYYMMDDHH`, UTC |
| `test.npz` (~1.4 MB) | `X` | `(792,17,13,4)` | float32, GFS |
| | `times` | `(792,)` | strings UTC; sin `Y` |
| `static.npz` (~10 KB) | `dem` | `(70,35)` | Elevación en metros, misma grilla que Y |
| | `wrf_lats`, `wrf_lons` | `(70,)`, `(35,)` | Coordenadas aproximadas de grilla regular |
| | `gfs_lats`, `gfs_lons` | `(17,)`, `(13,)` | Coordenadas GFS |
| | `vars` | `(4,)` | `RH,T,U,V` |
| `sample_submission.csv` (~26 MB) | `id,RH,T,U,V` | 646800 filas de datos | Plantilla con climatología; respetar IDs y orden |

Para cada índice de train, `X[i]`, `Y[i]` y `times[i]` corresponden a la misma hora. Usar `np.load(..., allow_pickle=False)` cuando sea compatible; no habilitar pickle indiscriminadamente. Verificar tipos y claves reales.

| Índice canal | Variable | Unidad |
|---|---|---|
| 0 | RH, humedad relativa | % |
| 1 | T, temperatura | K (°C = K − 273.15 solo para análisis/visualización) |
| 2 | U, componente zonal del viento | m/s, positiva hacia este |
| 3 | V, componente meridional del viento | m/s, positiva hacia norte |

Fuentes oficiales: WRF v4.5 del proyecto AIRE-ANDINO (PUCP); GFS NOAA vía Open-Meteo; SRTM NASA de 30 m promediado a grilla de 3 km. La organización eliminó siete horas WRF duplicadas. No asumir por ello que toda la calidad está verificada. Uso académico no comercial y para la competencia, sin redistribución de la data.

### 2.1. Geografía y orientación

| Propiedad | GFS | WRF / DEM |
|---|---|---|
| Grilla | 17 × 13 | 70 × 35 |
| Resolución | 0.25° (~27 km) | ~3 km |
| Latitud | −7.25 a −11.25 | −10.26 a −8.40 |
| Longitud | −79.00 a −76.00 | −78.03 a −77.10 |
| Fila 0 | Norte | Sur |
| Columna 0 | Oeste | Oeste |

El dominio GFS incluye alrededores de la región objetivo (costa y Amazonía). No redimensionar directamente 17×13 a 70×35 ni recortar el contexto prematuramente. El DEM abarca aproximadamente 115–5780 m según la documentación. La orografía nativa GFS no se proporciona. El gradiente térmico aproximado de 4 K/km citado por los organizadores no es una ley universal.

### 2.2. Tiempo

Train: 18 febrero–30 junio de 2024. Test: 2 julio–4 agosto de 2024. Frecuencia nominal horaria, con huecos. Ejemplos documentados: 21–25 marzo, 24–27 abril, 31 mayo, 22 junio, 1 julio y 31 julio, además de horas sueltas. Obtener la lista exacta desde los timestamps; no asumir continuidad. UTC−5 para visualización peruana; mantener UTC como identidad canónica. La documentación señala mínimos térmicos alrededor de 11 UTC y máximos alrededor de 19 UTC; comprobar en datos y por elevación.

### 2.3. Métrica oficial y formato

Para cada variable v, RMSE sobre todos los píxeles y horas evaluados. No promediar RMSE de batches como sustituto del RMSE global. Mayor score es mejor:

```python
REF = [25.360, 2.0652, 2.6776, 2.0876]  # RH,T,U,V
score = 1 - mean(RMSE / REF)
```

Score 1 = perfecto, 0 = igual a la referencia de climatología, negativo = peor. Una climatología calculada sobre un fold local no necesariamente obtiene cero con los denominadores fijos. Algunas capturas del glosario/Data indican erróneamente score 1.0 para climatología; la fórmula explícita y el README indican 0. Usar fórmula y contrastar con las reglas vigentes.

Horas evaluadas UTC: 00,03,06,09,12,15,18,21. Test incluye 792 horas para contexto. Se evalúan 264, cada una con 2450 celdas, para 646800 filas. La documentación indica ~30% de días en el leaderboard público, ~70% en el privado y dos envíos finales. El límite diario está pendiente de cotejo. El contrato previo indicaba cinco y el PDF local del reto indica diez. No ajustar exclusivamente al leaderboard público.

```csv
id,RH,T,U,V
2024070200_00_00,82.66,293.21,-0.21,3.44
```

ID `YYYYMMDDHH_fila_columna`, fila 00–69 (sur a norte), columna 00–34 (oeste a este). Predicción completa `P.shape == (792,70,35,4)`, selección por IDs de la plantilla, no por un reshape ciego. Verificar columnas, igualdad exacta de IDs y orden, unicidad, valores finitos, unidades y cobertura. CSV puede comprimirse en ZIP según documentación.

### 2.4. Propiedades verificadas en la copia local

- Las claves y shapes de la tabla coinciden. Los arrays numéricos, incluido el DEM y los ejes, son `float32`. `times` es Unicode `<U10` y `vars`, Unicode `<U2`, enumera RH, T, U, V. Las unidades, UTC y la asignación física de los canales se interpretan según la especificación.
- Train y test tienen timestamps válidos, estrictamente crecientes y sin duplicados ni solapamiento. Se midieron 281 horas faltantes en train, 24 en test y 24 entre ambos. Los 24 campos WRF del 10/03 se repiten íntegros el 11/03 en horas del día iguales, con GFS distinto. No se comprobó un pareado temporal independiente del vector compartido.
- Se verificaron orientación de los ejes, inclusión de WRF dentro de GFS y coincidencia dimensional WRF/DEM. El DEM no trae coordenadas independientes. No hubo NaN ni infinitos en los miembros numéricos ni en la plantilla, ni RH fuera de 0–100.
- La plantilla contiene exactamente los 646800 IDs únicos que resultan de las horas elegibles de test y la grilla WRF en orden hora, fila y columna. Los valores de la plantilla siguen siendo una referencia de envío. [Informe, cortes y rangos](phases/01_data_audit.md#resultados).

## 7. Pipeline de datos común

```text
raw NPZ + sample -> auditoría -> manifest de splits -> limpieza trazable
 -> coordenadas y ventanas -> features estáticas/dinámicas
 -> fit de climatología/baselines/normalización SOLO en train del fold
 -> transform train/val/test con artefactos congelados
 -> Dataset/DataLoader -> modelo residual -> reconstrucción física
 -> evaluación global -> checkpoint/bundle -> submission por IDs
```

### 7.1. Alineamiento geoespacial

Crear interpolador bilineal usando coordenadas reales, comparar con SciPy `RegularGridInterpolator`. Conservar GFS nativo y versión interpolada; no usar resize geométrico. En `grid_sample` con `align_corners=True`, para grillas uniformes, `gx = 2*(lon-glon[0])/(glon[-1]-glon[0])-1`, análogo para `gy` con latitudes; stack `(gx,gy)` en ese orden. Verificar uniformidad antes de aplicar fórmula; manejar latitudes descendentes GFS correctamente. Tests con campo constante, rampa lat/lon, esquinas e índices de DEM; verificar que target y salida mantienen fila 0 sur. No invertir signo de U/V solo por invertir filas. `flipud` para visualización no debe modificar el contrato de salida.

### 7.2. Ventanas temporales

Parsear UTC y construir por timestamps, no por índices. Inicial L=3, orden `[t-2,t-1,t]`. Comparar L=1,3,6 y solo si merece la pena 12/24. No utilizar información futura indisponible en producción. Definir política causal determinista para ausencias (por ejemplo, vecino disponible <= t y distancia explícita; no atravesar huecos largos sin marcar). Máscara por lag y opcional edad real. Mantener todos los instantes de test necesarios; no eliminar IDs de entrega. En límites entre folds permitir contexto GFS previo únicamente si estaría disponible, sin usar targets; documentar política y aplicarla también al producto. Diferencias temporales solo para lags realmente consecutivos o con máscara.

Hora cíclica: `sin(2πh/24), cos(2πh/24)`. Día del año opcional; pocos meses de entrenamiento no garantizan generalizar a todo el ciclo anual. No usar identificador temporal como atajo de memorización sin comprobar extrapolación.

### 7.3. Características físicas/topográficas

Inicial: DEM original, elevación relativa `D - smooth(D)` (ventana 9×9 como candidato), gradientes `Dx,Dy` en m/m usando distancias de coordenadas, pendiente `sqrt(Dx²+Dy²)`, curvatura/laplaciano, rugosidad y coordenadas si aportan. Evaluar grupos incrementalmente; escalas candidatas 3×3,5×5,9×9, no todas obligatorias. Documentar tratamiento de bordes y orientación este/norte. No confundir elevación suavizada con orografía nativa GFS; DEM cubre dominio menor.

Dinámicas: velocidad `W=sqrt(U²+V²)`, proyección viento-terreno `P=U*Dx+V*Dy` usando campos interpolados y unidades consistentes. P es descriptor, no velocidad vertical observada. Derivadas temporales, anomalías GFS y vapor estimado opcionales. No introducir features derivadas del WRF contemporáneo como entradas.

### 7.4. Baselines y normalización por fold

`C_X(h)` y `C_Y(h)` son promedios de X/Y para hora UTC y píxel ajustados exclusivamente en train. Baselines sin red: climatología, interpolación bilineal, `C_Y + alpha*I(X-C_X)` (alpha=1 y calibrada por variable), Ridge de residuos como control sencillo. Baseline térmico `I(T_GFS) - gamma*ΔD` con gamma en K/m y ΔD aproximada; probar 0.004, 0.0065 y calibrada, no asumir validez. Las demás variables pueden usar baseline estadístico. Comparar con baseline climatológico sin duplicar correcciones.

Ajustar media/std de X por canal y residual `R=Y-B` en train. Usar epsilon o fallback documentado para varianza nula; no usar estadísticas de Y val/test. Mantener reconstrucción `Y_hat = B + mu_R + sd_R*R_hat_norm`, o conservar la convención original sin media residual si se reproduce el starter. En experimentos donde baseline cambia, recalcular estadísticas de residuos. Si el baseline es aprendido con alta capacidad, considerar predicciones out-of-fold para entrenar residual y evitar memorizar targets.

### 7.5. Contrato de interfaces

Propuesta interna PyTorch NCHW, adaptar explícitamente el starter NHWC y verificar paridad. Cada muestra puede exponer:

| Campo | Shape |
|---|---|
| `x_native` | `(L,4,17,13)` |
| `x_interp` opcional | `(L,4,70,35)` |
| `terrain` | `(C,70,35)` |
| `time_features` | `(F,)` |
| `availability` | `(L,)` |
| `baseline` | `(4,70,35)` |
| `target` solo train/val | `(4,70,35)` |
| `timestamp` | UTC canónico |

Compartir DEM estático sin duplicarlo por muestra, calcular features bajo demanda o cachear con hash/config. Usar float32 para tensores, acumulación estable float64 en evaluación cuando sea útil. Entrenamiento y producto deben compartir exactamente el mismo preprocesador. Evitar cargar todo en VRAM. Guardar un manifiesto con versión de datos, config, semillas, commit, dependencias, layout, unidades y artefactos.

## Diagnóstico y máscaras de fase 02

[A02](phases/02_eda_cleaning.md#ejecución-a02) usa exclusivamente el desarrollo anterior a 2024061600 UTC para distribución, meteorología, residuos y tratamientos. Holdout y test aportan solo evidencia estructural. La interpolación bilineal usa las coordenadas de destino WRF y revierte el eje de latitud GFS junto con su tensor. Sin orografía nativa GFS ni coordenadas independientes de DEM/WRF, el pareado geográfico y físico de origen sigue abierto.

Las alternativas D0–D3 de A02 son vectores booleanos con timestamps de desarrollo, separados de `gfs_valid`. D0 conserva 2599 targets; D1 excluye 20240311 (2575); D2 excluye 20240310 (2575); D3 excluye ambos días UTC (2551). Las cuatro mantienen 2599 entradas GFS. Las horas inexistentes se detectan por timestamp y requieren disponibilidad explícita para contexto. WRF ausente no se imputa. El contrato no prescribe ninguna modificación de los NPZ ni el uso definitivo de una máscara.

En desarrollo RH permanece entre 0 y 100. WRF contiene cuatro ceros y 568242 valores a 100%; GFS nativo contiene 3302 a 100% y cero ceros. Los límites observados no acreditan las convenciones meteorológicas originales. Mantener valores y unidades en la fuente; la revisión de clipping se limita a una eventual variante sobre predicciones.

## Implementación de fase 03

La [interfaz común y su reproducción](phases/03_data_pipeline.md#interfaz-común) fijan el layout de muestras, las políticas de disponibilidad y edad, y el ajuste enmascarado de climatología y escala residual. A03 ejecuta los baselines en F1–F3 con cobertura común. El corte Final se verifica por timestamps y permanece reservado.


## Compatibilidad GFS para Pastoreo Andino

Los puntos solicitados por el starter coinciden exactamente con ambos ejes oficiales. Las coordenadas nativas devueltas y los niveles, ajuste por elevación, ciclos y horizontes operativos requieren cotejo por variable y hora válida. La documentación del proveedor describe resolución mixta para GFS Global. Los datos operativos se mantienen independientes de la competencia. [Contrato del producto](product/WEATHER_CONTRACT.md) · [Open-Meteo GFS](https://open-meteo.com/en/docs/gfs-api)
