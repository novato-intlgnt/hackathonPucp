# 22. Evolución de modelos y validación incremental

El servicio consume `WeatherPredictor.predict(WeatherBlock, target_times)` y entrega `WeatherPrediction`. Cada adaptador traduce los campos físicos al contrato nativo del modelo y reconstruye la salida física. El registro identifica cada revisión mediante `modelo@versión`. Los consumidores siguen usando el contrato meteorológico publicado. [Contrato meteorológico](WEATHER_CONTRACT.md)

`M03@1` es la selección histórica y `M02@1` está disponible para reversión. La autorización histórica inicial refleja el replay privado comprobado en P01 y sigue sujeta a revisión del equipo. `M00@1` queda registrado como referencia con acceso de evaluación. Demostración y operación requieren aprobaciones propias. [Evidencia P01](phases/P01_weather_engine.md)

## Registrar

1. Conservar la revisión anterior, sus artefactos, entorno y referencia. Elegir un identificador nuevo e inmutable. Clasificar el cambio según la matriz de abajo.
2. Implementar o reutilizar una fábrica `módulo:fábrica` accesible en el entorno de la app. Recibe `(manifest, **paths)` y devuelve un predictor. El adaptador devuelve versión, hash canónico del manifiesto, huella del bloque y metadatos físicos. El código de la fábrica y sus dependencias locales deben figurar en el manifiesto. Usar solo fábricas y artefactos revisados localmente.
3. Guardar en un directorio privado un manifiesto JSON UTF-8 serializado con `weather_engine.canonical` y sin salto final. Incluir `schema`, `model`, `version`, `contract` (`weather-v1`), `inputs`, `artifacts`, `code_and_config`, entorno, operación temporal, receta y procedencia. Los tres mapas de huellas usan rutas relativas a `data/`, `.local-runs/` y al repositorio, respectivamente. Enumerar pesos, escalas, grillas, estática, referencias científicas, configuraciones, código y lockfile transitivos. Registrar unidades, orden de variables, orientación, composición y permisos. Cada adaptador verifica al cargar la compatibilidad del entorno y los auxiliares nativos.
4. Añadir la clave explícita a `models` en `experiments/configs/weather_models.json`, con `contract`, `adapter`, `manifest` (ruta desde el repositorio), `manifest_sha256` y `approvals: {}`. Reservar `active` para versiones aprobadas. Los alias son opcionales y la selección activa debe usar la identidad completa.

## Validar

Para el snapshot oficial, preparar un NPZ independiente de investigación con `times` ISO UTC, `fields`, `lats`, `lons` e `input_sha256`. Fijar su huella en `artifacts` y declarar `historical_reference: {"path": "...", "atol": 0}` en el manifiesto. Elegir y justificar la tolerancia antes de inferir. Ejecutar en PowerShell desde el repositorio con los montajes privados disponibles.

```powershell
$env:PYTHONPATH = 'experiments'
uv run --locked python -m unittest discover -s tests
uv run --locked python app/validate_weather_model.py MODELO@VERSION --out .local-runs/validacion-historica.json
```

El comando verifica dependencias, ejecuta el adaptador mediante el servicio, coteja contexto, ejes y valores contra la referencia propia, y registra error y segundos en un archivo nuevo. Para otros snapshots o modos, usar su proveedor y fixtures representativos a través de `WeatherService`. Completar la evidencia de las ocho puertas antes de aprobar:

| Puerta | Evidencia requerida |
|---|---|
| `integrity` | SHA-256 transitivos, carga limpia y entorno reproducible. |
| `contract` | Shape, grilla exacta, ejes, unidades, valores finitos, cobertura y metadatos. |
| `normalization_reconstruction` | Escalas congeladas, transformación inversa, baseline, residuo y clipping con casos límite. |
| `scientific_parity` | Tiempos, ejes y campos contra artefactos científicos de la misma revisión. Registrar tolerancia y error por variable. |
| `chronology` | Cutoffs de ajuste, ausencia de fuga, UTC válido frente a emisión, ventanas, huecos, ciclos y casos de 00 UTC. |
| `latency_memory` | Medir ejecución fría y caliente y pico RSS en el equipo objetivo, para tamaños previstos. Comparar con límites fijados antes de medir. |
| `operational_compatibility` | Adquisición, cadencia, frescura, cobertura y respuesta a datos ausentes según el modo. Para replay, verificar disponibilidad y etiquetado privado. Para live, aplicar las puertas GFS y transferencia vigentes. |
| `product_regression` | Escenarios de mapas, horarios Lima, disponibilidad y alertas aplicables. Validar comportamiento y cambios de decisión con casos revisados. |

La mejora de Skill público es evidencia competitiva. La aprobación requiere las puertas del modo y decisión explícita del equipo. M03 conserva su referencia congelada para detectar regresiones de M03.

| Tipo de cambio | Qué repetir | Evidencia reutilizable |
|---|---|---|
| 1. Pesos del ensemble | Integridad, paridad de composición, precisión cronológica del blend, operación final, perfil de la receta y escenarios. Probar orden, Z06, clipping y miembros faltantes. | Contrato, escalas y pruebas individuales de miembros intactos. |
| 2. Pesos entrenados bajo arquitectura existente | Puertas de cada miembro modificado, paridad de extremo a extremo, corte del entrenamiento, perfil y regresión de producto. | Fixtures y pruebas de esquema, proveedor y miembros sin cambios. Reutilizar normalización solo si sus parámetros y dependencias coinciden. |
| 3. Arquitectura nueva con contrato vigente | Ocho puertas sobre adaptador y arquitectura, carga limpia, y suite de integración del servicio. | Pruebas del proveedor y consumidores si su contrato y sus dependencias coinciden. |
| 4. Contrato de datos o requisitos temporales nuevos | Versionar contrato. Repetir ocho puertas, pruebas de proveedores, consumidores, coexistencia, migración y reversión. Añadir fixtures de ventanas, huecos y ciclos nuevos. | Componentes que queden fuera del cambio transitivo. El registro actual rechaza contratos distintos de `weather-v1` hasta que el servicio soporte su versión. |

Registrar por control la versión de la prueba y sus fixtures, huellas del componente y dependencias transitivas, contrato, entorno relevante y resultado. Al revisar una actualización, reutilizar el informe anterior solo donde coincidan esas huellas y el alcance del modo. Si cambia una dependencia, repetir esa prueba y las de sus consumidores transitivos. Repetir siempre las comprobaciones integradas de la revisión candidata. Esta decisión de reutilización se registra en el informe de validación.

## Aprobar, activar y revertir

1. Tras la revisión, generar un informe privado por modo con `model` (identidad completa), `mode` (`historical`, `demo` o `live`), `manifest_sha256`, `checks` (las ocho claves con valor `pass`) y `evidence` (las mismas ocho claves, cada una con un mapa no vacío de ruta relativa al repositorio a SHA-256). Conservar quién aprobó, cuándo y los límites y resultados usados. El informe parcial de la CLI es evidencia de tres puertas.
2. Agregar a `approvals[modo]` de la versión revisada `{"report":"ruta privada","sha256":"huella del informe"}`. La carga comprueba informe, evidencias, manifiesto e identidad. Configurar `active[modo]` con la versión completa y recargar el servicio. Para replay, probar primero con `uv run --locked python app/pastoreo_andino.py --model MODELO@VERSION --out .local-runs/replay-version` y después ejecutar sin `--model` para comprobar la selección activa.
3. Para revertir, elegir la identidad anterior con aprobación en el mismo modo, cambiar `active[modo]`, recargar y repetir el smoke test del modo en un directorio nuevo. Para replay, el destino de respaldo inicial es `M02@1`. Conservar salidas, artefactos y evidencia de ambas versiones.

`FieldStore` identifica resultados por el hash de los metadatos que incluyen modelo, versión, manifiesto, contexto del bloque y tiempos objetivo. Persiste de forma atómica. El replay de la app guarda esas identidades en el NPZ y coteja la huella del archivo al renderizar una hora desde caché. Mantener cada replay en su propio directorio.
