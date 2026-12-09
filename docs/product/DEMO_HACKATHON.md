# MichiqÑan · Guion de demostración

## Preparación local

Usar Node compatible con `app/frontend/package.json`, el entorno Python de [reproducción](../REPRODUCIBILITY.md) y el NPZ M03@1 ya materializado. Comprobar SHA-256 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. En las dos terminales Python, sustituir el valor de `$replay` por la ruta absoluta del archivo autorizado.

```powershell
# Terminal 1, desde la raíz.
$replay = '<ruta-absoluta-al-NPZ-autorizado>'
Get-FileHash -Algorithm SHA256 -LiteralPath $replay
python -m app.weather_api $replay --port 8000
```

```powershell
# Terminal 2, desde la raíz. Base exclusiva de demostración.
$replay = '<ruta-absoluta-al-NPZ-autorizado>'
New-Item -ItemType Directory -Force .local-runs/michiqnan-demo | Out-Null
python -m app.herd_api --port 8001 --replay $replay --database .local-runs/michiqnan-demo/domain.sqlite3
```

```powershell
# Terminal 3, compilación real con proxy local.
Set-Location app/frontend
npm ci
$env:VITE_WEATHER_MODE = 'historical'
$env:VITE_ENABLE_MOCKS = 'false'
npm run build
npm run preview
```

Desde la raíz ejecutar `node app/frontend/scripts/seed-hackathon-demo.mjs http://127.0.0.1:5173`. Crea un rebaño de 24 cabezas, una observación, dos pasturas ficticias dentro de la grilla y un recorrido manual. Imprime los identificadores y las dos primeras horas. Es repetible contra la misma base sintética. Abrir `http://127.0.0.1:5173` en un perfil exclusivo de Chromium. Para ensayar desde cero, usar otro perfil y otro archivo SQLite.

## Flujo principal

1. En Inicio presentar «MichiqÑan · El camino del pastor» y Kusi. Mostrar fecha histórica, M03@1, grilla de 3 km y advertencia experimental.
2. En Mapa avanzar una hora y alternar temperatura, humedad relativa y rapidez del viento. Mostrar leyenda, unidades y consulta por coordenadas. La referencia WRF corresponde a estimaciones en grilla.
3. En Mi rebaño abrir «Demo sintética · Rebaño Ichu». Mostrar conteo y observación. En Pasturas mostrar Ladera y Altura como geometrías ficticias.
4. En Planificador usar el mismo rebaño y una pastura por alternativa con el mismo intervalo entre las dos primeras horas de Lima. Dejar el recorrido opcional. Añadir a la primera un límite ilustrativo de temperatura de 100 °C para mostrar la regla. En Preferencias añadir la opción predeterminada para minimizar temperatura media. Pulsar **Evaluar alternativas**.
5. Mostrar cobertura, reglas y frontera de Pareto. Distinguir predicción, evaluación de reglas, comparación y decisión humana. Elegir una alternativa, guardar, volver al Planificador y recuperar el plan desde **Planes guardados** con el mismo rebaño.

## Complementos y contingencia

- Relieve 3D requiere WebGL y teselas autorizadas del piloto de Cusco. Las pasturas de la comparación están en la Cordillera Blanca. Usar la pastura sintética del fixture del piloto para relieve.
- Para GPS y geocercas, usar posiciones simuladas del harness de Chromium y consentimiento explícito. La ubicación corresponde al dispositivo. En offline mostrar una copia preparada y explicar su revisión. En Ajustes distinguir operación incierta de recibo remoto.
- Si faltan los servicios, usar las capturas de respaldo. El perfil MSW se identifica explícitamente como demo simulada.
