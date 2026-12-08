# Línea base de datos y persistencia

## 1. Identificación del documento

| Campo | Valor |
|---|---|
| Identificador | LB02 |
| Proyecto | Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Evaluación | Evaluación 3 |
| Versión | 1.0 |
| Fecha | 02-12-2026 |
| Rama | Cristobal |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Estado | Línea base previa a la implementación |

## 2. Objetivo

Registrar las estructuras de almacenamiento, las condiciones
iniciales de los datos, las comprobaciones de integridad y
los mecanismos de respaldo y restauración.

Los resultados permitirán comparar la persistencia y la
integridad comercial antes y después de la implementación
de las mejoras de la Evaluación 3.

## 3. Inventario de bases de datos

| ID | Servicio | Motor activo previsto | Tablas | Registros |
|---|---|---|---:|---:|
| BD01 | Auth | SQLite | 1 | 9 |
| BD02 | Inventory | SQLite | 1 | 2 |
| BD03 | Orders | PostgreSQL | 2 | 15 |
| BD04 | Clients | SQLite | 1 | 3 |
| BD05 | Payments | SQLite | 1 | 4 |
| Total | 5 servicios | | 6 | 33 |

Orders conserva adicionalmente una base SQLite alternativa
con siete pedidos y ocho detalles.

Esta base alternativa no se incluye en los 33 registros
del almacenamiento activo previsto.

La coincidencia de cantidades entre SQLite y PostgreSQL
no demuestra igualdad completa de sus contenidos.

## 4. Persistencia y montajes

| Servicio | Tipo | Destino |
|---|---|---|
| Auth | Bind mount | /app/services/auth/auth.db |
| Inventory | Bind mount | /app/services/inventory/inventory.db |
| Orders | Bind mount | /app/services/orders/orders.db |
| Clients | Bind mount | /app/services/clients/clients.db |
| Payments | Bind mount | /app/services/payments/payments.db |
| PostgreSQL | Volume | /var/lib/postgresql/data |

Volumen PostgreSQL:

    backenddulcehogar_postgres_orders_data

Resultados:

- Montajes SQLite identificados: 5.
- Volúmenes PostgreSQL identificados: 1.
- Montajes con escritura habilitada: 6.
- Montajes de solo lectura: 0.

La configuración de Orders utiliza PostgreSQL dentro de
Docker Compose y conserva SQLite como alternativa local.

Se verificó una conexión efectiva desde Orders hacia
PostgreSQL mediante SQLAlchemy.

## 5. Estructuras de almacenamiento

### ENT01 - Usuario

Servicio: Auth.
Tabla: usuarios.

| Columna | Tipo SQLite | PK |
|---|---|---|
| id | INTEGER | Sí |
| nombre | VARCHAR(150) | No |
| correo | VARCHAR(150) | No |
| password_hash | VARCHAR(255) | No |
| rol | VARCHAR(30) | No |
| activo | BOOLEAN | No |

Registros iniciales: 9.

### ENT02 - Producto

Servicio: Inventory.
Tabla: productos.

| Columna | Tipo SQLite | PK |
|---|---|---|
| id | INTEGER | Sí |
| nombre | VARCHAR(150) | No |
| categoria | VARCHAR(50) | No |
| precio | INTEGER | No |
| disponible | BOOLEAN | No |

Registros iniciales: 2.

La estructura no contiene cantidades físicas de stock,
cantidades reservadas ni mecanismos de reserva.

### ENT03 - Pedido

Servicio: Orders.
Tabla: pedidos.

| Columna | Tipo PostgreSQL | PK |
|---|---|---|
| id | integer | Sí |
| cliente_id | integer | No |
| estado | character varying | No |
| total | integer | No |
| metodo_pago | character varying | No |
| estado_pago | character varying | No |
| codigo_transaccion | character varying | No |

Registros iniciales: 7.

### ENT04 - DetallePedido

Servicio: Orders.
Tabla: detalle_pedidos.

| Columna | Tipo PostgreSQL | PK |
|---|---|---|
| id | integer | Sí |
| pedido_id | integer | No |
| producto_id | integer | No |
| cantidad | integer | No |
| precio_unitario | integer | No |
| subtotal | integer | No |

Registros iniciales: 8.

### ENT05 - Cliente

Servicio: Clients.
Tabla: clientes.

| Columna | Tipo SQLite | PK |
|---|---|---|
| id | INTEGER | Sí |
| nombre | VARCHAR(150) | No |
| correo | VARCHAR(150) | No |
| telefono | VARCHAR(20) | No |
| direccion | VARCHAR(250) | No |

Registros iniciales: 3.

### ENT06 - Pago

Servicio: Payments.
Tabla: pagos.

| Columna | Tipo SQLite | PK |
|---|---|---|
| id | INTEGER | Sí |
| pedido_id | INTEGER | No |
| monto | INTEGER | No |
| metodo_pago | VARCHAR(30) | No |
| estado | VARCHAR(30) | No |

Registros iniciales: 4.

Resumen del modelo activo previsto:

- Servicios con almacenamiento: 5.
- Entidades: 6.
- Tablas: 6.
- Columnas: 34.
- Registros: 33.

## 6. Verificaciones de integridad

| ID | Comprobación | Resultado |
|---|---|---|
| BDV01 | Identificación de montajes | Correcto |
| BDV02 | Integridad de archivos SQLite | 5/5 |
| BDV03 | Identificación del volumen PostgreSQL | Correcto |
| BDV04 | Verificación de estructuras | Correcto |
| BDV05 | Conexión efectiva Orders a PostgreSQL | Correcto |
| BDV06 | Comprobación de infracciones FK SQLite | 0 |
| BDV07 | Consistencia interna PostgreSQL | Correcto |

Las consultas SQLite se ejecutaron mediante conexiones
de solo lectura.

La consistencia PostgreSQL se examinó mediante una
transacción READ ONLY.

### Consistencia interna de Orders

| Comprobación | Anomalías |
|---|---:|
| Detalles huérfanos | 0 |
| Subtotales incorrectos | 0 |
| Pedidos con total incorrecto | 0 |
| Pedidos sin detalles | 0 |
| Cantidades, precios o subtotales inválidos | 0 |

La ausencia de infracciones FK en SQLite no demuestra
que todas las relaciones lógicas estén implementadas
mediante restricciones de claves foráneas.

Tampoco acredita la consistencia entre bases independientes.

## 7. Condiciones iniciales de Auth y Clients

| Condición | Cantidad |
|---|---:|
| Usuarios registrados | 9 |
| Usuarios activos | 9 |
| Usuarios con rol cliente | 9 |
| Usuarios administradores | 0 |
| Clientes registrados | 3 |
| Usuarios sin correspondencia por correo en Clients | 6 |

La correspondencia fue examinada mediante correos
normalizados, sin imprimir información personal.

La relación actual requiere revisión antes de integrar
el registro, la autenticación y la creación de pedidos.

No se eliminaron ni modificaron registros existentes.

## 8. Condiciones iniciales de Inventory

| Condición | Cantidad |
|---|---:|
| Productos registrados | 2 |
| Productos disponibles | 2 |
| Productos de panadería | 2 |
| Productos con precio negativo | 0 |
| Productos definidos estáticamente en frontend | 43 |

Existe una diferencia entre el catálogo estático del
frontend y los registros existentes en Inventory.

La integración deberá utilizar el backend como fuente
autorizada de información comercial.

La disponibilidad actual es booleana y no permite
acreditar existencias suficientes para una cantidad
solicitada.

## 9. Condiciones iniciales de Orders

| Estado pedido | Estado pago | Método | Registros |
|---|---|---|---:|
| pendiente | aprobado | tarjeta | 3 |
| pendiente | pagado | tarjeta | 3 |
| pendiente | pendiente | tarjeta | 1 |

Resultados:

- Pedidos registrados: 7.
- Detalles registrados: 8.
- Pedidos confirmados: 0.
- Pedidos pendientes: 7.
- Pedidos confirmados sin pago aprobado: 0.
- Pedidos con estado de pago aprobado sin código: 0.

La ausencia de pedidos confirmados sin pago aprobado
no acredita la eficacia del control, porque no existen
pedidos confirmados en la línea base.

La coexistencia de los estados pagado y aprobado requiere
normalización y una estrategia de tratamiento de datos
históricos.

## 10. Condiciones iniciales de Payments

| Estado | Método | Registros |
|---|---|---:|
| aprobado | tarjeta | 3 |
| aprobado | transferencia | 1 |

Resultados:

- Pagos registrados: 4.
- Pagos aprobados: 4.
- Pagos con monto inválido: 0.
- Pedidos con pagos duplicados: 0.
- Pagos sin pedido existente: 0.

Los pagos corresponden a operaciones gestionadas por
el mecanismo de simulación del proyecto.

No se acredita procesamiento mediante una entidad
financiera real.

## 11. Consistencia entre microservicios

Se realizaron comprobaciones de referencias lógicas
entre las bases de datos independientes.

El comando 34 presentó una incidencia de procesamiento
de arreglos JSON en PowerShell 5.1.

El comando 34.1 corrigió la enumeración de los objetos
y confirmó las cantidades examinadas.

| Elemento | Cantidad examinada |
|---|---:|
| Usuarios | 9 |
| Clientes | 3 |
| Pagos | 4 |
| Pedidos | 7 |

### Resultados confirmados

| Comprobación | Resultado inicial | Resultado corregido |
|---|---:|---:|
| Usuarios sin cliente asociado | 1 | 6 |
| Pagos sin pedido existente | 1 | 0 |

Los resultados iniciales de estas dos comprobaciones
quedan reemplazados por los resultados corregidos.

### Resultados preliminares pendientes

| Comprobación | Resultado inicial | Estado |
|---|---:|---|
| Pedidos sin cliente existente | 0 | No confirmado |
| Detalles sin producto existente | 0 | No confirmado |
| Pagos con monto diferente | 0 | No confirmado |
| Pagos con método diferente | 0 | No confirmado |
| Pagos con estado diferente | 0 | No confirmado |

Estas cinco comprobaciones requieren una nueva ejecución
con el procesamiento corregido durante las pruebas
posteriores.

En particular, la distribución de métodos de pago
observada entre Orders y Payments indica que existe
al menos una discrepancia que deberá investigarse.

No se acredita consistencia comercial integral.

## 12. Registro de hallazgos

### Hallazgos de persistencia

| ID | Hallazgo | Clasificación |
|---|---|---|
| BD-H01 | Integridad estructural SQLite correcta | Favorable |
| BD-H02 | Conexión efectiva Orders a PostgreSQL | Favorable |
| BD-H03 | Consistencia interna PostgreSQL | Favorable |
| BD-H04 | Catálogo backend de 2 productos frente a 43 del frontend | Pendiente |
| BD-H05 | Almacenamiento SQLite alternativo en Orders | Identificado |
| BD-H06 | Ausencia de cantidades y reservas de stock | Brecha |
| BD-H07 | Consistencia comercial entre servicios no acreditada | Pendiente |

### Hallazgos de condiciones iniciales

| ID | Hallazgo | Clasificación |
|---|---|---|
| DAT-H01 | No existen administradores registrados | Pendiente |
| DAT-H02 | Diferencia entre cantidad de usuarios y clientes | Brecha |
| DAT-H03 | Coexistencia de estados pagado y aprobado | Brecha |
| DAT-H04 | Todos los pedidos permanecen pendientes | Brecha |
| DAT-H05 | Ausencia de pagos duplicados | Favorable |
| DAT-H06 | Ausencia de precios negativos y montos inválidos | Favorable |
| DAT-H07 | No existen confirmados sin pago aprobado | No concluyente |
| DAT-H08 | Seis usuarios sin correspondencia en Clients | Brecha |
| DAT-H09 | Los cuatro pagos tienen un pedido existente | Favorable |

DAT-H02 y DAT-H08 corresponden al mismo problema de
identidad observado con distinto nivel de detalle.

Los hallazgos no deben contabilizarse automáticamente
como incidencias independientes.

## 13. Datos ficticios y condiciones de prueba

No se ha certificado que todos los registros históricos
correspondan a datos ficticios.

Las pruebas posteriores deberán utilizar registros
controlados e identificables, evitando exponer
información personal.

| ID | Condición de prueba prevista |
|---|---|
| DTP01 | Usuario cliente ficticio activo |
| DTP02 | Usuario administrador ficticio |
| DTP03 | Segundo cliente para pruebas de propiedad |
| DTP04 | Usuario inactivo o sesión inválida |
| DTP05 | Producto disponible con cantidad conocida |
| DTP06 | Producto con stock insuficiente |
| DTP07 | Producto no disponible |
| DTP08 | Pedido pendiente controlado |
| DTP09 | Pago simulado aprobado |
| DTP10 | Pago simulado rechazado |
| DTP11 | Solicitud comercial duplicada |
| DTP12 | Dependencia temporalmente no disponible |

Estas condiciones son propuestas de preparación de pruebas.
No representan registros creados ni pruebas ejecutadas.

Los identificadores definitivos se registrarán antes
de cada ejecución.

No se realizarán transacciones financieras reales.

## 14. Respaldo de bases de datos

Identificador:

    BK-20261202-214632

Fecha: 02-12-2026.
Hora identificada: 21:46:32.

Ubicación local:

    %LOCALAPPDATA%\DulceHogar\Respaldos\20261202_214632

Los respaldos se encuentran fuera del repositorio Git.

### Inventario

| Archivo | Tamaño en bytes |
|---|---:|
| auth.db | 16384 |
| clients.db | 16384 |
| inventory.db | 12288 |
| orders.db | 20480 |
| payments.db | 16384 |
| postgres_orders.dump | 6298 |
| Total | 88218 |

Métodos utilizados:

- SQLite: API sqlite3.Connection.backup.
- PostgreSQL: pg_dump en formato personalizado.
- Transferencia de archivos: docker compose cp.

Resultados:

- Respaldos SQLite: 5/5.
- Respaldo PostgreSQL: correcto.
- Copia PostgreSQL: correcta.
- Archivos generados: 6/6.

Los archivos contienen datos existentes y deben
mantenerse privados.

No deben incorporarse al repositorio Git ni
publicarse como evidencias académicas.

## 15. Identificación SHA-256 de respaldos

| Archivo | SHA-256 |
|---|---|
| auth.db | CF225235CFDBE7D650C08F0B6E9CCE5C1433AB38F75EF153FD609A879927128F |
| clients.db | 6B7C6D01690B9CB4A826A943C90998D375184E7EB69E32F2821E3E31E89BADEE |
| inventory.db | A0C20707652F531FA76FEEAD69816358495B04161432FB69B4EE34DB1E71CB61 |
| orders.db | DA2039E281F7F778E59A71E992220316ACD1A01B564CFF944E50CC8DE71DCF01 |
| payments.db | D89C066802C2B0CD7DFB44C2770E8217145ACDCA3DE4CBBF863C2B10469FA57B |
| postgres_orders.dump | 23AECB03065954BC1C14843382AC04D49A1841DF3D926D5891D453068AA33312 |

Los hashes permiten identificar los archivos respaldados
y detectar modificaciones posteriores.

No sustituyen una prueba de restauración.

## 16. Restauración aislada

SQLite se restauró mediante copias en memoria utilizando
Python 3.12.

PostgreSQL se restauró mediante pg_restore sobre una
base temporal con nombre generado exclusivamente para
la comprobación.

| Base | Registros originales | Registros restaurados |
|---|---:|---:|
| Auth SQLite | 9 | 9 |
| Clients SQLite | 3 | 3 |
| Inventory SQLite | 2 | 2 |
| Orders SQLite | 15 | 15 |
| Payments SQLite | 4 | 4 |
| Orders PostgreSQL | 15 | 15 |
| Total | 48 | 48 |

Resultados:

- Restauraciones SQLite exitosas: 5/5.
- Integridad SQLite restaurada: 5/5.
- Restauración PostgreSQL: código 0.
- Validación PostgreSQL: código 0.
- Eliminación de base temporal: código 0.
- Coincidencia de cantidades: 48/48.

Los 48 registros incluyen la base SQLite alternativa
de Orders. No representan 48 registros comerciales únicos.

No se sobrescribieron las bases activas.

## 17. Alcance de la recuperación

La restauración acredita que los seis archivos
respaldados pudieron utilizarse para recuperar sus
estructuras y cantidades de registros examinadas.

Limitaciones:

- No se comparó individualmente cada registro.
- No se acreditó una instantánea atómica entre servicios.
- No se restauró toda la infraestructura desde cero.
- No se verificó una recuperación completa de Vault.
- No se realizó una sustitución de las bases activas.
- No se acredita recuperación ante pérdida del equipo.

Vault utiliza almacenamiento temporal en memoria.

Su recuperación requiere recrear los secretos,
políticas y tokens correspondientes.

## 18. Criterios para modificaciones posteriores

Las modificaciones deberán considerar:

- Preservación de datos históricos.
- Migraciones controladas y verificables.
- Respaldo previo a cambios de estructura.
- Correspondencia estable entre Auth y Clients.
- Cantidades de stock y reservas atómicas.
- Idempotencia en pedidos y pagos.
- Compensación ante fallos comerciales.
- Normalización de estados.
- Verificación independiente de persistencia.
- Pruebas de regresión.

No se eliminarán registros históricos para obtener
resultados favorables artificialmente.

Las estructuras adicionales que resulten necesarias
deberán justificarse durante la implementación.

## 19. Relación con otros documentos

- [Entorno y configuración](01_Entorno_y_Configuracion.md)
- [Procedimiento reproducible](03_Procedimiento_Reproducible.md)
- [Arquitectura actual](../02_Arquitectura/01_Arquitectura_Actual.md)
- [Arquitectura objetivo](../02_Arquitectura/02_Arquitectura_Objetivo.md)
- [Dependencias y contratos](../02_Arquitectura/03_Dependencias_y_Contratos.md)

## 20. Conclusión

La persistencia inicial presenta estructuras disponibles,
archivos SQLite íntegros y consistencia interna de los
pedidos almacenados en PostgreSQL.

Los seis respaldos fueron generados y restaurados
exitosamente en condiciones aisladas.

Sin embargo, existen brechas de identidad, disponibilidad
de cantidades, estados comerciales y consistencia entre
microservicios.

Estas condiciones constituyen la referencia inicial
para evaluar las mejoras del backend.

La integridad estructural y la restauración de datos
no equivalen a una validación integral del proceso
comercial.
