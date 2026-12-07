# Arquitectura de entrega

| Ruta | Responsabilidad |
|---|---|
| `src/hackathonpucp/` | Contrato, interpolación, ventanas, entrenamiento residual, RAL y exportación |
| `experiments/phase08c_production.py` | Replay desde bundles y exportación de producción |
| `experiments/phase08c_m03_reproduction.py` | Reajuste completo desde datos oficiales |
| `experiments/configs/production.json` | Composición y huellas congeladas A/B/C |
| `experiments/configs/` | Estadísticos, variantes, pesos SK02 y parámetros históricos |
| `train/` | Notebook de entrenamiento, notebook de inferencia y archivos históricos |
| `app/pastoreo_andino.py` | Caché verificada y mapas del replay. Consume el mismo runner de inferencia que la CLI |
| `app/gfs_forecast.py`, `app/ejemplo_producto.py` | Adaptador y demostración del starter, separados del replay M03 |
| `tests/` | Contrato, geometría, canales, redes, política y exportación |
| `data/`, `models/`, `.local-runs/` | Instrucciones de aprovisionamiento y almacenamiento privado |
| `docs/phases/`, `docs/research/` | Archivo científico indexado |

La cadena exacta se describe en [Metodología](METHODOLOGY.md). Los runners quedan con sus nombres históricos porque la inferencia, los notebooks y los informes comparten dependencias y rutas.
