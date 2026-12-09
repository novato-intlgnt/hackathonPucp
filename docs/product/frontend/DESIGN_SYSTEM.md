# Sistema visual inicial

F05.1 sitúa acciones de borrador dentro del formulario y administración de copias en Ajustes. El texto distingue copia local, fecha válida y disponibilidad del servicio. Los avisos de almacenamiento se anuncian con una región de estado. [Informe F05.1](phases/F05_1_offline.md)

En Mi rebaño, las listas usan filas separadas con nombre y cantidad. Los formularios preservan etiquetas visibles y errores asociados. Las acciones principales heredan ladera y los avisos combinan texto y color. La navegación móvil redistribuye destinos completos al ampliar texto. [Aplicación en F03](phases/F03_livestock_workspace.md)

El fondo claro, el verde de ladera y el acento de arcilla definen la identidad. La cabecera meteorológica usa curvas de nivel decorativas en CSS. El logo, la iconografía y las métricas se sirven localmente. Se usa tipografía de sistema para lectura y Georgia para títulos y cifras, evitando solicitudes de fuentes.

| Grupo | Tokens y patrón |
|---|---|
| Superficies y texto | `paper`, `surface`, `ink`, `muted`, `land`, `moss`, `clay`, `line` |
| Estado | `sand` y `warning` con icono y mensaje, `offline` con texto explícito, `ring` para foco |
| Forma | Escala de 4 px, radios `card` y `control`, sombra `card` |
| Tipografía | Sans de sistema para interfaz, serif local para jerarquía y cifras |
| Interacción | Foco visible, controles principales de 48 px, destino activo con atributo accesible y borde |

En móvil se usa barra inferior con etiquetas y área segura, y desde 48 rem una barra lateral. Las tarjetas se ajustan al espacio. Los títulos pueden ocupar varias líneas. El orden de lectura sigue el contenido. Hay enlace de salto, foco al cambiar de ruta y anuncios de carga y error. Modos, advertencias y conectividad se leen en texto. El movimiento se limita al desplazamiento directo.

Componentes de F01: shell, indicador de conexión, navegación, secciones de destino, pantalla meteorológica, métricas, mensajes de carga/ausencia/error y accesos rápidos. Se usan componentes nativos con estilos compartidos. Se evaluará shadcn/ui cuando aparezcan patrones interactivos que justifiquen sus primitivas.

En el visor, hora y variable se eligen con controles nativos de 48 px. La leyenda presenta intervalos fijos, unidad y muestra gris con etiqueta «Sin dato». La disponibilidad, la vigencia y las advertencias tienen texto. La consulta por coordenadas ofrece una alternativa al toque del mapa. Ajustar cobertura y cambiar de grilla prescinden de transiciones.

El selector usa fechas abreviadas de Lima para conservar la hora y el modelo en anchos reducidos. La vista presenta el origen y la resolución junto a los controles y abre los identificadores y huellas en el detalle de procedencia. Los campos táctiles del mapa conservan al menos 16 px de texto.

En I02, los flujos ganaderos usan formularios, filas y mensajes de estado del sistema existente. El conflicto mantiene el borrador, ofrece consultar el registro vigente y requiere una confirmación posterior para guardar. El archivo tiene una confirmación con texto sobre conservación de detalle, historial o vínculos. [Auditoría I02](../phases/I02_livestock_integration.md)

El Planificador agrupa los campos obligatorios por alternativa y usa detalles desplegables para límites, preferencias, celdas y procedencia. La cobertura precede a los indicadores. Estados textuales, controles de 48 px, unidades visibles y resúmenes aritméticos permiten leer la comparación sin interpretar una escala de riesgo. [Diseño y auditoría F04](phases/F04_planning_workspace.md)

En I03 se comprob? la disposici?n del plan consultado en escritorio, m?vil y tablet, y con texto al 200 % en tablet. Mantener salida textual para la grilla y estados de guardado y conexi?n visibles. [Evidencia I03](../phases/I03_planning_integration.md)

### Planes guardados

Dentro del planificador, usar un selector etiquetado y una lista de filas con separadores. Mantener objetivos táctiles de 48 px, controles nativos y estados de carga, vacío y error visibles. Mostrar por separado la fecha de guardado y la ventana histórica. Usar enlaces directos y conservar rebaño y cursor en el regreso desde el detalle.


En Recorridos, usar acciones explícitas, precisión en metros, fecha de captura y estados de sesión en texto. Conservar los controles táctiles del sistema y dejar el centrado a la persona. Marcar los puntos aislados y dibujar cada tramo independiente. [Movilidad](phases/F05_3_gps.md)

En Pasturas, mantener el estado territorial en texto, la precisión en metros, el mapa opcional y el historial en hora de Lima. Las acciones distinguen preparación, consentimiento, parada y eliminación local. [Geocercas](phases/F05_4_geofencing.md)

Idioma en Ajustes con etiqueta explícita y opción de variante en preparación. Mantener controles táctiles, texto ampliable y regiones de estado; marcar el idioma que se muestra. [Contrato i18n](I18N_CONTRACT.md)

### Controles y jerarquía en F06.1

En el Planificador, el enlace Preparar alternativas lleva el foco al encabezado del formulario. El selector de idioma muestra borde y fondo con los tokens existentes y un mínimo de 48 px de alto. El zoom territorial conserva 48 × 48 px después de cargar Leaflet, con el contorno dentro del control. En Inicio de escritorio, la advertencia ocupa la altura de su contenido. El estado activo de navegación siempre es visible y el efecto hover de navegación y botones se aplica cuando el dispositivo lo admite. [Validación](phases/F06_1_product_refinement.md)

### MichiqÑan

La identidad aprobada usa los tokens oficiales de bosque, terracota, marfil y grafito. Inter y Noto Sans usan fallback del sistema sin solicitudes de fuentes. Radios de referencia de 8, 14 y 22 px. Las acciones principales priorizan 56 px. El logo horizontal conserva sus proporciones. Kusi es decorativo y se muestra en Inicio y ausencia de datos. [Contraste y recursos](../MICHIQNAN_FINAL.md)
