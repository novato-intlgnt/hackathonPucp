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
