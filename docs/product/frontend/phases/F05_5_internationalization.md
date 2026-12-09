# F05.5 · Internacionalización

## Base F05.4

Consolidación local en develop, develop-backend y develop-frontend por fast-forward a 42d0b35 desde la base integrada 49a5262. main conserva 697dcf8. Se comprobaron previamente los árboles abiertos. Los cambios encontrados en los dos destinos pertenecían al grafo. Se conservaron los cambios locales y los árboles científicos.

Prueba contractual con 2.000 posiciones, incluidos cierre y clasificación interior, exterior y borde. Chromium migró desde IndexedDB v3 a v4 y preservó filas de borrador, Outbox y recorrido. QA real con perfil privado profile-PKtQuV. 51 Vitest con HTTP real y 62 Python en perfil completo. Auditorías npm completas y de producción sin hallazgos. SHA-256 verificado del NPZ autorizado: dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f.

## F05.5 en curso

- Internacionalización: proveedor React y catálogo estático integrado en el shell. Selección y fallback explícito en Ajustes. 55 pruebas Vitest con HTTP real, incluyendo cuatro nuevas de localización. La frase de Outbox para operaciones sin confirmar usa plural e interpolación.
- Localización regional: constructores Intl compartidos con los formatos existentes. Reglas de entrada y contratos preservados.
- Traducción: español para las claves extraídas. Cusco-Collao es candidato. Pendientes textos y revisión de variante, lengua, cultura y comprensión. [Glosario](../QUECHUA_GLOSSARY.md) · [Protocolo](../QUECHUA_VALIDATION.md)
- i18next + react-i18next ofrece integración React, namespaces diferidos, fallback, tipos y plural basado en Intl. Licencia MIT. FormatJS/react-intl ofrece mensajes ICU, plural e interpolación, contexto React y herramientas de extracción. Licencia BSD-3-Clause. Ambas pueden empaquetar recursos locales y dependen de la cobertura Intl o de polyfills según navegador. Tamaños comparativos sin medición. Esta primera fase usa React existente, claves TypeScript y recursos estáticos, con cero dependencias adicionales y responsabilidad local por validaciones y expansión. [i18next](https://github.com/i18next/i18next) · [react-i18next](https://github.com/i18next/react-i18next) · [FormatJS](https://github.com/formatjs/formatjs)
- Inventario parcial: shell, navegación, Ajustes, nombres accesibles del shell y primer mensaje dinámico de Outbox extraídos. Falta inventario exhaustivo de Inicio meteorológico, Mapa, Planificador, formularios ganaderos, Pasturas, recorridos, geocercas, sincronización, PWA instalada, relieve y errores de dominio, incluidos controles internos de mapas y demás textos accesibles.
- Faltan paridad, obsolescencia y cobertura multilingüe, QA exhaustivo de cambio de idioma por flujo, expansión al 125 % y 200 %, actualización con preferencia, mediciones de red y memoria y validación por hablantes.

F06 propuesto: validación física autorizada en campo, GPS, señal y suspensión, batería y GPU, Safari/iOS y Firefox PWA/WebGL. Terreno offline sujeto a procedencia, permiso y capacidad comprobada. Mantener WinError 10053 abierto y P07 condicionado.

## Evidencia de la primera entrega F05.5

- Builds real y demo, TypeScript estricto y smoke aprobados. JavaScript inicial real 102,05 kB gzip (+1,27 kB frente a F05.4). Shell de 24 recursos: 643.011 B en disco, 212.986 B como suma de gzip por recurso. MapLibre y su worker quedan fuera de ese inventario.
- Chromium compilado con proxy y dominio real, perfil privado profile-kzKvu0. El cambio en Ajustes se hizo durante una supervisión activa en otra pestaña y mostró el aviso a los 32 ms, incluida la detección del DOM por el arnés. La pestaña con geocerca mantuvo un watcher GPS y el estado dentro. La actualización del worker pasó al estado de espera, se reinició Chromium y Ajustes abrió offline con la selección conservada. Mediciones emuladas de escritorio, una corrida. [Captura Ajustes offline](../../../../.local-runs/f05-offline/profile-kzKvu0/f055-language-offline.png) · [Captura supervisión activa](../../../../.local-runs/f05-offline/profile-kzKvu0/f055-language-active-geofence.png)
- Regresión combinada profile-RT5EJR: PWA, Outbox, GPS, recuperación remota y recorrido extenso. Primera apertura y control del shell: 1.370 ms en esa corrida. Las mediciones de 128, 512 y 2.000 kbps de ese perfil corresponden a mutaciones chicas, no al coste i18n. Pendiente aislar memoria y renderizado atribuibles a i18n.
- Diff vacío en backend y núcleo científico entre la base integrada y F05.5. Replay HTTP del NPZ existente. Sin nuevas inferencias.
