# Validación y puertas

| Puerta | Evidencia exigida |
|---|---|
| P00 | Inventario, huellas locales contra manifiesto, inputs contra registro, reconstrucción física revisable, 12 documentos y revisión del equipo. Métricas P00: archivos cotejados, discrepancias, filas/valores contrastados. |
| P01 paridad | Recarga de ambos candidatos en proceso limpio, shape/ejes/horas/unidades y arrays finitos. Comparar contra miembros físicos archivados con máximo absoluto ≤0,0002, tolerancia usada en 08C; paridad de clipping, Z06 y valores a tres decimales en el replay oficial. Probar arranque, huecos, lags, cruce de ciclo, hora 00 UTC y fallo de manifiesto. |
| P01 GFS | Pedir a organizadores niveles, campos, orografía/remuestreo, ciclo, emisión, plazos y empalmes del train. Comparar casos pareados Open-Meteo y referencia GFS por ciclo/hora válida: coordenadas, unidades, viento, continuidad, cobertura, sesgo, MAE y cuantiles por variable, horizonte y régimen UTC. Reportar 00 UTC por separado. Fijar tolerancias de entrada antes del ensayo con metadatos y equipo; sin correspondencia verificable, permitir replay/demo y mantener IA live bloqueada. |
| P02 API | Pruebas unitarias de geometría y clipping de dominio e integración de API, caché por versión, single-flight concurrente y reintento tras fallo. Verificar orígenes y estados de histórico, vivo y demo. Medir tiempo p50/p95 en frío y caliente y memoria por receta, documentando entorno. |
| P03 PWA | E2E de comparar alternativas y abrir último plan tras cortar red. Repetir sincronización tras reconectar produce una sola revisión; conflicto visible. Validar vigencia, fallas de red y trazabilidad hasta las celdas. |
| P04 campo | Observaciones autorizadas con QC y comparación pareada IA/GFS por variable, plazo, altitud y hora. Publicar sesgo, MAE/RMSE, cobertura, tamaño muestral y representatividad. Revisar comprensión del plan y mensajes con el piloto. Acordar mínimos de cobertura y error antes de evaluar. |
| P05–P06 | Pruebas de aviso humano y privacidad si se activa geocerca. E2E del piloto, revisión de permisos y decisión documentada de continuar. |

Los resultados P01 se registran en el [informe de fase](phases/P01_weather_engine.md). Mantener cerrada la puerta de IA con GFS externo hasta completar el cotejo pareado y la evaluación de Z06. Los resultados científicos previos conservan su propio registro. [Roadmap](ROADMAP.md)
