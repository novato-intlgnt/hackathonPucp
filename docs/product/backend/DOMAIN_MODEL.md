# Dominio ganadero y territorial

El producto ayuda a registrar rebaños y alternativas conocidas de pastoreo en condiciones de conectividad limitada. La comunidad, las especies, el acceso a GPS, la delimitación de terrenos y la necesidad de un historial individual requieren validación de campo. El piloto usa castellano. El quechua requiere revisión con hablantes locales. La persona responsable conserva la decisión de manejo. [Contexto](../PRODUCT_CONTEXT.md) · [MVP](../MVP.md)

```mermaid
erDiagram
    AMBITO_LOCAL ||--o{ REBANO : agrupa
    AMBITO_LOCAL ||--o{ PASTURA : agrupa
    AMBITO_LOCAL ||--o{ RECORRIDO : agrupa
    PASTURA o|--o{ RECORRIDO : referencia_opcional
    REBANO o|--o{ RECORRIDO : referencia_opcional
    REBANO ||--o{ REGISTRO_MANEJO : tiene
```

| Entidad | Atributos propios e invariantes | Estado |
|---|---|---|
| Ámbito de gestión | Una instalación privada es el ámbito implícito. Validar propiedad y membresías antes de introducir ámbitos persistidos | Implícito |
| Rebaño | Nombre libre obligatorio, cantidad agregada entera no negativa o desconocida. El nombre puede repetirse. Especie queda por validar | Alta, lectura, edición descriptiva y archivo implementados |
| Pastura | Nombre libre, polígono de uso pastoral declarado por la persona. Una pastura representa una zona de uso y se expone como `zone` para conservar la consulta existente. La geometría expresa uso declarado, sin valor catastral ni capacidad de carga | Alta, lectura, edición y archivo implementados |
| Recorrido guardado | Nombre, LineString manual, referencias opcionales a una pastura y a un rebaño, mismo ámbito. Múltiples recorridos pueden referir el mismo rebaño o pastura | Alta, lectura, edición y archivo implementados |
| Registro de manejo | Rebaño obligatorio. Evento inmutable `count` con cantidad absoluta o `observation` con texto. Instante de observación explícito y procedencia declarada. Un cambio de cantidad actualiza agregado y versión junto con el evento, en una transacción | Alta y lectura implementadas |
| Zona general, recorrido planificado, traza GPS, plan | Zona no pastoral, decisión futura con horario, observación real con precisión y consentimiento, y comparación asociada a `forecast_id`/revisiones tienen ciclos de vida propios | Diferidos |

Todos los registros propios usan UUID v4 canónico generable offline. El servidor asigna `created_at` y `updated_at` en UTC con segundos, y una revisión entera positiva. Para geometrías se conserva `version` como cadena decimal opaca compatible con `Versioned<T>`. `archived_at` diferencia activo (null) y archivado (UTC). La edición valida revisión base, incrementa revisión y actualiza fecha. El archivado conserva identidad y referencias, excluye del listado activo y bloquea nuevas asociaciones. El detalle sigue disponible para revisión. El MVP proyecta la revisión actual. La disponibilidad histórica de geometrías referenciadas por planes debe resolverse en P03 antes de persistir planes.

Un registro de manejo guarda `observed_at` aportado por la persona, separado de la hora de recepción del servidor. Si solo se conoce el día, una evolución debe preservar `YYYY-MM-DD` y zona civil cuando aplique, con un campo distinto. La cantidad inicial forma parte del alta. Para eventos `count`, un evento atrasado anterior al último conteo aceptado se rechaza con conflicto hasta que exista reconciliación de historial. Una corrección se registra como nuevo evento. Las observaciones pueden llegar fuera de orden y conservan su instante.

| Caso | Alcance |
|---|---|
| Crear, listar y consultar rebaños | Primer flujo reproducible P08 y candidato a integración F03 |
| Editar nombre y archivar rebaño | Implementado en P09 |
| Actualizar cantidad, anotar observaciones | Implementado en P09; formulario real pendiente |
| Crear, listar, editar y archivar pasturas | Implementado en P09 con perfil Polygon |
| Guardar, listar, editar y archivar recorridos conocidos | Implementado en P09. Asociación territorial opcional |
| Programar, comparar alternativas, sincronizar, obtener trazas | P03 para planificación y datos offline de planes. F05 se reserva para recuperar necesidades de sincronización frontend, con alcance por acordar. GPS sujeto a piloto |

La creación conserva ID durante reintentos. SQLite guarda la solicitud normalizada y la respuesta original en la misma transacción que cada alta. Para mutaciones futuras, deduplicar por ámbito e ID de operación en la misma transacción que verifica la revisión y escribe los cambios. Tras un 409 el cliente conserva las entradas y pide resolver la revisión. Las fechas del dispositivo carecen de autoridad sobre la revisión. La futura base offline del navegador es independiente de SQLite en el servidor.

El plan guardado P03 tiene UUID v4 inmutable y fecha UTC. Conserva solicitud, proyecci?n territorial, versiones y evaluaci?n en SQLite v3. El reba?o permanece referenciado por ID y revisi?n; su n?mero de cabezas queda fuera de las variables. [API P03](PLANNING_API.md)
