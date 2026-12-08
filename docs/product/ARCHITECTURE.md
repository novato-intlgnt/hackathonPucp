# Arquitectura y auditoría del repositorio

F05.1 agrega apertura local con shell precacheado y copias explícitas en IndexedDB. P02, P03 y SQLite siguen detrás del proxy. [Arquitectura offline](frontend/phases/F05_1_offline.md)

## Inventario P00

| Ubicación | Hallazgo y destino |
|---|---|
| `app/` | `gfs_forecast.py` consulta Open-Meteo en vivo e histórico, convierte °C a K y dirección/velocidad a U/V. Útil como referencia de adquisición. Su caché por edad y ruta carece de identidad del ciclo; revisar correspondencia de puntos, tiempos por lote, valores nulos y continuidad. `make_windows` y `ejemplo_producto.py` son del starter. El ejemplo interpola y corrige T por altura con DEM; sirve de control de demostración. |
| `src/hackathonpucp/` | Reusar validadores, grillas, ventanas y normalización en `pipeline.py`, arquitectura propia en `ral.py` y modelos de `neural_models.py`. Mantener el orden físico y el procesamiento congelado. |
| `train/` | Starter, notebooks de EDA, entregas 08B/08C, reproducción M03 y CSV histórico de predicciones. Se conservan como evidencia. |
| `models/` | `modelo.pt` del starter según README y archivo README. Los pesos y estados definitivos de la mezcla viven en varias rutas locales. |
| `experiments/` | Runners, recetas, registro y exportación competitiva. Fuente de paridad y linaje. La API de producto necesita entrada por bloque, independiente del runner. |
| `data/` | `train.npz`, `test.npz`, `static.npz`, `sample_submission.csv` presentes. Y de train es WRF, test carece de Y y sample es plantilla. |
| Dependencias | `requirements.txt` trae NumPy, pandas, Matplotlib, requests, Torch y Jupyter. `pyproject.toml` fija Python ≥3.15 y otros mínimos y omite requests. P01 debe registrar un entorno reproducible de inferencia y acotar dependencias del servicio sin cambiar el de competición. |

## Implementación P01

`app/weather_engine.py` reúne contratos, proveedor de replay, registro, verificación de manifiestos, adaptador físico, almacén NPZ y servicio local. `app/weather_sources.py` adquiere GFS de Open-Meteo para cotejo. Las funciones científicas comparten código con los runners de regresión. El consumidor local selecciona la receta por configuración o con `--model`. [Registro P01](phases/P01_weather_engine.md)

## Monolito modular

P02 implementa el borde local de lectura con biblioteca estándar y NumPy. El NPZ que materializa `FieldStore` se verifica y carga una vez en memoria. La serialización y las consultas espaciales están en `app/weather_api.py`. FastAPI y Pydantic siguen como propuesta para un borde de despliegue posterior. [P02](phases/P02_weather_service.md)

El frontend consume el contrato HTTP y sus fixtures explícitos. El backend valida entradas, expone procedencia y disponibilidad y adapta los campos físicos del núcleo científico independiente. La interfaz usa campos, unidades y geometría del contrato, con independencia de la arquitectura neuronal. Un fallo del servicio se muestra como tal y la simulación requiere activación explícita.

Distinguir el origen y la vigencia de datos históricos, predicciones experimentales y pronósticos operativos. El replay privado conserva su identidad y linaje. La aceptación operativa requiere evidencia por modo, compatibilidad GFS, transferencia Z06 y permisos aplicables. Los cambios de modelo requieren regresión física y de contrato. La IA neurosimbólica requiere justificación científica o funcional verificable.

```text
Adquisición GFS / replay / demo → bloque validado e inmutable
                               → servicio meteorológico → adaptador WeatherPredictor
                               → almacén de campos → consultas espaciales → HTTP P02
Dominio ganadero y territorial → SQLite v2 local → HTTP P09
API → React / TypeScript / Vite / Leaflet → PWA e IndexedDB
```

Núcleo científico propio NumPy/PyTorch. Los adaptadores locales HTTP y SQLite de P08 se mantienen independientes de P02. FastAPI y Pydantic siguen como candidatos para un futuro borde compartido. Shapely/GEOS valida Polygon en P09. PyProj queda como candidato si se justifican métricas. PostgreSQL y PostGIS quedan sujetos a necesidades demostradas de concurrencia y consulta espacial. Capacitor y las opciones de autenticación y sincronización quedan sujetos al piloto. [Decisiones de P08](phases/P08_livestock_domain.md)

Cachear adquisición por modo, proveedor, ciclo o snapshot, cobertura, grilla y huella del bloque. Cachear inferencia por huella del bloque y contexto, grilla, versión/hash del manifiesto y política de inferencia. Un trabajo por clave en vuelo dentro del proceso, con caché reconsultada antes de ejecutar, espera compartida, publicación atómica al terminar y liberación de la clave tras error. Si se añaden procesos, se requiere coordinación compartida antes de prometer la misma garantía. Consultas espaciales leen campos ya materializados. Los clientes guardan plan, procedencia y caducidad. La cola offline usa ID de operación estable, revisión base y deduplicación transaccional.

Referencia conceptual BurrosMX app-fusion, registrada como app/fusion en 08C. Los patrones adoptados tendrán implementación propia. La revisión pública del commit archivado quedó inaccesible en P00. Aplican las restricciones 7c/7d. Código, pesos, interfaz y artefactos de otros equipos se mantienen fuera de la implementación. [Referencia registrada](../phases/08c/01_architecture_redesign.md) · [Fuentes y permisos](DATA_SOURCES.md)

P09 usa un repositorio SQLite con claves foráneas, recibos transaccionales y una migración v1→v2. Shapely/GEOS se carga al escribir Polygon con el perfil geoespacial. La recomendación I02 es un proxy loopback con prefijos separados y validación de origen en ambos bordes. [Implementación y alternativas](phases/P09_livestock_persistence.md)

## I02 · Origen común local

Vite en loopback sirve la interfaz, encamina `/api/*` a P02 y traduce `/domain-api/v1/*` a `/api/v1/*` de P09. Los dos servicios conservan sus contratos y ciclos de vida independientes. P09 mantiene SQLite y el perfil opcional Polygon. [Configuración y pruebas](phases/I02_livestock_integration.md)

P03 usa adaptadores internos sobre SQLite y el lector P02 residente en el listener de dominio. El motor depende de arrays y proyecciones de entrada. Las lecturas P02 y las rutas P09 mantienen independencia funcional. [Arquitectura y alcance](phases/P03_planning_engine.md)

F04 consume P03 desde el listener de dominio I02. El proxy aplica 32 KiB exclusivamente a los POST de planificación. P02 se consulta de forma independiente para horas y grilla. [F04](frontend/phases/F04_planning_workspace.md)

I03 verifica frontend compilado, P02 y dominio en loopback y la migración de SQLite v3 a v4 para listar planes por rebaño. El proxy transporta gzip negociado y conserva los prefijos y cabeceras de privacidad. [Integración I03](phases/I03_planning_integration.md)
