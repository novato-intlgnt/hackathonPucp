# Fase 01 — Auditoría de datos

**Estado: CIERRE TÉCNICO APROBADO.** Estructura y reproducibilidad de la copia local. La procedencia, las reglas y la validación independiente del pareado siguen abiertas. Fase 02 autorizada.

## Alcance y aceptación

Hipótesis inicial: las cuatro entradas locales cumplen el contrato documentado. Controles de solo lectura con Python 3.15.2 y NumPy 2.5.5. Se comprobaron hashes antes y después, claves, dimensiones, finitud, extremos, duplicación exacta de campos, ejes, cobertura horaria e IDs. La salida requiere evidencia reproducible, contrato actualizado, cortes temporales y revisión del equipo.

## Evidencia y reproducción

El [auditor](../../src/hackathonpucp/data_audit.py) escribe JSON a stdout. Desde la raíz, PowerShell:

```powershell
New-Item -ItemType Directory -Force .local-runs/phase01-audit | Out-Null
.venv/Scripts/python.exe src/hackathonpucp/data_audit.py data |
    Out-File .local-runs/phase01-audit/quality-reproduction.json -Encoding utf8 -NoClobber
$env:PYTHONPATH = 'src'
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

Registro **A01** en [registry.csv](../../experiments/registry.csv). Informe detallado en `.local-runs/phase01-audit/quality-final.json`, excluido de Git. Incluye todos los intervalos faltantes, grupos repetidos, extremos de ejes, cobertura e inventario. Se compararon dos ejecuciones byte a byte y se cotejaron los SHA-256 con PowerShell. El starter conserva el hash de fase 00.

| Entrada | Bytes | SHA-256 |
|---|---:|---|
| train.npz | 109597845 | `f5120b7a7cf5661e8e4143a726f2d22d13905d11d878afb60c8ff5cd02444844` |
| test.npz | 1367964 | `97894492e5caae72e45b09f0d4d8bd87e03c12e5029f33d276b353870aa5c0bd` |
| static.npz | 10216 | `0e181ff372a9a33fdbbcede81da6ddd2da8208f15b94594d78d3f10464852165` |
| sample_submission.csv | 26347410 | `507d20c815b09f253b43696dc611312355672f1552d2b313e940b32f7f0ca6a7` |

## Resultados

- **Estructura.** Claves y shapes coinciden con el [contrato](../DATA_CONTRACT.md). NPZ legibles con pickle deshabilitado. Todos los miembros numéricos son `float32`. `times` es `<U10` y `vars` es `<U2`. `vars` confirma RH, T, U, V. Unidades y UTC provienen de la documentación.
- **Finitud.** Cero NaN y cero ±Inf en GFS, WRF, DEM, coordenadas y plantilla. Cero campos numéricos vacíos o inválidos en el CSV. No hay un catálogo acreditado de centinelas finitos. Los ceros y extremos se conservaron.
- **Tiempo.** Train tiene 2935 horas únicas y ordenadas, del 18/02 00 al 30/06 23 UTC. Faltan 281 horas internas en 13 intervalos. Los más largos son 121 h desde el 20/03 23, 96 h desde el 24/04 00 y 24 h cada uno el 31/05 y 22/06. Test tiene 792 horas únicas y ordenadas, del 02/07 00 al 04/08 23 UTC, con 24 h faltantes el 31/07. Sin solapamiento. El 01/07 queda entre ambas particiones.
- **Correspondencia temporal.** En train los 2935 índices de GFS y WRF comparten un único vector de horas. En test los 792 índices de GFS coinciden en longitud con su vector. Los archivos carecen de timestamps independientes por campo para verificar el pareado de origen.
- **Repeticiones.** Cero campos completos GFS repetidos dentro de train o test. Hay 24 pares WRF idénticos por bytes. Cada hora UTC del 10/03 se repite a la misma hora del 11/03 con GFS distinto. Ningún par cruza ajuste y validación en los cortes registrados. La eliminación documentada de siete horas WRF duplicadas no explica el día repetido con timestamps distintos. Queda por confirmar el origen.
- **Espacio.** GFS latitud −7.25 → −11.25° y longitud −79 → −76°, paso absoluto exacto de 0.25°. WRF latitud −10.26420 → −8.40310° y longitud −78.03300 → −77.10360°, con pasos positivos aproximados de 0.026972° y 0.027335°. Ambos ejes WRF son uniformes a tolerancia absoluta de 0.00001° y caen dentro de GFS. Fila 0 norte en GFS y sur en WRF, columna 0 oeste en ambas. DEM y WRF comparten dimensiones 70 × 35 y usan los mismos ejes estáticos por contrato. El DEM carece de coordenadas propias para un cotejo por celda independiente. Rango DEM 115.27–5781.83 m, compatible con la aproximación documental.
- **Plantilla.** Encabezado exacto `id,RH,T,U,V`. 646800 filas y 646800 IDs únicos. 264 horas de test cada tres horas UTC, con 2450 celdas por hora. Cero IDs fuera de cobertura, faltantes, mal formados o en orden distinto de hora/fila/columna. Todas las filas son indexables con la lógica del starter.

| Entrada | RH (%) | T (K) | U (m/s) | V (m/s) |
|---|---:|---:|---:|---:|
| GFS train | 10–100 | 263.55–308.85 | −8.09–9.03 | −6.99–10.59 |
| WRF train | 0–100 | 259.14–302.42 | −19.81–26.89 | −17.61–17.47 |
| GFS test | 6–100 | 263.45–309.85 | −8.41–8.31 | −9.61–10.01 |
| Plantilla | 33.85–98.40 | 267.71–296.05 | −7.57–7.49 | −8.81–8.77 |

### Compatibilidad con el starter

Las formas fijas, canales, hora de ejemplo, cobertura de las 24 horas UTC en ajuste, DEM no constante, grilla para interpolar e índices CSV cumplen los supuestos de entrada. Se extrajo por AST y ejecutó únicamente la función original `windows` con ambos NPZ. Las formas y la posición del campo actual coincidieron con lo esperado. Se confirmaron 14 y 23 repeticiones del campo actual para lag 1 y 2 en train, y 2 y 4 en test. Incluye inicio de partición y huecos. La validación del starter usa todas las horas y denominadores locales. El protocolo documentado de Kaggle usa ocho horas UTC y denominadores fijos, pendientes de cotejo oficial.

### Cortes reproducibles

Cortes preexistentes de [VALIDATION](../VALIDATION.md), fijados en el auditor antes de EDA. Ajuste con horas anteriores al inicio y validación con intervalo UTC semiabierto. Los conteos usan horas existentes.

| Fold | Inicio incluido | Fin excluido | Ajuste | Validación | Horas cada 3 h |
|---|---|---|---:|---:|---:|
| F1 | 2024040100 | 2024050100 | 903 | 617 | 207 |
| F2 | 2024050100 | 2024060100 | 1520 | 719 | 239 |
| F3 | 2024060100 | 2024061600 | 2239 | 360 | 120 |
| Final | 2024061600 | 2024070100 | 2599 | 336 | 112 |

## Procedencia, discrepancias y revisión pendiente

Las entradas coinciden estructuralmente con el README y en tamaño con fase 00. Los SHA-256 identifican esta copia local. El PDF local *Hackathon IA PUCP — El reto*, fechado por sus metadatos el 24/11/2026, corrobora el uso exclusivo de datos oficiales para entrenar y las escalas aproximadas de 27 y 3 km. La diapositiva 6 indica diez envíos diarios frente a cinco en el contrato previo. El PDF carece de hashes o identificadores de versión de los archivos. Sin acceso al contenido de Rules y Data, quedan pendientes la versión oficial, el límite vigente, las condiciones de publicación y el cotejo de la métrica. [Kaggle Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules) · [Kaggle Data](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/data).

**Traspaso.** Revisar con el equipo los resultados y cortes. En fase 02, investigar primero la repetición WRF de marzo y el patrón de horas faltantes. Explorar frecuencia y localización de RH 0/100 y extremos de viento en desarrollo, con el holdout reservado. Conservar originales y registrar evidencia antes de proponer limpieza. Sin entrenamiento, métricas de modelo ni cambios al starter.
