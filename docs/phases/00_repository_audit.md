# Fase 00 — Auditoría del repositorio

**Estado: COMPLETE.** Inventario del 1 de diciembre de 2026 y cierre técnico autorizado. La fase 01 requiere autorización independiente.

## Alcance y criterio de aceptación

Sin dependencias de fases anteriores. Hipótesis de trabajo: el checkout contiene el starter, sus entradas locales y un entorno capaz de importar sus dependencias. Controles de solo lectura sobre Git, inventario, sintaxis e imports. El criterio de aceptación es registrar rutas y tamaños, versiones, comandos reproducibles y bloqueadores. Las métricas de esta fase son de inventario y ejecución básica. El cierre comprueba además la excepción de Git, el aislamiento de salidas y la ejecución de un kernel local.

## Repositorio y archivos

- `main` y la referencia local `origin/main` apuntan a `99a4111524b3e09f5d66524feba6d7b8ed2934ca`. El remoto configurado es `novato-intlgnt/hackathonPucp`. Sin consulta al remoto para comparar su punta actual.
- Git registra README, reporte de producto, requisitos, starter, dos módulos en `app/` y README de `data/` y `models/`. Al inicio ya estaban sin seguimiento `.codex/`, `.python-version`, `AGENTS.md`, `docs/`, `experiments/`, `models/modelo.pt`, `pyproject.toml`, `src/` y `uv.lock`.
- Al inicio, `.gitignore` cubría los NPZ y CSV locales y la `.venv`. La regla global `*.csv` también excluía `experiments/registry.csv`. En el cierre se añadió una excepción anclada a ese archivo y se excluyeron los formatos locales de checkpoints, archivos de datos adicionales, archivos ZIP, variantes de .env y el directorio de ejecuciones. El checkpoint existente queda ignorado. Su procedencia y permiso de publicación están pendientes.
- `.codex/hooks.json` referencia un ejecutable Graphify en una ruta absoluta local para Bash. La integración RTK falló con acceso denegado en comandos envueltos. `git.exe` y `rg.exe` funcionaron usando el ejecutable directo.

| Archivo presente | Bytes | Función según nombre y código |
|---|---:|---|
| `data/train.npz` | 109597845 | Entrada de entrenamiento con objetivos WRF |
| `data/test.npz` | 1367964 | Entrada GFS de test |
| `data/static.npz` | 10216 | Relieve y coordenadas |
| `data/sample_submission.csv` | 26347410 | Plantilla de Kaggle |
| `train/submission.csv` | 29612573 | Predicciones locales |
| `models/modelo.pt` | 579697 | Checkpoint local |

La presencia y el tamaño se comprobaron en disco. Procedencia, cotejo con Kaggle, contenido y correspondencia entre el checkpoint y el CSV quedan pendientes.

## Entorno y dependencias

- Windows 11 x64, compilación 26200, Intel Core i7-8650U, 8 procesadores lógicos, 15,9 GiB de RAM y 140,9 GiB libres en el volumen del proyecto. El registro muestra Intel UHD Graphics 620. `nvidia-smi` no estaba en PATH y las consultas WMI fueron denegadas.
- Python 3.15.2 en PATH y en `.venv`. `.python-version` fija 3.15, `pyproject.toml` y `uv.lock` requieren 3.15 o superior. uv 0.13.10. El Python en PATH carece de pandas, matplotlib, requests, torch y Jupyter completo. La `.venv` de uv carece de pip.
- La `.venv` contiene NumPy 2.5.5, pandas 3.1.1, Matplotlib 3.11.2, requests 2.34.2, PyTorch 2.15.0+cpu, Jupyter 1.1.1 e ipykernel 7.4.0. Imports científicos y operación mínima en PyTorch correctos. `torch.cuda.is_available()` dio `False` y `torch.version.cuda` dio `None`. Sin CLI `kaggle` en PATH.
- `requirements.txt` declara mínimos de NumPy, pandas, Matplotlib, requests, torch y Jupyter. `pyproject.toml` declara mínimos distintos y omite requests como dependencia directa, aunque `app/gfs_forecast.py` lo importa y el lock lo trae transitivamente. Queda pendiente definir la vía reproducible de instalación y contrastar la versión Python con el runtime elegido en Kaggle o Colab.
- Jupyter CLI intentó crear `~/.jupyter` y recibió acceso denegado por el entorno. La búsqueda directa mediante `jupyter_client` sí localizó el kernel `python3` dentro de `.venv`. La prueba de cierre confirmó que la CLI y la ejecución local funcionan con directorios escribibles. Ver procedimiento y límites más abajo.

## Starter y puntos para seguimiento

- `train/starter_notebook.ipynb` coincide con HEAD. SHA-256 `53F8A287EDC857071BD22A4DA33B8CD390B68AEE32A416C874B1FCD89EE52971`. Sus siete celdas de código carecen de salidas y contadores de ejecución guardados. Todas compilaron, igual que los dos módulos de `app/`.
- CNN residual sobre climatología por hora, con DEM, coordenadas y tres horas GFS. Usa semilla 0, corte `2024061600`, 25 épocas o 2 con `QUICK=1`. El ~0,40 es una referencia del starter. Rendimiento local pendiente de reproducción.
- La validación del starter calcula su denominador climatológico en la validación local y usa todas las horas. Contrastar en fase 04 con `docs/DATA_CONTRACT.md`, que documenta denominadores fijos y evaluación cada tres horas. El checkpoint depende además de la grilla, DEM y estadísticas externas al `state_dict`.
- `find()` elige la primera coincidencia. Una ejecución desde `train/` puede sobrescribir `train/submission.csv` y `models/modelo.pt`. Antes de reproducir, usar una ruta de ejecución con salidas aisladas y verificar la ruta de cada entrada.
- Las ventanas del starter buscan lags por timestamp y repiten la hora actual cuando faltan. `app/gfs_forecast.py` usa posiciones y puede cruzar huecos. `app/ejemplo_producto.py` interpola la hora actual y aplica una corrección térmica de 6,5 K/km con DEM suavizado. Revisar paridad de entradas antes de integrar pesos en el producto.

## Restricciones y bloqueadores

- Según el [README](../../README.md), Kaggle usa exclusivamente la data oficial y Open-Meteo se reserva al producto. Se mantiene la restricción de AGENTS.md sobre uso de datos externos, preservación de originales y publicación de datos o derivados, a la espera de las bases completas.
- Se intentó acceder a [Rules](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/rules), [Data](https://www.kaggle.com/competitions/hackathon-ia-pucp-2026/data) y al [enlace de bases difundido por DSC PUCP](https://lnkd.in/gBskH3Qn). No se recuperó el contenido. La convocatoria de DSC PUCP confirma el 7 de diciembre para inscripción, el 8 para entregas y el 12 para la final. Falta cotejar con bases, guía y Kaggle la fórmula, horas evaluadas, límites de envíos, horario exacto de cierre y condiciones de distribución de pesos y estadísticas. [Convocatoria de DSC PUCP republicada en LinkedIn](https://pe.linkedin.com/in/jacob-herrera-fuentes-78117934a).
- Tras revisión y autorización, fase 01 debe verificar origen y hashes de las entradas, claves, shapes, dtypes, tiempos, grillas, calidad e IDs. Congelar los cortes antes del EDA. La sección de validación del starter se reserva como referencia para fase 04. Producto aplazado.

## Comandos y pruebas

- `git.exe status --short --ignored`, `git.exe ls-files`, `git.exe rev-parse HEAD origin/main`, `git.exe check-ignore -v` sobre datos, registro y checkpoint, y `git.exe diff --exit-code HEAD -- train/starter_notebook.ipynb`.
- `rg.exe --files --hidden --no-ignore -g '!**/.git/**' -g '!**/.venv/**'`, `Get-Item` para tamaños y `Get-FileHash train/starter_notebook.ipynb`.
- `uv.exe --version`, `python -V`, `.venv/Scripts/python.exe -V`, consulta de paquetes con `pip list` en PATH e `importlib.metadata` en la venv. Prueba de imports y tensor con `torch.ones(1)+1`. Hardware consultado por Python (`platform`, `os`, `psutil`, `shutil`) y registro de Windows.
- JSON del notebook y `compile(..., "exec")` sobre cada celda de código y los dos módulos. Inspección de kernels con `jupyter kernelspec list` y `KernelSpecManager().find_kernel_specs()`.

## Cierre controlado

**Fuentes oficiales.** Se volvieron a consultar Rules, Data, el enlace de las bases y la [página de inscripción](https://luma.com/rdg0awcq). Las cuatro consultas quedaron sin contenido accesible. La convocatoria pública coincide con el README en las fechas generales. La fórmula, el horario exacto y los permisos de distribución siguen pendientes de cotejo. Mantener las restricciones vigentes del proyecto hasta leer las fuentes. Este pendiente queda abierto tras el cierre técnico. [Convocatoria de DSC PUCP](https://pe.linkedin.com/in/jacob-herrera-fuentes-78117934a).

**Protección de predicciones y checkpoints.** Aplicar antes de la próxima ejecución autorizada del starter:

1. Inventariar `train/submission.csv` y `models/modelo.pt` y registrar SHA-256 con `Get-FileHash`. Copiarlos, conservando sus rutas relativas, a un directorio nuevo `.local-runs/backup-<id>/`. Comprobar que los hashes de las copias coinciden y abortar si falta una copia o hay una diferencia. Conservar las dos rutas originales. Para restaurar, copiar desde el respaldo a una ruta nueva y verificar el hash antes de considerar cualquier reemplazo.
2. Crear un directorio nuevo `.local-runs/<id>/` con `train/`, `data/` y `models/`. Copiar allí el notebook intacto y únicamente las cuatro entradas oficiales verificadas. La copia bajo `<id>/data/` permite que el starter encuentre las entradas mediante `../data`. Confirmar que el kernel tiene como directorio de trabajo `<id>/train/`, que las entradas resuelven dentro de `<id>/data/` y que las dos rutas de salida están libres antes de ejecutar celdas de escritura.
3. Con ese directorio de trabajo el starter escribe en `<id>/train/submission.csv` y `<id>/models/modelo.pt`. Usar un ID nuevo por ejecución, guardar las salidas allí y comparar los hashes originales al terminar. Revisar tamaños y contenido permitido antes de seleccionar archivos para Git. Las reglas de exclusión cubren los formatos y rutas indicados. Git no aplica un límite general de tamaño mediante `.gitignore`.

En esta sesión se verificaron las rutas del código y la exclusión en Git. El respaldo y la ejecución quedan para cuando se vaya a reproducir el starter. Los artefactos existentes permanecen en sus ubicaciones.

**Jupyter.** El fallo original fue `PermissionError [WinError 5]` al crear `~/.jupyter`. En un directorio temporal escribible dentro de `.venv` se crearon subdirectorios para `JUPYTER_CONFIG_DIR`, `JUPYTER_DATA_DIR`, `JUPYTER_RUNTIME_DIR` e `IPYTHONDIR`, y se asignaron esas variables solo al proceso de prueba y sus hijos. Con ese entorno, `.venv/Scripts/jupyter.exe kernelspec list` listó `python3` y `nbclient.NotebookClient(..., kernel_name="python3", timeout=30).execute(cwd=...)` ejecutó una celda sintética y devolvió `kernel-ok`. Para repetir, usar cuatro subdirectorios escribibles por sesión de trabajo, por ejemplo bajo `.local-runs/<id>/jupyter/`, y configurar las variables en la misma sesión antes de lanzar Jupyter o nbclient. El permiso del perfil no bloquea la fase 01 ni la ejecución local de celdas con esa configuración. Pendientes el arranque interactivo y la reproducción completa del starter.

**Comprobación de Git.** `git check-ignore -v --no-index` mostró la excepción exclusiva para el registro y confirmó las exclusiones de datos, predicciones, checkpoints, archivos de entorno y salidas aisladas. El registro queda elegible para seguimiento. El cierre no modifica el índice ni ejecuta experimentos. Próxima acción: esperar autorización para fase 01.
