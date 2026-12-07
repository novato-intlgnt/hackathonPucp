# P01 · Núcleo meteorológico y adquisición GFS

**Implementación local verificada para replay privado. Puerta operacional pendiente.** P00 quedó habilitado para avanzar y su auditoría se conserva como evidencia. La investigación 00–08C permanece como linaje de las recetas y los controles.

## Núcleo y selección

- `WeatherBlock` representa GFS físico `N × 17 × 13 × 4`, con ejes, orientación, horas UTC, huecos, identidad, modo, emisión, ciclo y horizonte cuando existen, y huella del bloque. Valida orden, grilla, finitud, límites de RH y temperatura absoluta.
- `WeatherPrediction` lleva campos físicos `M × 70 × 35 × 4`, ejes WRF, horas, cobertura, advertencias, vigencia, estado operacional y huellas de entrada y manifiesto. RH/T/U/V se conservan en %, K, m/s y m/s. Grilla GFS norte→sur, WRF sur→norte y longitud oeste→este en ambas.
- `WeatherPredictor` permite seleccionar receta por configuración. M03 (0.49238) es el candidato provisional, M02 (0.49212) la alternativa de menor costo y M00 (SK02 + Z06) la referencia. Los valores son skill público comunicado respecto a WRF. La precisión frente a observaciones requiere validación de campo.
- La instancia recarga los pesos y estadísticos una vez, reconstruye el snapshot oficial con la política congelada y conserva el resultado en memoria. Los objetivos se solicitan en ISO 8601 UTC y deben pertenecer a las 264 horas elegibles del snapshot. El servicio local materializa resultados NPZ mediante escritura atómica.
- La mezcla conserva acumulación float64 y orden de miembros. Z06 reemplaza los cuatro campos a la hora válida 00 UTC antes del clipping final de RH. La vista transforma K a °C y deriva rapidez fuera del núcleo.

## Manifiestos y referencias

| Dependencia | Fuente y verificación |
|---|---|
| Entradas oficiales | Pines de 08B. El producto abre X/times de train y test y la estática con DEM y ejes. El cuarto archivo, la plantilla, se usa en regresión competitiva. |
| SK02 · cinco bundles base | Pines `b_hashes` de 08B v2 para E04, calibrated, dilated, unet y statistical. `statistics.npz` aporta climatologías y grilla, fechas, EOF y coeficientes Ridge, media y targets del Kernel original. |
| SK02 · W01/W02 | Pines del respaldo privado de entrega para configuración, pesos, procesamiento, entrenamiento y curva. |
| SK02 · Kernel half15 | Pines de `sk02.npz`, política e informe del respaldo privado. Contiene fechas, grilla, climatologías half15, media y targets Kernel. |
| Ridge y Kernel · referencia común | X y times de las 2.935 horas del train oficial. La normalización de características usa solo esas filas, con lags UTC exactos `[2,1,0]`, máscara y hora cíclica. La consulta se concatena cronológicamente detrás de la referencia. |
| C02/C03 y Z06 | Manifiesto congelado 08C autenticado por el pin de producción. M03 abre C02/C03 y M02 abre C03. Ambos cargan sus procesamientos y Z06 con su informe. Z06 usa los 20 predictores de esquina congelados. |
| Código y entorno | Inventario transitivo de código y configuraciones en `experiments/configs/product_weather.json`, `uv.lock` y `pyproject.toml`. El manifiesto por candidato registra sus SHA-256, versiones efectivas de Python/NumPy/pandas/Torch, receta, política temporal, orden de operaciones, procedencia y permisos pendientes de redistribución. |

Una dependencia ausente o con huella incompatible detiene la carga. Los manifiestos generados y los campos se guardan localmente. Las tablas de pesos y los checkpoints siguen bajo sus custodios originales.

## Evidencia

- P00 registró 32 huellas de producción, cuatro entradas oficiales, siete bundles SK02, reconstrucción M02/M03 desde miembros archivados, inferencia Z06 y paridad con los CSV. La evidencia posterior de 68,38 s se verificó en el código y los archivos locales. El NPZ histórico tiene SHA-256 `2f0a711c9570049b8d9939009c160a4d726f846d969bed3c17b21e9686709006`. [Consolidación 08C](../../phases/08c/10_delivery_consolidation.md#verificación-local-del-producto)
- El adaptador reconstruyó los dos candidatos con 264 horas y 646.800 pares hora–celda cada uno. Ambos coincidieron exactamente con la mezcla independiente de campos físicos archivados y Z06 recargado (máximo absoluto 0). M03 igualó además el array histórico del producto. Los arrays reprodujeron ambos CSV congelados al pasar por el exportador de regresión.

| Modelo | SHA-256 del CSV reproducido |
|---|---|
| M03 | `646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd` |
| M02 | `a70a1fcbc93816138abb0410e7e7f5c72a7f72228dd456be074812bc68398463` |

- Se verificaron los runners competitivos B y C y la CLI de M03 en frío y con una segunda hora desde caché. La suite pasó 30 pruebas. Los controles P01 cubren unidades, ejes, huecos, tiempos por celda, metadatos desconocidos, rechazo de otro snapshot, huellas incompatibles y escritura de campos.
- Manifiestos del árbol P01 en `.local-runs/pastoreo-andino/p01-manifests/`. M03 `148237099e5fec9761c1305889812495eaa9969289e5899bb2830351bd81ec4b`. M02 `cf968fb12c09b6b458495cc8e3f8f322d0de77b66b22fdf6b06480593b9281ea`.
- Evidencia privada bajo `.local-runs/pastoreo-andino/p01-parity/`, `.local-runs/pastoreo-andino/p01-cli/` y los replays competitivos `.local-runs/p01-competitive-{B,C}-checked/`. Entorno CPU Windows, Python 3.15.2, NumPy 2.5.5, pandas 3.1.1 y PyTorch 2.15.0+cpu. Graphify actualizado.

## Adquisición y dictamen

Open-Meteo se usa para adquisición y cotejo. El adaptador solicita NCEP GFS025, celda más cercana, elevación desactivada, RH/T a 2 m y viento a 10 m. Verifica coordenadas devueltas, unidades, tiempos UTC por punto y cobertura de cada lote. Convierte °C a K y rapidez/dirección meteorológica a U/V. Los campos de emisión, ciclo y plazos permanecen vacíos cuando el proveedor carece de ellos. [Documentación GFS](https://open-meteo.com/en/docs/gfs-api) · [Catálogo GFS025](https://github.com/open-meteo/open-data)

La sonda del 7 de diciembre de 2026 con `gfs_global` solicitó `(-7.25, -79)` y recibió `(-7.2046814, -78.984375)` para 15–17 UTC. La prueba confirma que la grilla de puntos solicitada por el starter no certifica las celdas nativas.

Con `ncep_gfs025`, las dos celdas de la sonda devolvieron los centros solicitados `(-7.25, -79)` y `(-7.25, -78.75)`. Para el mismo tramo, las variables llegaron nulas y las unidades como `undefined`. El proveedor rechazó el primer lote tanto en vivo como para el 2 de julio de 2024 por unidades inesperadas. Las pruebas con respuestas sintéticas verificaron la adquisición y validación de las 221 celdas. Queda pendiente obtener un bloque real completo y parearlo con la referencia del reto.

La inferencia con GFS externo queda bloqueada hasta obtener el linaje de los insumos del reto y validar parejas por ciclo, hora válida, nivel, plazo y régimen 00 UTC. Siguen pendientes el cotejo autenticado de la versión oficial, permisos de distribución, validación meteorológica de campo y acuerdos comunitarios. [Puertas de validación](../VALIDATION.md) · [Fuentes y permisos](../DATA_SOURCES.md)
