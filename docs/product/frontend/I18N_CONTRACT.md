# Contrato i18n v1

Idioma inicial y fallback de contenido: español de Perú, `es-PE`. La preferencia preparatoria `quz-PE` apunta a Cusco-Collao. Mientras toda la interfaz use el fallback, `html[lang]` permanece en `es-PE`. Al aprobar recursos parciales, marcar cada fragmento según el idioma realmente mostrado. `es-XA` es un diagnóstico visual del perfil demo.

Las claves de `src/i18n/es-PE.ts` son semánticas por dominio. TypeScript valida clave e interpolaciones. El runtime devuelve texto español legible para una clave desconocida. React escapa los valores interpolados en nodos de texto. Las variantes de plural español usan Intl.PluralRules y la cantidad se formatea en es-PE.

La preferencia vive en localStorage con claves separadas por perfil. Un cambio propaga la selección entre pestañas del mismo origen. Mantener el proveedor por encima de las rutas y evitar claves React por idioma. La preferencia queda fuera de peticiones, consultas, IndexedDB, revisiones, cuerpos y huellas.

Los recursos compilados en JS forman parte del inventario hash de la PWA. MapLibre conserva su carga diferida. No hay servicios remotos de traducción. La preferencia sigue siendo válida tras actualizar el shell.

Presentación: Intl es-PE y America/Lima para las fechas territoriales. UTC y WGS84 longitud/latitud siguen en el contrato. Preservar unidades, valores nulos, ceros, identificadores, topónimos, atribuciones y texto del usuario. Los formatos de entrada siguen sujetos al contrato GeoJSON.

Node 26 reconoce quz-PE en DateTimeFormat y NumberFormat por alias qu-PE, pero no en PluralRules. Para quy-PE ninguna de las tres APIs devolvió un locale compatible. Mantener fallback regional explícito y repetir la medición en navegadores físicos.

La integración actual cubre navegación, Ajustes, avisos del shell, cuenta pendiente y constructores regionales existentes. La validación cruzada de catálogos comienza al incorporar un segundo catálogo efectivo.
