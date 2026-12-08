# P03 · Reglas p03-rules@1

| ID | Aplicabilidad, condición y resultado | Justificación y faltantes |
|---|---|---|
| references_current | IDs y revisiones tipadas coinciden con registros activos. Los vínculos no nulos del recorrido coinciden con el rebaño y la pastura elegidos. Éxito `met`. | Contrato P09. Ausencia 404, revisión obsoleta, archivo o vínculo incompatible 409. |
| complete_weather_support | Huella y pares celda–instante completos en los territorios declarados. Éxito `met`; disponibilidad incompleta `not_evaluable`. | P02 define ejes, tiempos y máscara conjunta RH/T/U/V. La separación de cobertura hace explícito el soporte de cada indicador. |
| declared_limit | Ámbito, indicador y estadístico con unidades contractuales. `at_most` usa ≤; `at_least` usa ≥. Resultado `met` o `violated`. | Límite declarado por la persona. Ámbito ausente o evaluación parcial `not_evaluable`. |
| Preferencias explícitas | Pareto determinista sobre indicadores originales, con sentido creciente o decreciente elegido por la persona. | Falta de soporte o regla pendiente excluye de la selección. La preferencia carece de interpretación de bienestar animal. |

La conversión Kelvin/°C, rapidez euclídea y dirección meteorológica son transformaciones físicas. La dirección se calcula desde las componentes medias con atan2(−U,−V) en grados horarios desde el norte, módulo 360. El vector medio nulo lleva dirección null. La rapidez escalar media promedia hypot(U,V) por muestra, y puede ser positiva con vector medio nulo. El resumen por instante separa variación espacial y permite observar variación temporal a la cadencia disponible.

## Evidencia de dominio consultada el 8 de diciembre de 2026

| Fuente | Especie, contexto y variables | Aplicabilidad |
|---|---|---|
| [SENAMHI, monitoreo de bajas temperaturas](https://www.gob.pe/institucion/senamhi/campa%C3%B1as/117276-monitoreo-e-identificacion-del-umbral-de-bajas-temperaturas-para-camelidos) | Alpacas, siete rebaños en Moquegua, Arequipa, Puno y Cusco según el resumen institucional indexado. Monitoreo de baja temperatura y mortalidad. | La página completa no estuvo accesible durante la consulta. El resumen identifica una línea de validación local, sin aportar umbrales verificables para este piloto. |
| [Huanca, INIA, Producción de alpacas, abril de 2020](https://hdl.handle.net/20.500.12955/2147) | Alpacas de Puno y Ayacucho. Manual de manejo y producción para validación por técnicos y promotores. Se consultó la ficha institucional. | Orienta la caracterización de manejo y población; sin parámetros calibrados para Cordillera Blanca. |
| [Gómez-Quispe y cols., 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7807147/) | Crías de alpaca en altoandino peruano. Supervivencia y ganancia en kg/día bajo diferentes protecciones nocturnas. Discute frío, humedad, viento y aislamiento por fibra. | Resultado de manejo en crías. La transferencia a otras edades, especies, refugios o a celdas de 3 km requiere datos adicionales. |
| [FAO, bofedales en Chalhuanca](https://www.fao.org/family-farming/detail/es/c/1606146/) | Alpacas y manejo hídrico de bofedales en Perú. Describe ampliación del hábitat de pastoreo. | Contexto de manejo local. La humedad relativa del aire no estima agua ni alimento disponible. |
| [Capacidad de carga y parámetros vegetacionales, Puno, campaña 2018](https://unaj.edu.pe/revista/index.php/vpin/article/view/209) | Alpaca; transectos, producción de materia seca y consumo de referencia en gramos de MS/día para un perfil específico. | Requiere medición de vegetación y demanda por animal. El conteo de cabezas no aporta esas variables. |

Una regla ganadera requeriría especie, edad, estado fisiológico, condición y fibra/esquila, abrigo, disponibilidad de agua y forraje, condiciones observadas y resultados locales medidos con consentimiento. La exposición en recorrido además requiere tiempos o posición observada, y transitabilidad requiere otro conjunto de datos. El motor actual informa hechos calculados y preferencias. Umbrales de bienestar, precipitación, forraje y condiciones de suelo quedan sin evaluación.
