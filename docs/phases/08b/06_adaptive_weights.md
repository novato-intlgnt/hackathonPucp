# Fase 08B ? Sexta sesión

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

[Pesos y contrastes por régimen](../../../.local-runs/phase08b-s3/session6-regimes.json)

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

F1 usó 86,688 filas de ajuste, 63.0 s y 1.07 GiB de pico del proceso. [JSON](../../../.local-runs/phase08b-s3/session6-boost-F1.json)
F2 usó 145,920 filas de ajuste, 82.4 s y 1.13 GiB de pico del proceso. [JSON](../../../.local-runs/phase08b-s3/session6-boost-F2.json)
F3 usó 214,944 filas de ajuste, 48.7 s y 1.06 GiB de pico del proceso. [JSON](../../../.local-runs/phase08b-s3/session6-boost-F3.json)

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

[Ablaciones topográficas](../../../.local-runs/phase08b-s3/session6-terrain.json)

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

La cola original de U-Net F3 se interrumpió tras diez épocas del reajuste, sin checkpoint. La recuperación rehace únicamente el reajuste con la selección interna de 16 épocas. La configuración y trazas originales y de recuperación se conservan por separado. [Selección](../../../.local-runs/phase08b-s3/F3/unet/selection.json) · [Recuperación](../../../.local-runs/phase08b-s3/F3/unet/session6-refit-recovery/config.json)

### Siguiente submission y líneas abiertas

D03 encabeza la media descriptiva de candidatos fijos, con +0.002228 sobre B. El IC95 % de F3 cruza marginalmente cero en D01–D03. La mezcla variable con W01/W02 mejora B +0.004799 en F2 y +0.005053 en F3 con IC95 % positivos. La magnitud queda por debajo de +0.015. B sigue como el primer CSV preparado, seguido de C, con E16 como respaldo. Conservar D03 y la mezcla U/V ampliada para confirmación con semillas adicionales antes de congelar otro candidato.

La validación de instalación y el piloto usan un destino local aislado. El entorno base carece de LightGBM y CatBoost. No se encontró rueda de CatBoost para CPython 3.15. [LightGBM](https://pypi.org/project/lightgbm/4.7.0/) · [SciPy](https://pypi.org/project/scipy/) · [CatBoost](https://pypi.org/project/catboost/)

El piloto de relieve mide correcciones estadísticas de W01. La especialización RH/T queda sujeta al presupuesto.

[Comparación](../../../.local-runs/phase08b-s3/session5-comparable.json) · [Climatología](../../../.local-runs/phase08b-s3/session6-interim.json) · [Evaluador](../../../experiments/phase08b_session5.py) · [Pilotos](../../../experiments/phase08b_session6.py)

## Producción de submissions de sexta sesión

El equipo tokenPanik comunicó Skill público **0.47272**, puesto **58**, y un incremento de **+0.01499** desde el 0.45773 informado para E16. El resultado nuevo corresponde al equipo. La atribución a un candidato queda pendiente del nombre del archivo, ID de envío y SHA-256.

### Evidencia histórica

| Candidato comparable | Skill F1 | Skill F2 | Skill F3 | ΔSkill sobre B F1 / F2 / F3 |
| --- | ---: | ---: | ---: | --- |
| B | 0.530765 | 0.430883 | 0.471527 | — |
| B-variable-UV8 | — | 0.435682 | 0.476580 | — / +0.004799 / +0.005053 |
| B-variable-UV8-UTC | — | 0.436154 | 0.477264 | — / +0.005271 / +0.005737 |
| D03 | 0.532452 | 0.433733 | 0.473675 | +0.001687 / +0.002850 / +0.002148 |

F2 transfiere pesos de F1 y F3 transfiere pesos de F1/F2. Los tres cortes son de desarrollo reutilizado. Los resultados miden los reajustes exteriores, previos a clipping. El test de los candidatos definitivos carece de etiquetas disponibles. [Comparación](../../../.local-runs/phase08b-s3/session5-comparable.json) · [Bandas UTC](../../../.local-runs/phase08b-s3/session6-regimes.json)

### Política congelada

- UV8 ajusta en las horas oficiales de F1–F3 con el mismo peso por fold y el MSE de B como normalizador por variable. La penalización hacia B es 0.10. RH/T usa seis miembros y U/V añade W01/W02. Los archivos guardan los coeficientes completos.
- UTC conserva las bandas 00–05, 06–11, 12–17 y 18–23 UTC. Usa penalización 0.50 hacia UV8 y requiere 24 instantes y 10.000 pares instante-celda por grupo en cada fold de ajuste. UV8 es el fallback. Los cuatro grupos cumplieron el mínimo.
- D03 preserva RH/T de B y combina U/V al 50 % de B, 25 % de W01 y 25 % de W02.
- W01 y W02 usan la mediana de 22, 17 y 14 épocas seleccionadas internamente en desarrollo. Mantienen el horizonte OneCycle de 25 épocas, lote 32, AdamW, semilla 0, ventana starter, DEM y objetivo evaluado. Se usa train oficial completo para los checkpoints definitivos. Junio final queda fuera del ajuste de mezclas y la selección de épocas. W01 minimiza MSE de residuos normalizados. W02 minimiza MSE de U/V en unidades físicas escalado por los denominadores de referencia. Se reprodujo exactamente la pérdida de su primera época exterior en F3 con semilla 0 (0.5251579360271893). [Cotejo](../../../.local-runs/phase08b-production-v2/W02-loss-parity-F3.jsonl)
- El B definitivo reutiliza E04/calibrado/dilatada/U-Net en épocas 16/16/16/17 con la política histórica. Las épocas de los reajustes F1, F2 y F3 fueron 18/18/19/19, 19/18/19/19 y 16/16/16/16. La producción histórica baraja los índices en sitio con NumPy global; el reajuste exterior aplica permutaciones independientes con Generator. También cambia la longitud del prefijo y con ello la cantidad de pasos de OneCycle. Ridge y Kernel conservan rango/alphas y usan estadísticas de train completo. Estas diferencias limitan la extrapolación de los resultados comparables a los bundles definitivos.

[Pesos y configuración](../../../experiments/configs/phase08b_production_v2.json) · [Notebook](../../../train/kaggle_submission_phase08b_v2.ipynb)

### Reglas y cuota

Las bases v1.3 exigen datos oficiales para ajuste e inferencia y coincidencia exacta del nombre del equipo. Los insumos locales coinciden con los SHA-256 de A01. El PDF oficial del reto documenta diez envíos diarios y dos selecciones finales. El registro inicial indicaba cinco. El límite activo y el saldo del equipo requieren acceso autenticado a Kaggle. La consulta pública de Rules no permitió verificarlos. Los derivados y CSV se mantienen locales. [Bases locales](../../../.local-runs/phase08/official/Bases_Hackathon_IA_PUCP_2026.pdf) · [Cotejo anterior](../08_final_evaluation.md#reglas-y-procedencia) · [Kaggle Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules)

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

[Diagnósticos y hashes de semillas](../../../.local-runs/phase08b-production-v2/stability-F3-3seeds.json)

### Validación de producción

| Candidato | Evidencia de estabilidad F3 | SHA-256 del CSV |
| --- | --- | --- |
| B-variable-UV8 | confirmed_across_3_seeds_on_F3 | `8b723ae8769d49bde39909197b018dbf54c249cacc50e38321675117ccd245f4` |
| B-variable-UV8-UTC | confirmed_across_3_seeds_on_F3 | `96b36333494290ddcbd8574bade0a6d732360b79bbc056e07fa76f822810019c` |
| D03 | exploratory | `f836f73eca9ac96da14efb5773f5dbfe1f823e997054d73c097e145903129ad3` |

W01 y W02 registraron 1186.3 s y 45970.6 s de reloj de pared en CPU. El reloj de W02 incluye pausas largas del equipo y no mide tiempo activo de cómputo. Cada CSV cubre 646.800 IDs, 264 instantes y 2.450 celdas por instante. Se comprobó el orden de la plantilla, unicidad, finitud, RH dentro de 0–100, Kelvin, viento en m/s, orientación WRF y tres decimales. El notebook aislado regeneró los tres hashes. RH/T de D03 coincide a tres decimales con el B congelado. E16, B y C mantienen los hashes registrados. Se registraron pesos y perturbaciones por miembro. UV8 conserva prioridad por la transferencia histórica y por la política más simple que UTC. El cupo autenticado y la identidad del envío público siguen pendientes.

[Validación](../../../.local-runs/phase08b-production-v2/output/validation.json) · [Manifiesto](../../../.local-runs/phase08b-production-v2/output/manifest.sha256) · [Recarga independiente](../../../.local-runs/phase08b-production-v2/independent_verification.json) · [Pesos](../../../.local-runs/phase08b-production-v2/output/weights_and_config.json) · [W01](../../../.local-runs/phase08b-production-v2/bundles/W01) · [W02](../../../.local-runs/phase08b-production-v2/bundles/W02) · [UV8](../../../.local-runs/phase08b-production-v2/output/submission_phase08b_UV8.csv) · [UV8_UTC](../../../.local-runs/phase08b-production-v2/output/submission_phase08b_UV8_UTC.csv) · [D03](../../../.local-runs/phase08b-production-v2/output/submission_phase08b_D03.csv)

