# Metodología M03

1. Validar las cuatro huellas del [contrato de entrada](DATA_CONTRACT.md). Usar la estática y la orientación oficiales.
2. Reconstruir SK02 con las redes dilated, unet, E04 y calibrated, los cabezales W01/W02 y el bloque estadístico. Kernel Ridge usa el paquete privado SK02 con anomalías, climatologías half15, referencias y residuos de ajuste. Los pesos UV8/UV8-UTC por canal y bloque de seis horas se conservan en [configuración 08B](../experiments/configs/phase08b_production_v2.json).
3. C02 FiLM y C03 con atención cruzada usan RAL, ventanas causales T00, estadísticas congeladas y reconstrucción física con baseline más residual desnormalizado. El ajuste usa semilla 0, batch 16, pérdida L01, AdamW y OneCycle nominal de 30 épocas. El reajuste completo usa 29 épocas para C02 y 26 para C03, a partir de las medianas de selección interna F1–F3. [Configuración RAL](../experiments/configs/phase08c.json) · [Producción](phases/08c/07_competitive_production.md)
4. Seleccionar horas UTC múltiplo de tres. Acumular en float64 según el orden de la [política congelada](../experiments/configs/production.json) y reemplazar los cuatro campos a 00 UTC con Z06. Z06 carga un Ridge local con lambda 1, intercepto sin penalizar y 20 predictores. Se ajustó en 123 horas oficiales de entrenamiento a 00 UTC.
5. Aplicar clipping de RH a [0, 100]. Alinear con la plantilla oficial y serializar RH/T/U/V a tres decimales.

La variante M02 omite C02 y transfiere su peso a C03. Conserva SK02, Z06 y la exportación. [Dependencias transitivas](product/MODEL_INTEGRATION.md)
