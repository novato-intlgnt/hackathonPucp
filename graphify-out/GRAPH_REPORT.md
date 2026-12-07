# Graph Report - hackathonPucp  (2026-12-07)

## Corpus Check
- 176 files · ~209,757 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: .ipynb 10, (none) 4, .bib 1)

## Summary
- 1425 nodes · 3454 edges · 95 communities (87 shown, 8 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 39 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `26e53577`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Estado operativo
- .fit
- phase07.py
- ejemplo_producto.py
- phase08b_neural.py
- Contexto científico y técnico
- 7. Pipeline de datos común
- Fase 04 — Reproducción del starter
- Registro de decisiones
- phase08b_session7.py
- phase08c_production.py
- Consolidación de entrega
- data_audit.py
- Ejecución A02
- Fase 05 — Aprendizaje residual físico-estadístico
- Sexta sesión
- 08C · Sesión 06 — Predictibilidad regional y selección eficiente
- Fase 06 — Optimización neuronal
- Reproducibilidad
- Guía de sesiones Codex
- DATA_CONTRACT.md
- data/README.md
- phase08c_session8.py
- hackathonpucp
- 11. Evaluación común y criterios de selección
- Hipótesis pendientes
- Fase 08 — Evaluación final
- 08C · Sesión 01 — RAL-Net
- Fase 08B — Optimización competitiva
- Tercera sesión — Reajuste cronológico, viento y ventanas causales
- starter_eval.py
- Octava sesión — Horizonte, especialización RH/T y anomalías GFS
- Novena sesión — Diagnóstico del potencial predictivo
- Octava sesión — Horizonte, especialización RH/T y anomalías GFS
- Fase 08B — Optimización competitiva
- Fase 06B — Extensión selectiva
- Segunda sesión
- Fase 08B — Optimización competitiva
- Sexta sesión
- Séptima sesión — Adaptación estacional
- Segunda sesión
- Fase 01 — Auditoría de datos
- Undécima sesión — Regímenes horarios, corrección selectiva y decisión estratégica
- Cuarta sesión — Confirmación vectorial y optimización competitiva
- Séptima sesión — Adaptación estacional
- Tercera sesión — Reajuste cronológico, viento y ventanas causales
- Producción de submissions de sexta sesión
- Cuarta sesión — Confirmación vectorial y optimización competitiva
- numpy
- 08B · Sesión 12 — U-Net regional FiLM y aprendizaje lineal por píxel
- Quinta sesión — Selección competitiva y ensembles
- Preguntas de investigación
- Producción privada de B y C
- phase08b_session11.py
- phase08.py
- phase08b_session5.py
- Décima sesión — Predictibilidad del error común y aprendizaje espacial multiescala
- Quinta sesión — Selección competitiva y ensembles
- Fase 09 — Producto (aplazado)
- Auditoría experimental y reconstrucción del problema
- Instrucciones permanentes - Hackathon IA PUCP 2026
- 6. Línea de acción P0: auditoría, EDA y data cleaning
- Fase 04B — Submission de referencia S00
- Validación y diseño experimental
- torch
- 08C · Sesión 07 — Producción competitiva
- 08B · Sesión 13 — Capacidad completa y atención cruzada
- docs/DECISIONS.md
- 04_RESEARCH_QUESTIONS.md
- 08C · Sesión 02 — Selección y referencia causal
- 08C · Sesión 04 — Operadores meteorológicos y consolidación competitiva
- 08C · Sesión 05 — RAL-Lite y reconstrucción meteorológica regional-local
- phase05_report.py
- Revisión crítica de literatura
- product/STATUS.md
- phase08b_refit.py
- ral.py
- phase08b_production.py
- json
- 07_symbolic_support.md
- 08C · Sprint competitivo final
- argparse
- pipeline.py
- 08C · Sesión 08 — Consolidación pública y optimización predictiva de bajo costo
- phase06.py
- research/README.md
- 00_repository_audit.md
- phase08b_session12.py
- Cuellos de botella y potencial predictivo
- NeuralChecks
- Pastoreo Andino · tokenPanik
- finish
- GEO_DATA_CONTRACT.md

## God Nodes (most connected - your core abstractions)
1. `Registro de decisiones` - 62 edges
2. `read()` - 22 edges
3. `transfer()` - 21 edges
4. `run()` - 20 edges
5. `fit_predict()` - 19 edges
6. `train()` - 19 edges
7. `run()` - 19 edges
8. `main()` - 18 edges
9. `main()` - 18 edges
10. `features()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Qué se predice` --references--> `metrics()`  [INFERRED]
  docs/research/strategic_review/01_EXPERIMENTAL_AUDIT.md → src/hackathonpucp/pipeline.py
- `Interfaz común` --references--> `fold_masks()`  [INFERRED]
  docs/phases/03_data_pipeline.md → src/hackathonpucp/pipeline.py
- `Inventario P00` --references--> `make_windows()`  [INFERRED]
  docs/product/ARCHITECTURE.md → app/gfs_forecast.py
- `Auditoría` --references--> `Samples`  [INFERRED]
  docs/phases/08c/01_architecture_redesign.md → src/hackathonpucp/pipeline.py
- `Dependencias locales y ruta física` --references--> `load_bundle()`  [EXTRACTED]
  docs/product/MODEL_INTEGRATION.md → experiments/phase08c.py

## Import Cycles
- None detected.

## Communities (95 total, 8 thin omitted)

### Community 0 - "Estado operativo"
Cohesion: 0.12
Nodes (17): Cuarta sesión de 08B, Décima sesión de 08B, Estado operativo, Fase activa 08C, Handoff, Línea competitiva 08B, Novena sesión de 08B, Octava sesión de 08B (+9 more)

### Community 1 - ".fit"
Cohesion: 0.13
Nodes (9): Interfaz común, interpolate(), baseline_fields(), fold_masks(), Scaling, FoldTests, grid_fixture(), MetricsTests (+1 more)

### Community 2 - "phase07.py"
Cohesion: 0.14
Nodes (19): analyze(), bootstrap(), wind(), analyze(), mix_weight(), vapour(), bins_mean(), detection() (+11 more)

### Community 4 - "ejemplo_producto.py"
Cohesion: 0.13
Nodes (13): a_hora_lima(), alerta_heladas(), guardar_mapa(), _interpolar_a_wrf(), main(), predecir(), _suavizar(), _fetch_chunk() (+5 more)

### Community 5 - "phase08b_neural.py"
Cohesion: 0.16
Nodes (19): eof(), features(), global_fields(), main(), predict(), train(), compose(), GlobalCNN (+11 more)

### Community 6 - "Contexto científico y técnico"
Cohesion: 0.12
Nodes (16): 10. Línea C — Soporte neurosimbólico (no troncal, opcional), 12. Repositorio y organización sugerida, 1. Reto y objetivo, 3. Entregables y alcance actual, 4.1. Cinco observaciones, NO cambios obligatorios, 4. Estado inicial: starter y hallazgos a verificar, 5. Arquitectura y estrategia de experimentación, 8. Línea A — Aprendizaje neuronal (troncal) (+8 more)

### Community 7 - "7. Pipeline de datos común"
Cohesion: 0.13
Nodes (15): 2.1. Geografía y orientación, 2.2. Tiempo, 2.3. Métrica oficial y formato, 2.4. Propiedades verificadas en la copia local, 2. Especificación del reto según fuentes documentales, 7.1. Alineamiento geoespacial, 7.2. Ventanas temporales, 7.3. Características físicas/topográficas (+7 more)

### Community 8 - "Fase 04 — Reproducción del starter"
Cohesion: 0.17
Nodes (12): Ablaciones exploratorias con QUICK, Control de 25 épocas, Cotejo para 04B, Criterio de aceptación, Dependencias, Ejecución y controles, Fase 04 — Reproducción del starter, Guías (+4 more)

### Community 9 - "Registro de decisiones"
Cohesion: 0.03
Nodes (62): D010 — Cortes temporales de desarrollo y holdout, D011 — Cierre técnico de fase 01 e inicio de fase 02, D012 — Datos intactos y alternativas reproducibles, D013 — Aprobación descriptiva de A02 e inicio de fase 03, D014 — Aprobación técnica de A03 e inicio de fase 04, D015 — Aprobación de fase 04 y política de épocas de S00, D016 — Apertura de fase 05, D017 — Revisión de E04 (+54 more)

### Community 10 - "phase08b_session7.py"
Cohesion: 0.12
Nodes (29): a02_baseline(), main(), main(), slow_component(), run(), causal_baseline(), causal_pilot(), causal_training() (+21 more)

### Community 11 - "phase08c_production.py"
Cohesion: 0.06
Nodes (45): plot(), run(), Dependencias locales y ruta física, Integración M02/M03, export_csv(), hashes(), check_weights(), freeze() (+37 more)

### Community 12 - "Consolidación de entrega"
Cohesion: 0.40
Nodes (5): Checklist, Consolidación de entrega, Evidencia técnica, Inventario y limpieza, Respaldo y trazabilidad

### Community 13 - "data_audit.py"
Cohesion: 0.17
Nodes (12): audit(), axis_quality(), channels(), inventory(), main(), numeric(), parse_stamp(), repeated_frames() (+4 more)

### Community 14 - "Ejecución A02"
Cohesion: 0.25
Nodes (8): Aceptación y traspaso, Cobertura y contexto temporal, Cotejo para la aprobación técnica, Decisiones de limpieza para revisión, Distribuciones, meteorología y residuos, Duplicación WRF, Ejecución A02, Reproducción y artefactos

### Community 15 - "Fase 05 — Aprendizaje residual físico-estadístico"
Cohesion: 0.15
Nodes (13): Ablación topográfica E07, Comparación completa E00 común frente a E04, Criterio de aceptación, Criterios de decisión, Dependencias, Diagnóstico de los residuos de referencia, Fase 05 — Aprendizaje residual físico-estadístico, Guías (+5 more)

### Community 16 - "Sexta sesión"
Cohesion: 0.12
Nodes (16): Ablación topográfica sobre W01, Climatología adaptativa, Comparación exterior contra B, Confirmación acotada en F3, Costos y procedencia, Evidencia histórica, Fase 08B ? Sexta sesión, Pesos por régimen (+8 more)

### Community 17 - "08C · Sesión 06 — Predictibilidad regional y selección eficiente"
Cohesion: 0.18
Nodes (11): 08C · Sesión 06 — Predictibilidad regional y selección eficiente, Costo de omitir una red, Costo residente, Descomposición fina, Eliminación individual y sustitución por canal, Producción SK02 + Z06, Promedio de semillas, RAL-Lite (+3 more)

### Community 18 - "Fase 06 — Optimización neuronal"
Cohesion: 0.18
Nodes (11): Aprobación técnica, Fase 06 — Optimización neuronal, Presupuesto completo, Protocolo, QUICK F1, semilla 0, Reproducción, Resultados, Selección para revisión (+3 more)

### Community 19 - "Reproducibilidad"
Cohesion: 0.40
Nodes (5): Entrenamiento, Inferencia y producto, Instalar, Preparar archivos, Reproducibilidad

### Community 20 - "Guía de sesiones Codex"
Cohesion: 0.40
Nodes (4): Cierre, Guía de sesiones Codex, Inicio o continuación, Integración

### Community 21 - "DATA_CONTRACT.md"
Cohesion: 0.14
Nodes (10): Arquitectura de entrega, Metodología M03, Ficha de modelo · M03, Contrato meteorológico · borrador v0.1, 14. Referencias y grado de evidencia, Referencias y límites de evidencia, Siguiente paso del equipo, Artefactos de modelo (+2 more)

### Community 23 - "phase08c_session8.py"
Cohesion: 0.21
Nodes (16): inputs(), paired_mse(), summaries(), wind_scores(), design(), hourly_center(), main(), modes() (+8 more)

### Community 26 - "11. Evaluación común y criterios de selección"
Cohesion: 0.09
Nodes (22): 08B · Décima sesión, 08B · Octava sesión, 08B · Sesión 12, 08B · Sesión 13, 08C · Consolidación, 08C · Operadores meteorológicos, 08C · Pérdida, EMA y operador V, 08C ? RAL-Net (+14 more)

### Community 27 - "Hipótesis pendientes"
Cohesion: 0.07
Nodes (30): 08B — Cuarta sesión, 08B · Décima sesión, 08B · Especialización RH/T y anomalías temporales GFS, 08B · Hipótesis de sesión 13, 08B — Hipótesis estacionales, 08B · Margen de combinación y error compartido, 08B — Quinta sesión, 08B · Sesión 12 (+22 more)

### Community 28 - "Fase 08 — Evaluación final"
Cohesion: 0.11
Nodes (19): Artefactos congelados, Checklist de envío, Cierre científico, Cotejo de fase 07, Criterio de aceptación, Dependencias, Desarrollo frente al holdout, Eficiencia (+11 more)

### Community 29 - "08C · Sesión 01 — RAL-Net"
Cohesion: 0.20
Nodes (10): 08C · Sesión 01 — RAL-Net, Arquitectura, Contraste con las correcciones de 08B, Entrenamiento y controles, Entrenamientos completos en CPU, Evidencia y decisión, Producción 08B, Pruebas y costo medido (+2 more)

### Community 30 - "Fase 08B — Optimización competitiva"
Cohesion: 0.12
Nodes (17): Adaptación, RH/T y GFS multiescala, Alternativas estacionales sobre las mismas horas de F2/F3, Arquitectura actual, Bloqueadores, Candidatos públicos y producción, Complementariedad, Diagnóstico de la sesión 09, Evidencia acumulada (+9 more)

### Community 31 - "Tercera sesión — Reajuste cronológico, viento y ventanas causales"
Cohesion: 0.17
Nodes (12): Ejecución en GPU, Ejecución y entrega privada, Evidencia de desarrollo, Fase 08B ? Tercera sesión — Reajuste cronológico, viento y ventanas causales, Producción privada de B y C, Protocolo de reajuste, Resultados de desarrollo disponibles, Tercera sesión — Reajuste cronológico, viento y ventanas causales (+4 more)

### Community 32 - "starter_eval.py"
Cohesion: 0.16
Nodes (22): check_grid(), metrics(), utc_hour(), describe(), error_summary(), relative_elevation(), slope(), study() (+14 more)

### Community 33 - "Octava sesión — Horizonte, especialización RH/T y anomalías GFS"
Cohesion: 0.18
Nodes (11): Anomalías lentas y rápidas en desarrollo, Especialización RH/T, Fase 08B ? Octava sesión — Horizonte, especialización RH/T y anomalías GFS, Horizonte desde el corte, Octava sesión — Horizonte, especialización RH/T y anomalías GFS, Pendientes de revisión, Piloto neuronal M02, Producción privada UV8-UTC-SK02 (+3 more)

### Community 34 - "Novena sesión — Diagnóstico del potencial predictivo"
Cohesion: 0.20
Nodes (10): Alcance y revisión de la octava sesión, Complementariedad de TH01/TH02, Componente compartida, Escala espacial, Novena sesión — Diagnóstico del potencial predictivo, Oracle retrospectivo y transferencia, Piloto residual A02, Ranking comparable (+2 more)

### Community 35 - "Octava sesión — Horizonte, especialización RH/T y anomalías GFS"
Cohesion: 0.20
Nodes (10): Anomalías lentas y rápidas en desarrollo, Especialización RH/T, Horizonte desde el corte, Octava sesión — Horizonte, especialización RH/T y anomalías GFS, Pendientes de revisión, Piloto neuronal M02, Producción privada UV8-UTC-SK02, Reproducción local (+2 more)

### Community 36 - "Fase 08B — Optimización competitiva"
Cohesion: 0.22
Nodes (9): A. Curvas reales de E04 y E16, B. EOF y regresión global, E. Ensembles de bundles existentes, Fase 08B — Optimización competitiva, Presupuesto y próxima matriz, Protocolo de la primera sesión, Referencias para la matriz, Reproducción (+1 more)

### Community 37 - "Fase 06B — Extensión selectiva"
Cohesion: 0.25
Nodes (8): Confirmación de arquitecturas, Decisión propuesta al cerrar 06B, E16 — Resultados de combinación, Fase 06B — Extensión selectiva, Preguntas y controles, Preparación para fase 07 — Humedad, Procedencia, Reproducción

### Community 38 - "Segunda sesión"
Cohesion: 0.22
Nodes (9): Complementariedad fija de controles, Controles cronológicos y configuraciones, Cribado neuronal y controles pareados, Entorno y reproducción, Fase 08B ? Segunda sesión, Piloto global-local en F3, Reproducción E04 de 25 épocas, Revisión del equipo (+1 more)

### Community 39 - "Fase 08B — Optimización competitiva"
Cohesion: 0.22
Nodes (9): A. Curvas reales de E04 y E16, B. EOF y regresión global, E. Ensembles de bundles existentes, Fase 08B — Optimización competitiva, Presupuesto y próxima matriz, Protocolo de la primera sesión, Referencias para la matriz, Reproducción (+1 more)

### Community 40 - "Sexta sesión"
Cohesion: 0.22
Nodes (9): Ablación topográfica sobre W01, Climatología adaptativa, Comparación exterior contra B, Costos y procedencia, Pesos por régimen, Piloto de boosting, Sexta sesión, Siguiente submission y líneas abiertas (+1 more)

### Community 41 - "Séptima sesión — Adaptación estacional"
Cohesion: 0.25
Nodes (8): Ablaciones y descomposición adicionales, Baselines y cambio de distribución, Confirmación y recomendación de séptima sesión, Fase 08B ? Séptima sesión — Adaptación estacional, Modelos estadísticos y ensembles, Piloto causal y matriz neuronal, Reproducción privada, Séptima sesión — Adaptación estacional

### Community 42 - "Segunda sesión"
Cohesion: 0.25
Nodes (8): Complementariedad fija de controles, Controles cronológicos y configuraciones, Cribado neuronal y controles pareados, Entorno y reproducción, Piloto global-local en F3, Reproducción E04 de 25 épocas, Revisión del equipo, Segunda sesión

### Community 43 - "Fase 01 — Auditoría de datos"
Cohesion: 0.29
Nodes (7): Alcance y aceptación, Compatibilidad con el starter, Cortes reproducibles, Evidencia y reproducción, Fase 01 — Auditoría de datos, Procedencia, discrepancias y revisión pendiente, Resultados

### Community 44 - "Undécima sesión — Regímenes horarios, corrección selectiva y decisión estratégica"
Cohesion: 0.17
Nodes (12): Consulta para los organizadores, Corrector regional exclusivo de RH, Costos y comprobaciones, Diagnóstico reproducido a 00 UTC, Potencial predictivo restante, Propuesta experimental B · Interacción atmósfera–terreno, Protocolo fijado antes de puntuar, Recomendación de submission y continuidad (+4 more)

### Community 45 - "Cuarta sesión — Confirmación vectorial y optimización competitiva"
Cohesion: 0.29
Nodes (7): Cuarta sesión — Confirmación vectorial y optimización competitiva, Ejecución restante y criterio de envío, Fase 08B ? Cuarta sesión — Confirmación vectorial y optimización competitiva, Mezclas reajustadas en F1, Resultados exteriores de W02 en F2 y F3, Revisión aprobada y controles, Viento y temporal en F1

### Community 46 - "Séptima sesión — Adaptación estacional"
Cohesion: 0.29
Nodes (7): Ablaciones y descomposición adicionales, Baselines y cambio de distribución, Confirmación y recomendación de séptima sesión, Modelos estadísticos y ensembles, Piloto causal y matriz neuronal, Reproducción privada, Séptima sesión — Adaptación estacional

### Community 47 - "Tercera sesión — Reajuste cronológico, viento y ventanas causales"
Cohesion: 0.29
Nodes (7): Ejecución en GPU, Protocolo de reajuste, Resultados de desarrollo disponibles, Tercera sesión — Reajuste cronológico, viento y ventanas causales, Viento y recurrencia, W02 en F1 con RH/T de E04, W02 en F1 con RH/T de E16

### Community 48 - "Producción de submissions de sexta sesión"
Cohesion: 0.33
Nodes (6): Confirmación acotada en F3, Evidencia histórica, Política congelada, Producción de submissions de sexta sesión, Reglas y cuota, Validación de producción

### Community 49 - "Cuarta sesión — Confirmación vectorial y optimización competitiva"
Cohesion: 0.33
Nodes (6): Cuarta sesión — Confirmación vectorial y optimización competitiva, Ejecución restante y criterio de envío, Mezclas reajustadas en F1, Resultados exteriores de W02 en F2 y F3, Revisión aprobada y controles, Viento y temporal en F1

### Community 50 - "numpy"
Cohesion: 0.20
Nodes (17): autocorrelation(), correlation(), distribution(), duplicates(), errors(), fallback_diagnostics(), figures(), hours() (+9 more)

### Community 51 - "08B · Sesión 12 — U-Net regional FiLM y aprendizaje lineal por píxel"
Cohesion: 0.29
Nodes (7): 08B · Sesión 12 — U-Net regional FiLM y aprendizaje lineal por píxel, A · Transferencia de posprocesamiento, Auditoría de referencia, B · RFPL-Net, Protocolo propio, Recomendación y pendientes, Revisión de la sesión 11

### Community 52 - "Quinta sesión — Selección competitiva y ensembles"
Cohesion: 0.40
Nodes (5): Evidencia exterior pareada, Mezclas con B y pesos por variable, Piloto de análogos y presupuesto, Quinta sesión — Selección competitiva y ensembles, Revisión aprobada y envío manual

### Community 53 - "Preguntas de investigación"
Cohesion: 0.11
Nodes (19): Generalización, Meteorología, Optimización y metodología, Predictibilidad, Preguntas de investigación, Representación y arquitectura, RQ-01 — ¿Qué escala del error común de U/V se puede predecir sin 00 UTC?, RQ-02 — ¿La desalineación GFS–WRF a escala gruesa domina frente a la recuperación local? (+11 more)

### Community 54 - "Producción privada de B y C"
Cohesion: 0.50
Nodes (4): Ejecución y entrega privada, Evidencia de desarrollo, Producción privada de B y C, Validación de producción local

### Community 55 - "phase08b_session11.py"
Cohesion: 0.20
Nodes (21): bootstrap_weights(), by_hour(), check(), design(), evaluation(), fit(), gradient(), main() (+13 more)

### Community 56 - "phase08.py"
Cohesion: 0.25
Nodes (18): benchmark(), bundle_verified(), environment(), evaluation(), export(), holdout_predictions(), infer(), inputs() (+10 more)

### Community 57 - "phase08b_session5.py"
Cohesion: 0.16
Nodes (16): analog_fields(), convex_weights(), error_moments(), evaluate_fold(), record(), score(), main(), boost_pilot() (+8 more)

### Community 58 - "Décima sesión — Predictibilidad del error común y aprendizaje espacial multiescala"
Cohesion: 0.22
Nodes (9): 1. Calibración de temperatura, 2. Error común y rasgos GFS/DEM, 3. Señal a 00 UTC, 4. Escala espacial, 5. Decisión y costo, Diseño y controles, Documentación de 00 UTC, Décima sesión — Predictibilidad del error común y aprendizaje espacial multiescala (+1 more)

### Community 59 - "Quinta sesión — Selección competitiva y ensembles"
Cohesion: 0.33
Nodes (6): Evidencia exterior pareada, Fase 08B ? Quinta sesión — Selección competitiva y ensembles, Mezclas con B y pesos por variable, Piloto de análogos y presupuesto, Quinta sesión — Selección competitiva y ensembles, Revisión aprobada y envío manual

### Community 60 - "Fase 09 — Producto (aplazado)"
Cohesion: 0.33
Nodes (6): Criterio de aceptación, Dependencias, Fase 09 — Producto (aplazado), Guías, Objetivo y alcance, Registro de ejecución

### Community 61 - "Auditoría experimental y reconstrucción del problema"
Cohesion: 0.25
Nodes (8): Auditoría experimental y reconstrucción del problema, Comprobaciones directas de esta revisión, Cotejo adicional sobre artefactos originales, Formulaciones en competencia, Matriz consolidada, Procedencia y cobertura, Qué se predice, Sesiones 11–13 y 08C

### Community 63 - "6. Línea de acción P0: auditoría, EDA y data cleaning"
Cohesion: 0.40
Nodes (5): 6.1. Inventario y auditoría reproducible, 6.2. Definir cortes antes de análisis que influyan en decisiones, 6.3. EDA orientado a hipótesis, 6.4. Política de limpieza basada en evidencia, 6. Línea de acción P0: auditoría, EDA y data cleaning

### Community 64 - "Fase 04B — Submission de referencia S00"
Cohesion: 0.40
Nodes (5): Fase 04B — Submission de referencia S00, Política congelada, Reglas y envío, Reproducción, Resultado local

### Community 65 - "Validación y diseño experimental"
Cohesion: 0.33
Nodes (6): Auditoría de F1–F3, F4 propuesto, Protocolo restante, Tarjeta propuesta para el siguiente ensayo, RQ-01/04, Validación y diseño experimental, Árboles de decisión

### Community 66 - "torch"
Cohesion: 0.21
Nodes (8): bundles(), curves(), evaluate(), freeze(), main(), main(), self_check(), summarize()

### Community 67 - "08C · Sesión 07 — Producción competitiva"
Cohesion: 0.33
Nodes (6): 08C · Sesión 07 — Producción competitiva, Cierre verificado de producción, Continuación local, Evidencia de esta sesión, Exportación local de A, Recetas congeladas y criterios de aceptación

### Community 68 - "08B · Sesión 13 — Capacidad completa y atención cruzada"
Cohesion: 0.25
Nodes (8): 08B · Sesión 13 — Capacidad completa y atención cruzada, Ablaciones a ancho 32, Comparación técnica, Disponibilidad y líneas aplazadas, Evidencia de la sesión 12, Reproducción CPU y criterio de avance, Resultados completos en CPU, Z06 y combinación predefinida

### Community 69 - "docs/DECISIONS.md"
Cohesion: 0.18
Nodes (11): 08C · RAL-Lite, Controles, Hipótesis y orden, Validación y frontera de Pareto, Admisibilidad y checklist, Desplazamiento de U/V, Diagnósticos y plan de entrega, Ranking y cierre científico (+3 more)

### Community 70 - "04_RESEARCH_QUESTIONS.md"
Cohesion: 0.14
Nodes (11): Qué explica el estancamiento, Resumen ejecutivo, Tres prioridades, Decisiones que reconsideraría si comenzáramos nuevamente, Direcciones de investigación, Diseño desde cero, Plan científico extendido, Plan competitivo y plan científico (+3 more)

### Community 71 - "08C · Sesión 02 — Selección y referencia causal"
Cohesion: 0.33
Nodes (6): 08C · Sesión 02 — Selección y referencia causal, Auditoría de arquitectura, Mezclas con 08B, REF01, Selección de épocas, Sonda y ejecución portable

### Community 72 - "08C · Sesión 04 — Operadores meteorológicos y consolidación competitiva"
Cohesion: 0.25
Nodes (8): 08C · Sesión 04 — Operadores meteorológicos y consolidación competitiva, Decisión y reproducibilidad, Estado público y producción, M03 y costo marginal, RAL-Lite, RQ-10 y frontera de costo, RQ-01/04 · Exposición direccional, RQ-02 · Suficiencia del campo grueso, RQ-06/07 · Regresión de campo

### Community 73 - "08C · Sesión 05 — RAL-Lite y reconstrucción meteorológica regional-local"
Cohesion: 0.18
Nodes (11): 08C · Sesión 05 — RAL-Lite y reconstrucción meteorológica regional-local, Confirmación con semilla 1, EF00–EF02, EF00?EF02, Latencia marginal de las mezclas, Mezclas congeladas, Negativos, alcance y ejecución, Perfil conjunto batch 1 con modelos residentes (+3 more)

### Community 74 - "phase05_report.py"
Cohesion: 0.21
Nodes (9): finalize(), main(), read(), row(), register(), register(), epoch_summary(), summarize() (+1 more)

### Community 75 - "Revisión crítica de literatura"
Cohesion: 0.33
Nodes (6): Actualización de fuentes y alcance, Caso andino, Coordenadas continuas y distribución condicional, Fichas por mecanismo, Implicaciones para este dominio, Revisión crítica de literatura

### Community 76 - "product/STATUS.md"
Cohesion: 0.12
Nodes (10): Fuentes y separación, Decisiones del producto, MVP del piloto, Pastoreo Andino · contexto, Roadmap del producto, Bloqueos y revisión, Estado · Pastoreo Andino, Evidencia de integración (+2 more)

### Community 77 - "phase08b_refit.py"
Cohesion: 0.20
Nodes (15): compact_model(), evaluate_mixtures(), compare(), record(), fit_predict(), decode(), forward(), predict() (+7 more)

### Community 78 - "ral.py"
Cohesion: 0.06
Nodes (13): DilatedResidual, TemporalEncoder, TemporalModel, UNetDecoder, positions(), RALNet, ReferenceUNet, RegionalBlock (+5 more)

### Community 79 - "phase08b_production.py"
Cohesion: 0.24
Nodes (14): load_fit(), main(), mixtures(), net_config(), predict_net(), predict_stats(), prepare_nets(), prepare_stats() (+6 more)

### Community 80 - "json"
Cohesion: 0.21
Nodes (3): align(), export(), SubmissionAlignment

### Community 81 - "07_symbolic_support.md"
Cohesion: 0.22
Nodes (8): Controles de RH y T, Correlación de errores, Cotejo de datos y E11, Lectura de resultados y decisión, Mezclas fijas, Probabilidad de saturación, Protocolo y criterios, Reproducción

### Community 82 - "08C · Sprint competitivo final"
Cohesion: 0.14
Nodes (14): 08C · Sprint competitivo final, Arquitectura, Auditoría y presupuesto, Consolidación de los planes y correcciones del informe estratégico, Diagnóstico espacial, MS2 y peso fijo RAL, Notebook de desarrollo C03-MLP, Recomendación y estado (+6 more)

### Community 83 - "argparse"
Cohesion: 0.11
Nodes (21): main(), run(), parity(), compare(), main(), transfer(), infer(), main() (+13 more)

### Community 84 - "pipeline.py"
Cohesion: 0.12
Nodes (17): Auditoría, Configuraciones históricas recuperadas, load_npz(), target_masks(), check_fields(), climatology(), FittedFold, hourly_index() (+9 more)

### Community 85 - "08C · Sesión 08 — Consolidación pública y optimización predictiva de bajo costo"
Cohesion: 0.22
Nodes (9): 08C · Sesión 08 — Consolidación pública y optimización predictiva de bajo costo, Complementariedad medida en desarrollo, Contrastes de desarrollo, Costo medido con bundles definitivos, Estado de entrenamiento y candidato, Frontera observada de precisión y costo, Operador regional V, Resultado público y referencias congeladas (+1 more)

### Community 87 - "research/README.md"
Cohesion: 0.18
Nodes (11): Criterio de aceptación, Dependencias, Guías, Objetivo y alcance, Alcance y controles, Cotejo de aprobación técnica, Ejecución y resultados, Revisión y traspaso (+3 more)

### Community 88 - "00_repository_audit.md"
Cohesion: 0.25
Nodes (7): Alcance y criterio de aceptación, Cierre controlado, Comandos y pruebas, Entorno y dependencias, Repositorio y archivos, Restricciones y bloqueadores, Starter y puntos para seguimiento

### Community 89 - "phase08b_session12.py"
Cohesion: 0.54
Nodes (6): midnight_mix(), analog_detail(), box(), highpass(), main(), scales()

### Community 90 - "Cuellos de botella y potencial predictivo"
Cohesion: 0.40
Nodes (5): Cuellos de botella y potencial predictivo, Cómo medir margen adicional, Diagnóstico diferencial, Qué cambia con la evidencia 08C, Qué mide un techo

### Community 92 - "Pastoreo Andino · tokenPanik"
Cohesion: 0.29
Nodes (7): 1. Modelo, 2. Usuario y problema, 3. Propuesta de valor, 4. Diferencia, 5. Uso de la salida, 6. Limitaciones, Pastoreo Andino · tokenPanik

### Community 93 - "finish"
Cohesion: 1.00
Nodes (3): finish(), phase(), python()

## Knowledge Gaps
- **1 isolated node(s):** `hackathonpucp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 713 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Fase 08B — Optimización competitiva` connect `Fase 08B — Optimización competitiva` to `docs/DECISIONS.md`, `Octava sesión — Horizonte, especialización RH/T y anomalías GFS`, `Sexta sesión`, `Segunda sesión`, `Séptima sesión — Adaptación estacional`, `Tercera sesión — Reajuste cronológico, viento y ventanas causales`, `Producción de submissions de sexta sesión`, `Cuarta sesión — Confirmación vectorial y optimización competitiva`, `Quinta sesión — Selección competitiva y ensembles`, `Producción privada de B y C`?**
  _High betweenness centrality (0.096) - this node is a cross-community bridge._
- **What connects `hackathonpucp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Estado operativo` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._
- **Why does `Registro de decisiones` connect `Registro de decisiones` to `docs/DECISIONS.md`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **Should `.fit` be split into smaller, more focused modules?**
  _Cohesion score 0.13043478260869565 - nodes in this community are weakly interconnected._
- **Why does `Hipótesis pendientes` connect `Hipótesis pendientes` to `docs/DECISIONS.md`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Should `phase07.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13793103448275862 - nodes in this community are weakly interconnected._