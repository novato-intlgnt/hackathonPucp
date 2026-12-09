# Contrato de geocercas F05.4 · reglas v1

## Identidad y privacidad

Una copia local por perfil real o demo. Registra UUID, identidad y nombre de la pastura, versión opaca del dominio, Polygon manual, hora de copia y modificación UTC, estado y parámetros v1. La preparación requiere una pastura activa. Una revisión diferente, archivo o 404 comprobado obliga a revisar y preparar otra copia mediante acciones explícitas. Sin red, la copia conserva la revisión conocida. La aplicación revalida el registro al abrir la vista y recuperar conectividad. Durante la supervisión revalida cada minuto. Solo circula la consulta ordinaria de identidad territorial.

El registro local contiene los últimos 200 eventos por copia, con UUID, identidad y revisión, regla, hora de registro y tipo como motivo. Cuando aplica, guarda estados anterior y posterior, IDs de las lecturas, horas de adquisición, precisiones y el identificador contextual de la sesión GPS activa. Ese identificador aporta contexto y puede sobrevivir a la eliminación de la sesión. Una lectura utilizada por la geocerca puede quedar fuera de los puntos guardados del recorrido. El instante de confirmación delimita cuándo se reunió evidencia. La hora exacta del cruce queda desconocida. La interfaz presenta los tiempos en America/Lima.

Se conserva la geometría local y el último lado confirmado. La posición y los candidatos existen en memoria durante la supervisión. Al eliminar la copia se elimina su historial en una operación y los recorridos conservan su propia gestión. IndexedDB usa el almacenamiento que provee el navegador. No se añade transmisión, telemetría ni sincronización de geocercas.

## Geometría y posición

Polygon 2D y WGS84, en orden longitud/latitud. Máximo 16 anillos y 2.000 posiciones incluidas las clausuras. El cliente comprueba estructura, coordenadas, cierre, segmentos, área y topología acotada. Admite concavidad y huecos estrictamente interiores y disjuntos. El perfil v1 rechaza también huecos tangentes y segmentos que cruzan el antimeridiano. La orientación de los anillos es indiferente. Una copia faltante o incompatible impide activar.

La pertenencia cruza un rayo en el plano de coordenadas GeoJSON, con comprobación explícita de aristas y vértices. El hueco pertenece al exterior y sus aristas a la frontera. La distancia mínima usa proyección métrica equirectangular local centrada en la lectura, radio terrestre de 6.371 km y proyección ortogonal limitada a cada segmento de todos los anillos. La aproximación se destina a pasturas locales andinas. En límites extensos, latitudes polares o cercanías del antimeridiano debe cotejarse con una referencia geodésica antes de usar el umbral como evidencia. La comparación con GEOS verifica topología y distancias en el mismo plano local.

## Decisión v1

| Regla | Parámetro |
| --- | --- |
| Precisión horizontal y antigüedad | Hasta 50 m y 30 s, heredados de movilidad |
| Cadencia mínima de evaluación efectiva | 5 s entre lecturas admitidas |
| Incertidumbre | Distancia al borde menor o igual a precisión reportada más 5 m |
| Permanencia para un cruce | 3 lecturas concluyentes consecutivas durante al menos 10 s |
| Discontinuidad | 60 s sin posición utilizable, ocultación, cierre o salto |
| Criterio de salto | Distancia mayor que 12 m/s por intervalo más ambas precisiones |

La precisión reportada describe una región estimada. El margen de 5 m crea una banda de histéresis alrededor del límite sin alterar el polígono. La primera lectura concluyente fija una referencia. Las lecturas dudosas invalidan el candidato salvo que solo sean duplicados o lleguen fuera de orden, que se descartan. El último estado confirmado se conserva mientras el estado visible indique espera, incertidumbre o un cruce pendiente. Después de una discontinuidad se vuelve a fijar la referencia y un cambio de lado queda como observación posterior a la interrupción. El tiempo transcurrido sin lecturas solo informa de señal insuficiente.

## Operación y concurrencia

Activación y reanudación exigen consentimiento y aplicación visible. Se comparte un watchPosition cuando geocerca y recorrido operan en la misma página. La ejecución no depende de un mapa. Las bases de demostración y real tienen stores separados por nombre de base. La migración v3 → v4 agrega el store de geocerca. Un solo registro transaccional actualiza referencia e historial juntos.

El Web Lock de geocercas precede a su transacción y se mantiene durante la supervisión. Movilidad y Outbox conservan sus propios locks. El distribuidor GPS no toma locks y ningún flujo adquiere los locks vecinos mientras espera el suyo. Sin Web Locks se puede leer una copia disponible, con mutaciones deshabilitadas. Otra pestaña puede consultar el registro, con avisos de cambios por BroadcastChannel cuando exista. Tras cierre abrupto, la siguiente carga que obtenga el lock registra una interrupción si el registro quedó activo.

Los avisos describen el dispositivo que ejecuta la aplicación y se muestran en la interfaz. Las coordenadas de la lectura y su círculo estimado pueden verse en el mapa seleccionado. Los visores marcan en memoria la lectura que confirmó el último cambio de la supervisión activa. La lista de avisos sirve como alternativa textual y conserva su hora y calidad.
