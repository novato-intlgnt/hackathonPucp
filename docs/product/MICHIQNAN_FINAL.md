# MichiqÑan · F06-FINAL, R01 y D01

Candidato local para Hackathon IA PUCP 2026. «El camino del pastor» identifica la aplicación de inteligencia de campo andina. Kusi acompaña Inicio y la ausencia de datos. Este cierre unificado incorpora el refinamiento previo y sustituye las ejecuciones independientes de F06 antes del deadline.

## Producto y recursos

- Implementación de identidad y preparación sintética en `bb6ce7e` y ajuste de cabecera móvil en `17c8213`. Se incorpora `82a3b38` para el acceso por teclado a las alternativas, los controles de idioma y los objetivos táctiles del zoom territorial. Evidencia preliminar en [F06.1](frontend/phases/F06_1_product_refinement.md).
- Nueve archivos oficiales y activos en `app/frontend/public/michiqnan/`. Incluyen logotipo horizontal, favicon, dos poses estáticas de Kusi, iconos PWA 192/512, variantes maskable y Apple touch. Se inspeccionaron los SVG para descartar scripts, atributos de evento y referencias externas. Los bytes de producción se cotejaron con el ZIP local. Los tokens de interfaz incorporan la paleta, tipografía del sistema, radios y objetivo táctil de 56 px para acciones principales. Las escalas meteorológicas conservan sus colores.
- Originales íntegros en `.local-runs/michiqnan-brand/source/`. SHA-256 de `michiqnan-marca.zip` `e4f05c8dbb8d136c40b6cc2e478fbb317cd640aad515d02db727804897240105` y de `oveja-componentes.zip` `f41684a8fe666c49be176fbe3d931238495680daab2ba1cc5f435b7a4439b7eb`. Se extrajeron 60 recursos de referencia y partes de Kusi en `.local-runs/michiqnan-brand/kusi/`. Los tokens fuente están en `reference/`. Los ZIP, generadores, rig y componentes articulados quedan fuera de la distribución.
- El manifest mantiene `id`, `start_url` y `scope` en `/`. Se conservan la URL del worker, la familia de cachés, los nombres IndexedDB, el esquema v4, SQLite v5 y los contratos de API. MapLibre, el worker cartográfico y las teselas siguen bajo demanda.

## Verificación de la RC

- Python 62/62 con los perfiles de recorridos, Vitest 57/57 con HTTP real, TypeScript estricto, builds real y demo, smoke y auditoría i18n. Catálogo es-PE con 881 claves y cero candidatos. Auditorías npm completa y de producción con cero vulnerabilidades. El navegador demo verificó es-XA y el regreso a es-PE, incluida la estabilidad de Leaflet.
- Chromium compilado con proxy real verificó las cinco secciones a 320, 390 y 1366 px y en horizontal, selección de fecha, temperatura, humedad y viento, consulta por punto, rebaño y pasturas. Se evaluaron dos alternativas con una regla y una preferencia, se mostró la frontera de Pareto y se guardó y reabrió el plan. La carga sintética fue repetible. Ajustes, consentimiento, GPS simulado, geocercas, Outbox y terreno del piloto se verificaron mediante los harness integrados. El relieve depende de WebGL y de las teselas privadas del piloto.
- Chromium actualizó un build anterior de Pastoreo Andino al build MichiqÑan en el mismo origen, conservó las filas de prueba en los cuatro almacenes IndexedDB y reabrió Ajustes con el logo disponible offline.
- Contraste medido sobre combinaciones usadas. Grafito sobre marfil 12,12:1, bosque sobre superficie 9,33:1, terracota de texto sobre marfil 5,52:1, aviso sobre arena 5,51:1 y anillo azul sobre superficie 6,61:1. El foco por teclado llega a Preparar alternativas. La revisión es técnica y por emulación.
- NPZ M03@1 cotejado físicamente con `dbc76f79859d5ae5737321a35663bcb85ebcbe59d4c86a7dbfd80478b5d5e27f`. Se usó el replay histórico experimental existente. El diff del núcleo científico, experimentos, backend Python y contratos ejecutables está vacío respecto de la base funcional. P07 conserva su estado condicionado.

| Medida | Base local | MichiqÑan |
| --- | ---: | ---: |
| JavaScript inicial gzip | 116.917 B | 116.982 B |
| Shell sin comprimir | 707.605 B | 886.333 B |
| Suma gzip de recursos | 225.783 B | 345.675 B |
| Recursos | 24 | 30 |

La diferencia del shell es +178.728 B sin comprimir y +119.892 B en la suma gzip por recurso. Incluye la marca disponible offline, las poses elegidas y los iconos de instalación. Worker de referencia `555e5de31b64041db95b6402b3aba00e7bb5777216740b02371cc119afdae17c`.

## D01 · Operación de la demo

[Guion y arranque con datos sintéticos](DEMO_HACKATHON.md). La base preparada está en `.local-runs/michiqnan-demo/domain.sqlite3`. Evidencia privada en `.local-runs/michiqnan-final/qa-1796786231304/` y `.local-runs/michiqnan-final/upgrade-final/`. Para respaldo se conservan capturas de Inicio, Mapa, comparación y plan reabierto desde el historial. La validación física, la revisión lingüística, el paquete topográfico offline y el antecedente WinError 10053 permanecen abiertos. `main` conserva `697dcf8`.

## Consolidación

`develop` avanzó por fast-forward desde `4f482c3` hasta la RC verificada `7e4e51d`. El build compilado en ese worktree quedó en `.local-runs/michiqnan-final/release/`. Se repitió el flujo principal en Chromium con el proxy y los servicios reales. Las capturas y el resultado están en `.local-runs/michiqnan-final/integrated-1796786353915/`. El checkout de Windows usa CRLF en varios recursos públicos y cambia la huella del worker a `aed128f78e474c83e635d4bbce3f42c8c81db0dba1c80d7cc850ce4f0ea796ff`. JavaScript inicial idéntico en tamaño gzip, 116.982 B. Shell integrado de 886.360 B y suma gzip de 345.684 B. El paquete local de la RC conserva la ruta bajo demanda del relieve y depende del fixture privado para mostrarlo.
