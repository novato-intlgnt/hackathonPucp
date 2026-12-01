# Graph Report - hackathonPucp  (2026-12-01)

## Corpus Check
- 53 files · ~43,254 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 4, .ipynb 2, .csv 1)

## Summary
- 443 nodes · 915 edges · 28 communities (23 shown, 5 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 7 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `99a41115`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- pipeline.py
- numpy
- starter_eval.py
- 02_eda_cleaning.md
- ejemplo_producto.py
- 00_repository_audit.md
- Contexto científico y técnico
- 7. Pipeline de datos común
- Fase 04 — Reproducción del starter
- Registro de decisiones
- Ejecución A02
- Reporte del producto · [Nombre del equipo]
- Fase 01 — Auditoría de datos
- Instrucciones permanentes — Hackathon IA PUCP 2026
- json
- Fase 05 — Aprendizaje residual físico-estadístico
- Fase 06B — Extensión selectiva
- Fase 06 — Optimización neuronal
- Fase 09 — Producto (aplazado)
- Guía de sesiones Codex
- Referencias y límites de evidencia
- data/README.md
- models/README.md
- hackathonpucp
- phase06b.py
- Hipótesis pendientes
- Fase 08 — Evaluación final

## God Nodes (most connected - your core abstractions)
1. `run()` - 20 edges
2. `run()` - 19 edges
3. `train()` - 19 edges
4. `study()` - 17 edges
5. `run()` - 16 edges
6. `audit()` - 15 edges
7. `utc_hour()` - 15 edges
8. `Fase 05 — Aprendizaje residual físico-estadístico` - 13 edges
9. `export()` - 12 edges
10. `Registro de decisiones` - 12 edges

## Surprising Connections (you probably didn't know these)
- `3. Construye tu producto (`app/`)` --references--> `predecir()`  [INFERRED]
  README.md → app/ejemplo_producto.py
- `Interfaz común` --references--> `fold_masks()`  [INFERRED]
  docs/phases/03_data_pipeline.md → src/hackathonpucp/pipeline.py
- `FoldTests` --uses--> `FittedFold`  [INFERRED]
  tests/test_pipeline.py → src/hackathonpucp/pipeline.py
- `run()` --uses--> `FittedFold`  [INFERRED]
  src/hackathonpucp/validate_pipeline.py → src/hackathonpucp/pipeline.py
- `train()` --indirect_call--> `audit()`  [INFERRED]
  src/hackathonpucp/train_s00.py → src/hackathonpucp/data_audit.py

## Import Cycles
- None detected.

## Communities (28 total, 5 thin omitted)

### Community 0 - "pipeline.py"
Cohesion: 0.09
Nodes (16): Interfaz común, interpolate(), baseline_fields(), climatology(), FittedFold, fold_masks(), Samples, Scaling (+8 more)

### Community 1 - "numpy"
Cohesion: 0.10
Nodes (34): audit(), axis_quality(), channels(), inventory(), load_npz(), main(), numeric(), parse_stamp() (+26 more)

### Community 2 - "starter_eval.py"
Cohesion: 0.07
Nodes (32): DilatedResidual, TemporalEncoder, TemporalModel, UNetDecoder, check_fields(), check_grid(), load_training(), metrics() (+24 more)

### Community 3 - "02_eda_cleaning.md"
Cohesion: 0.07
Nodes (34): 6.1. Inventario y auditoría reproducible, 6.2. Definir cortes antes de análisis que influyan en decisiones, 6.3. EDA orientado a hipótesis, 6.4. Política de limpieza basada en evidencia, 6. Línea de acción P0: auditoría, EDA y data cleaning, Criterio de aceptación, Dependencias, Guías (+26 more)

### Community 4 - "ejemplo_producto.py"
Cohesion: 0.15
Nodes (10): a_hora_lima(), alerta_heladas(), guardar_mapa(), _interpolar_a_wrf(), main(), predecir(), _suavizar(), _fetch_chunk() (+2 more)

### Community 5 - "00_repository_audit.md"
Cohesion: 0.10
Nodes (18): Alcance y criterio de aceptación, Cierre controlado, Comandos y pruebas, Entorno y dependencias, Repositorio y archivos, Restricciones y bloqueadores, Starter y puntos para seguimiento, 0. Crea el repositorio de tu equipo (+10 more)

### Community 6 - "Contexto científico y técnico"
Cohesion: 0.12
Nodes (16): 10. Línea C — Soporte neurosimbólico (no troncal, opcional), 12. Repositorio y organización sugerida, 1. Reto y objetivo, 3. Entregables y alcance actual, 4.1. Cinco observaciones, NO cambios obligatorios, 4. Estado inicial: starter y hallazgos a verificar, 5. Arquitectura y estrategia de experimentación, 8. Línea A — Aprendizaje neuronal (troncal) (+8 more)

### Community 7 - "7. Pipeline de datos común"
Cohesion: 0.14
Nodes (14): 2.1. Geografía y orientación, 2.2. Tiempo, 2.3. Métrica oficial y formato, 2.4. Propiedades verificadas en la copia local, 2. Especificación del reto según fuentes documentales, 7.1. Alineamiento geoespacial, 7.2. Ventanas temporales, 7.3. Características físicas/topográficas (+6 more)

### Community 8 - "Fase 04 — Reproducción del starter"
Cohesion: 0.17
Nodes (12): Ablaciones exploratorias con QUICK, Control de 25 épocas, Cotejo para 04B, Criterio de aceptación, Dependencias, Ejecución y controles, Fase 04 — Reproducción del starter, Guías (+4 more)

### Community 9 - "Registro de decisiones"
Cohesion: 0.17
Nodes (12): D010 — Cortes temporales de desarrollo y holdout, D011 — Cierre técnico de fase 01 e inicio de fase 02, D012 — Datos intactos y alternativas reproducibles, D013 — Aprobación descriptiva de A02 e inicio de fase 03, D014 — Aprobación técnica de A03 e inicio de fase 04, D015 — Aprobación de fase 04 y política de épocas de S00, D016 — Apertura de fase 05, D017 — Revisión de E04 (+4 more)

### Community 10 - "Ejecución A02"
Cohesion: 0.25
Nodes (8): Aceptación y traspaso, Cobertura y contexto temporal, Cotejo para la aprobación técnica, Decisiones de limpieza para revisión, Distribuciones, meteorología y residuos, Duplicación WRF, Ejecución A02, Reproducción y artefactos

### Community 11 - "Reporte del producto · [Nombre del equipo]"
Cohesion: 0.25
Nodes (7): 1. ¿Qué modelo o arquitectura usaron?, 2. ¿Para quién es y qué problema le resuelve?, 3. ¿Cuál es la propuesta de valor del producto?, 4. ¿Por qué tu producto es diferente a algo usual?, 5. ¿Cómo usa el producto la salida de tu modelo?, 6. Limitaciones y próximos pasos, Reporte del producto · [Nombre del equipo]

### Community 12 - "Fase 01 — Auditoría de datos"
Cohesion: 0.29
Nodes (7): Alcance y aceptación, Compatibilidad con el starter, Cortes reproducibles, Evidencia y reproducción, Fase 01 — Auditoría de datos, Procedencia, discrepancias y revisión pendiente, Resultados

### Community 13 - "Instrucciones permanentes — Hackathon IA PUCP 2026"
Cohesion: 0.33
Nodes (5): Cierre de sesión, graphify, Inicio de sesión, Instrucciones permanentes — Hackathon IA PUCP 2026, Mapa documental

### Community 14 - "json"
Cohesion: 0.20
Nodes (7): main(), finalize(), main(), read(), row(), register(), register()

### Community 15 - "Fase 05 — Aprendizaje residual físico-estadístico"
Cohesion: 0.15
Nodes (13): Ablación topográfica E07, Comparación completa E00 común frente a E04, Criterio de aceptación, Criterios de decisión, Dependencias, Diagnóstico de los residuos de referencia, Fase 05 — Aprendizaje residual físico-estadístico, Guías (+5 more)

### Community 16 - "Fase 06B — Extensión selectiva"
Cohesion: 0.29
Nodes (7): Confirmación de arquitecturas, E16 — Resultados de combinación, Fase 06B — Extensión selectiva, Preguntas y controles, Preparación para fase 07 — Humedad, Procedencia, Reproducción

### Community 18 - "Fase 06 — Optimización neuronal"
Cohesion: 0.18
Nodes (11): Aprobación técnica, Fase 06 — Optimización neuronal, Presupuesto completo, Protocolo, QUICK F1, semilla 0, Reproducción, Resultados, Selección para revisión (+3 more)

### Community 19 - "Fase 09 — Producto (aplazado)"
Cohesion: 0.33
Nodes (6): Criterio de aceptación, Dependencias, Fase 09 — Producto (aplazado), Guías, Objetivo y alcance, Registro de ejecución

### Community 20 - "Guía de sesiones Codex"
Cohesion: 0.40
Nodes (4): Cierre, Guía de sesiones Codex, Inicio o continuación, Integración

### Community 26 - "phase06b.py"
Cohesion: 0.16
Nodes (7): analyze(), bootstrap(), wind(), analyze(), mix_weight(), vapour(), NeuralChecks

### Community 27 - "Hipótesis pendientes"
Cohesion: 0.29
Nodes (7): Comparación neuronal E04, Controles de fase 06, Evidencia A02 y A03, Evidencia de 06B, Evidencia de fase 05, Evidencia exploratoria de fase 04, Hipótesis pendientes

### Community 28 - "Fase 08 — Evaluación final"
Cohesion: 0.33
Nodes (6): Criterio de aceptación, Dependencias, Fase 08 — Evaluación final, Guías, Objetivo y alcance, Registro de ejecución

## Knowledge Gaps
- **1 isolated node(s):** `hackathonpucp`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 214 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Contexto científico y técnico` connect `Contexto científico y técnico` to `02_eda_cleaning.md`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **What connects `hackathonpucp` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `pipeline.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08502024291497975 - nodes in this community are weakly interconnected._
- **Why does `Contrato de datos` connect `7. Pipeline de datos común` to `02_eda_cleaning.md`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.09836065573770492 - nodes in this community are weakly interconnected._
- **Why does `Fase 05 — Aprendizaje residual físico-estadístico` connect `Fase 05 — Aprendizaje residual físico-estadístico` to `02_eda_cleaning.md`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Should `starter_eval.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07062146892655367 - nodes in this community are weakly interconnected._