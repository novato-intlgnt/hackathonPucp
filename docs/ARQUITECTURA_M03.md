# Arquitectura definitiva del modelo M03

M03 es el candidato B de entrega de tokenPanik. Su **Skill público comunicado es 0.49238**. Transforma GFS y estática oficiales en estimaciones WRF para la Cordillera Blanca. La identidad del modelo se fija mediante [production.json](../experiments/configs/production.json), la configuración de los miembros y el manifiesto de producción. [Ficha del modelo](MODEL_CARD.md) · [Contrato de datos y métrica](DATA_CONTRACT.md)

## 1. Grafo de inferencia y formulación

```mermaid
flowchart TD
    I["GFS oficial y estática"] --> S["SK02 · ocho miembros"]
    I --> C2["C02 · RAL con FiLM"]
    I --> C3["C03 · RAL con atención cruzada"]
    I --> Z["Z06 · Ridge local"]
    S --> M["Mezcla física float64 · 0.75 SK02 + 0.125 C02 + 0.125 C03"]
    C2 --> M
    C3 --> M
    M --> R["Reemplazar los cuatro canales a 00 UTC"]
    Z --> R
    R --> P["Limitar RH a 0–100 · alinear IDs · tres decimales"]
    P --> O["CSV · 264 horas × 2450 celdas"]
```

Sea $h(t)$ la hora válida UTC, $g(t)=\lfloor h(t)/6\rfloor$, $p$ una celda WRF y $v\in(\mathrm{RH},T,U,V)$. Las salidas de cada miembro están en unidades físicas. $\mathcal J$ es el orden de acumulación fijado por el código.

$$
\begin{aligned}
\mathcal J &= (\mathrm{E04},\mathrm{calibrated},\mathrm{dilated},\mathrm{unet},
                 \mathrm{ridge\_eof},\mathrm{kernel\_residual},\mathrm{W01},\mathrm{W02}),\\
S_{tpv} &= \sum_{j\in\mathcal J}^{\text{en orden}} w_{g(t),v,j}\,F_{j,tpv},\\
M_{tpv} &= ((0.75S_{tpv}+0.125C02_{tpv})+0.125C03_{tpv}),\\
P_{tpv} &= \begin{cases}
 Z06_{tpv} & h(t)=0,\\
 M_{tpv} & h(t)\ne 0.
\end{cases}
\end{aligned}
$$

En SK02, la posición «kernel_residual» usa **Kernel Ridge half15**. W01 y W02 solo aportan a U y V. Los pesos y la acumulación de SK02 permanecen en float64. El runner M03 multiplica SK02 y suma C02 y C03 en ese orden convirtiendo ambos RAL a float64. Luego reemplaza el campo completo a 00 UTC y aplica $\mathrm{RH}\leftarrow \min(100,\max(0,\mathrm{RH}))$. La exportación solo incluye $h(t)\in\{0,3,6,9,12,15,18,21\}$ y conserva el orden de la plantilla. Se escribe con tres decimales. [Mezcla SK02](../experiments/phase08b_production_v2.py) · [Mezcla y replay M03](../experiments/phase08c_production.py)

La política M02 queda definida en el mismo archivo con 0.75 SK02 y 0.25 C03 fuera de 00 UTC, seguido por Z06. M02 es el respaldo eficiente y conserva su Skill público comunicado de 0.49212.

## 2. SK02 y pesos exactos

Los bloques son intervalos UTC semiabiertos. Cada fila de la matriz tiene pesos no negativos y suma uno dentro de la tolerancia de validación $10^{-12}$. Los cuatro bloques están presentes en el bundle congelado. La columna Kernel half15 ocupa la posición **kernel_residual** en el JSON. La matriz UV8 es el respaldo de selección de bloque que implementa el runner. Z06 reemplaza la salida final de las 00 UTC, incluida la contribución del primer bloque para esa hora. [Configuración exacta](../experiments/configs/phase08b_production_v2.json) · [Reconstrucción SK02](../experiments/phase08b_sk02.py)

### 00?05 UTC

| Canal | E04 | calibrated | dilated | U-Net | Ridge EOF | Kernel half15 | W01 | W02 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RH | 0.09381697958875229 | 0.24406008776103832 | 0.12952896617796167 | 0.17556147201911873 | 0.2564205721819312 | 0.1006119222711978 | 0.0 | 0.0 |
| T | 0.12172298318971828 | 0.3446796444006849 | 0.08535045730955562 | 0.17029840452192008 | 0.23713850507864445 | 0.040810005499476665 | 0.0 | 0.0 |
| U | 0.14177686402685555 | 0.10977605369268228 | 0.0288148557755364 | 0.08991338346034165 | 0.1498194078768192 | 0.1957026373892328 | 0.13303890524428058 | 0.15115789253425155 |
| V | 0.10862221607718046 | 0.16704196592196527 | 0.023191206483008153 | 0.11960235694987886 | 0.1645980775750091 | 0.16757166340576007 | 0.12001633358030338 | 0.1293561800068946 |

### 06?11 UTC

| Canal | E04 | calibrated | dilated | U-Net | Ridge EOF | Kernel half15 | W01 | W02 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RH | 0.060711614764502236 | 0.2660468685895825 | 0.07964099578875067 | 0.18301825518434145 | 0.3931797368000496 | 0.017402528872773687 | 0.0 | 0.0 |
| T | 0.10353181465002284 | 0.40335421867815546 | 0.06143160466966746 | 0.15738183583578932 | 0.27430052616636497 | 0.0 | 0.0 | 0.0 |
| U | 0.14157227748284643 | 0.12206915962049093 | 0.019522310349756045 | 0.052552093431736696 | 0.22596269127210047 | 0.18451212833293013 | 0.11277386512809784 | 0.1410354743820415 |
| V | 0.10363238689600866 | 0.16878684333571947 | 0.015305279072808042 | 0.10439937666514137 | 0.21437215588382344 | 0.14396964830496936 | 0.12128013051180846 | 0.12825417932972116 |

### 12?17 UTC

| Canal | E04 | calibrated | dilated | U-Net | Ridge EOF | Kernel half15 | W01 | W02 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RH | 0.059732167600125036 | 0.2510145714024169 | 0.058181926115440125 | 0.15583028811822677 | 0.3922760464841307 | 0.08296500027966044 | 0.0 | 0.0 |
| T | 0.11348087947402563 | 0.3760597126153319 | 0.08267125880145146 | 0.17124369797164316 | 0.2565444511375478 | 0.0 | 0.0 | 0.0 |
| U | 0.1183589550542474 | 0.11588354117631697 | 0.019837400595308086 | 0.06379008838407804 | 0.20493687934021815 | 0.15570317210522022 | 0.14729310896750258 | 0.1741968543771086 |
| V | 0.10524087307526334 | 0.1651315253951928 | 0.028147788903960663 | 0.11391180273242021 | 0.2256052063121602 | 0.12118823711911465 | 0.1150047992579286 | 0.12576976720395958 |

### 18?23 UTC

| Canal | E04 | calibrated | dilated | U-Net | Ridge EOF | Kernel half15 | W01 | W02 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RH | 0.08123481983214179 | 0.24396183497096238 | 0.11847440685548413 | 0.205390657549648 | 0.30145387051585215 | 0.04948441027591144 | 0.0 | 0.0 |
| T | 0.10599567297641957 | 0.32395542306542635 | 0.08629246451633396 | 0.15811051121348774 | 0.3256459282283323 | 0.0 | 0.0 | 0.0 |
| U | 0.10707706634734251 | 0.1084949520106263 | 0.012304677445845527 | 0.05088031913834069 | 0.2437382346349573 | 0.16059730129089533 | 0.150818325048967 | 0.16608912408302529 |
| V | 0.08269512678330786 | 0.14561175148596456 | 0.023394014126493834 | 0.11542022553686222 | 0.25031370320359303 | 0.1357392841128351 | 0.11498194893773038 | 0.13184394581321296 |

### Respaldo UV8

| Canal | E04 | calibrated | dilated | U-Net | Ridge EOF | Kernel half15 | W01 | W02 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RH | 0.08806632237079756 | 0.24788543192006757 | 0.08804139580691209 | 0.16718447739112294 | 0.3328595853297581 | 0.07596278718134161 | 0.0 | 0.0 |
| T | 0.12845249330531933 | 0.3476010342015392 | 0.08161038628162676 | 0.1575436882929597 | 0.28479239791855504 | 0.0 | 0.0 | 0.0 |
| U | 0.13415421552395385 | 0.12420747197246534 | 0.024478120891329752 | 0.06038809976001813 | 0.2167177586957724 | 0.18224036093753682 | 0.11925352997908195 | 0.13856044223984174 |
| V | 0.11090306257924737 | 0.16431887195735773 | 0.028060819967787476 | 0.10489796583781168 | 0.22435578499309844 | 0.15331361154633166 | 0.10189456407413013 | 0.11225531904423557 |

El procedimiento histórico seleccionó pesos en F1–F3 con ponderación igual por fold y normalización por el MSE de referencia B por variable. Para asignar un bloque se exigieron al menos 24 horas y 10.000 pares según la configuración. El ajuste por bloque penaliza el alejamiento de UV8 con 0.50 y restringe RH/T a los seis primeros miembros. El runner final lee las matrices congeladas. [freeze y validación de matrices](../experiments/phase08b_production_v2.py)

### Baselines y reconstrucción común

Sea $I$ la interpolación georreferenciada GFS→WRF y $\mu^X_h,\mu^Y_h$ las climatologías horarias congeladas. Definimos $A_t=I(X_t-\mu^X_{h(t)})$. E04, dilated, U-Net, W01, W02 y Ridge EOF parten de $b_t=\mu^Y_{h(t)}+A_t$. Calibrated usa $b_t=\mu^Y_{h(t)}+\alpha\odot A_t$. Para cada canal, $\alpha_v=\sum A_v(Y_v-\mu^Y_v)/\sum A_v^2$ sobre la supervisión válida del ajuste. El vector guardado es:

```text
RH 1.1919224262237549 · T 0.7317357659339905 · U 1.0612435340881348 · V 0.7689074277877808
```

Para las redes SK02, el objetivo es $z=(Y-b-\mu_r)/\sigma_r$, con estadísticas de residual por canal y datos de ajuste. La salida de la red $\hat z$ se lleva a unidades físicas con $F=b+(\sigma_r\odot\hat z+\mu_r)$. La red recibe GFS normalizado con media y desviación por canal. Los arrays de climatología GFS y WRF tienen, respectivamente, tamaños $24\times17\times13\times4$ y $24\times70\times35\times4$. Cada vector de media o desviación global tiene cuatro entradas, o dos para los residuales U/V de los especialistas. Las ventanas starter usan $t-2,t-1,t$ y sustituyen un lag exacto ausente con el GFS de la hora objetivo $t$, incluso en el borde inicial. Las edades y máscaras de lag no entran a estas CNN. [Normalización, ventanas y baseline](../src/hackathonpucp/pipeline.py) · [Preparación y predicción CNN](../src/hackathonpucp/starter_eval.py)

### Tronco CNN y variantes

Se usa $N$ para el tamaño de lote. En estas redes, las convoluciones 3×3 preservan altura y ancho con padding 1, salvo la dilatada. Las capas de salida son lineales.

| Paso | Operación | Tensor |
|---|---|---|
| GFS horario | Tres lags y cuatro variables, reordenados a canales | $N\times3\times17\times13\times4$ → $N\times12\times17\times13$ |
| Codificación temporal | Seno y coseno de $2\pi h/24$, difundidos en GFS | $N\times14\times17\times13$ tras concatenar |
| Encoder | Conv 3×3 14→64, GELU, Conv 3×3 64→64, GELU | $N\times64\times17\times13$ |
| Proyección | grid_sample bilineal con align_corners=True, rejilla WRF expresada en coordenadas GFS | $N\times64\times70\times35$ |
| Estática | DEM estandarizado (1 canal) y embedding entrenable de celda (8 canales) | $N\times73\times70\times35$ |
| Decoder común | Conv 3×3 73→64, GELU, Conv 3×3 64→64, GELU, Conv 1×1 64→4 | $N\times70\times35\times4$ tras permutar |

| Miembro | Diferencia respecto al tronco común | Parámetros entrenables |
|---|---|---:|
| E04 | Decoder común, baseline de anomalía con peso 1 | 143.956 |
| calibrated | Misma red y cuatro canales. Baseline con $\alpha$ por canal ajustado previamente | 143.956 |
| dilated | Tras la primera GELU del decoder, reemplaza el segundo bloque por $\operatorname{GELU}(s+\mathrm{Conv}_{3\times3,d=2}(s))$, con padding 2. Conserva Conv 1×1 | 143.956 |
| U-Net | Reemplaza todo el decoder por UNetDecoder, descrito abajo | 167.226 |
| W01 | Tronco común y Conv final 64→2 para U/V. Aprende con MSE sobre el residual normalizado | 143.826 |
| W02 | Misma topología de dos canales. Aprende con MSE de error físico normalizado por la referencia U/V | 143.826 |

**Decoder U-Net.** Rellena por réplica a $70\times36$. La rama fina aplica Conv 3×3 73→32 y GELU. AvgPool 2×2 da $35\times18$. La rama gruesa aplica Conv 3×3 32→62 y 62→62, ambas seguidas de GELU. Interpola bilinealmente a $70\times36$ (align_corners=False), concatena el skip fino para obtener 94 canales, aplica Conv 3×3 94→34 y GELU, y Conv 1×1 34→4. Recorta a $70\times35$.

**Especialistas de viento.** Ambos leen los cuatro canales GFS e infieren solo $N\times70\times35\times2$. La reconstrucción aplica el baseline y las estadísticas a U/V. Su mezcla se escribe exclusivamente en los canales 2 y 3. Las cabezas independientes RH/T y U/V descritas más adelante corresponden a C02/C03.

[Net del starter](../train/starter_notebook.ipynb) · [DilatedResidual y UNetDecoder](../src/hackathonpucp/neural_models.py) · [Construcción de CNN y carga](../src/hackathonpucp/starter_eval.py) · [W01/W02](../experiments/phase08b_refit.py) · [Inferencia W01/W02](../experiments/phase08b_production_v2.py)

### Ridge EOF64

Los dos miembros estadísticos usan un vector $\phi_t\in\mathbb R^{2657}$: 2.652 valores de GFS estandarizado ($3\times17\times13\times4$) para los lags exactos, tres indicadores de coincidencia exacta y dos valores de reloj. Un lag ausente aporta ceros en el espacio estandarizado. La normalización se estima en las 2.935 filas de train. La construcción de las ventanas concatena train y test cronológicamente.

Sea $R=Y-b$, $\bar R$ su media temporal por celda y canal y $s$ la desviación por canal del residual centrado, acotada inferiormente por $10^{-6}$. Sea $D=\operatorname{flatten}((R-\bar R)/s)\in\mathbb R^{2935\times9800}$. A partir de los 64 mayores autovalores positivos $\Lambda_{64}$ y sus autovectores $U_{64}$ del Gram temporal $DD^\top$, se guarda $V=D^\top U_{64}\Lambda_{64}^{-1/2}\in\mathbb R^{9800\times64}$ y $A=DV\in\mathbb R^{2935\times64}$. Con $\Phi$ y $\Phi_*$ centradas por la media de características de train, la inferencia calcula:

$$
\hat A_*=\Phi_*\Phi^\top(\Phi\Phi^\top+(0.1\cdot2935)I_n)^{-1}A,\qquad
F_{\rm EOF}=b_*+\left(s\odot\operatorname{reshape}(\hat A_*V^\top)+\bar R\right).
$$

El código resuelve por Cholesky. La base, los coeficientes, la media y la escala EOF se conservan en **statistics.npz**. El sistema dual se resuelve al inferir.

### Kernel Ridge half15

El punto de corte es la última hora de train más una hora. Para fecha $t_i$, $a_i$ es la antigüedad respecto a ese corte en días. La climatología de GFS y WRF en cada hora se recalcula con $q_i=2^{-a_i/15}$ dentro de esa hora. El baseline es $\mu^{Y,\mathrm{half15}}_h+I(X-\mu^{X,\mathrm{half15}}_h)$. Se obtienen $R^{H}=Y-b^H$, $\bar R^H=\operatorname{mean}_t(R^H)$ y $D_H=\operatorname{flatten}(R^H-\bar R^H)$ de tamaño $2935\times9800$. El decaimiento se aplica al cálculo de climatologías. Las 2.935 referencias siguen en el sistema Kernel Ridge.

$$
K_{ij}=\exp\!\left(-\frac{\|\phi_i-\phi_j\|^2}{2657}\right),\qquad
F_{\rm kernel}=b_*^H+
 \left(\operatorname{reshape}\left[K_{*}(K+(0.01\cdot2935)I_n)^{-1}D_H\right]+\bar R^H\right).
$$

Kernel usa las características **sin el centrado adicional** de Ridge EOF. El runner trunca a cero los cuadrados de distancia negativos por redondeo y resuelve por Cholesky. **sk02.npz** guarda climatologías half15, fechas de ajuste, grilla, media y residuos centrados. Las características se reconstruyen de GFS oficial. El runner de SK02 calcula además el Kernel original para validar el CSV de control UV8-UTC y lo sustituye antes de acumular SK02.

[features, eof y ridge_weights](../experiments/phase08b.py) · [Soporte estadístico](../experiments/phase08b_production.py) · [seasonal_fit](../experiments/phase08b_session7.py) · [Bundle half15](../experiments/phase08b_sk02.py)

## 3. RAL-Net C02 y C03

Ambos usan formulación B, climatología original, horizonte único 0 y ancho base 32. La entrada nativa apilada tiene tamaño $N\times3\times4\times17\times13$. En RAL, el baseline físico es $\mu_h^Y$. Se aprende a reconstruir $Y-\mu_h^Y$. Cada lag de GFS usa la anomalía respecto a la climatología de **su hora de origen**, dividida por $\sigma_X$. Los lags $[-2,-1,0]$ admiten la hora previa más cercana hasta una hora antes del lag solicitado. La disponibilidad indica coincidencia exacta y la edad expresa el retraso efectivo. Un lag sin fuente se rellena con ceros y su edad NaN se codifica como −1 al entrar a la red. [Configuración RAL](../experiments/configs/phase08c.json) · [RegionalSamples y RegionalTask](../experiments/phase08c.py)

### Diagrama de C02

```mermaid
flowchart TD
    I["Ventana causal y metadatos"] --> R["Bloque regional 20 → 16 · 17×13"]
    I --> F["Entrada fina 50 canales · 70×35"]
    R -->|"Proyección de 16 canales"| F
    R --> C["Promedio espacial + reloj · Linear 18 → 16"]
    F --> E["Encoder FiLM · 32 canales"]
    E --> M["AvgPool + bloque FiLM · 64 canales"]
    M --> B["AvgPool + cuello FiLM · 128 canales"]
    B --> D["Dos bloques de subida FiLM con skips"]
    M --> D
    E --> D
    C -. "Escala y sesgo por bloque" .-> E
    C -.-> M
    C -.-> B
    C -.-> D
    D --> H["Cabezas RH/T y U/V"]
    I --> L["Rama lineal por lag, celda y canal"]
    H --> S["Suma en residual normalizado"]
    L --> S
```

### Diagrama de C03

```mermaid
flowchart TD
    I["Ventana causal y metadatos"] --> R["Bloque regional 20 → 16 · 17×13"]
    I --> F["Entrada fina 50 canales · 70×35"]
    R -->|"Proyección de 16 canales"| F
    F --> E["Encoder 32 canales"]
    E --> M["AvgPool + bloque 64 canales"]
    M --> B["AvgPool + cuello 128 canales"]
    B -->|162 consultas| A["Atención cruzada · 4 cabezas · residual y LayerNorm"]
    R -->|221 claves y valores| A
    A --> D["Dos bloques de subida con skips"]
    M --> D
    E --> D
    D --> H["Cabezas RH/T y U/V"]
    I --> L["Rama lineal por lag, celda y canal"]
    H --> S["Suma en residual normalizado"]
    L --> S
```

### Tensores y bloques

La rama regional concatena 12 canales de anomalías, 3 banderas, 3 edades y 2 posiciones nativas. La entrada fina concatena 12 anomalías proyectadas, 4 canales de relieve (DEM/1000, pendientes este y norte, magnitud), 2 posiciones, 8 señales (banderas, edades, reloj), 8 canales de embedding por celda y 16 canales regionales proyectados. La proyección bilineal usa grid_sample con align_corners=True en ambos casos.

| Etapa | Entrada → salida, sin dimensión de lote | C02 parámetros | C03 parámetros |
|---|---|---:|---:|
| Bloque regional | $20\times17\times13$ → $16\times17\times13$ | 5.616 | 5.616 |
| Contexto FiLM | $18$ → $16$ | 304 | — |
| Encoder | $50\times70\times35$ → $32\times70\times35$ | 26.528 | 25.440 |
| Pool y bloque medio | $32\times35\times18$ → $64\times35\times18$ | 59.968 | 57.792 |
| Pool y cuello | $64\times18\times9$ → $128\times18\times9$ | 234.624 | 230.272 |
| Atención, posiciones y LayerNorm | $162\times128$ y $221\times16$ → $162\times128$ | — | 37.920 |
| Subida y skip medio | $192\times35\times18$ → $64\times35\times18$ | 162.368 | 160.192 |
| Subida y skip fino | $96\times70\times35$ → $32\times70\times35$ | 41.248 | 40.160 |
| Dos cabezas | Dos mapas $2\times70\times35$, concatenados en RH,T,U,V | 37.380 | 37.380 |
| Embedding estático | $1\times8\times70\times35$ | 19.600 | 19.600 |
| Rama lineal e intercepto | Pesos $1\times3\times4\times70\times35$, sesgo $1\times4\times1\times1$ | 29.404 | 29.404 |
| **Total** | Residual normalizado $N\times1\times4\times70\times35$ | **617.040** | **643.776** |

**Bloque RegionalBlock.** Conv 3×3 → GroupNorm de 4 grupos → SiLU → Dropout2d (0.05) → Conv 3×3 → GroupNorm de 4 grupos. Ambas convoluciones usan padding 1. El skip es identidad o Conv 1×1 si cambia el ancho. La salida aplica SiLU después de sumar el skip y la rama principal. El pooling es promedio 2×2 con ceil_mode=True. La subida interpola bilinealmente con align_corners=False antes de concatenar cada skip. Dropout está activo en entrenamiento y se desactiva al recargar los bundles en modo evaluación. [RALNet y posiciones](../src/hackathonpucp/ral.py) · [RegionalBlock](../src/hackathonpucp/rfpl.py)

### FiLM en C02

Con $R$ el tensor regional de 16 canales y $q$ el reloj seno/coseno, $c=\mathrm{Linear}_{18\to16}([\operatorname{media}_{espacial}(R);q])$. Cada bloque FiLM tiene su propia $\mathrm{Linear}_{16\to2w}(c)=(\gamma,\beta)$ para ancho de salida $w$. Si $u$ es la salida de su segunda GroupNorm, se calcula:

$$
\operatorname{salida}=\operatorname{SiLU}\bigl((1+\gamma)\odot u+\beta+\operatorname{skip}(x)\bigr).
$$

$\gamma$ y $\beta$ se difunden en el plano espacial. Las capas FiLM se inicializan en cero. Modulan encoder, medio, cuello, subida media y decoder. El bloque nativo y las cabezas finales operan sin FiLM.

### Atención cruzada en C03

Sea $B$ el cuello fino aplanado de $N\times162\times128$, y $R$ el tensor regional aplanado de $N\times221\times16$. La entrada de consultas es $B+P_q(\xi_{\rm fina})$, con posiciones reducidas mediante los mismos dos pools. Las claves reciben $R+P_k(\xi_{\rm nativa})$ y los valores reciben $R$. $P_q$ y $P_k$ son proyecciones lineales sin sesgo 2→128 y 2→16. Tras las proyecciones internas de MultiheadAttention, cada cabeza tiene dimensión 32:

$$
D_i=\operatorname{softmax}_{\rm claves}\!\left(\frac{Q_iK_i^\top}{\sqrt{32}}\right)V_i,\qquad
B'=\operatorname{LayerNorm}\!\left(B+W_O\operatorname{concat}_{i=1}^{4} D_i+b_O\right).
$$

Cada mapa de atención es $N\times162\times221$ por cabeza. $B'$ se reorganiza como $N\times128\times18\times9$. Esta variante desactiva FiLM.

### Cabezas y rama lineal

Sobre el decoder de 32 canales, cada cabeza aplica un RegionalBlock 32→32 sin FiLM seguido de Conv 1×1 32→2, inicializada en cero. La primera devuelve RH/T y la segunda U/V. Ambas se supervisan con la misma pérdida multicanal. No hay activación final ni clipping interno en el forward.

La rama lineal suma $L_{p,v}=\sum_{\ell=-2}^{0}\theta_{\ell,p,v}\,I(a_\ell)_{p,v}+\iota_v$ a la salida de las cabezas. $a_\ell$ es el lag de anomalía estandarizada. Sus coeficientes entrenables empiezan en cero salvo el lag central, inicializado con $\sigma_{X,v}/\sigma_{r,v}$ en cada celda. El intercepto comienza en $-\mu_{r,v}/\sigma_{r,v}$. Con las cabezas inicializadas en cero, estos valores dan el baseline de anomalía interpolada al reconstruir. La predicción física usada por M03 es $\mu^Y_{h}+\hat z\,\sigma_r+\mu_r$, con $(\mu_r,\sigma_r)$ ajustadas sobre $Y-\mu^Y_{h}$.

## 4. Z06

Z06 ajusta una regresión local multisalida en cada celda WRF, solo con las **123 horas oficiales de train de 00 UTC**. Para cada celda se concatenan los cuatro valores RH/T/U/V de cada uno de los cuatro vértices GFS, en orden $(0,0),(0,1),(1,0),(1,1)$ en el arreglo nativo, y las cuatro variables bilineales interpoladas. El tensor de diseño es $123\times70\times35\times20$.

Para una celda, con $X\in\mathbb R^{123\times20}$, $Y\in\mathbb R^{123\times4}$ y $X_c=X-\bar X$:

$$
W=(X_c^\top X_c+I_{20})^{-1}X_c^\top(Y-\bar Y),\qquad
Z06(x)=(x-\bar X)W+\bar Y.
$$

El intercepto queda sin penalizar. Se resuelve en float64 y la predicción se convierte a float32 antes de insertarla en la mezcla. El bundle guarda medias de entrada $70\times35\times1\times20$, medias de salida $70\times35\times1\times4$ y coeficientes $70\times35\times20\times4$, todos float64. En toda la grilla hay 196.000 pendientes y 9.800 términos de intercepto en coordenadas centradas. Las 49.000 medias de entrada son estadísticas. [corners, fit_local_ridge y predict_local_ridge](../experiments/phase08b_session12.py) · [fit_z06](../experiments/phase08c_production.py)

## 5. Arquitectura de entrenamiento

El entrenamiento procesa datos oficiales, estima auxiliares y ajusta **miembros independientes**. La mezcla B y el reemplazo Z06 se aplican después. El runner de reconstrucción usa las políticas ya seleccionadas y conserva los schedulers nominales al guardar la época definitiva.

Sea $e=\hat z-z$, $m$ la máscara de supervisión y $r_v$ el denominador fijo por canal de la [métrica](DATA_CONTRACT.md#23-métrica-oficial-y-formato). Las redes neuronales de SK02 usan MSE normalizada con $\operatorname{mean}_m(e^2)$, salvo W02, que usa $\operatorname{mean}(((\hat Y-Y)/r_v)^2)$ sobre U/V. C02 y C03 usan **L01**, implementada como media de **RMSE por canal** con error físico escalado por $r_v$, pesos temporales unitarios, supervisión D0 y horizonte central único:

$$
L_{01}=\frac{1}{|\{v:n_v>0\}|}
  \sum_{v:n_v>0}\sqrt{\frac{\sum_{t,p}m_{tpv}(e_{tpv}\sigma_{r,v}/r_v)^2}{n_v}+10^{-8}},
  \qquad n_v=\sum_{t,p}m_{tpv}.
$$

| Familia | Ajuste | AdamW y scheduler | Épocas definitivas |
|---|---|---|---|
| E04, calibrated, dilated, U-Net | Semilla 0, batch 32, D0, MSE del residual normalizado | LR máximo 0.002, weight decay 0.0001, OneCycleLR de 25 épocas nominales | E04 16, calibrated 16, dilated 16, U-Net 17 |
| W01 y W02 | Semilla 0, batch 32, D0. Pérdidas independientes descritas arriba | LR máximo 0.002, weight decay 0.0001, OneCycleLR de 25 épocas nominales | 17 y 17 |
| C02 y C03 | Semilla 0, batch 16, D0, L01, clipping de norma de gradiente a 1, sin EMA | LR máximo 0.002, weight decay 0.01, OneCycleLR nominal de 30 épocas, pct_start=0.15 | C02 29, C03 26. Medianas de [30,29,25] y [28,25,26] |
| Ridge EOF64, Kernel half15 y Z06 | Ajustes cerrados y estadísticas descritos arriba | Regularización dual por fila 0.1 y 0.01 para EOF y Kernel; Ridge local 1 para Z06 | Sin epochs |

**Flujo de reconstrucción.** Verificar hashes y rango temporal del dataset → ajustar las cuatro CNN base y el bundle estadístico → ajustar W01 y W02 → reconstruir SK02 y estimar su bundle half15 → ajustar C02 y C03 desde cero con las épocas fijas → estimar Z06 → predecir test, mezclar y exportar → escribir validation.json y manifest.sha256. Cada miembro se ajusta con train oficial. El entrenamiento desde cero del pipeline completo sigue pendiente de una verificación integral. [Guía de ejecución](GUIA_EJECUCION_M03.md) · [Runner de reconstrucción](../experiments/phase08c_m03_reproduction.py)

[Configuración CNN y estadísticos](../experiments/configs/phase08b_production.json) · [Especialistas y pesos UTC](../experiments/configs/phase08b_production_v2.json) · [train_epochs](../src/hackathonpucp/starter_eval.py) · [objective y ajuste W01/W02](../experiments/phase08b_refit.py) · [fit_predict RAL](../experiments/phase08b_session13.py)

## 6. Arquitectura de inferencia

1. Verificar SHA-256 de los cuatro insumos, el manifiesto de 32 entradas de 08C y los bundles transitivos SK02. Cargar checkpoints en modo evaluación y conservar sus estadísticas.
2. Predecir los miembros SK02 sobre las 792 horas GFS. Las CNN base usan batch 128, W01/W02 batch 32, y las salidas tienen $792\times70\times35\times4$ o dos canales para especialistas. Ridge EOF y Kernel reconstruyen sus pesos duales a partir de las características GFS. SK02 acumula por régimen UTC y exporta su CSV de control por separado. Para M03 se conserva su tensor float64 **anterior al clipping y al redondeo**.
3. C02/C03 agregan las dos últimas filas GFS de train al contexto, construyen lags sobre la cronología combinada y seleccionan las 264 horas oficiales de test. Usan batch 16. La reconstrucción de cada miembro es $264\times70\times35\times4$ y conserva hora y orientación oficiales.
4. Evaluar Z06 en las filas de 00 UTC con el bundle de coeficientes. Aplicar la mezcla B, sustituir esos campos, limitar RH y escribir según los IDs de la plantilla. Confirmar shape, finitud, columnas, orden y SHA-256.
5. Pastoreo Andino consume el mismo replay y muestra T en °C y rapidez $\sqrt{U^2+V^2}$ con hora de Lima. El CSV conserva las unidades del contrato.

La verificación en CPU produjo **646.800 filas** con SHA-256 **646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd**. El manifiesto de producción tiene SHA-256 **47cebf25e2f52949cb36024bd05cc4b29c532269c441e2cac3bf80dcd518d711**. [Replay, blend e infer](../experiments/phase08c_production.py) · [Exportación](../experiments/phase08b_production.py) · [Producto](../app/pastoreo_andino.py)

## 7. Costos de producción y perfiles

| Miembro o etapa | Tiempo CPU registrado | Alcance del reloj |
|---|---:|---|
| E04 | 1.215,42 s | training_seconds, más 9,08 s de preprocesamiento registrado aparte |
| calibrated | 1.121,49 s | training_seconds, más 12,32 s de preprocesamiento registrado aparte |
| dilated | 815,33 s | seconds del bundle |
| U-Net | 901,78 s | seconds del bundle |
| W01 | 1.186,29 s | seconds del bundle |
| W02 | 45.970,59 s | seconds del bundle |
| Estadísticos SK02 | 12,44 s | Preparación de statistics.npz |
| Kernel half15 | 6,09 s | fit_seconds del informe SK02 |
| C02 | 3.839,58 s | seconds de reajuste en el bundle; 3.469.752 bytes en model.pt, model_config.json y processing.npz |
| C03 | 4.646,76 s | seconds de reajuste en el bundle; 3.576.260 bytes en esos tres archivos |
| Z06 | 0,35 s | seconds del ajuste y recarga del bundle |
| Replay M03 | 65,62 s | Corrida CPU local de las 264 horas, con verificación, predicción y CSV |
| Replay M02 | 64,22 s | Mismo flujo de validación local |

Los relojes de ajuste corresponden a corridas archivadas de los componentes. La estimación histórica de **16,6 h CPU** orienta el reajuste completo, que aún requiere verificación de punta a punta. El runner de producción usa cuatro hilos intraop y uno interop en el replay CPU. El reloj de replay cubre el lote completo, por lo que no mide la latencia de una consulta individual ni incluye una fuente GFS externa. [Replay acreditado](DELIVERY.md#evidencia-técnica)

## 8. Mapa reproducible de fuentes y bundles

| Componente | Fuente de implementación | Configuración y carpeta privada bajo .local-runs/ |
|---|---|---|
| E04 y calibrated | Net del [starter](../train/starter_notebook.ipynb), [starter_eval.network/load_bundle](../src/hackathonpucp/starter_eval.py) | [phase08b_production.json](../experiments/configs/phase08b_production.json), phase08/full/{E04,calibrated}/ |
| Dilated y U-Net | [DilatedResidual y UNetDecoder](../src/hackathonpucp/neural_models.py) | Misma config base, phase08b-production/bundles/{dilated,unet}/ |
| W01 y W02 | [phase08b_refit.fit_predict](../experiments/phase08b_refit.py), [predict_wind](../experiments/phase08b_production_v2.py) | [phase08b_production_v2.json](../experiments/configs/phase08b_production_v2.json), phase08b-production-v2/bundles/{W01,W02}/ |
| Ridge EOF y Kernel half15 | [phase08b](../experiments/phase08b.py), [phase08b_production](../experiments/phase08b_production.py), [phase08b_sk02](../experiments/phase08b_sk02.py) | Config base y V2, phase08b-production/bundles/statistical/ y phase08b-production-sk02/sk02.npz |
| C02 y C03 | [RALNet](../src/hackathonpucp/ral.py), [RegionalBlock](../src/hackathonpucp/rfpl.py), [RegionalTask y load_bundle](../experiments/phase08c.py) | [phase08c.json](../experiments/configs/phase08c.json), phase08c-production/{C02,C03}/ |
| Z06 | [fit_z06](../experiments/phase08c_production.py), [Ridge local](../experiments/phase08b_session12.py) | Política de producción, phase08c-production/Z06.npz y Z06.json |
| Ensemble B | [phase08c_production.replay/blend](../experiments/phase08c_production.py) | [production.json](../experiments/configs/production.json), phase08c-production/manifest.sha256 |

Los bundles neuronales SK02 separan config.json, processing.npz y weights.pt. Los RAL separan model_config.json, processing.npz y model.pt. Las estadísticas y referencias de inferencia se obtienen de esos paquetes más los archivos oficiales requeridos. [Rutas de aprovisionamiento](product/MODEL_INTEGRATION.md)

## 9. Límites científicos y operacionales

- Los objetivos corresponden a WRF en la grilla oficial. El Skill competitivo mide aproximación a esa referencia. Validar por separado exactitud frente a observaciones, extremos e idoneidad para decisiones sensibles.
- Las climatologías, los escalados, la grilla y el régimen de 00 UTC corresponden a la procedencia de los datos oficiales. El uso con Open-Meteo queda condicionado al cotejo de rejilla, niveles, unidades, ciclo, hora válida, continuidad, distribución y aplicabilidad de Z06. [Contrato meteorológico del producto](product/WEATHER_CONTRACT.md)
- La huella exacta se acreditó en CPU local. La portabilidad entre dispositivos y la reconstrucción integral desde cero siguen pendientes. Las referencias y los derivados permanecen sujetos a autorización de redistribución. [Ficha del modelo](MODEL_CARD.md) · [Estado de entrega](DELIVERY.md)
