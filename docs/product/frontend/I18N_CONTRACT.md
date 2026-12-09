# Contrato i18n v1

Idioma inicial y fallback de contenido: español de Perú, `es-PE`. La preferencia preparatoria `quz-PE` apunta a Cusco-Collao. Mientras toda la interfaz use el fallback, `html[lang]` permanece en `es-PE`. Al aprobar recursos parciales, marcar cada fragmento según el idioma realmente mostrado. `es-XA` es un diagnóstico visual del perfil demo.

Las claves de `src/i18n/es-PE.ts` se agrupan por dominio. TypeScript valida claves e interpolaciones en cada llamada. El runtime devuelve texto español legible para una clave desconocida. React escapa los valores interpolados en nodos de texto. Las variantes de plural mantienen los mismos parámetros. Los contadores de Outbox y recorridos usan Intl.PluralRules y formatos es-PE.

La preferencia vive en localStorage con claves separadas por perfil. Un cambio propaga la selección entre pestañas del mismo origen. Mantener el proveedor por encima de las rutas y evitar claves React por idioma. La preferencia queda fuera de peticiones, consultas, IndexedDB, revisiones, cuerpos y huellas.

Los recursos compilados en JS forman parte del inventario hash de la PWA. MapLibre conserva su carga diferida. No hay servicios remotos de traducción. La preferencia sigue siendo válida tras actualizar el shell.

Presentación: Intl es-PE y America/Lima para las fechas territoriales. UTC y WGS84 longitud/latitud siguen en el contrato. Preservar unidades, valores nulos, ceros, identificadores, topónimos, atribuciones y texto del usuario. Los formatos de entrada siguen sujetos al contrato GeoJSON.

Node 26 reconoce quz-PE en DateTimeFormat y NumberFormat por alias qu-PE, pero no en PluralRules. Para quy-PE ninguna de las tres APIs devolvió un locale compatible. Mantener fallback regional explícito y repetir la medición en navegadores físicos.

El catálogo español contiene textos de Inicio, meteorología, mapas, planificación, rebaños, territorio, recorridos, geocercas, sincronización, PWA y relieve. `es-XA` se deriva en demo de cada entrada española. Las tres entradas a la preferencia (lectura, selección y cambios entre pestañas) restringen el pseudoidioma al perfil demo. El recurso quechua sigue en preparación, con cero claves aprobadas y fallback íntegro a español.

Desde `app/frontend`, ejecutar `npm run audit:i18n` y `npm run typecheck`. Usar `npm run audit:i18n -- --json` para ver candidatos con archivo y línea. El análisis usa el AST de TypeScript y tipos de argumentos de `t`. Detecta claves duplicadas, inexistentes, sin referencia estática, recursos vacíos, llaves de interpolación inválidas y discordancias en pares One/Other. Vitest recorre las claves con fallback y pseudolocalización.

Los candidatos son literales de JSX, ramas de expresiones y atributos de presentación. La auditoría omite atributos técnicos, fixtures, pruebas, logs, topónimos listados, marca, unidades y avisos legales de Copernicus. Las cadenas provenientes del servicio y las generadas por helpers, estados o controles de terceros requieren revisión manual. El conteo por módulo mide claves referenciadas y puede contar la misma clave en varios módulos.

La revisión de F05.5 incluyó opciones y leyendas cartográficas, criterios y resultados del planificador, validaciones de formularios y geometría, nombres de copias locales, estados de sincronización y errores locales. El auditor también comprueba claves en llamadas a `message`. Los estados en curso guardan claves o errores con parámetros y se presentan con el idioma activo. La versión española de cada error local sigue disponible como diagnóstico.

Se conservan los nombres escritos por el usuario, las etiquetas de datos sintéticos, los topónimos, las atribuciones, los valores y unidades, los códigos de dominio, los UUID, las revisiones y las huellas. Los detalles libres del servicio se muestran como datos cuando no hay una correspondencia estable. Tampoco se reescriben respuestas o recibos persistidos. Las fechas y números siguen el formato regional de Perú. El análisis automatizado no certifica cobertura absoluta.
