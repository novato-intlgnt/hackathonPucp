# Frontend · MichiqÑan

[Guion con backend real y datos sintéticos](../../docs/product/DEMO_HACKATHON.md)

## Instalación en Windows, macOS y Linux

Instala [Node.js 26.14.0](https://nodejs.org/download/release/v26.14.0/) para tu sistema y arquitectura. F02 conserva el pin de F01 sobre la rama LTS Lithium. En macOS selecciona x64 para Intel o arm64 para Apple Silicon. Comprueba `node -v` y `npm -v`. Si npm difiere, instala la versión fijada con `npm install --global npm@11.21.3` mediante tu instalación de Node. En Linux, usa una distribución soportada por Node y los binarios de las dependencias.

Desde `app/frontend/`:

```sh
npm ci
npm run dev:demo
npm run typecheck
npm test
npm run build
npm run smoke:preview
```

Vite imprime la URL local. Abre **Mapa** o prueba los escenarios en **Ajustes**. El servidor demo activa MSW y exige localhost o HTTPS. `npm run build` deja mocks apagados por defecto. Usa `npm run build -- --mode demo` para una demo compilada explícita.

- **Windows**. Si PowerShell bloquea `npm.ps1`, usa `npm.cmd` en los comandos anteriores o ejecuta desde CMD. Si esbuild recibe acceso denegado al leer la configuración dentro de un sandbox, ejecuta en una terminal local con acceso al proyecto y sus directorios padres.
- **macOS**. Confirma la arquitectura efectiva con `node -p "process.arch"`. En Apple Silicon usa Node arm64 y reinstala desde el lockfile si cambias desde una sesión x64.
- **Linux**. Si un binario opcional falta, comprueba la arquitectura y la libc. Para esbuild, Rollup, Oxide y Lightning CSS, instala con dependencias opcionales activas.
- **Todos los sistemas**. Ejecuta `npm ci` en cada entorno. Evita copiar `node_modules` entre plataformas. Si el puerto de Vite está ocupado, usa la URL que imprime. Si el mapa base falla, la capa meteorológica conserva su consulta mientras el servicio siga disponible.

Para consumir la API, configura `.env.local` según `.env.example` y ejecuta `npm run dev`. El servidor de despliegue debe enviar `index.html` para rutas de interfaz como `/mapa` y dirigir el prefijo API al backend. Ante un error del servicio, la pantalla ofrece reintentar.

Para replay histórico, ejecuta el backend con el NPZ autorizado y configura el mismo origen de Vite en CORS. Los comandos independientes, la configuración para preview y el verificador Chrome están en el [informe I01](../../docs/product/phases/I01_weather_integration.md). La matriz de F02 queda en su [informe histórico](../../docs/product/frontend/phases/F02_weather_map.md).
