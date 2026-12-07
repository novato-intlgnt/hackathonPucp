# Guía de ejecución del modelo M03

Para ejecutar M03 en otra máquina necesitas el repositorio, un entorno compatible y los cuatro archivos del dataset oficial. El entrenamiento reconstruye los pesos y auxiliares en CPU a partir de esos archivos. Está pendiente verificar el entrenamiento completo en un clon limpio. Ejecuta los comandos desde la raíz del repositorio.

## 1  Preparar el entorno y los datos

```console
uv sync --locked
uv run --locked python -m unittest discover -s tests -v
```

Instala uv y usa una máquina con Python 3.15 y paquetes compatibles con `uv.lock`. Se verificó la instalación y el replay en Windows con Python 3.15.2 y PyTorch 2.15.0 CPU. Descarga el dataset oficial desde la pestaña Data de Kaggle con acceso autorizado o usa la copia compartida si conserva las huellas originales. Coloca estos cuatro archivos directamente en `data/`.

- `train.npz`  ·  GFS, objetivos WRF y horas UTC para el ajuste.

- `test.npz`  ·  GFS y horas UTC para contexto e inferencia.

- `static.npz`  ·  Relieve y coordenadas de las dos grillas.

- `sample_submission.csv`  ·  Plantilla que fija IDs, orden y columnas.

El runner compara las cuatro huellas al arrancar. Si detecta una diferencia, revisa la versión descargada y la carpeta indicada en `--data`.

## 2  Entrenar y producir el CSV

```console
uv run --locked python experiments/phase08c_m03_reproduction.py --data data --out .local-runs/reajuste-m03
```

El directorio indicado en `--out` debe ser nuevo.

Alternativa en Jupyter: abre `train/submission_notebook.ipynb` y ejecuta las celdas con el kernel del entorno instalado. `M03_DATA` permite definir la carpeta de entrada y `M03_REPRODUCTION_OUT`, la salida.

El runner procesa los NPZ, ajusta redes y estadísticos base, entrena W01/W02, reconstruye SK02 y ajusta C02/C03 y Z06. Luego predice el test y exporta. El costo histórico estimado es 16,6 h CPU. El reajuste integral todavía requiere presupuesto, autorización y una corrida limpia de verificación.

## 3  Revisar y guardar las salidas

- base/ y wind/  ·  Pesos, configuración y auxiliares de las redes que componen SK02.

- sk02/  ·  Referencias y estadísticos Kernel Ridge, CSV de control y reportes.

- C02/ y C03/  ·  `model.pt`, `model_config.json`, `processing.npz` y evidencia de ajuste.

- `Z06.npz` y `Z06.json`  ·  Coeficientes Ridge y huella de verificación.

- `submission.csv`  ·  Predicciones competitivas en el orden oficial de la plantilla.

- `validation.json` y `manifest.sha256`  ·  Validación del CSV y huellas de las salidas.

Conserva los pesos junto con configuraciones, normalizaciones, climatologías y referencias. El campo `matches_frozen_csv` de `validation.json` indica si el CSV coincide byte a byte con la referencia. Para verificar la huella en PowerShell:

```console
Get-FileHash .local-runs/reajuste-m03/submission.csv
```

SHA-256 del CSV congelado de referencia. El reajuste registra la coincidencia en `matches_frozen_csv`. La igualdad byte a byte tras entrenar en otra máquina queda por verificar.

`646bcebc54733bfe8143af3d9c8c6d9b1c10ea3c2aad9e0422f0b22c3f2cf1fd`

## 4  Replay opcional con bundles congelados

Restaura del respaldo autorizado las rutas de producción SK02 y 08C bajo .local-runs/ según docs/product/MODEL_INTEGRATION.md. Mantén los cuatro archivos oficiales en data/. El comando verifica los paquetes y escribe `m03-regression.csv` y `validation.json` en una salida nueva.

```console
uv run --locked python experiments/phase08c_production.py B --replay --out .local-runs/replay-m03
```

El notebook `train/kaggle_submission_phase08c.ipynb` llama al mismo replay con rutas configurables.

El replay se verificó en CPU local. La ejecución hospedada y la publicación de auxiliares requieren validación y permisos. Conserva los NPZ oficiales, los CSV y los derivados en almacenamiento privado.

## Referencias

- [Reproducibilidad](REPRODUCIBILITY.md)
- [Informe de entrega](DELIVERY.md)
- [Runner de entrenamiento](../experiments/phase08c_m03_reproduction.py)
