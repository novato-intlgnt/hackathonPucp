# F04 · Planificador histórico

**Implementación local en revisión técnica.** P03 conserva el nombre «PWA y planificación». F04 consume su motor backend en el punto `cec8717` de `develop-backend`. Base frontend e integrada `6faefe0`, merge I02 `b5015d5`, main `697dcf8`, M04 `bad1ea3`. P03 deriva de `3896183`, `29c933c`, `8ececa0`, `4353e0a` y `1f9af15`. Consultar los documentos canónicos con `git show cec8717:docs/product/backend/PLANNING_API.md`, `PLANNING_MODEL.md` y `PLANNING_RULES.md` en el mismo directorio. La sincronización de esos documentos corresponde al flujo de integración compartida.

## Experiencia

Una página une alternativas explícitas y comparación. Se eligen referencias activas, el recorrido opcional y dos horas del catálogo P02. Los extremos conservan UTC y el texto usa America/Lima. El formulario muestra la cantidad de instantes esperados y los huecos intermedios, incluso cuando la ventana cruza de día. Duplicar copia el borrador con otro UUID. Preferencias y límites aparecen a demanda. Las listas usan paginación y el recorrido incompatible mantiene un aviso explícito. La consulta de revisión vigente muestra el valor antes de confirmarlo.

Al evaluar aparecen cobertura, pares válidos, horas ausentes y estados independientes de pastura y recorrido. Luego se pueden consultar indicadores en sus unidades, variabilidad, vector de viento, resultados por instante, reglas y procedencia. Los resúmenes son agregaciones aritméticas sin ponderar área o longitud. Los trazos reutilizan la vista Leaflet de F03 y el detalle de celdas solicita los bordes y la máscara P02 bajo demanda. La máscara corresponde al instante rotulado y las celdas siguen siendo intersecciones geométricas WGS84. La escala nominal del replay es 3 km.

La comparación muestra criterios, valores originales, exclusiones, dominancia y opciones no superadas recibidas del servidor. Una selección del cálculo se explica en función de las preferencias declaradas. La persona elige el plan que guarda. Si la observación persistida cambia, se muestra la evaluación persistida. El acceso por UUID admite enlaces directos. La carga del bloque en el proceso y la reproducción futura son capacidades separadas.

Las hipótesis de uso exterior, luz intensa, dispositivos económicos, conectividad limitada y distintas edades y niveles de alfabetización guiaron el uso de etiquetas breves, controles nativos y ausencia de movimiento añadido. Castellano inicial y quechua pendiente de validación. La evaluación histórica y la interfaz aún requieren revisión con usuarios reales.

## Matriz de consumo

| Entrada pública de Vite | Listener | Uso y contrato |
| --- | --- | --- |
| `/api/v1/forecasts` | P02 8000 | Catálogo histórico M03@1 y horas originales. `forecast_id` es la huella del artefacto. |
| `/api/v1/forecasts/{id}/grid` | P02 8000 | Bordes rectilíneos, filas sur a norte, columnas oeste a este y máscara por instante. |
| `/domain-api/v1/{herds,zones,routes}` y detalle | P09 8001 | Selección y consulta vigente. Revisión ganadera numérica, territorial en cadena decimal. |
| `POST /domain-api/v1/plans/compare` | `POST /api/v1/plans/compare` | Uno a ocho casos. Sin escritura. Identidad estable si se reintenta la misma entrada. La respuesta conserva procedencia GFS en `snapshot.snapshot_id`. |
| `POST /domain-api/v1/plans` | `POST /api/v1/plans` | Una alternativa evaluada. UUID nuevo y cuerpo fijo en retry incierto. 201 o recibo 200. |
| `GET /domain-api/v1/plans/{id}` | `GET /api/v1/plans/{id}` | Evaluación persistida, fecha y disponibilidad del bloque en ese proceso. |

El flujo se carga al visitar Planificador. `contracts.ts` y `api.ts` enlazan P03 con el cliente HTTP común. TanStack Query lee referencias y planes y ejecuta el guardado sin repetición automática. La comparación tiene cancelación explícita con AbortSignal, y el bloqueo de pulsaciones usa una referencia síncrona. `draft.ts` valida, `references.tsx` selecciona, `criteria.tsx` configura y `Results.tsx` presenta la evaluación. La grilla abre solo al desplegar su detalle. MSW se carga por el modo demo explícito y usa registros sintéticos. La respuesta temporal queda obsoleta si cambian las entradas.

El proxy conserva loopback, orígenes, Content-Length, no-store y Location. Solo los POST de planificación admiten 32 KiB. El presupuesto cooperativo de P03 es cinco segundos, con revisión posterior a operaciones territoriales. GEOS puede terminar una llamada ya iniciada tras el presupuesto. El proxy espera 6,5 s y el cliente 8 s.

## Diseño y accesibilidad

Impeccable se aplicó en modo Operate. El lanzador de contexto falló y se consultaron el sistema vigente, la referencia Operate y el craft floor. Se conservaron paleta territorial, tipografía, navegación y jerarquía local. Ponytail guio la reutilización del cliente, geometría, consultas y controles nativos. Se descartaron hero narrativo, biblioteca adicional de gráficos, gestos, transiciones y otra capa de estado por no aportar a este recorrido. Las habilidades centradas en animaciones y sitios promocionales quedaron fuera por el mismo motivo.

Chrome headless con MSW recorrió el formulario, mapa de geometría, comparación parcial, comparación incomparable, guardado, consulta, revisión obsoleta y conexión interrumpida. Comprobó foco en el encabezado del resultado, ausencia de desborde horizontal en 390 px y 820 px, móvil horizontal de 844 × 390, y al ampliar tamaño de texto CSS al 125 % y 200 %. Se comprobó la preferencia de movimiento reducido en emulación. Etiquetas nativas, salida textual para mapas y estados anunciados siguen el sistema existente. En navegador sin mocks se comprobó Tab, el enlace de salto y la llegada al primer desplegable. El contraste calculado fue 14,90:1 para texto sobre superficie, 6,83:1 para texto secundario sobre papel, 11,67:1 para blanco sobre ladera y 5,33:1 para el anillo sobre superficie. Quedan pendientes recorrido completo solo por teclado, lector de pantalla, contraste de todos los estados, zoom nativo y hardware.

### Índice visual

Capturas locales ignoradas bajo `.local-runs/f04/browser/`, todas con datos sintéticos y Chrome headless.

| Archivo PNG | Escena |
| --- | --- |
| `01-escritorio-entrada` | Entrada, 1280 × 900 |
| `02-territorio` | Rebaño, pastura, recorrido y geometría |
| `03-movil-horario` | Ventana parcial, 390 × 844 |
| `04-tablet-preferencias-limites` | Preferencias y restricciones, 820 × 1000 |
| `05-cobertura-parcial` | Evaluación y celdas intersectadas |
| `06-guardado` | Recibo guardado |
| `07-horizontal-plan` | Plan consultado, 844 × 390 |
| `08-incomparables` | Comparación incomparable |
| `09-conflicto`, `10-conexion` | Conflicto y red |
| `11-texto-125`, `11-texto-200` | Texto ampliado |

## Rendimiento y pruebas

Verificación en Windows x64, Node 26.14.0, npm 11.21.3 y Python 3.15.2. Vitest local con replay P02 pasó 36 pruebas y la suite Python con perfil científico y geoespacial pasó 57. TypeScript estricto, builds real y demo y smoke de preview pasaron con instalación limpia del lockfile y Vite 7.3.8. El smoke aislado F04 usó P02 y P03 del worktree backend, replay autorizado y una base sintética. Confirmó revisión territorial en cadena, procedencia, 6.671 bytes aceptados, 32.769 bytes rechazados, restricción de métodos, recibo 201/200, GET y conflicto 409. Pasó también el smoke I02. Esto comprueba compatibilidad HTTP en loopback. La aceptación combinada de navegador con persistencia real corresponde a I03.

| Medición | Resultado |
| --- | --- |
| Real, 1 alternativa y 1 instante | 959 B de solicitud, 10.872 B de respuesta, 26 ms |
| Real, 8 alternativas y 24 instantes, pastura amplia compartida | 6.671 B de solicitud, 268.545 B de respuesta, 647 ms |
| MSW en Vite dev, navegación y opciones visibles | 1.727 ms |
| MSW en Vite dev, comparación individual visible | 575 ms, incluye la espera simulada y el sondeo de navegador |
| MSW, heap JS al final del recorrido de navegador | 28,1 MB de uso del heap en el proceso observado, sin aislamiento por ruta |
| Build real, JS inicial y Planificador diferido | 288,43 kB / 92,88 kB gzip y 28,27 kB / 9,38 kB gzip |
| Navegador sin mocks, ocho alternativas | 1.208 ms hasta opciones, 2.355 ms desde evaluar hasta render de ocho resultados, 486 ms para abrir 2.450 celdas SVG |
| Navegador sin mocks, transferencia y heap JS | 255.992 B en compare, 26.358 B en grilla y 45,8 MB de heap usado al terminar |
| Leaflet compartido, diferido hasta abrir el trazo | ≈153 kB / 45 kB gzip |

Las cifras HTTP son observaciones individuales con JSON sin comprimir. La respuesta grande requiere un mínimo teórico de 16,8 s a 128 kbps, 4,2 s a 512 kbps y 1,1 s a 2 Mbps solo para transferir el cuerpo, sin incluir latencia ni procesamiento. I03 debe medir los tres perfiles con navegador y servicios reales. El sondeo en navegador incluye red, JavaScript y actualización de DOM. Quedan por aislar esos costos y el pico de memoria por ruta. La matriz existente contempla Windows, Linux, macOS Intel y Apple Silicon. Aquí se ejecutó Windows; CI remoto, macOS y Linux quedan pendientes.

## Dependencias, Git y próximas verificaciones

`npm audit --omit=dev` informó cero avisos. La instalación completa informó cuatro entradas, dos críticas. Afectan `vitest`, `@vitest/mocker`, `tinypool` y `esbuild`. Se usó Vitest en modo run local. La migración mayor sugerida por npm requiere comprobar el árbol Vite/Vitest y la matriz de CI en un cambio aislado; evitar exponer servidores de pruebas y ejecutar configuración de confianza. Los lockfiles se conservan.

Cambios locales selectivos en `develop-frontend`: proxy `d07faf7`, contrato y transporte `85036a8`, flujo y presentación `5c8eff7`, fixtures y pruebas `28034a1` y formato `02c8111`. Se conservaron los cambios previos de hooks, skills, Impeccable y evidencia. Se respaldó el grafo local antes de la actualización AST. El resultado quedó en el árbol de trabajo con 7.153 nodos, 15.799 aristas y 348 comunidades. Sin cambios científicos o backend. Los artefactos de navegador, la base sintética, el perfil de Chrome y los registros locales se mantienen ignorados.

I03 debe verificar proxy y servicios combinados desde builds, conflictos reales de revisión en navegador y rendimiento bajo conectividad limitada. Evaluar un listado autorizado de planes por rebaño, con alcance y privacidad acordados. Hoy el acceso necesita el UUID o su enlace. F05 requiere decidir persistencia de borradores e identidades, caducidad, recuperación, conciliación y privacidad. Durante F04 el flujo usa memoria. El demo puede perder sus recibos al recargar. La meteorología operativa y la PWA quedan fuera de esta entrega.

Para repetir el smoke F04 desde un entorno autorizado, arrancar P02 en 8000 y ejecutar `python -m app.herd_api --replay <NPZ-autorizado> --database <base-privada>` en el worktree de P03 con `--port 8001` y el perfil geoespacial. Usar la configuración real de I02 para Vite y desde `app/frontend` ejecutar `node scripts/smoke-f04-proxy.mjs` con `F04_PORT` si difiere de 5173. Usar una base exclusiva de QA porque la prueba crea registros sintéticos y un plan.

La integraci?n posterior del frontend compilado con P03 y P02 queda registrada en [I03](../../phases/I03_planning_integration.md).
