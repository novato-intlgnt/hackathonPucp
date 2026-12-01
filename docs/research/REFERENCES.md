# Referencias y límites de evidencia

## 14. Referencias y grado de evidencia

Fuentes del contrato: capturas de Overview/Data/Evaluation de Kaggle aportadas por el equipo, notebook oficial adjunto y [README del repositorio](https://github.com/novato-intlgnt/hackathonPucp/blob/main/README.md). Confirmar reglas completas y guía si están disponibles. No usar resultados del paper original como benchmark de la competencia reprocesada.

Referencias académicas discutidas previamente, para fundamentar y verificar antes de reproducir métodos (no implican que la combinación propuesta esté validada):

- Carhuancho, C., Villanueva, E., Yarlequé, C., Principe, R. E., & Castromonte, M. (2025). *Generating high-resolution climate data in the Andes using artificial intelligence: A lightweight alternative to the WRF model*. Artificial Intelligence in Geosciences, 6, 100143. https://doi.org/10.1016/j.aiig.2025.100143 — referencia oficial del dataset y antecedente andino de ConvLSTM.
- Liston y Elder (2006), MicroMet. https://doi.org/10.1175/JHM486.1 — interpolación y correcciones meteorológicas topográficas.
- Vaughan et al. (2022), local climate downscaling. https://gmd.copernicus.org/articles/15/251/2022/ — uso de información topográfica en downscaling.
- Physics-guided deep learning (2024), https://doi.org/10.1073/pnas.2311808121 — aprendizaje residual e integración de conocimiento físico.
- Zanetta et al., https://doi.org/10.1175/AIES-D-22-0089.1 — coherencia temperatura/humedad, adaptación parcial por variables disponibles.
- Harder et al., https://research.ibm.com/publications/hard-constrained-deep-learning-for-climate-downscaling — restricciones duras y cautela cuando las entradas tienen sesgo o no satisfacen conservación.
- Terrain-aware residual U-Net (preprint), https://egusphere.copernicus.org/preprints/2026/egusphere-2026-4059/ — residual térmico en relieve complejo; el gradiente térmico es baseline de comparación, no prueba de superioridad de nuestro prior físico integrado.
- Cranmer, PySR, https://arxiv.org/abs/2305.01582 — herramienta de regresión simbólica; evidencia metodológica, no validación de este reto.
- Biggio et al., https://proceedings.mlr.press/v139/biggio21a.html — regresión simbólica neuronal; antecedente metodológico.

**Estado de evidencia:** viabilidad técnica del aprendizaje residual y de mecanismos físicos respaldada por literatura y starter; superioridad de nuestra combinación, eficiencia de datos, gradientes adaptativos, destilación y mejoras de score aún pendientes de experimentación propia. No hay NPZ originales auditados ni score Kaggle confirmado en la revisión que da origen a este documento. Las referencias de investigación se mantienen como rutas de lectura, no como resultados revalidados en esta elaboración.
