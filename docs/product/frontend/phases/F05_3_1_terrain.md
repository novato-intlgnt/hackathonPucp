# F05.3.1 · Relieve territorial

Implementado en develop-frontend para revisión. Leaflet conserva la vista inicial. Relieve 3D abre MapLibre GL JS 6.21.0 con un worker, exageración 1×, sombreado de elevación, giro, inclinación, norte, zoom y centrado. Pasturas y recorridos declarados comparten la geometría WGS84 de su selección con el visor. Movilidad pasa el punto del dispositivo y los segmentos independientes, incluidos puntos aislados. Leaflet conserva su propia vista al volver. El relieve se limita al recorte, y el resto del trazo se consulta en 2D. La meteorología histórica sigue en su visor 2D.

La vista carga JS, CSS, worker y teselas después de activar 3D, fuera de la precaché de la PWA. Si falla la importación, el manifiesto, una tesela o el contexto WebGL, el selector vuelve a Leaflet con un aviso. Al cerrar, se aborta la consulta del manifiesto y se elimina la instancia de MapLibre. El build incluye las teselas solo si se generaron localmente en el directorio público indicado. Mantener los builds con teselas dentro del piloto local durante la revisión.

## Procedencia y controles

Se usó un recorte público de aproximadamente 9,5 × 9,5 km en Cusco, Perú. Oeste −71,630859, sur −13,539201, este −71,542969, norte −13,453737. Los objetos Copernicus DSM COG proceden de GLO-30 Public y GLO-90 DGED, edición 2021 según el registro de AWS administrado por Sinergise. Acceso HTTPS sin cuenta. Ambos productos son modelos de superficie con WGS84 horizontal y alturas EGM2008 en metros. Se aplicó la licencia Copernicus correspondiente, con atribución de adaptación y aviso de responsabilidad en el visor. La fuente GLO-90 quedó para comparación local. [Registro AWS](https://registry.opendata.aws/copernicus-dem/) · [Guía COG](https://copernicus-dem-30m.s3.amazonaws.com/readme.html) · [Licencias Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)

| Fuente | SHA-256 del COG | Rango del recorte m | Teselas PNG B |
| --- | --- | ---: | ---: |
| GLO-30 1″ | d94c9751c2b1aeaf1d4d6f47dd6e544397a2b635267c4cb18c72e43491a678e6 | 3.228,18–4.236,35 | 523.344 |
| GLO-90 3″ | 533998d4acf8f2c9db3464a967f4cd9733db983a684aae982c758c46b3859635 | 3.230,75–4.231,25 | 495.257 |

Rasterio 1.5.2 reproyecta el mosaico continuo a EPSG:3857 con interpolación bilineal. Pillow 13.0.0 escribe cuatro teselas Terrarium de 256 px en z13. Ambas fuentes cubrieron todos los píxeles. La verificación decodificó cada PNG, reconstruyó el mosaico y comparó cada píxel y los saltos entre vecinos, incluidos los límites de las cuatro teselas. Error máximo por píxel ≤ 0,001954 m y error máximo en los saltos ≤ 0,003901 m. Son errores de codificación de la cuadrícula reproyectada. La exactitud vertical del modelo de superficie requiere validación independiente.

## Reproducción local

Desde la raíz, en PowerShell:

```powershell
New-Item -ItemType Directory -Force .local-runs/terrain
foreach ($product in 30, 90) {
  $spacing = if ($product -eq 30) { 10 } else { 30 }
  $tile = "Copernicus_DSM_COG_${spacing}_S14_00_W072_00_DEM"
  curl.exe -fL "https://copernicus-dem-${product}m.s3.amazonaws.com/$tile/$tile.tif" -o ".local-runs/terrain/glo$product.tif"
}
uv run --no-project --with rasterio==1.5.2 --with pillow==13.0.0 python app/frontend/scripts/prepare_terrain.py .local-runs/terrain/glo30.tif app/frontend/public/terrain-pilot
uv run --no-project --with rasterio==1.5.2 --with pillow==13.0.0 python app/frontend/scripts/prepare_terrain.py .local-runs/terrain/glo90.tif .local-runs/terrain/glo90-tiles
Set-Location app/frontend
npm.cmd ci
npm.cmd run build
$env:F05_CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
$env:F05_TERRAIN = '1'
foreach ($rate in 0, 2000, 512, 128) {
  $env:F05_KBPS = [string]$rate
  node scripts/qa-offline.mjs
}
```

## Evidencia en navegador

Chromium en Windows con WebGL por software. Perfil de escritorio sin limitación y perfiles de 390 px con 150 ms de latencia, CPU 4× más lenta y ancho de banda emulado. Una corrida por perfil con caché nueva. Se comprobó ausencia de las dependencias 3D antes de activarlo, teselas reales, contorno de un polígono ilustrativo sobre el relieve, retorno a Leaflet tras quitar el canvas y degradación ante webglcontextlost y bloqueo de teselas. JS inicial del build 2D 100,69 kB gzip. La primera carga opcional de relieve transfirió aproximadamente 990 kB entre JS, worker, CSS, manifiesto, teselas y cabeceras.

| Perfil | Activación hasta primer mapa completo | 12 giros en cuadros consecutivos | Captura local |
| --- | ---: | ---: | --- |
| Escritorio | 965 ms | 250 ms | profile-Fkvdmr/relieve-real-escritorio.png |
| 2.000 kbps | 6.582 ms | 521 ms | profile-LxCDpP/relieve-real-2000.png |
| 512 kbps | 17.295 ms | 354 ms | profile-95eOF1/relieve-real-512.png |
| 128 kbps | 64.203 ms | 479 ms | profile-JKVNQj/relieve-real-128.png |

Pasaron 43 pruebas Vitest, incluido HTTP con el replay autorizado, TypeScript, builds real y demo, smoke de preview y auditoría npm de producción sin vulnerabilidades.

Las capturas están en .local-runs/f05-offline/. Verificadas visualmente en escritorio y ancho de 390 px. Los tiempos de giro incluyen planificación de cuadros y composición. Faltan GPU, memoria, batería, precisión GPS y accesibilidad con lector en los teléfonos objetivo. La prominencia del 2D y la activación bajo demanda evitan transferir este costo durante captura local. Antes de ofrecer 3D en campo, revisar el presupuesto de primera carga y la operación en teléfonos de gama baja. La distribución del build con teselas queda en revisión.
