# Reproducibilidad

## Instalar

Desde la raíz de un clon autorizado, con uv instalado.

```console
uv sync --locked
uv run --locked python -m unittest discover -s tests -v
```

Entorno de paridad observado en Windows CPU: Python 3.15.2, NumPy 2.5.5, pandas 3.1.1, PyTorch 2.15.0+cpu, matplotlib 3.11.2 y Jupyter 1.1.1. `uv.lock` fija las versiones resueltas. El replay usa CPU; en Linux hay que verificar la variante de PyTorch y repetir los hashes antes de certificar paridad. `requirements.txt` conserva la instalación flexible del starter, incluido requests para su adaptador. Las instalaciones GPU y los kernels Kaggle/Colab requieren comprobación aparte de versiones, ruedas compatibles y resultados. Instalar un kernel compatible antes de ejecutar cualquier notebook que use otro intérprete.

## Preparar archivos

Descargar `train.npz`, `test.npz`, `static.npz` y `sample_submission.csv` desde la pestaña Data de la competencia y colocarlos bajo `data/`. Conseguir los bundles del custodio del equipo con autorización. Conservar su árbol relativo bajo `.local-runs/` y cotejar las huellas con el manifiesto privado de respaldo. El runner verifica las entradas, el manifiesto de producción, los bundles al cargarlos y el SHA-256 final. [Rutas de bundles](product/MODEL_INTEGRATION.md)

## Inferencia y producto

Usar un directorio de salida nuevo en cada replay. B corresponde a M03 y C a M02.

```console
uv run --locked python experiments/phase08c_production.py B --replay --out .local-runs/replay-m03
uv run --locked python experiments/phase08c_production.py C --replay --out .local-runs/replay-m02
```

La CLI admite `--data` y `--runs`. Produce el CSV y `validation.json`. La [interfaz de notebook](../train/kaggle_submission_phase08c.ipynb) llama al mismo replay. Configurar las rutas según los montajes privados para reconstruir SK02 y el modelo final desde bundles.

Para el producto en PowerShell, usar `$env:PYTHONPATH = 'experiments'`. En bash, anteponer `PYTHONPATH=experiments` a las dos invocaciones.

```console
uv run --locked python app/pastoreo_andino.py --out .local-runs/pastoreo-replay
uv run --locked python app/pastoreo_andino.py --out .local-runs/pastoreo-replay --cached --time 2024070203
```

Abrir `pastoreo-andino.png`. La etiqueta indica reconstrucción histórica y la hora se muestra en Lima.

El aplicativo usa el núcleo físico P01. La selección histórica está en `experiments/configs/weather_models.json` y admite `--model M02@1`. La salida del aplicativo contiene NPZ, manifiesto, caché y mapa. La exportación de CSV permanece en el comando competitivo. [Registro, validación y reversión](product/MODEL_EVOLUTION.md)

## Entrenamiento

Para partir del dataset oficial en una máquina nueva, sigue la [guía de ejecución de M03](GUIA_EJECUCION_M03.md).

Solo con presupuesto y aprobación explícitos. Abrir [el notebook oficial](../train/submission_notebook.ipynb) con el entorno instalado o ejecutar el mismo runner.

```console
uv run --locked python experiments/phase08c_m03_reproduction.py --data data --out .local-runs/reajuste-m03
```

El runner reconstruye redes, escalas, estadísticos, SK02, C02, C03 y Z06; exporta un CSV, registra la comparación con el hash congelado y genera un manifiesto SHA-256. La ejecución integral fue detenida anteriormente. La construcción completa y la portabilidad Kaggle/Colab siguen pendientes. [Recetas y costos](phases/08c/09_final_competitive_sprint.md)
