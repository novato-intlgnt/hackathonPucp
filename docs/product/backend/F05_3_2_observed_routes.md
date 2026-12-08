# F05.3.2 · Recorridos observados

Estado de diseño. [Contrato propuesto](OBSERVED_ROUTE_API.md). F05.3 guarda y recupera sesiones localmente tras reiniciar y en ausencia de backend. La persistencia remota y su integración en Outbox siguen pendientes.

## Tamaño y transferencia

Medición de JSON compacto UTF-8 y gzip en Python. Señal sintética con UUID secuenciales, un tramo, reloj de 5 s, coordenadas graduales y cuatro campos nulos. El documento reproduce la forma aproximada de las posiciones y omite parte del manifiesto. Los UUID secuenciales favorecen la compresión. Los tiempos son mínimos teóricos del JSON a tasa constante, sin latencia ni retransmisiones.

| Posiciones | JSON (B) | gzip (B) | 128 kbps (s) | 512 kbps (s) | 2 Mbps (s) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 360 | 78.214 | 4.360 | 4,89 | 1,22 | 0,31 |
| 2.880 | 625.382 | 33.638 | 39,09 | 9,77 | 2,50 |
| 5.760 | 1.250.719 | 66.999 | 78,17 | 19,54 | 5,00 |
| 6.000 | 1.302.839 | 69.772 | 81,43 | 20,36 | 5,21 |

El documento monolítico simplifica el contrato y obliga a repetir el envío tras perder la conexión. Gzip reduce bytes, con el mismo costo de repetición y necesidad de limitar entradas comprimidas y descomprimidas. Los lotes permiten recuperar progreso y requieren manifiesto, cuotas y ciclo de vida para cargas parciales. Decidir con UUID aleatorios, sesiones multitramos, red emulada, desconexiones y mediciones de validación, SQLite, memoria y concurrencia. Los límites de 6.000 posiciones y 3 MiB siguen siendo candidatos.

## Arquitectura a verificar

Migración v4 a v5 con sesiones, segmentos y posiciones normalizados, claves foráneas y confirmación atómica de contenido y recibo. Una carga parcial debe quedar fuera de las lecturas de sesiones confirmadas. Conservar datos originales, tramos de un punto y orden de adquisición. Validar referencias y revisiones dentro de la transacción. Probar backup, rollback, restauración y compatibilidad anterior. La API de sesiones debe operar con el servicio de dominio sin NPZ.

En I04, integrar tras revisión el consentimiento de envío y su conciliación con IndexedDB y Web Locks. Mantener identidad, cuerpo y revisión base en reintentos. Antes de enviar, acordar retención y eliminación y verificar protección de recibos, límites de lectura y ausencia de coordenadas en logs. Probar también una sesión local cuando no haya meteorología ni backend. Incorporar el visor territorial únicamente tras validar procedencia, alineación y degradación.
