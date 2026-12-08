# P02 · Servicio meteorológico para F02

**En revisión.** P02 es la fase equivalente a B01 en el roadmap. El alcance autorizado cubre una conexión local de lectura con datos reales de replay. F02 tiene suficiencia técnica y sigue en revisión hasta I01.

## Auditoría

| Área | Hallazgo y resolución |
|---|---|
| Adquisición | `OfficialReplayProvider` y `WeatherBlock` de P01 validan el insumo oficial. `OpenMeteoProvider` sirve para cotejo. Bloqueo operativo por compatibilidad GFS, ciclos, niveles y Z06. |
| Inferencia | `WeatherPredictor`, `FrozenPredictor`, registro y `WeatherService` ya existen. P02 consume el NPZ de `FieldStore` mediante un lector de solo lectura. |
| HTTP | FastAPI/Pydantic figuraban como propuesta. El árbol carecía de servidor y endpoints HTTP. P02 usa `HTTPServer` en loopback y NumPy. Expone catálogo/estado/metadatos, grilla y punto por las rutas pactadas. Polígono y planes quedan pendientes de necesidad del visor y geometrías autorizadas. |
| Artefactos | Disponibles NPZ P01 para M03/M02, manifiestos y CSV. M03@1 es el autorizado para el replay. Se usa una huella fijada, carga sin pickle y validación antes de abrir el puerto. El servidor carece de rutas de archivos o acceso a checkpoints. |
| Configuración | Ruta NPZ explícita, puerto y orígenes permitidos en CLI. Frontend configura URL, modo histórico y MSW desactivado. Las pruebas CI usan NPZ sintético creado en el test y el replay real se comprueba localmente. |

### Modelo y procedencia

M03@1 mezcla SK02/C02/C03 fuera de 00 UTC (0,75/0,125/0,125). SK02 integra miembros estadísticos, convolucionales y U-Net. C02/C03 usan RAL residual con escalas congeladas y reconstrucción sobre baseline físico. Ventanas [t−2,t−1,t], contexto exacto o política congelada de huecos según miembro, DEM y ejes de estática fijada. Z06 reemplaza RH/T/U/V a la hora válida 00 UTC antes del clipping RH. El servicio transporta el resultado físico sin ejecutar esa cadena. [Receta, pesos, normalización y dependencias](../MODEL_INTEGRATION.md) · [Pines y evidencia P01](P01_weather_engine.md)

- NPZ M03 `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Manifiesto que declara el NPZ y cuyo archivo se cotejó por SHA-256 `483c08c7698bd673c01585efaedc71fe4cbac000794b750c8bf125e6f8a58c75`. Huella física de entrada `d7140b9e1329c6f0c6657230503db21ffbbe17123e5e327adf35e376da22c2d9`. CSV reproducido `646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd`.
- WRF identifica referencia y dominio espacial. GFS oficial 2024 identifica el insumo. El NPZ contiene predicciones experimentales para horas históricas. Emisión, adquisición y generación quedan nulas por falta de registro verificable en el artefacto. Se conserva la identidad de snapshot y el manifiesto.
- M03 obtuvo 0.49238 frente a WRF. M02 (0.49212) es el respaldo con un componente regional menos y 13,7–17,8 % menos tiempo mediano fuera de 00 UTC en el perfil archivado batch 1. M00 (0.48539) sirve de referencia. La evidencia competitiva no acredita precisión de campo ni operación. [Selección y reversión](../MODEL_EVOLUTION.md)

### Ejecución y rendimiento

Usar Python 3.15.2 y NumPy 2.5.5. Para un entorno liviano, crear un venv con `python -m venv .venv-weather`, activarlo y ejecutar `python -m pip install --only-binary=:all: numpy==2.5.5`. Desde la raíz, usando el NPZ privado original:

```sh
python -m app.weather_api .local-runs/pastoreo-andino/p01-parity/fields/c2ade7cc65e5054bc4e47df3861bdc694284b7fcb802f0fb5b7cb34b4b25ac3d.npz --origin http://127.0.0.1:5173
```

En `app/frontend/.env.local`, configurar `VITE_API_BASE_URL=http://127.0.0.1:8000/api`, `VITE_WEATHER_MODE=historical` y `VITE_ENABLE_MOCKS=false`. Iniciar Vite en el origen permitido con `npm run dev -- --host 127.0.0.1 --strictPort`. La prueba HTTP optativa del cliente usa `VITE_PASTOREO_TEST_API=http://127.0.0.1:8000/api`. La regresión Python privada usa `PASTOREO_REPLAY` con la ruta del NPZ. [Frontend](../frontend/STATUS.md)

Se eligió lectura y validación una vez al arranque, con campos en memoria y serialización por solicitud. NPZ 18.722.020 B y matriz 20.697.600 B. Primera carga con hash y validación 153,5 ms. Mediana de cinco recargas 141,1 ms. Working set del proceso de medición 64,4 MB y pico 82,4 MB, incluidos NumPy y recargas. Windows x64, Core i7-8650U, Python 3.15.2, NumPy 2.5.5. Consulta inicial de cada ruta seguida de 30 repeticiones por loopback, con arrays residentes y sin caché de respuestas.

| Consulta | Primera (ms) | Mediana (ms) | JSON (ms) | Bytes |
|---|---:|---:|---:|---:|
| Catálogo | 17,45 | 0,92 | 0,04 | 7.299 |
| Grilla completa | 11,76 | 8,80 | 6,59 | 200.612 |
| Punto | 20,04 | 1,12 | 0,01 | 347 |

P01 midió reconstrucción por bloque M03 en 68,38 s CPU, incluyendo recarga. P02 no repitió inferencia ni aisló costo de checkpoint, RAM/GPU del modelo o inferencia bajo demanda. Esos perfiles se necesitan si cambia el modo de ejecución. El visor F02 medía interacción con MSW y 350 ms de latencia simulada por consulta. Las mediciones HTTP locales excluyen render y teselas. Ejemplos reales `catalog.json`, `grid.json`, `point.json` y mediciones bajo `.local-runs/pastoreo-andino/p02/`.

## Verificación y pendientes

- 264 horas reales UTC, 70 × 35 celdas, ejes sur→norte y oeste→este. Tolerancia cero para arrays y puntos contra NPZ. CSV permite hasta 0,0005 por su redondeo a tres decimales. Se cotejaron los ejes con la estática fijada, puntos a 115,27 y 5.781,83 m de DEM, y las 646.800 filas/IDs del CSV. Diferencia máxima 0,0005000000000024, dentro del redondeo más error de representación. Hueco entre 30 de julio 21 UTC y 1 de agosto 00 UTC. El visor usa límites explícitos cuando el servicio los entrega. [Contrato geográfico](../GEO_DATA_CONTRACT.md)
- 37 pruebas Python locales, incluida regresión con replay real, y 15 pruebas frontend con API local y mocks apagados en la prueba real. TypeScript, build y smoke de preview en `/mapa` pasaron. Se verificaron CORS, modo histórico, respuesta 503 en vivo y consistencia punto/grilla. Validación del servicio separada de la evaluación predictiva.
- CI frontend incorporado con Node 26.14.0 y su npm 11.21.3, rutas compartidas, smoke con timeout y runners Windows, Linux, macOS Intel y Apple Silicon. CI backend ejecuta contrato sintético CPU con NumPy fijado. Windows verificado localmente. Runners remotos y plataformas nativas adicionales pendientes. El lock científico incluye Torch macOS arm64 y carece de wheel equivalente x64 para esta versión. El camino precalculado evita esa dependencia. [Node](https://nodejs.org/en/download/archive/v26.14.0) · [Runners](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job)
- Archivos principales `app/weather_api.py`, `tests/test_weather_api.py`, transporte, tipos y consumidores F02, prueba de replay, workflows y documentos de producto. Se conserva la ruta científica congelada.
- I01 propuesto para navegador real. Depende del servicio local y acceso privado al NPZ, ambos comprobados en Windows. Pendientes de operación y publicación: GFS/Z06, validación de campo y permisos de redistribución. Aceptar I01 cuando Inicio y Mapa seleccionen el mismo bloque/hora, muestren procedencia y vigencia histórica, y verifiquen cobertura, errores y ausencia de fallback. Requiere autorización.
