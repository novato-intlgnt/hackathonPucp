# 08C · Consolidación de entrega

**Recomendación provisional para la selección manual: M03 (B), con M02 (C) como segundo envío si Kaggle confirma dos selecciones.** Las bases v1.3 archivadas y la convocatoria pública coinciden en el cierre del **8 de diciembre de 2026 a las 23:59, hora Lima**. El corte interno de 12 h de reserva empieza ese día a las 11:59. Esta sesión prioriza la admisibilidad y sustituye los planes de ampliar el sprint. [Convocatoria DSC PUCP](https://luma.com/rdg0awcq) · [Bases](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view)

## Ranking y cierre científico

| Ranking público del equipo | Candidato | Skill |
|---:|---|---:|
| 1 | M03 (B) | 0.49238 |
| 2 | M02 (C) | 0.49212 |
| 3 | M00 (A), SK02 + Z06 | 0.48539 |
| 4 | SK02 | 0.47994 |

Los scores provienen de evidencia archivada. La selección remota y la identidad de los archivos siguen pendientes. M03 conserva 0.443813 en F2, 0.491022 en F3 y 0.459092 agregado local. [Registro de envíos](../../../experiments/submissions.json) · [Producción M02 y M03](07_competitive_production.md#cierre-verificado-de-producción)

| Contraste frente a M03 | Δ Skill | Resultado |
|---|---:|---|
| MS2 | −0.000048 agregado | Sin ganancia |
| RAL 35 %, semilla 0 | +0.000696 agregado | Bajo el umbral |
| RAL 35 %, dos semillas | +0.000913 agregado | IC95 % de tres días [−0.000057, +0.001853] |
| RAL 50 %, dos semillas | +0.000880 agregado | Deterioro en F2 |
| H01 | −0.000110 en F3 | Sin señal favorable |
| EMA | −0.000261 en F2 | Sin señal favorable |
| L03 | −0.000494 agregado | Sin ganancia |
| REF01 reemplaza C03 | +0.000005 agregado | F2 −0.000652, F3 +0.001430, IC95 % [−0.000845, +0.000889] |

La media por semilla y la media agrupada por arquitectura son equivalentes con la misma composición. Aumentar RAL por encima de 50 % fue desfavorable en los contrastes realizados. H01, EMA y L03 carecen de señal para ampliar búsqueda. REF01 usa 4.552.116 parámetros frente a 643.776 de C03. La comparación individual gana +0.009029 en F3 y pierde −0.011559 en F2. Cambia simultáneamente arquitectura, lags, pérdida, política y regularización, por lo que queda abierta la contribución aislada de capacidad. La oposición F2/F3 limita la transferencia. El déficit de potencia U/V en escalas cortas no implica una reducción del RMSE al amplificarlas. El multiplicador retrospectivo de mínimo MSE está cerca de uno (U 0.914/1.003 y V 0.955/0.968 en F2/F3). Estos resultados corresponden a los contrastes medidos en periodos de desarrollo reutilizados. [Pareados, curvas y espectros](09_final_competitive_sprint.md)

Líneas cerradas para la competencia: H01, EMA de C03, L03, más pesos RAL, MS2 y promedios equivalentes, más semillas REF01, C03-MLP (solo consta una sonda), correcciones regionales V, más climatologías adaptativas, boosting, ConvLSTM, análogos, PySR, ampliación indiscriminada de parámetros y pérdidas dedicadas a elevar potencia. Conservar artefactos y negativos.

## Desplazamiento de U/V

Se reconstruyó la política M03 de desarrollo desde SK02, C02 y C03 archivados y se verificó la paridad de sus métricas. F2 y F3 aportaron 239 y 120 horas respectivamente. Cada comparación usa el interior común de 66 × 31 celdas. Se probaron 25 traslaciones enteras con componentes entre −2 y +2 celdas, sin interpolación ni borde circular. La máscara común comprobó datos finitos para todos los desplazamientos. Los signos positivos trasladan el campo hacia norte y este. El oracle minimiza el MSE vectorial por hora observando WRF y conserva Z06 intacto en M03 a 00 UTC. Se midió correlación cruzada centrada y se separaron diferencias de amplitud y desalineación de fase con coespectro en cuatro bandas radiales más la media espacial. La desalineación por banda incluye desfases heterogéneos. [Código](../../../experiments/phase08c_displacement.py) · [F2](../../../.local-runs/phase08c-final-displacement/F2.json) · [F3](../../../.local-runs/phase08c-final-displacement/F3.json)

| Modelo | F2 U/V base → oracle, m/s | F3 U/V base → oracle, m/s |
|---|---|---|
| M03 | 1.6109/1.6149 → 1.6099/1.6138 | 1.4140/1.4323 → 1.4068/1.4351 |
| SK02 | 1.6213/1.6275 → 1.6208/1.6257 | 1.4448/1.4519 → 1.4375/1.4534 |
| C02 | 1.7293/1.7149 → 1.7223/1.7151 | 1.5993/1.5672 → 1.5906/1.5717 |
| C03 | 1.7463/1.6918 → 1.7385/1.6922 | 1.5588/1.5526 → 1.5543/1.5514 |

M03 conservó desplazamiento cero en 230/239 y 115/120 horas. En F3 su coespectro normalizado en la banda más corta fue 0.681/0.649 para U/V. El término de desalineación superó al de amplitud en esa banda. La regla ajustada con F2, usando cuatro sectores del viento GFS medio y calma por debajo de 0.5 m/s, eligió cero en los cinco grupos para los cuatro modelos. Su aplicación cronológica a F3 devolvió el control sin cambio. El oracle muestra margen retrospectivo pequeño para traslaciones rígidas de dominio completo. Se archiva warping para el reto. Quedan abiertas deformaciones locales y otras explicaciones. Junio final y test quedaron fuera del diagnóstico.

## Último contraste y costos

Para aislar capacidad en una revisión posterior, elegir RAL-C03 ancho 64 (2.363.392 parámetros frente a 643.776). Mantener atención global, fusión geográfica, cabezas, residual local, T00, L01, semilla 0 y particiones de C03. Usar el mismo presupuesto de selección y política exterior. Medir si reduce error por banda y mejora coespectro sin degradar viento intenso. F3 decide si se abre F2 según la puerta existente. REF01 ya aporta un contraste de receta de capacidad alta. U-Net multiescala y especialización RH/T–U/V quedarían como ablaciones posteriores. Esta corrida aislada sigue pendiente. [Arquitecturas y costos](09_final_competitive_sprint.md#arquitectura)

No se abrió otro entrenamiento. WT01 queda como hipótesis posterior con WT00 como control de arquitectura y un único cambio de entrada. La sonda debería verificar alturas relativas en m, derivadas a lo largo y a través del flujo en m/m con U este y V norte, relieve aguas arriba en la dirección opuesta al vector, soporte de DEM y calma explícitos. Una sustitución vectorial preservaría RH/T y evaluaría RMSE U/V, rapidez, dirección, P90, celdas difíciles, coespectro y complementariedad. El multihorizonte aislado queda reservado a un contraste independiente con C03, objetivos vecinos enmascarados dentro del prefijo y salida central en inferencia. Para cualquiera de las líneas se requiere evidencia independiente, presupuesto GPU medido y tiempo de producir y verificar el resultado. Puerta fija: cribado F3, confirmación F2, Δ agregado ≥ +0.002, ganancia en ambos folds e IC95 % inferior positivo con bloques temporales pareados de 3 días. [Protocolo](../../VALIDATION.md)

El diagnóstico completó F2 y F3 en 15.83 s acumulados. REF01 archivado costó 42.30 min en F2 y 61.25 min en F3 en T4, con picos de 927/932 MB asignados. C03/C02 de producción costaron 4.646,76/3.839,58 s en CPU. La reproducción completa de M03 se estima en 16,6 h a partir de costos CPU medidos por componente. El runner de reconstrucción usa CPU y una verificación en GPU requeriría adaptar las etapas que fijan dispositivo y comparar numéricamente contra el CSV. El ensayo desde cero se canceló por indicación del equipo. [Costos y paridad REF01](09_final_competitive_sprint.md)

## Admisibilidad y checklist

- [x] Plazo cotejado con bases v1.3 archivadas (SHA-256 d3f0dcd21e7815ff7fdb47a1cc59f98c0457ecbd6dd962e80e0f22de6a68886b) y convocatoria DSC PUCP. Bases remotas y avisos del grupo oficial requieren acceso del equipo.
- [ ] Kaggle autenticado: cotejar Rules/Data/Evaluation, versión de NPZ, cupo vigente (guía 10 diarios frente a 5 en el contrato histórico), dos selecciones de la guía, nombre registrado del equipo, ID, hash remoto y selección manual M03/M02. La aceptación de un CSV acredita solo el envío.
- [ ] Confirmar URL pública. El remoto origin devolvió 404 en el conector GitHub. El árbol de entrega contiene cambios locales sin publicar.
- [x] Preservar CSV, policy, manifiesto SHA-256, bundles, configuraciones, resultados y [notebook de exportación desde bundles](../../../train/kaggle_submission_phase08c.ipynb). Reconstrucción local desde pesos congelados acreditada con SHA-256 646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd.
- [ ] Ejecutar [notebook oficial de entrenamiento M03](../../../train/submission_notebook.ipynb) de principio a fin desde NPZ oficiales en un entorno limpio compatible, guardar salidas y reportar diferencias de dispositivo. El notebook histórico E16 quedó archivado aparte. La portabilidad Kaggle/Colab sigue pendiente.
- [ ] Autorizar y verificar acceso a pesos y auxiliares (normalización, climatologías, referencias kernel, residuos y coeficientes). Las bases piden pesos públicos. El alcance de redistribución para derivados sigue sin aclarar. Los NPZ oficiales, CSV y artefactos locales siguen excluidos.
- [ ] Producto admisible con datos actuales. [Pastoreo Andino](../../../app/pastoreo_andino.py) recarga M03 para replay privado con mapa de T y rapidez, caché y hora Lima. Su usuario objetivo son pastores de la Cordillera Blanca que comparan horario y exposición entre rutas conocidas. Falta validar GFS operativo antes de activar el producto y verificarlo de punta a punta.
- [ ] Completar integrantes, enlaces y revisión de [reporte del producto](../../../REPORTE_PRODUCTO.md). Sin evidencia de URL de un video publicado de hasta 5 min ni de acceso o recepción del formulario final. El equipo debe confirmar ambos en el canal oficial.
- [ ] Revisión del equipo y registro de entrega final. Mantener los dos CSV locales congelados y usar los envíos existentes después del cotejo autenticado.

Open-Meteo es la fuente operativa indicada por las bases. El starter solicita RH/T a 2 m y viento a 10 m, convierte °C a K y dirección meteorológica a U/V y solicita una rejilla de puntos cada 0.25°. Open-Meteo documenta GFS Global de resolución mixta, ajuste por elevación y selección de celda por defecto. La rejilla solicitada no acredita la rejilla nativa devuelta. Falta emparejar muestras con el GFS oficial por nivel, coordenada, ejecución, horizonte y hora válida, revisar continuidades, unidades y distribución física y confirmar transferencia de Z06 a las 00 UTC. La consulta de muestra al endpoint no devolvió datos en esta sesión. [Contrato meteorológico](../../product/WEATHER_CONTRACT.md) · [Open-Meteo GFS](https://open-meteo.com/en/docs/gfs-api)


## Verificación local del producto

El replay final desde los bundles pasó los 32 hashes del manifiesto de producción y reprodujo el CSV de M03 en 68,38 s para 264 horas. Se verificaron la lectura de caché y el mapa de una segunda hora. Pasaron 24 pruebas unitarias y se actualizó el grafo. Entorno local: Python 3.15.2, NumPy 2.5.5, pandas 3.1.1, PyTorch 2.15.0 CPU, matplotlib 3.11.2, requests 2.34.2 y Jupyter 1.1.1 con ipykernel 7.4.0. [Evidencia privada](../../../.local-runs/pastoreo-andino-final-v2/replay-cache.json)

## Diagnósticos y plan de entrega

La verificación de esta sesión repitió el replay del producto en un directorio privado nuevo. Las 264 horas reprodujeron el SHA-256 congelado de M03 en 52.94 s. Una segunda consulta generó el mapa desde caché. Pasaron las 24 pruebas unitarias, la comprobación sintética de rapidez/dirección y el cotejo exacto contra los informes previos de desplazamiento. [Caché privada](../../../.local-runs/pastoreo-andino-strategic-check/replay-cache.json)

Reutilización de F2/F3 con las horas oficiales de tres en tres. La traslación rígida conserva exactamente los resultados archivados. Rapidez y dirección usan la grilla completa. El umbral P90 de rapidez WRF se calcula en cada prefijo (6.187/6.165 m/s). La dirección usa error angular absoluto con ambos vectores ≥0.5 m/s. Los soportes de dirección varían ligeramente por modelo y los conteos están en los informes.

| Candidato | RMSE rapidez F2/F3 (m/s) | MAE dirección F2/F3 (°) | RMSE U/V intenso F2 | RMSE U/V intenso F3 |
| --- | ---: | ---: | ---: | ---: |
| M03 | 1.585/1.469 | 31.01/26.88 | 3.303/3.085 | 2.871/2.080 |
| SK02 | 1.599/1.488 | 32.17/28.60 | 3.336/3.102 | 2.906/2.073 |
| C02 | 1.642/1.590 | 33.94/30.79 | 3.364/3.174 | 3.060/2.312 |
| C03 | 1.662/1.584 | 34.95/30.90 | 3.308/3.092 | 3.002/2.296 |

M03 tiene menor RMSE vectorial, RMSE de rapidez y MAE de dirección en ambos folds. SK02 conserva menor RMSE de V intenso en F3. La reducción de MSE vectorial atribuible al oracle rígido de M03 en el interior común es 0.13 % en F2 y 0.31 % en F3. Esta fracción está limitada a traslaciones enteras de dominio completo y al soporte evaluado. La exposición topográfica previa de 6/12 km falló frente a controles y placebo, y degradó U intenso. Falta localizar celdas difíciles para una evaluación específica de M03. Se registraron cinco [hipótesis independientes](../../research/HYPOTHESES.md#08c--hipótesis-independientes-para-después-de-la-entrega). [Viento F2](../../../.local-runs/phase08c-strategic-wind/F2.json) · [Viento F3](../../../.local-runs/phase08c-strategic-wind/F3.json) · [Topografía](04_operators_and_consolidation.md#rq-0104--exposición-direccional)

Las bases archivadas §5 y §7d exigen cuatro entregables y el mismo núcleo de Kaggle con GFS de Open-Meteo en el producto. Kaggle y calidad del producto cuentan en la preselección. Los porcentajes requieren la Guía del participante. La final evalúa pitch y producto en vivo. El propio equipo debe verificar la versión actual de la Guía, avisos oficiales y condiciones del formulario con acceso autenticado. [Bases](https://drive.google.com/file/d/1O0cks2-KBW8M9Hs8cqAbpCTM1IK7_u6H/view) · [Convocatoria oficial](https://luma.com/rdg0awcq)

Al corte de las 21:57 del 6 de diciembre quedaban unas 50 h hasta el cierre y 38 h antes de la reserva. El entorno tiene PyTorch CPU, unos 119.8 GiB libres y ninguna GPU confirmada para una nueva corrida. Se congela M03 y se reservan recursos para reproducibilidad y entrega. El plazo de 16.6 h para reproducir el ajuste es una estimación histórica de CPU. Cualquier relanzamiento de ese ensayo requiere decisión del equipo porque la reconstrucción desde cero fue detenida a su indicación.

1. **Antes del 7 dic, 12:00 Lima.** Cotejar en paralelo Guía, reglas, permisos de pesos y auxiliares, repo y selecciones Kaggle. Confirmar quién puede ejecutar el entrenamiento limpio con recursos compatibles y quién verifica hashes y CSV. Mantener los bundles y el exportador ya verificados como respaldo.
2. **Hasta el 8 dic, 11:59 Lima.** Emparejar GFS Open-Meteo con el contrato de coordenadas, niveles, hora válida, ciclo y continuidad del modelo. Con una puerta científica y de procedencia aprobada, conectar el bloque nuevo al mismo pipeline SK02+C02+C03+Z06 y verificar clipping, caché por identidad de insumo/modelo, errores de cobertura y mapa con hora Lima. El replay privado acredita identidad del núcleo. La admisibilidad del producto depende de probar el flujo con GFS actual. La decisión del usuario es comparar horarios y sectores conocidos por temperatura y viento de la grilla, con límites explícitos de resolución y representatividad.
3. **Reserva de 12 h.** Revisar instalación desde un entorno limpio, evidencia del notebook, pesos permitidos, reporte y video de hasta cinco minutos. Mostrar decisión, ruta GFS→M03→mapa y límites del producto. Comprobar cada URL y registrar la confirmación del formulario antes de las 23:59. La selección y el envío quedan a cargo del equipo.

La consolidación del repositorio y las verificaciones posteriores están en el [informe de entrega](../../DELIVERY.md).
