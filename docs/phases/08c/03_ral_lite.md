# 08C · RAL-Lite

**Línea complementaria abierta · Protocolo en revisión · EF01 y EF02 pendientes.**

Hipótesis central. Una representación meteorológica regional, una reconstrucción estadística explícita y un residual neuronal compacto pueden acercarse a la precisión de modelos de alta capacidad con menor costo medido. Objetivo inicial de 100.000–300.000 parámetros, ampliable si el contraste demuestra una ventaja de precisión y costo. REF01 queda como referencia causal de alta fidelidad y posible profesor. Su corrida completa puede avanzar en paralelo.

## Controles

| Control | Evidencia reutilizable |
| --- | --- |
| E04 peso 1 | Control eficiente de 143.956 parámetros. Reusar los reajustes semilla 0, épocas 19/16 en F2/F3 bajo OneCycle nominal de 25. [F2](../../../.local-runs/phase08b-s3/F2/E04/report.json) · [F3](../../../.local-runs/phase08b-s3/F3/E04/report.json) · [Reproducción histórica F1](../../../.local-runs/phase08b-s2-e04-historical/verification.json) |
| C03 corregido | C03-S, selección 1–30 y reajustes a 13/15. [Evidencia](02_reference_reproduction.md#selección-de-épocas) |
| Mejor ensemble 08B en desarrollo comparable | SK02 + Z06 en F2/F3. Incluir también UV8-UTC como respaldo competitivo con evaluación local. [Controles pareados](02_reference_reproduction.md#mezclas-con-08b) |
| REF01 | Añadir al disponer de predicciones exteriores, cobertura y bundle cotejados. La sonda CPU aporta solo evidencia de costo de entrenamiento. [REF01](02_reference_reproduction.md#ref01) |

Usar el pipeline y runner de 08C y las utilidades de contraste de 08B. Cotejar hashes, linaje del ajuste, fechas, orientación, cobertura, unidades y paridad de recarga antes de reutilizar predicciones o bundles. El archivo histórico F1 de época 25 acredita reproducción y tiene una política distinta del reajuste de control.

## Hipótesis y orden

| ID reservado | Hipótesis y contraste |
| --- | --- |
| 08C-RL-EF01 | E04 con lags UTC −24, −12, −5, −4, −3, −2, −1 y 0. Mantener baseline, arquitectura salvo ancho de entrada, política de huecos causal, pérdida y presupuesto de E04. Usar el brazo −2, −1, 0 con el mismo preprocesado si cambia el tratamiento de huecos. Medir cobertura por lag y controlar el cambio de parámetros de entrada. |
| 08C-RL-EF02 | Encoder regional en GFS 17×13. Interpolar características aprendidas a WRF por coordenadas y decodificar allí con una red fina y compacta que interactúe con el DEM oficial. Conservar la reconstrucción de E04. Parear ventana, pérdida y entrenamiento con EF01 para estimar el efecto del rediseño. |
| 08C-RL-EF03 | EF02 con operador lineal adaptable sobre anomalías GFS. Comparar con EF02 y con operador diagonal. Probar términos U←V y V←U, inicializados a cero. Evaluar su aporte en RMSE U/V y viento intenso. |
| 08C-RL-EF04 | Factorizar el operador de EF03 con rango seleccionado internamente. Medir si conserva la ganancia del operador completo y reduce costo real. |
| 08C-RL-EF05 | Repartir capacidad de forma asimétrica entre RH/T y U/V. Contrastar contra reparto simétrico con presupuesto comparable. |
| 08C-RL-EF06 | Destilar el mejor ensemble elegible de 08B en la misma red compacta que se entrena con etiquetas WRF. Comparar con esa red sin destilación. Añadir REF01 como posible profesor si su evidencia y linaje lo justifican. |

Para EF02, reconstruir con climatología WRF + anomalía GFS interpolada + residual neuronal. Para EF03/04, sustituir el término de anomalía por el operador inicializado para reproducirlo. El operador emite una sola contribución lineal y la red aprende el residual restante. Si se ensaya una corrección aditiva, calcularla como diferencia frente al operador fijo. Verificar paridad de la reconstrucción inicial. Mantener los diagnósticos meteorológicos en GFS siempre que su definición lo permita. En WRF se calculan las interacciones con relieve, por ejemplo la proyección del viento sobre la pendiente con unidades consistentes.

FiLM requiere una hipótesis de modulación regional útil, atención una de dependencia espacial que el encoder compacto no cubra y convoluciones separables una de reducción de latencia real. Cada variante requiere ablación pareada y perfil CPU. La regresión simbólica queda para cuando aparezcan relaciones estables y transferibles entre cortes.

## Validación y frontera de Pareto

- Empezar con EF01 y EF02 en F2/F3 tras la corrección documentada de C03 y la revisión del equipo. Congelar sus configuraciones antes del contraste exterior. Mantener D0, máscara y denominadores oficiales RH/T/U/V de 25.360 / 2.0652 / 2.6776 / 2.0876. Fijar selección cronológica interna, recalcular estadísticas en cada prefijo y reajustar desde cero sobre el prefijo exterior completo hasta la época elegida con el horizonte nominal preservado. Reservar holdout final y test.
- En EF06, generar predicciones del profesor por bloques cronológicos dentro del tramo de ajuste de cada etapa, con miembros, pesos, calibradores y estadísticas aprendidos en prefijos anteriores al bloque. Excluir de la pérdida de destilación los casos sin predicción causal. Congelar política y peso de destilación con validación interna. Regenerar supervisión dentro del prefijo completo para el reajuste. Auditar fechas, hashes y linaje de cada miembro. El fold exterior queda reservado para evaluación, incluidas sus etiquetas y predicciones archivadas.
- Registrar Skill oficial y RMSE físico RH/T/U/V por fold y diferenciales pareados con IC95 % por bloques de tres días UTC. Reportar RMSE vectorial y por componente en celdas de viento intenso con umbral p90 de rapidez WRF del prefijo, junto con el número de casos.
- Medir parámetros totales de inferencia y operaciones estimadas por hora (MAC y convención FLOP, incluyendo interpolación y posproceso o declarando su cobertura). Medir tiempo de selección y reajuste, RAM pico de entrenamiento e inferencia, bytes del bundle completo y latencia CPU de extremo a extremo. Usar mismo hardware, precisión, número de hilos, batch 1, calentamiento y repeticiones, con p50/p95 y horarios representativos. Incluir preprocesado y todos los miembros activos del ensemble. Informar por separado la primera carga y las diferencias de entorno durante entrenamiento. Medir la latencia aunque bajen los parámetros.
- Construir por fold la frontera maximizando Skill y minimizando latencia CPU. Usar RAM, bundle, operaciones y tiempo de entrenamiento como dimensiones adicionales de decisión. Marcar faltantes e incertidumbre y evitar clasificar como dominado un candidato con costos esenciales sin medir. Revisar viento intenso junto al Skill antes de avanzar. La evidencia inicial favorable requiere cobertura y recarga válidas, más una mejora pareada de Skill a costo similar o una reducción medible de costo con pérdida dentro de un margen fijado con el equipo antes de puntuar. Confirmar finalistas en F1 y con semillas adicionales antes de recomendar una arquitectura.

Registrar corridas favorables y negativas en [registry.csv](../../../experiments/registry.csv) con ID reservado, sufijo de fold, semilla y configuración, hashes, configuración y resultados privados. La apertura de la línea reserva los identificadores en esta matriz. La primera ejecución queda acotada a EF01/EF02 tras revisión. Cada hipótesis posterior se autoriza a partir del contraste que la precede.
