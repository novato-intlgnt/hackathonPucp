# F05.3.2 · Recorridos observados

Implementado para revisión local en develop-backend. SQLite v5 agrega sesiones, tramos, posiciones y recibos, en una migración transaccional. La API HTTP local valida estructura, cronología y referencias, comprueba revisiones dentro de la transacción y preserva el recibo ante reinicio. Los listados y el detalle tienen límites independientes. DELETE elimina la carga y conserva una marca mínima que impide recrearla por reintento. [Contrato implementado y preparación de Outbox](OBSERVED_ROUTE_API.md)

## Transferencia verificada

Windows, Python local y SQLite en disco. Documentos completos con UUIDv4 aleatorios, tramos de 137 posiciones, intervalos y precisión variables, coordenadas irregulares y campos opcionales mixtos. Una medición por tamaño. El tiempo HTTP incluye serialización de la respuesta, transferencia de loopback, descompresión, validación y commit.

| Puntos | JSON B | gzip B | gzip ms | JSON y validación ms | HTTP y SQLite ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 360 | 83.088 | 23.298 | 1,3 | 4,2 | 25,1 |
| 2.880 | 662.924 | 183.358 | 9,5 | 41,7 | 91,2 |
| 5.760 | 1.325.706 | 366.386 | 30,7 | 84,6 | 176,2 |
| 6.000 | 1.380.872 | 381.581 | 20,3 | 71,3 | 171,0 |

Para 6.000 puntos la reducción fue 72,37 %. Las muestras de red enviaron un cuerpo gzip completo con escrituras TCP limitadas por el cliente. A 128/512/2.000 kbps, la subida real tomó 23,853/5,962/1,527 s y el recibo llegó 195/212/253 ms después del último bloque. Loopback sin pérdida o latencia del enlace de campo. También se provocó una desconexión a mitad de cuerpo y se verificó que el listado seguía vacío. Se descartó una confirmación y se recuperó el mismo recibo. La estrategia recomendada para I04 es monolítica con CompressionStream('gzip') y tamaño conocido. Medir en navegadores objetivo y probar el proxy antes de considerar lotes.

## Controles y reproducción

- Definir PASTOREO_REPLAY con el NPZ autorizado de SHA-256 dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f. Con OBSERVED_BENCH=1 y OBSERVED_NETWORK=1, ejecutar python -m unittest discover -s tests. Pasaron 62 casos con los dos benchmarks. El backend observado se probó sin cargar NPZ.
- La suite migra v4, conserva filas existentes, prueba confirmación, colisión, revisión desactualizada, archivo, límites de gzip, reinicio, paginación, borrado y reintento. Se migró además una copia de la SQLite del QA F05.2. Pasaron integrity_check y foreign_key_check y se conservaron los conteos de las cinco colecciones existentes.
- Para abrir el servidor local, ejecutar python -m app.herd_api --database RUTA --port 8001. Las rutas observadas pueden consultarse directamente en loopback. La transferencia con navegador a través del proxy y la inscripción efectiva en Outbox quedan para I04.
- El servicio activo por defecto conserva sesiones hasta borrado explícito. Falta acordar con el equipo la retención de copias, autorización por propietario y operación fuera del entorno local.
