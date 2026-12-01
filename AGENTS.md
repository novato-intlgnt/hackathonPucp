# Instrucciones permanentes — Hackathon IA PUCP 2026

Fuente de verdad: repositorio y evidencia registrada, no el historial de chat. Prioridad: modelo meteorológico; producto aún no definido. No avanzar de fase sin revisión del equipo.

## Inicio de sesión
1. Leer `docs/STATUS.md`, decisiones pertinentes de `docs/DECISIONS.md` y la fase activa en `docs/ROADMAP.md`.
2. Inspeccionar Git, código y archivos existentes. Consultar `docs/DATA_CONTRACT.md` para tareas de datos y `docs/PROJECT_CONTEXT.md` para diseño científico. Leer solo las secciones pertinentes.
3. Presentar alcance, dependencias, controles y criterios de aceptación; ejecutar únicamente la tarea autorizada.



- Leer el README, las reglas oficiales disponibles, `.gitignore`, dependencias y código existente antes de cambiar archivos. Las bases oficiales prevalecen sobre este documento y sobre el README si existe contradicción.
- Verificar que los archivos locales corresponden a la versión oficial; no confundir `submission.csv` (predicciones) con `sample_submission.csv` (plantilla) ni con etiquetas WRF.
- Mantener datos originales inmutables. No publicar datos oficiales, predicciones o derivados potencialmente restringidos; no añadirlos a Git. Revisar condiciones para distribuir artefactos derivados necesarios para la inferencia.
- No usar datos externos para entrenar ni predecir en Kaggle, incluyendo orografía externa, observaciones meteorológicas, pronósticos descargados por el aplicativo o pesos preentrenados de procedencia no autorizada. Las ecuaciones científicas y algoritmos pueden implementarse sin incorporar datos externos; consultar las reglas si hay duda.
- Antes de cada etapa indicar hipótesis, archivos afectados, controles, métricas y criterio de aceptación. Registrar también experimentos negativos. No afirmar mejoras sin resultados medidos.
- Si faltan NPZ, informar qué falta y preparar código/tests sintéticos claramente identificados; no inventar estadísticas, scores ni ejecutar entrenamientos simulados presentándolos como reales.
- No sobrescribir el starter ni resultados previos; no hacer commits, pushes o submissions sin autorización explícita. Evitar refactorizaciones amplias que no aporten a la etapa actual.


## Cierre de sesión
Actualizar STATUS (fase, tarea siguiente, bloqueos, pruebas, archivos y commit si existe), documento de fase y DECISIONS cuando haya evidencia. Registrar experimentos en `experiments/registry.csv` con referencias a config y resultados. No marcar completado sin pruebas y revisión. No inventar resultados, ni commits, ni métricas. No duplicar documentación: enlazar evidencia. Si hay discrepancias, investigarlas antes de seguir. No cargar todos los documentos indiscriminadamente.

## Mapa documental
- `docs/PROJECT_CONTEXT.md`: reto, entregables, arquitectura y líneas A/B/C, starter.
- `docs/DATA_CONTRACT.md`: contrato esperado, pendiente de verificar con NPZ.
- `docs/ROADMAP.md`: fases, dependencias y puertas de avance.
- `docs/VALIDATION.md`: protocolo y matriz de experimentos.
- `docs/research/REFERENCES.md`: bibliografía y límites de evidencia.
- `docs/research/HYPOTHESES.md`: hipótesis falsables.
- `docs/phases/`: registro operativo por fase.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
