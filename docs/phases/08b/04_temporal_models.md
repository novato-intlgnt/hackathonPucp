# Fase 08B ? Cuarta sesión — Confirmación vectorial y optimización competitiva

## Cuarta sesión — Confirmación vectorial y optimización competitiva

### Revisión aprobada y controles

Se aprueba técnicamente la tercera sesión. El reajuste completo mejora el Skill del MLP EOF64 respecto al control reducido pareado en +0.01801, +0.02436 y +0.05981 en F1–F3. El MLP reajustado todavía no demuestra superioridad sobre E16 histórico. Ridge seleccionó 0.30 × n en los tres tramos internos y mejoró sobre 0.10 × n con IC95 % positivos en cada fold. W02 al 50 % con viento de E04 alcanzó 0.52108 en F1. Con viento de E16 reajustado alcanzó 0.52512, +0.00376 sobre E16. La señal inicial de W02 se limita a F1 y quedan por completar las comparaciones W01/W03. Al cierre del informe anterior, TC03 figuraba incompleto y ConvLSTM solo tenía perfiles publicados. La revisión de artefactos encontró predicciones exteriores F1 para TC03, CL03 y W01. [Resultados previos](03_vector_specialization.md#resultados-de-desarrollo-disponibles) · [Decisión](../../DECISIONS.md#d035--aprobación-técnica-de-la-tercera-sesión-08b)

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

La sustitución de Ridge en B da +0.000062 con IC95 % de tres días [−0.000264, +0.000638]. En C da +0.000043 [−0.000201, +0.000290]. El cambio aumenta la correlación de error U/V con E16 y empeora ambos componentes en viento intenso. La ganancia individual de Ridge no confirma una ganancia de ensemble. B y C conservan IC95 % positivos frente a E16 en F1. La magnitud de las ganancias observadas queda por debajo de +0.015. [RMSE, viento, correlaciones y bootstrap de uno y tres días](../../../.local-runs/phase08b-s3/F1/mixtures-session4.json)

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

Con RH/T fijos, W01 sube +0.003847 sobre U/V de E04 [IC95 % de tres días +0.002361, +0.005513]. W02 frente a W01 da −0.000049 [−0.000381, +0.000490]. W03 cae −0.001376 frente a W01 [−0.001959, −0.000413], aunque reduce el RMSE de U intenso. Con C, W01 y W02 al 50 % dan +0.001608 y +0.001498, con límites inferiores +0.000112 y +0.000062. W03 da +0.000648 [−0.000841, +0.002200]. Los tres reemplazos completos caen por debajo de C. TC03 mejora RMSE de viento intenso frente a W02, con ΔSkill al 100 % de −0.000832 [−0.003370, +0.000452]. CL03 frente a TC03 da −0.000523 [−0.001719, +0.001421]. CL03 y TC03 comparten entradas y máscara, con 205.010 y 154.194 parámetros respectivamente. El contraste mide el cambio conjunto del encoder y su capacidad. [Diagnósticos pareados](../../../.local-runs/phase08b-s3/F1/mixtures-session4-W03.json)

TC06 empeora el reemplazo completo frente a TC03 en −0.001419 [−0.004581, +0.002429] y sube ambos RMSE en viento intenso. Al 50 % mejora C +0.001974 [+0.000863, +0.003118]. Es la mayor ganancia sobre C entre los reemplazos F1 disponibles, con Skill inferior al de B. Al ampliar el contexto de 3 a 6 horas, la CNN concatena más entradas y los parámetros suben de 154.194 a 171.474. [Diagnósticos con TC06](../../../.local-runs/phase08b-s3/F1/mixtures-session4-TC06.json)

TC12 pierde −0.003681 respecto de TC06 en reemplazo completo [−0.005977, −0.000852]. Al 50 % mejora C +0.001304, con IC de tres días [+0.000002, +0.002741] y un IC de un día que cruza cero. Tiene 206.034 parámetros. En F1, el incremento de ventana de 6 a 12 horas empeora el RMSE U/V global y reduce el RMSE de U intenso. [Diagnósticos con TC12](../../../.local-runs/phase08b-s3/F1/mixtures-session4-TC12.json)

CL06 se seleccionó tras 25 épocas y se reajustó hasta la época 22. En reemplazo completo mejora a TC06 por +0.000304 [−0.001729, +0.002734], con 205.010 frente a 171.474 parámetros y las mismas entradas temporales. Sube ambos RMSE en viento intenso. Como miembro de C al 50 % aporta +0.000783, frente a +0.001974 de TC06. F1 deja abierta la contribución de la recurrencia y el efecto de capacidad. [Diagnósticos con CL06](../../../.local-runs/phase08b-s3/F1/mixtures-session4-CL06.json)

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

Las semillas 0/1/2 disponibles para CNN EOF64 en F1 son 0.47911/0.48022/0.48120 y en F3 0.36713/0.34695/0.36609. Corresponden al cribado de prefijo reducido de la segunda sesión. Las mezclas y los controles vectoriales de prefijo completo de esta tabla usan semilla 0. [Resultados multisemilla archivados](02_heterogeneous_ensembles.md#cribado-neuronal-y-controles-pareados)

### Resultados exteriores de W02 en F2 y F3

| Fold | Época | Horas ajuste/exterior | Celdas oficiales por variable | Skill crudo | RMSE U/V | Rapidez | Dirección | U/V intenso | Selección/reajuste (s) | Pico RAM (GB) |
|---|---:|---|---:|---:|---|---:|---:|---|---|---:|
| F2 | 17 | 1.520/719 | 585.550 | 0.370107 | 1.737/1.595 | 1.626 | 39.45° | 3.326/3.108 | 760.8/651.1 | 1.120 |
| F3 | 14 | 2.239/360 | 294.000 | 0.367027 | 1.638/1.474 | 1.527 | 31.81° | 2.967/2.092 | 1203.4/734.2 | 1.124 |

El Skill crudo incluye RH/T del baseline de anomalía. La confirmación de F3 con RH/T de E16 y sus reemplazos de 50/100 % depende de los controles reajustados. Los dos cortes conservan cobertura oficial completa. [Reporte F2](../../../.local-runs/phase08b-s3/F2/W02/report.json) · [Reporte F3](../../../.local-runs/phase08b-s3/F3/W02/report.json)

| F2 con RH/T de E04 reajustado | Skill | ΔSkill vs E04 | IC95 % de 3 días | RMSE U/V | U/V intenso |
|---|---:|---:|---|---|---|
| E04 | 0.412843 | 0 | Referencia | 1.791/1.639 | 3.345/3.185 |
| W02 al 50 % | 0.423344 | +0.010501 | [+0.007708, +0.013767] | 1.738/1.593 | 3.312/3.129 |
| W02 al 100 % | 0.423131 | +0.010288 | [+0.005642, +0.015618] | 1.737/1.595 | 3.326/3.108 |

W02 al 50 % repite la ventaja frente a E04 reajustado observada en F1. En F2 el RMSE de rapidez baja de 1.645 a 1.623 m/s y el angular de 40.71° a 39.45°. El resultado corresponde al control E04. El contraste con E16 y C depende de los otros miembros. [Comparación pareada F2](../../../.local-runs/phase08b-s3/F2/W02-paired-E04-session4.json)

TC03 también completó F2. Seleccionó la época 17 en 780.9 s y se reajustó en 569.7 s, con 1.074 GB de pico de proceso. Obtuvo Skill crudo de 0.367112, RMSE U/V de 1.761/1.602 m/s, RMSE de rapidez de 1.652 m/s, dirección de 39.73° y U/V intenso de 3.416/3.154 m/s. Conserva la cobertura oficial de W02. [Reporte TC03 F2](../../../.local-runs/phase08b-s3/F2/TC03/report.json)

| F2 con RH/T de E16 reajustado | Skill | ΔSkill vs E16 | IC95 % de 3 días | RMSE U/V | U/V intenso |
|---|---:|---:|---|---|---|
| E16 | 0.423204 | 0 | Referencia | 1.779/1.609 | 3.331/3.118 |
| W02 al 50 % | 0.430385 | +0.007181 | [+0.004939, +0.009665] | 1.736/1.583 | 3.309/3.098 |
| W02 al 100 % | 0.428777 | +0.005573 | [+0.001838, +0.009644] | 1.737/1.595 | 3.326/3.108 |
| TC03 al 50 % | 0.429460 | +0.006256 | [+0.004028, +0.008633] | 1.743/1.585 | 3.352/3.121 |
| TC03 al 100 % | 0.425782 | +0.002578 | [−0.001052, +0.005999] | 1.761/1.602 | 3.416/3.154 |

W02 al 50 % mejora E16 reajustado en F1 y F2 con IC95 % positivos en ambos, con incrementos inferiores a +0.015. TC03 al 100 % pierde −0.002995 frente a W02 al 100 % en F2 [−0.005052, −0.000827]. Para los controles de E16 en F2, E04 seleccionó época 19 con 749.8/675.1 s de selección/reajuste y 1.056 GB de pico. Calibrado seleccionó época 18 con 767.2/617.3 s y 1.063 GB. [Comparaciones F2](../../../.local-runs/phase08b-s3/F2/mixtures-session4-E04-calibrated.json)

TC06 completó F2 y perdió −0.005120 frente a TC03 con reemplazo completo [−0.006818, −0.003032]. Con mezcla al 50 % alcanzó 0.426544, +0.003340 sobre E16 y por debajo de TC03 y W02. El RMSE U/V puro fue 1.785/1.625 m/s y el intenso 3.415/3.105 m/s. El RMSE de rapidez fue 1.627 m/s y el de dirección 41.12°. Se eligió la época 13, con 728.8/444.9 s de selección/reajuste y pico de 1.152 GB. [Diagnósticos TC06 F2](../../../.local-runs/phase08b-s3/F2/mixtures-session4-TC06.json)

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

Para reproducir en GPU verificada, usar un directorio independiente y añadir `--device cuda`. Si una corrida queda parcial, conservar su carpeta y volver a ajustar el miembro en una raíz separada. Cada NPZ contiene las predicciones por miembro en unidades físicas y los timestamps. [Runner](../../../experiments/phase08b_refit.py) · [Configuración](../../../experiments/configs/phase08b_neural.json)

La evaluación conjunta genera un orden por media de Skill en F1–F3 y marca la diferencia frente a E16 y al mejor candidato congelado entre A/B/C/E16 disponible en los tres folds. Los reportes por fold preservan los intervalos y diagnósticos pareados. La media es un resumen de desarrollo, sin inferencia sobre junio ni sobre el leaderboard.

Orden exploratorio en F1 por Skill. B-Ridge30 0.530826, B 0.530765, C con TC06 al 50 % 0.529179, C con W01 al 50 % 0.528813 y C con W02 al 50 % 0.528703. El primer incremento competitivo de +0.015 queda fuera de las ganancias observadas. B es el mejor CSV ya preparado, seguido de C. E16 conserva el respaldo y el único Skill público comunicado. Para el siguiente envío, elegir B tras el cotejo autenticado del cupo y de la distribución de derivados. C queda como candidato independiente. Reservar un nuevo CSV Ridge30 para evidencia pareada favorable en varios folds. Los tres SHA-256 del CSV local coinciden con sus valores congelados.

Estado de ejecución local. W02 tiene predicciones exteriores en F1–F3 y comparaciones pareadas con E04 y E16 en F1/F2. A/B/C, W01–W03, TC03/06/12 y CL03/06 tienen comparaciones F1. TC03 y TC06 completaron F2. E04 F3 y TC12 F2 están en CPU. La cola incluye los controles espaciales y de viento, las ventanas restantes, el reporte conjunto y su registro. Los resultados de F2/F3 que dependen de esos miembros siguen pendientes. La fase continúa en revisión y el producto queda aplazado.

