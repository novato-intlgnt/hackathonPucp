# Estado frontend · F03 para revisión técnica

Inicio y Mapa consultan el replay privado real en modo histórico. La demo usa MSW por configuración explícita. Mapa muestra la grilla por hora y variable, consulta por punto y declara cobertura y procedencia. F03 implementa alta, listado y detalle de rebaños según P08, y prototipos territoriales en modo demo. Planificador conserva su alcance futuro. [Informe F03](phases/F03_livestock_workspace.md)

## Entorno reproducible

Node 26.14.0 y npm 11.21.3 son las versiones verificadas. Node se fija en `.node-version` y npm en `packageManager`. Los scripts usan la misma invocación en macOS, Windows y Linux. En PowerShell, si la política local bloquea `npm.ps1`, usar `npm.cmd`.

Desde `app/frontend/`:

```sh
npm ci
npm run dev:demo
npm run typecheck
npm test
npm run build
```

Vite indica la dirección local, normalmente `http://localhost:5173`. Ajustes abre cada escenario de MSW. Para configurar el servicio real, usar `.env.example` como guía de `.env.local` y ejecutar `npm run dev`. `npm run build` genera la versión con mocks apagados por defecto. Para compilar una demo explícita, ejecutar `npm run build -- --mode demo`. MSW requiere localhost o HTTPS.

El lockfile incluye binarios de esbuild, Rollup, Tailwind Oxide y Lightning CSS para macOS, Windows y Linux. La instalación y ejecución se verificaron en Windows. Las ejecuciones nativas de macOS y Linux quedan pendientes.

## Validación histórica F00/F01

- `npm ci`, `npm run typecheck`, `npm test` y `npm run build` completados en Windows. Vitest pasó 7 pruebas de transporte HTTP, cancelación, modos, disponibilidad, valores físicos y consultas propuestas.
- Chrome headless en Windows verificó las cinco rutas y el foco de navegación, carga, siete escenarios, estado de conexión y ausencia de fallback a MSW en el build normal. Pasaron los controles de ancho a 375 × 812, 667 × 375, 768 × 1024 y 1440 × 900, además de texto al 125 % y movimiento reducido. Capturas locales en `.local-runs/pastoreo-frontend/`.
- La suite Python del repositorio pasó 32 pruebas con `.venv/Scripts/python.exe -m unittest discover -s tests -v`. El alcance frontend no toca la ruta predictiva. Se conservó la evidencia de replay P01.
- El build con mocks apagados contiene HTML, CSS, JS y el worker generado sin registro activo. Se cotejó que los recursos empaquetados carecen de NPZ y checkpoints.
- SHA-256 `package-lock.json` · `2ef4a7ee4f6803654da1de2800c09b8bc831ba9a4516b3994a86d9911630b3a5`.
- SHA-256 `public/mockServiceWorker.js` · `6230924fcbea80ab68c7bc5be6c85e632cff6e89aa90db3aaba677e96743a509`.
- Graphify actualizado mediante extracción AST.

## Bloqueos y siguiente fase

La planificación requiere acuerdo de contrato y geometrías autorizadas. Quedan pendientes las ejecuciones nativas fuera de Windows, el hardware móvil y la validación con personas usuarias. I02 requiere autorización propia. [Integración en navegador](../phases/I01_weather_integration.md) · [Estado backend](../backend/STATUS.md)

[Decisiones y propuestas](DECISIONS.md) · [F00](phases/F00_foundation.md) · [F01](phases/F01_application_shell.md)
