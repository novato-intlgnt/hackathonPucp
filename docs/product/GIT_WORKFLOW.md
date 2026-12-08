# Flujo Git del producto

## Ramas y propiedad

| Rama | Alcance |
|---|---|
| `main` | Versiones estables. Merge con autorización explícita. |
| `develop` | Base integrada del producto. |
| `develop-frontend` | Aplicación, componentes, estilos, cliente API, mocks y pruebas en las rutas frontend existentes. |
| `develop-backend` | Servicio HTTP, adaptadores, validación geoespacial y pruebas en las rutas backend existentes. |
| `integration/i01`, `integration/i02` | Integración meteorológica y siguiente integración funcional. |
| `feature/*`, `fix/*` | Cambios que requieren aislamiento adicional. |

Git impide alojar `develop` y referencias bajo `develop/` a la vez. Los nombres planos conservan la rama integrada. Las ramas de ambos frentes parten de un commit común verificable. Contratos, arquitectura, roadmap y configuración compartida se coordinan desde la base o la integración. Las ramas científicas mantienen su estrategia.

## Inicio y commits

Recuperar estado, entrega y decisiones. Auditar rama, árbol, índice, archivos sin seguimiento, remotos, historia, ancestros, worktrees, stashes e ignorados. Clasificar por frente, contratos, CI, ciencia y archivos locales. Preservar cambios previos y detener la operación si el staging seguro queda bloqueado.

Seleccionar las rutas del cambio y revisar el diff staged antes de cada commit. Usar Conventional Commits, por ejemplo `feat(frontend): implement weather map` o `docs(integration): record replay validation`. Registrar propósito, pruebas y huellas. Mantener portabilidad entre Windows, macOS y Linux. Cada fase nueva requiere autorización.

## Integración y cierre

1. Identificar base y hashes de entrada, ejecutar pruebas independientes y revisar contratos, privacidad y configuración.
2. Crear la rama de integración desde la base común. Incorporar las ramas pendientes mediante merges controlados. Resolver conflictos por contenido, con atención a contratos, estado, decisiones, roadmap, instrucciones, ignorados, CI y dependencias.
3. Ejecutar Python, replay privado M03, frontend, TypeScript, build, smoke, contrato, navegador sin MSW y controles de ignorados y paridad científica. Registrar pruebas omitidas y sus motivos. Distinguir pruebas locales de CI remoto.
4. Si cumple los criterios y `develop` es compatible, integrar localmente, repetir controles críticos y registrar el commit. Si hay bloqueos, mantener la rama en revisión.
5. Sincronizar ambos frentes desde la base integrada mediante fast-forward cuando sea posible. Revisar historial y contenido antes de cualquier merge divergente. Conservar ramas y registrar árbol final, grafo, hashes y resoluciones.

## Privacidad y ciencia

Versionar código, contratos, registros como `experiments/registry.csv`, manifiestos publicables, fixtures sintéticos, ejemplos seguros, lockfiles y CI. Mantener localmente datos oficiales, pesos, checkpoints, predicciones, cachés, credenciales y asignaciones privadas. Comprobar reglas y excepciones con `git check-ignore -v --no-index`. Auditar índice e historial. Si un archivo privado requiere retiro del índice, conservar la copia local. Si aparece un secreto histórico, informar sin exponerlo y recomendar su revocación.

M03 es la referencia y M02 el respaldo. Preservar pesos, política, unidades, orientación, UTC, Z06 y orden de operaciones. Los derivados requieren autorización de redistribución. Quedan prohibidas las operaciones destructivas, la reescritura científica y la publicación, push, force push o merge a `main` sin autorización explícita.

I02 usa un worktree local dedicado bajo una ruta ignorada para conservar los árboles frontend, backend y científico. Antes de sincronizar, verificar el índice, cambios locales y fast-forward en cada árbol. [Auditoría I02](phases/I02_livestock_integration.md)

I03 usa un worktree dedicado e integra P03 y F04 desde la base I02. El trabajo de historial queda en commits locales selectivos. Integrar a develop y sincronizar ramas depende del cumplimiento de los criterios de cierre. [Auditoría I03](phases/I03_planning_integration.md)
