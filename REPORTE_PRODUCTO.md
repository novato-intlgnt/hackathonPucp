# Pastoreo Andino · tokenPanik

**Integrantes:** pendiente de confirmar con el equipo.

**Producto:** replay privado reproducible según el README. Integración operativa pendiente.

**Video pitch:** enlace pendiente.

## 1. Modelo

M03 combina 75 % SK02, 12,5 % C02 FiLM y 12,5 % C03 con atención cruzada. Z06 reemplaza el campo de las 00 UTC. El sistema combina predictores estadísticos y neuronales con climatologías congeladas. Usa GFS oficial, relieve y coordenadas oficiales. C02/C03 usan ventanas causales, pérdida cuadrática ponderada L01 y un reajuste de 29/26 épocas respectivamente.

| Medición | Resultado |
|---|---|
| Parámetros de C03 | 643.776. M03 incluye más miembros y estadísticos. |
| Bundles C02 y C03 | 3.469.752 y 3.576.260 bytes. El inventario incluye los componentes de SK02 y Z06. |
| Skill público M03 | 0.49238 |
| Skill local M03 | F2 0.443813, F3 0.491022, agregado 0.459092 |
| Latencia operativa de 24 h | Pendiente. El replay mide el lote histórico completo en CPU. |

[Producción y validación](docs/phases/08c/07_competitive_production.md) · [Inventario](docs/product/MODEL_INTEGRATION.md)

## 2. Usuario y problema

Pastores de la Cordillera Blanca que comparan rutas y horarios conocidos. El relieve puede generar contrastes de temperatura y viento dentro de una celda GFS. El mapa permite revisar si conviene cambiar la hora de salida o preferir una alternativa con menor exposición prevista. Falta validar el flujo de trabajo con una comunidad piloto.

## 3. Propuesta de valor

Mostrar en una misma vista cómo cambian la temperatura y la exposición al viento a lo largo del dominio. La escala nominal de grilla pasa de unos 27 km a unos 3 km. El ahorro de tiempo o reducción de riesgo aún no se ha medido.

## 4. Diferencia

El mapa usa el mismo ensemble que compitió en Kaggle y representa patrones locales condicionados por relieve y flujo. La resolución de 3 km describe la grilla de salida. La habilidad local frente a estaciones y la precisión sobre senderos requieren validación propia.

## 5. Uso de la salida

Pastoreo Andino representa temperatura en °C y rapidez calculada a partir de U/V en m/s, con coordenadas de la grilla oficial y hora de Lima. La reconstrucción privada usa los pesos y la política congelada, verifica la identidad del CSV y guarda un lote local por huella para cambiar de hora sin recalcular el modelo.

## 6. Limitaciones

El replay usa insumos oficiales históricos. El uso con datos actuales depende de verificar niveles, rejilla, unidades, distribución y ciclos de Open-Meteo frente a las entradas de entrenamiento y validar el régimen 00 UTC. Los permisos para distribuir los estadísticos auxiliares y las pruebas con usuarios y observaciones siguen pendientes. [Contrato y estado](docs/product/WEATHER_CONTRACT.md) · [Checklist de entrega](docs/phases/08c/10_delivery_consolidation.md)
