# MichiqÑan · tokenPanik

**El camino del pastor.** MichiqÑan reúne meteorología histórica experimental, planificación y gestión ganadera en una aplicación de inteligencia de campo andina. Proyecto del Hackathon IA PUCP 2026. Convierte campos GFS de unos 27 km en estimaciones sobre la grilla WRF de unos 3 km para la Cordillera Blanca.

[Preparar y ejecutar la demostración con replay y datos sintéticos](docs/product/DEMO_HACKATHON.md)

| Modelo | Skill público comunicado |
|---|---:|
| **M03 · entrega competitiva** | **0.49238** |
| M02 · respaldo eficiente | 0.49212 |

M03 combina SK02, C02 y C03 con pesos de 75 %, 12,5 % y 12,5 %. Z06 reemplaza el campo a 00 UTC. [Ficha de modelo](docs/MODEL_CARD.md) · [Metodología](docs/METHODOLOGY.md) · [Resultados públicos](experiments/submissions.json)

## Empezar

1. Desde un clon autorizado, ejecutar `uv sync --locked`.
2. Descargar los NPZ oficiales y la plantilla desde Kaggle. Aprovisionar los bundles privados con el custodio del equipo. [Contrato](docs/DATA_CONTRACT.md) · [Rutas y verificación](docs/REPRODUCIBILITY.md)
3. Ejecutar la inferencia con `uv run --locked python experiments/phase08c_production.py B --replay --out .local-runs/replay-m03`.
4. Ejecutar `uv run --locked python -m unittest discover -s tests -v`.

[Comandos de Pastoreo Andino, instalación y reconstrucción](docs/REPRODUCIBILITY.md) · [Reporte del producto](REPORTE_PRODUCTO.md)

Para entrenar M03 a partir del dataset oficial, sigue la [guía de ejecución](docs/GUIA_EJECUCION_M03.md).

## Construcción y organización

- `src/hackathonpucp/` contiene el núcleo de datos y modelos. `experiments/` conserva runners, configuración congelada y el [registro experimental](experiments/registry.csv). [Arquitectura](docs/ARCHITECTURE.md)
- `train/` contiene el [notebook de entrenamiento M03](train/submission_notebook.ipynb), el [notebook de inferencia](train/kaggle_submission_phase08c.ipynb) y los notebooks históricos.
- `app/` contiene el replay Pastoreo Andino y el starter separado. `data/` y `models/` describen el aprovisionamiento privado.
- `docs/` contiene el [checklist de entrega](docs/DELIVERY.md), el [archivo científico por fase](docs/research/README.md) y las [referencias](docs/research/REFERENCES.md).

El modelo aproxima WRF. El reajuste integral, la compatibilidad de Open-Meteo, la portabilidad fuera del entorno CPU verificado y los permisos para distribuir derivados siguen pendientes.

**Equipo:** tokenPanik. Integrantes pendientes de confirmación. [Convocatoria DSC PUCP](https://luma.com/rdg0awcq)
