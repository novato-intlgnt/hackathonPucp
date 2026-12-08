# I01 · Auditoría y preparación Git

**Estado: revisión en `integration/i01`.** La base de `develop` sigue en `a43f011`.

## Inventario inicial

- `delivery/consolidacion-m03` en `a43f011`, alineada con la referencia local de `origin/delivery/consolidacion-m03`. `main` en `697dcf8`, un commit por delante de la referencia conocida de `origin/main`. Se inspeccionaron las referencias locales y la configuración de fetch de `origin`.
- Ancestro con `main`: `697dcf8`. Ancestro con `experiment/m04`: `7a941bb`. Se conservan `backup/pre-consolidacion-m03-697dcf8` y el worktree científico separado de M04 en `bad1ea3`.
- Sin cambios staged ni stashes. Había 20 archivos trackeados modificados y cambios sin seguimiento de frontend, servicio HTTP, CI, documentación y herramientas locales. P01 está versionado en `4852706`. F00–F02 y P02 estaban pendientes de versionado. Los cambios compartidos se llevan en I01.
- Se conservan la configuración local de hooks, skills, configuración de Impeccable y matriz histórica de evidencia fuera del staging de producto. Graphify se actualizó localmente y sus cambios quedan visibles en el árbol.

## Entradas y merges

| Frente | Commit de entrada | Merge en I01 |
|---|---|---|
| Frontend | `2dd38d6` | `3c809cc` |
| Backend | `27d2c1e` | `578d144` |

Ambos frentes parten de `a43f011`. Merges con estrategia `ort`, sin conflictos. Se retiraron líneas vacías al final de archivos ingresados para pasar `git diff --cached --check`. Los nombres planos de rama se explican en el [flujo Git](../GIT_WORKFLOW.md).

## Privacidad y paridad

- Se verificaron exclusiones del dataset oficial, CSV generado, entorno privado, dependencias y corridas. Las excepciones conservan `experiments/registry.csv` y los ejemplos frontend. CSV de investigación y fixtures NPZ sintéticos pueden versionarse.
- El índice no contenía rutas excluidas. En el historial local referenciado, la búsqueda por rutas de datos, artefactos y credenciales revisadas encontró el README de datos y el registro experimental. La búsqueda por patrones comunes de llaves y tokens en el historial revisado y en las entradas staged no produjo coincidencias. Se conservaron los archivos locales.
- Sin cambios en `src/`, `experiments/` ni `train/` respecto a la base. Se usó el NPZ privado M03@1 de P01, con la huella fijada por P02 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`.

## Pruebas locales

| Momento | Evidencia |
|---|---|
| Antes de los merges | Python: 37 pruebas con replay privado. Frontend: 14 pruebas y una de replay omitida en la corrida independiente. TypeScript, build y smoke de preview en `/mapa` aprobados. |
| Después de los merges en I01 | Python: 37 pruebas con replay privado. Frontend: 15 pruebas, incluido contrato HTTP real de catálogo, grilla, punto y respuesta operativa 503. |
| Chrome headless en I01 | Catálogo de 264 horas, grilla 70 × 35, misma hora y mediciones del punto de referencia en Inicio y Mapa, procedencia M03@1, punto fuera de cobertura, ancho móvil de 375 px y error de red sin fallback ni controlador MSW. Cambio a la segunda hora: 144 ms en una medición local. Teselas externas bloqueadas durante la prueba. |

El recorrido local queda verificado. El anexo remite al prompt principal de I01 para los objetivos completos de aceptación. Ese documento no está disponible en la conversación ni en las referencias consultadas. `develop` sigue en la base y la sincronización de las ramas queda pendiente de esa aceptación. CI remoto, plataformas nativas adicionales y mediciones completas de rendimiento quedan pendientes. El árbol conserva cambios previos ajenos al staging de I01 y la actualización local de Graphify.
