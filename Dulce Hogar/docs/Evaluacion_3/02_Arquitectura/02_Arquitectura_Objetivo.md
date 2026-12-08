
# Dulce Hogar — Arquitectura objetivo del sistema

## 1. Identificación del documento

| Campo | Descripción |
|---|---|
| Proyecto | Dulce Hogar |
| Caso de estudio | Caso 19 — Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Código | DWM-8480 |
| Evaluación | Evaluación 3 |
| Documento | Arquitectura objetivo |
| Identificador | ARQ-02 |
| Versión documental | 1.0 |
| Fecha de elaboración | 02-12-2026 |
| Etapa | Etapa 1 — Línea base y alcance |
| Estado | Propuesta pendiente de implementación y validación |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Documento relacionado | ARQ-01 — Arquitectura actual |

## 2. Propósito y alcance

El presente documento establece la arquitectura objetivo del sistema Dulce Hogar para la Evaluación 3.

Su propósito consiste en orientar la evolución de la arquitectura existente, considerando las brechas técnicas identificadas, las observaciones del docente y los recorridos funcionales seleccionados.

Los objetivos principales son:

- Integrar el frontend con los servicios backend.
- Consolidar el API Gateway como punto de acceso comercial.
- Implementar cantidades reales de inventario.
- Incorporar reservas atómicas de stock.
- Garantizar la integridad de pedidos y pagos.
- Incorporar mecanismos de idempotencia.
- Implementar compensación ante fallos parciales.
- Reforzar autenticación, autorización y revocación.
- Mejorar el aislamiento de los servicios.
- Reforzar la gestión de secretos.
- Justificar experimentalmente el uso de gRPC.
- Integrar consultas GraphQL en pantallas reales.
- Garantizar la reproducibilidad de las pruebas.
- Facilitar la trazabilidad de operaciones.
- Documentar la evolución del backend.

La arquitectura objetivo representa una propuesta técnica.

Las funcionalidades descritas deberán implementarse, probarse y acreditarse mediante evidencias antes de considerarse completadas.

## 3. Principios y restricciones de implementación

### 3.1. Principios arquitectónicos

La evolución del sistema se realizará considerando los siguientes principios:

| ID | Principio | Aplicación |
|---|---|---|
| PA01 | Separación de responsabilidades | Mantener responsabilidades específicas por servicio |
| PA02 | Persistencia independiente | Cada servicio administra sus propios datos |
| PA03 | Integridad comercial | Evitar inconsistencias entre inventario, pedidos y pagos |
| PA04 | Seguridad por diseño | Incorporar controles en las operaciones protegidas |
| PA05 | Mínimo privilegio | Limitar permisos y accesos internos |
| PA06 | Contratos explícitos | Definir solicitudes, respuestas y errores |
| PA07 | Tolerancia a fallos | Gestionar errores y fallos parciales |
| PA08 | Idempotencia | Evitar efectos comerciales duplicados |
| PA09 | Observabilidad | Permitir seguimiento de operaciones |
| PA10 | Reproducibilidad | Permitir repetir instalaciones y pruebas |
| PA11 | Evolución incremental | Implementar y validar cambios progresivamente |
| PA12 | Simplicidad | Evitar componentes innecesarios |

### 3.2. Restricción sobre archivos existentes

La implementación deberá realizarse prioritariamente mediante modificaciones de los archivos existentes del proyecto.

Se establece lo siguiente:

- Mantener la estructura existente del backend.
- Mantener los cinco microservicios actuales.
- Mantener el API Gateway existente.
- Reutilizar los archivos HTML, CSS y JavaScript existentes.
- Reutilizar los modelos, funciones y configuraciones existentes.
- Reutilizar los archivos Docker y Vault existentes.
- Reutilizar los archivos de pruebas existentes cuando sea posible.
- Evitar duplicaciones innecesarias de código.
- Evitar la creación de nuevos archivos de código sin autorización previa.

Si una necesidad técnica exige incorporar un archivo nuevo, deberá justificarse y solicitarse autorización antes de su creación.

Se permite crear archivos nuevos destinados exclusivamente a documentación y evidencias.

Los archivos generados durante la ejecución, como bases de datos, registros y artefactos de prueba, deberán gestionarse de manera controlada y no confundirse con nuevos archivos de código fuente.

### 3.3. Restricciones tecnológicas

Se mantendrán las tecnologías existentes:

- Python.
- FastAPI.
- REST.
- GraphQL.
- gRPC.
- SQLite.
- PostgreSQL.
- JWT.
- Argon2.
- HashiCorp Vault.
- Docker.
- Docker Compose.
- NGINX.
- HTML.
- CSS.
- JavaScript.
- Bootstrap.
- Git y GitHub.

No se contempla incorporar nuevos microservicios, Kubernetes, una aplicación móvil nativa ni una pasarela bancaria real.

La incorporación de tecnologías adicionales deberá justificarse previamente.

### 3.4. Restricciones comerciales

Los pagos continuarán siendo simulados.

El sistema no deberá solicitar ni almacenar datos reales de tarjetas bancarias.

Los usuarios, clientes, productos y operaciones utilizados durante las pruebas deberán corresponder a datos ficticios o controlados.

## 4. Arquitectura objetivo general

La arquitectura objetivo conservará los componentes existentes y reforzará sus responsabilidades y mecanismos de comunicación.

### 4.1. Componentes

| ID | Componente | Responsabilidad objetivo |
|---|---|---|
| CT01 | Frontend | Interfaz comercial integrada |
| CT02 | API Gateway | Acceso centralizado, autorización y agregación |
| CT03 | Auth Service | Identidad, autenticación, roles y sesiones |
| CT04 | Inventory Service | Productos, cantidades y reservas |
| CT05 | Orders Service | Pedidos, coordinación e integridad comercial |
| CT06 | Clients Service | Identidad comercial y datos de clientes |
| CT07 | Payments Service | Pagos simulados y reconciliación |
| CT08 | Vault | Gestión controlada de secretos |
| CT09 | PostgreSQL | Persistencia de Orders |
| CT10 | NGINX | Publicación web y posible intermediación HTTP |
| CT11 | Docker Compose | Ejecución reproducible y aislamiento |

### 4.2. Distribución de responsabilidades

El frontend será responsable de presentar información y gestionar la interacción del usuario.

El Gateway será responsable de centralizar el acceso externo, validar las solicitudes y aplicar los controles de autorización correspondientes.

Los microservicios conservarán la responsabilidad sobre sus operaciones comerciales y sus datos.

La lógica comercial definitiva no deberá depender exclusivamente de validaciones realizadas en el navegador.

### 4.3. Acceso externo

Las operaciones comerciales del frontend deberán realizarse mediante el Gateway.

Los servicios privados no deberán depender de su exposición directa al navegador.

La configuración final de puertos y redes deberá permitir tanto el funcionamiento comercial como la ejecución controlada de pruebas técnicas.

## 5. Integración del frontend

### 5.1. Objetivo

Transformar el frontend existente en una interfaz comercial integrada con el backend.

Se conservarán la identidad visual, las categorías, los componentes de navegación y la estructura general del sitio.

### 5.2. Pantallas existentes

| ID | Archivo existente | Evolución prevista |
|---|---|---|
| PAN01 | index.html | Autenticación, registro y navegación integrada |
| PAN02 | panaderia.html | Catálogo real de panadería |
| PAN03 | pasteleria.html | Catálogo real de pastelería |
| PAN04 | bolleria.html | Catálogo real de bollería |
| PAN05 | producto.html | Detalle dinámico desde el backend |
| PAN06 | contacto.html | Revisión de alcance y comportamiento |

### 5.3. Vistas funcionales propuestas

| ID | Vista lógica | Responsabilidad |
|---|---|---|
| PAN07 | Finalización de compra | Validar carrito y registrar pedido |
| PAN08 | Pago | Ejecutar pago simulado |
| PAN09 | Confirmación | Mostrar resultado comercial |
| PAN10 | Pedidos propios | Consultar historial autorizado |
| PAN11 | Detalle de pedido | Mostrar información agregada |
| PAN12 | Administración | Interfaz administrativa condicional |

Los identificadores PAN07 a PAN12 representan vistas funcionales.

No constituyen una autorización para crear nuevos archivos HTML.

Estas vistas podrán implementarse mediante componentes, secciones, ventanas modales u otras estructuras dentro de los archivos existentes.

La decisión definitiva deberá considerar usabilidad, mantenibilidad y compatibilidad con la estructura actual.

### 5.4. Catálogo

El catálogo deberá obtener la información comercial desde Inventory Service mediante el Gateway.

Los productos deberán contar con identificadores coherentes entre frontend y backend.

El frontend deberá presentar:

- Nombre del producto.
- Categoría.
- Precio.
- Disponibilidad.
- Información descriptiva cuando corresponda.
- Imagen asociada cuando corresponda.

La incorporación de atributos adicionales al modelo Producto deberá justificarse según las necesidades de la interfaz.

El precio definitivo deberá proceder del backend.

### 5.5. Detalle de producto

La página producto.html deberá consultar el producto seleccionado mediante su identificador real.

Se eliminará la dependencia de una consulta GraphQL asociada permanentemente a un identificador fijo.

La interfaz deberá gestionar:

- Producto encontrado.
- Producto inexistente.
- Producto no disponible.
- Error de comunicación.
- Estado de carga.

### 5.6. Carrito

El carrito existente podrá mantener su almacenamiento local.

Sin embargo, deberá considerarse un estado provisional de selección.

El carrito no deberá:

- Reservar inventario por sí solo.
- Determinar el precio comercial definitivo.
- Garantizar disponibilidad sin consultar el backend.
- Permitir manipular el importe definitivo del pedido.

Durante la finalización de compra, el backend deberá validar nuevamente los productos, cantidades y precios.

### 5.7. Autenticación

Las solicitudes de registro e inicio de sesión deberán canalizarse mediante el Gateway.

El frontend deberá gestionar:

- Credenciales inválidas.
- Registro duplicado.
- Sesión válida.
- Sesión expirada.
- Sesión revocada.
- Acceso no autorizado.
- Fallos de comunicación.

La interfaz podrá utilizar información de sesión para adaptar la navegación.

La autorización efectiva deberá ejecutarse en el backend.

### 5.8. Compra y pago

La interfaz deberá permitir:

1. Seleccionar productos.
2. Gestionar el carrito.
3. Identificar al cliente autenticado.
4. Solicitar el registro del pedido.
5. Mostrar el importe validado por el backend.
6. Ejecutar el pago simulado.
7. Mostrar el resultado comercial.
8. Consultar el pedido registrado.

Los botones deberán gestionar solicitudes en curso para reducir envíos accidentales repetidos.

La protección definitiva contra duplicaciones deberá implementarse en el backend.

### 5.9. Estados de interfaz

| Estado | Comportamiento esperado |
|---|---|
| Carga | Informar que existe una operación en curso |
| Éxito | Mostrar el resultado confirmado |
| Vacío | Informar ausencia de datos |
| Validación | Identificar datos inválidos |
| Rechazo | Informar el motivo comercial permitido |
| Error técnico | Informar problemas de comunicación |
| Sesión expirada | Solicitar nueva autenticación |
| Resultado incierto | Evitar confirmar una operación no acreditada |

### 5.10. Diseño adaptable

Se conservará el diseño responsive existente.

La validación deberá considerar escritorio y dispositivos móviles mediante dimensiones de pantalla documentadas.

También deberán revisarse la navegación, los formularios, las ventanas modales, el contraste y la presentación de mensajes.

## 6. API Gateway

### 6.1. Objetivo

Consolidar el Gateway como punto central de acceso para las operaciones comerciales.

### 6.2. Responsabilidades

- Recibir solicitudes del frontend.
- Validar solicitudes y contratos.
- Gestionar autenticación y autorización.
- Obtener secretos autorizados.
- Canalizar solicitudes hacia los microservicios.
- Ejecutar consultas GraphQL.
- Agregar información de diferentes subsistemas.
- Gestionar errores de comunicación.
- Facilitar la trazabilidad de operaciones.

### 6.3. Dependencias objetivo

| Servicio | Finalidad |
|---|---|
| Auth | Registro, autenticación y gestión de sesiones |
| Inventory | Catálogo y operaciones autorizadas |
| Orders | Registro y consulta de pedidos |
| Clients | Identidad comercial |
| Payments | Registro y consulta de pagos |
| Vault | Obtención controlada de secretos |

### 6.4. Operaciones externas propuestas

| Operación | Mecanismo previsto |
|---|---|
| Registro de usuario | REST |
| Inicio de sesión | REST |
| Cierre de sesión | REST |
| Consulta de catálogo | GraphQL |
| Consulta de producto | GraphQL |
| Registro de pedido | REST |
| Registro de pago | REST |
| Consulta de pedidos propios | GraphQL |
| Consulta agregada de pedido | GraphQL |
| Operaciones administrativas | REST |

La selección de REST para operaciones comerciales de escritura y GraphQL para consultas constituye una decisión preliminar de diseño.

No implica que GraphQL sea técnicamente incapaz de realizar mutaciones.

Los contratos definitivos deberán documentarse antes de su implementación.

### 6.5. Agregación GraphQL

La consulta resumenPedido deberá evolucionar para presentar información comercial relevante procedente de múltiples subsistemas.

La agregación podrá incluir:

- Identificador del pedido.
- Estado del pedido.
- Productos asociados.
- Cantidades históricas.
- Precios históricos.
- Importe total.
- Estado del pago.
- Información descriptiva autorizada.

La información histórica del pedido deberá obtenerse desde Orders Service.

La información actual del producto podrá obtenerse desde Inventory Service.

La información del pago podrá obtenerse desde Payments Service.

La consulta deberá utilizarse en una vista real del frontend.

### 6.6. Seguridad GraphQL

El Gateway deberá mantener y validar:

- Límites de profundidad.
- Límites de campos.
- Validación de argumentos.
- Autorización por recurso.
- Protección de información sensible.
- Control de consultas inválidas.
- Gestión de fallos parciales.

La consulta de un pedido ajeno deberá rechazarse sin exponer información comercial no autorizada.

## 7. Auth Service

### 7.1. Objetivo

Consolidar la gestión de identidad, autenticación, roles y sesiones.

### 7.2. Responsabilidades objetivo

- Registrar usuarios.
- Validar credenciales.
- Mantener contraseñas protegidas mediante Argon2.
- Emitir tokens JWT.
- Gestionar roles.
- Verificar usuarios activos.
- Gestionar revocación de sesiones.
- Facilitar la vinculación con Clients Service.
- Obtener secretos autorizados desde Vault.

### 7.3. Roles

| Rol | Descripción |
|---|---|
| Visitante | Usuario no autenticado |
| Cliente | Usuario autenticado con operaciones comerciales propias |
| Administrador | Usuario autorizado para operaciones administrativas |

El visitante representa un estado de acceso y no necesariamente un rol persistido en la base de datos.

El registro público deberá asignar exclusivamente el rol cliente.

No deberá permitirse la asignación autónoma de privilegios administrativos.

### 7.4. Identidad

Se deberá establecer una relación estable entre la identidad autenticada y la identidad comercial.

El correo electrónico podrá utilizarse como atributo de identificación, pero no deberá ser el único mecanismo permanente de vinculación si su modificación puede producir inconsistencias.

La solución definitiva deberá garantizar que un usuario autenticado solo opere sobre los recursos que le correspondan.

### 7.5. Tokens

Se conservará JWT como mecanismo de autenticación.

Se evaluará la incorporación de atributos necesarios para:

- Identificación estable.
- Control de emisión.
- Control de expiración.
- Identificación individual de tokens.
- Revocación.
- Validación de contexto.

La estructura definitiva del token deberá documentarse antes de modificar los contratos.

### 7.6. Revocación

El cierre de sesión deberá producir un efecto verificable en el backend.

Un token revocado no deberá permitir nuevas operaciones protegidas.

La eliminación del token desde sessionStorage no constituirá por sí sola una revocación efectiva.

La estrategia deberá considerar persistencia, expiración y disponibilidad del mecanismo de validación.

## 8. Inventory Service

### 8.1. Objetivo

Evolucionar desde una disponibilidad booleana hacia una gestión efectiva de cantidades y reservas de inventario.

### 8.2. Responsabilidades objetivo

- Administrar productos.
- Administrar cantidades de inventario.
- Consultar disponibilidad real.
- Reservar cantidades.
- Liberar reservas.
- Consumir reservas.
- Evitar cantidades negativas.
- Gestionar operaciones concurrentes.
- Proteger operaciones administrativas.
- Mantener información comercial coherente.

### 8.3. Evolución del modelo Producto

Se conservará la entidad Producto existente.

Se evaluará incorporar atributos o estructuras que permitan representar:

- Cantidad física de inventario.
- Cantidad reservada.
- Cantidad disponible.
- Estado comercial del producto.

La representación definitiva deberá evitar redundancias que puedan producir inconsistencias.

La cantidad disponible podrá calcularse a partir de la cantidad física y la cantidad reservada.

### 8.4. Reglas de inventario

Se deberán mantener las siguientes condiciones:

- Stock físico mayor o igual a cero.
- Stock reservado mayor o igual a cero.
- Stock reservado menor o igual al stock físico.
- Stock disponible mayor o igual a cero.
- Cantidades solicitadas mayores que cero.
- Productos deshabilitados no disponibles para nuevas compras.

La disponibilidad comercial deberá considerar tanto el estado del producto como la cantidad solicitada.

### 8.5. Operaciones objetivo

| Operación | Finalidad |
|---|---|
| Consultar productos | Obtener catálogo real |
| Consultar producto | Obtener información individual |
| Consultar stock | Verificar disponibilidad |
| Reservar stock | Apartar cantidades para un pedido |
| Liberar reserva | Recuperar cantidades disponibles |
| Consumir reserva | Consolidar una compra |
| Modificar stock | Actualización administrativa autorizada |

### 8.6. Comunicación gRPC

La operación CheckStock deberá evolucionar para comprobar cantidades reales.

La consulta de disponibilidad no deberá confundirse con una reserva.

La reserva deberá realizarse mediante una operación atómica que impida que dos solicitudes concurrentes utilicen simultáneamente las mismas unidades disponibles.

La selección del mecanismo REST o gRPC para operaciones de reserva deberá justificarse durante el diseño de contratos.

## 9. Orders Service

### 9.1. Objetivo

Garantizar que el registro de pedidos sea consistente, autorizado, reproducible y resistente a duplicaciones.

### 9.2. Responsabilidades objetivo

- Identificar al cliente autorizado.
- Validar productos y cantidades.
- Obtener precios desde Inventory.
- Coordinar reservas de stock.
- Registrar pedidos y detalles.
- Calcular importes definitivos.
- Gestionar idempotencia.
- Coordinar estados comerciales.
- Gestionar compensaciones.
- Facilitar consultas autorizadas.

### 9.3. Registro objetivo de pedido

El registro de un pedido deberá contemplar:

1. Validación de la identidad autenticada.
2. Identificación del cliente comercial.
3. Validación de productos y cantidades.
4. Consolidación de productos repetidos cuando corresponda.
5. Verificación de idempotencia.
6. Solicitud de reserva atómica.
7. Obtención de precios autorizados.
8. Cálculo de subtotales y total.
9. Persistencia del pedido y sus detalles.
10. Confirmación del resultado de registro.

Si la reserva se realiza correctamente, pero la persistencia del pedido falla, deberá ejecutarse una compensación o registrarse una operación pendiente de recuperación.

### 9.4. Estados comerciales

Se conservarán inicialmente los estados existentes:

- pendiente.
- confirmado.
- cancelado.

Podrán incorporarse estados técnicos adicionales si resultan necesarios para representar operaciones inciertas o pendientes de recuperación.

La decisión deberá evitar confundir estados técnicos con estados comerciales.

### 9.5. Reglas de transición

| Estado inicial | Estado objetivo | Condición |
|---|---|---|
| pendiente | confirmado | Pago aprobado y reserva consumida de forma consistente |
| pendiente | cancelado | Cancelación autorizada y tratamiento de la reserva |
| confirmado | confirmado | Repetición idempotente de una operación equivalente |
| cancelado | cancelado | Repetición idempotente de una operación equivalente |

Las transiciones no autorizadas deberán rechazarse.

Un pedido no deberá confirmarse exclusivamente mediante una modificación manual del estado sin verificar las condiciones comerciales requeridas.

### 9.6. Persistencia

PostgreSQL continuará siendo el motor principal de Orders dentro del entorno Docker.

La alternativa SQLite deberá mantenerse o adaptarse según las necesidades de compatibilidad y reproducibilidad.

Las diferencias de comportamiento transaccional entre motores deberán considerarse durante las pruebas.

## 10. Clients Service

### 10.1. Objetivo

Consolidar la identidad comercial y su relación con los usuarios autenticados.

### 10.2. Responsabilidades objetivo

- Registrar clientes.
- Consultar clientes autorizados.
- Mantener información comercial.
- Vincular clientes con usuarios.
- Evitar duplicaciones.
- Proteger información personal.
- Facilitar la validación de propiedad.

### 10.3. Vinculación con Auth

El registro de un usuario cliente deberá permitir establecer una relación comercial verificable.

La solución deberá considerar:

- Identificador estable del usuario.
- Identificador del cliente.
- Correo electrónico normalizado.
- Prevención de registros duplicados.
- Recuperación ante fallos parciales.

No se deberá confiar exclusivamente en un identificador de cliente enviado por el navegador.

### 10.4. Fallos parciales

Si el registro de identidad se realiza correctamente, pero falla la creación del cliente comercial, el sistema deberá evitar presentar el proceso como completamente exitoso.

La estrategia podrá contemplar compensación, recuperación o finalización idempotente.

La alternativa definitiva deberá documentarse antes de su implementación.

### 10.5. Protección de datos

Las consultas y modificaciones deberán limitarse a los recursos autorizados.

Los secretos internos no deberán exponerse al frontend.

Los datos utilizados en las evidencias deberán ser ficticios o estar debidamente protegidos.

## 11. Payments Service

### 11.1. Objetivo

Garantizar consistencia entre pagos simulados, pedidos y reservas de inventario.

### 11.2. Responsabilidades objetivo

- Registrar pagos simulados.
- Validar pedidos.
- Validar importes.
- Validar métodos de pago.
- Evitar operaciones duplicadas.
- Gestionar resultados de pago.
- Comunicar resultados a Orders.
- Facilitar reconciliación.
- Permitir consultas autorizadas.

### 11.3. Validación comercial

El importe definitivo deberá obtenerse desde la información autorizada del pedido.

El navegador no deberá determinar de manera definitiva el monto del pago.

El servicio deberá verificar:

- Existencia del pedido.
- Identidad comercial autorizada.
- Estado del pedido.
- Estado del pago.
- Importe correspondiente.
- Método de pago permitido.
- Identificador de idempotencia cuando corresponda.

### 11.4. Pago aprobado

Un pago aprobado deberá conducir a una finalización comercial consistente.

El proceso deberá garantizar:

1. Registro verificable del resultado del pago.
2. Actualización correspondiente del pedido.
3. Consumo de la reserva de inventario.
4. Confirmación comercial cuando las condiciones estén acreditadas.
5. Respuesta coherente hacia el frontend.

El orden técnico exacto deberá definirse considerando fallos parciales y mecanismos de recuperación.

### 11.5. Pago rechazado

Un pago rechazado no deberá producir una confirmación comercial exitosa.

La política de cancelación, liberación de reserva o reintento deberá definirse explícitamente.

Si la política establece cancelación definitiva, la reserva deberá liberarse.

Si la política permite reintentos, deberá definirse durante cuánto tiempo permanece válida la reserva.

### 11.6. Resultado incierto

Un fallo de comunicación no deberá interpretarse automáticamente como un pago rechazado.

Si no es posible determinar el resultado definitivo, el sistema deberá:

- Registrar o identificar la operación pendiente.
- Evitar duplicar el pago.
- Consultar el estado autorizado.
- Ejecutar reconciliación.
- Informar un estado coherente al usuario.

### 11.7. Restricción de simulación

Los pagos permanecerán dentro de un entorno académico simulado.

No se contempla comunicación con bancos, procesamiento de tarjetas reales ni almacenamiento de información financiera sensible.

## 12. Persistencia e integridad comercial

### 12.1. Persistencia objetivo

| ID | Servicio | Motor previsto |
|---|---|---|
| BD01 | Auth | SQLite |
| BD02 | Inventory | SQLite |
| BD03 | Orders | PostgreSQL |
| BD04 | Clients | SQLite |
| BD05 | Payments | SQLite |

Cada servicio conservará la propiedad de sus datos.

No se deberán realizar modificaciones directas sobre la base de datos de otro microservicio como mecanismo habitual de integración.

### 12.2. Entidades existentes

| ID | Entidad | Evolución prevista |
|---|---|---|
| ENT01 | Usuario | Identidad, roles y sesiones |
| ENT02 | Producto | Cantidades y disponibilidad |
| ENT03 | Pedido | Coordinación e idempotencia |
| ENT04 | DetallePedido | Integridad histórica |
| ENT05 | Cliente | Vinculación con identidad |
| ENT06 | Pago | Consistencia y reconciliación |

### 12.3. Estructuras candidatas

| ID | Estructura | Servicio candidato |
|---|---|---|
| ENT07 | Reserva de inventario | Inventory |
| ENT08 | Registro de idempotencia de pedidos | Orders |
| ENT09 | Registro de idempotencia de pagos | Payments |
| ENT10 | Registro de revocación | Auth |
| ENT11 | Registro de intentos de pago | Payments |
| ENT12 | Operaciones pendientes de recuperación | Por definir |

Estas estructuras son candidatas de diseño.

No implican necesariamente la creación de seis tablas nuevas.

Podrán implementarse mediante entidades existentes, atributos adicionales o estructuras persistentes específicas, según la solución técnica seleccionada.

Tampoco implican autorización para crear nuevos archivos de código.

### 12.4. Integridad histórica

Los pedidos deberán conservar los precios y cantidades utilizados durante su registro.

Una modificación posterior del precio de un producto no deberá modificar automáticamente el importe histórico de un pedido.

La eliminación o deshabilitación de productos deberá considerar su relación con pedidos anteriores.

### 12.5. Evolución de bases de datos

Las modificaciones de modelos deberán considerar:

- Conservación de datos existentes.
- Copias de seguridad.
- Compatibilidad de esquemas.
- Restricciones de integridad.
- Procedimientos de migración.
- Restauración reproducible.
- Validación posterior.

La creación automática de tablas no deberá considerarse suficiente para modificar columnas de tablas previamente existentes.

No se deberán eliminar bases de datos o volúmenes existentes sin autorización y sin evaluar previamente el impacto.

## 13. Reservas atómicas

### 13.1. Objetivo

Evitar que diferentes pedidos utilicen simultáneamente las mismas cantidades de inventario.

### 13.2. Conceptos

| Concepto | Descripción |
|---|---|
| Stock físico | Cantidad total existente |
| Stock reservado | Cantidad apartada para operaciones pendientes |
| Stock disponible | Cantidad utilizable en nuevas operaciones |
| Reserva | Asignación temporal o controlada de cantidades |
| Liberación | Devolución de cantidades reservadas a disponibilidad |
| Consumo | Consolidación de cantidades asociadas a una compra |

### 13.3. Relación de cantidades

Stock disponible = Stock físico - Stock reservado.

Esta relación constituye una regla conceptual.

La implementación definitiva deberá garantizar que las cantidades permanezcan consistentes incluso ante solicitudes concurrentes.

### 13.4. Ejemplo de reserva

Estado inicial:

| Concepto | Cantidad |
|---|---:|
| Stock físico | 10 |
| Stock reservado | 0 |
| Stock disponible | 10 |

Solicitud de pedido por dos unidades:

| Concepto | Cantidad |
|---|---:|
| Stock físico | 10 |
| Stock reservado | 2 |
| Stock disponible | 8 |

Si el pago se aprueba y la reserva se consume:

| Concepto | Cantidad |
|---|---:|
| Stock físico | 8 |
| Stock reservado | 0 |
| Stock disponible | 8 |

Si el pago se rechaza definitivamente y la reserva se libera:

| Concepto | Cantidad |
|---|---:|
| Stock físico | 10 |
| Stock reservado | 0 |
| Stock disponible | 10 |

Si el resultado del pago permanece incierto:

| Concepto | Cantidad |
|---|---:|
| Stock físico | 10 |
| Stock reservado | 2 |
| Stock disponible | 8 |

El último escenario supone que la reserva todavía no ha sido consumida y permanece pendiente de reconciliación.

### 13.5. Atomicidad

La comprobación y modificación de cantidades deberán realizarse dentro de una operación transaccional controlada.

No será suficiente:

1. Consultar disponibilidad.
2. Finalizar la consulta.
3. Modificar posteriormente el stock sin protección de concurrencia.

La implementación deberá utilizar mecanismos compatibles con el motor de persistencia de Inventory.

### 13.6. Reservas de múltiples productos

Si un pedido contiene varios productos, la operación deberá evitar reservas parciales no controladas.

Si uno de los productos no dispone de cantidades suficientes, el resultado deberá ser coherente con la política de reserva definida.

La estrategia preferente será realizar una reserva conjunta atómica dentro de Inventory cuando las operaciones involucren su propia base de datos.

### 13.7. Ciclo de vida

Los estados candidatos de una reserva son:

- activa.
- consumida.
- liberada.

Podrán incorporarse estados adicionales para representar expiración o recuperación cuando resulte necesario.

La política de expiración deberá definirse antes de implementar la gestión automática de reservas.

## 14. Idempotencia y compensación

### 14.1. Idempotencia

La idempotencia deberá evitar que una solicitud repetida produzca múltiples efectos comerciales equivalentes.

Las operaciones prioritarias son:

- Registro de pedidos.
- Reserva de inventario.
- Registro de pagos.
- Actualización de resultados de pago.
- Consumo de reservas.
- Liberación de reservas.

### 14.2. Identificador de idempotencia

Se evaluará utilizar un identificador de operación asociado a cada solicitud comercial.

El identificador deberá relacionarse con:

- Usuario o cliente autorizado.
- Tipo de operación.
- Datos relevantes de la solicitud.
- Resultado registrado.
- Estado de procesamiento.

### 14.3. Comportamiento esperado

| Escenario | Resultado esperado |
|---|---|
| Primera solicitud válida | Ejecutar operación |
| Repetición equivalente | Recuperar resultado sin duplicar efectos |
| Mismo identificador con datos diferentes | Rechazar conflicto |
| Solicitud todavía en procesamiento | Informar estado controlado |
| Resultado incierto | Recuperar o reconciliar antes de repetir |

La estrategia deberá considerar solicitudes concurrentes y persistencia del resultado.

Una restricción de unicidad aislada no constituye por sí sola una implementación completa de idempotencia.

### 14.4. Compensación

La compensación permitirá corregir efectos parciales cuando una operación distribuida no pueda completarse.

| Escenario | Tratamiento objetivo |
|---|---|
| Reserva exitosa y pedido no persistido | Liberar reserva o registrar recuperación |
| Registro parcial de identidad comercial | Completar o compensar registro |
| Pago rechazado definitivamente | Aplicar política de cancelación y reserva |
| Pago aprobado con actualización incompleta | Reconciliar estados |
| Reserva consumida con confirmación incompleta | Recuperar operación sin consumir nuevamente |
| Fallo durante una compensación | Registrar operación pendiente de recuperación |

### 14.5. Consistencia distribuida

Las transacciones locales no garantizan automáticamente atomicidad entre microservicios independientes.

La arquitectura deberá coordinar operaciones mediante estados persistentes, identificadores y acciones compensatorias.

No se deberá afirmar que existe una transacción distribuida global si no se ha implementado y demostrado dicho mecanismo.

### 14.6. Reintentos

Los reintentos deberán considerar:

- Naturaleza de la operación.
- Existencia de idempotencia.
- Estado previo.
- Tiempo máximo de espera.
- Posibilidad de duplicación.
- Disponibilidad de dependencias.

No deberán repetirse automáticamente operaciones comerciales de escritura cuyo resultado sea desconocido sin un mecanismo de recuperación seguro.

## 15. Seguridad, roles y revocación

### 15.1. Objetivo

Reforzar los controles existentes y garantizar que las operaciones comerciales se ejecuten únicamente por usuarios y servicios autorizados.

### 15.2. Matriz preliminar de permisos

| Operación | Visitante | Cliente | Administrador |
|---|---|---|---|
| Consultar catálogo | Sí | Sí | Sí |
| Consultar producto | Sí | Sí | Sí |
| Gestionar carrito local | Sí | Sí | Según interfaz |
| Registrarse | Sí | No requerido | No requerido |
| Iniciar sesión | Sí | No requerido | No requerido |
| Registrar pedido propio | No | Sí | No por defecto |
| Registrar pago propio | No | Sí | No por defecto |
| Consultar pedidos propios | No | Sí | No por defecto |
| Consultar pedidos ajenos | No | No | Solo autorización explícita |
| Modificar inventario | No | No | Sí |
| Cerrar sesión | No | Sí | Sí |
| Asignar roles administrativos | No | No | Fuera del alcance público |

La matriz constituye una propuesta preliminar.

El administrador no deberá recibir automáticamente acceso ilimitado a datos personales o comerciales.

### 15.3. Autorización por recurso

La autenticación válida no será suficiente para acceder a cualquier recurso.

El sistema deberá verificar la propiedad o autorización correspondiente.

Las operaciones protegidas deberán identificar al usuario mediante información validada por el backend.

### 15.4. Autorización interna

Los servicios privados deberán verificar que las solicitudes internas provengan de componentes autorizados.

Se conservarán y reforzarán los mecanismos existentes de secretos internos.

Las operaciones administrativas de Inventory deberán incorporar controles equivalentes.

### 15.5. Revocación

Se deberá implementar un mecanismo que permita invalidar sesiones o tokens antes de su expiración natural.

La revocación deberá verificarse mediante solicitudes posteriores a operaciones protegidas.

### 15.6. Gestión de errores

Las respuestas de seguridad no deberán revelar:

- Contraseñas.
- Tokens.
- Secretos internos.
- Claves de firma.
- Información innecesaria de usuarios.
- Detalles internos que faciliten accesos no autorizados.

### 15.7. Escenarios de seguridad

Se deberán validar, como mínimo:

- Solicitud sin autenticación.
- Token inválido.
- Token expirado.
- Token revocado.
- Rol insuficiente.
- Acceso a recurso ajeno.
- Secreto interno incorrecto.
- Secreto interno ausente.
- Intento de manipulación de identidad.
- Intento de modificación administrativa no autorizada.

### 15.8. Seguridad del frontend

La interfaz deberá utilizar mecanismos seguros de presentación de datos.

Se evitará insertar contenido no confiable directamente mediante HTML dinámico sin controles adecuados.

La estrategia de almacenamiento de sesión deberá considerar los riesgos de acceso desde JavaScript y la protección contra ejecución de scripts no autorizados.

## 16. Infraestructura Docker, Vault y TLS

### 16.1. Docker Compose

Se conservará Docker Compose como mecanismo de ejecución local.

La configuración deberá evolucionar para mejorar:

- Segmentación de redes.
- Control de puertos.
- Dependencias entre servicios.
- Comprobaciones de salud.
- Configuración reproducible.
- Persistencia.
- Gestión de secretos.

### 16.2. Segmentación de red

Se evaluará una separación lógica entre:

- Acceso público.
- Comunicaciones internas.
- Persistencia.

La segmentación deberá limitar las comunicaciones innecesarias sin impedir las dependencias autorizadas.

No será suficiente retirar puertos publicados si los servicios mantienen accesos internos innecesarios.

### 16.3. Exposición de puertos

| Componente | Exposición objetivo |
|---|---|
| Frontend | Acceso autorizado desde el navegador |
| Gateway | Acceso público controlado o mediante NGINX |
| Auth | Acceso interno |
| Inventory HTTP | Acceso interno |
| Inventory gRPC | Acceso interno |
| Orders | Acceso interno |
| Clients | Acceso interno |
| Payments | Acceso interno |
| PostgreSQL | Acceso restringido |
| Vault | Acceso técnico autorizado |

Los puertos definitivos deberán establecerse considerando la configuración existente y las necesidades de validación.

Los accesos directos para pruebas técnicas deberán mantenerse controlados y documentados.

### 16.4. NGINX

Se evaluará reutilizar NGINX para centralizar el acceso web y las solicitudes hacia el Gateway.

La implementación deberá considerar los archivos de configuración existentes.

Si resulta indispensable incorporar una configuración nueva, deberá solicitarse autorización previamente.

### 16.5. Vault

Vault continuará administrando secretos autorizados.

Se deberá evaluar:

- Separación de políticas.
- Separación de tokens.
- Permisos mínimos.
- Gestión de secretos internos.
- Renovación o restauración de credenciales.
- Prevención de exposición de valores sensibles.

Los secretos no deberán incorporarse directamente al código fuente.

### 16.6. Reproducibilidad de Vault

Mientras se utilice Vault en modo desarrollo, deberá existir un procedimiento documentado para restaurar:

- Secretos.
- Políticas.
- Tokens autorizados.
- Variables de entorno.
- Conectividad de los servicios.

La utilización del modo desarrollo deberá declararse como limitación del entorno académico.

### 16.7. TLS

Se deberá diseñar y evaluar la protección de transporte mediante TLS.

La estrategia deberá identificar:

- Comunicaciones que requieren protección.
- Punto de terminación TLS.
- Gestión de certificados.
- Validación de certificados.
- Comunicaciones internas protegidas.
- Limitaciones del entorno local.

No deberá declararse protección TLS integral si únicamente se protege la comunicación externa.

La solución definitiva deberá justificarse y validarse mediante evidencias.

### 16.8. Disponibilidad

Se evaluará incorporar comprobaciones de salud que permitan distinguir:

- Servicio iniciado.
- Servicio disponible.
- Dependencia disponible.
- Servicio preparado para operaciones comerciales.

La existencia de una respuesta HTTP satisfactoria no deberá considerarse suficiente para acreditar la disponibilidad integral de todas las dependencias.

## 17. Integración REST, GraphQL y gRPC

### 17.1. REST

REST continuará utilizándose para operaciones de microservicios y comunicaciones internas que requieran contratos HTTP explícitos.

También podrá utilizarse para operaciones comerciales externas de escritura mediante el Gateway.

### 17.2. GraphQL

GraphQL se utilizará prioritariamente para consultas y agregación de información.

La integración deberá demostrar una consulta real que combine información de al menos dos subsistemas y se presente en una vista funcional del frontend.

La consulta agregada deberá mantener controles de autorización y gestión de errores.

### 17.3. gRPC

gRPC continuará utilizándose inicialmente en la comunicación entre Orders e Inventory.

La operación CheckStock deberá considerar cantidades reales.

La utilización de gRPC deberá justificarse mediante necesidades técnicas y mediciones directas.

### 17.4. Comparación experimental

La comparación REST frente a gRPC deberá considerar operaciones funcionalmente equivalentes.

Se deberán controlar:

- Datos utilizados.
- Operación evaluada.
- Entorno de ejecución.
- Concurrencia.
- Número de solicitudes.
- Repeticiones.
- Reutilización de conexiones.
- Tiempos de espera.
- Errores.
- Condiciones iniciales.

### 17.5. Métricas candidatas

| Métrica | Finalidad |
|---|---|
| Latencia media | Tiempo promedio |
| p50 | Mediana de latencia |
| p95 | Latencia del percentil 95 |
| p99 | Latencia del percentil 99 |
| Throughput | Solicitudes procesadas por unidad de tiempo |
| Tasa de errores | Proporción de operaciones fallidas |
| CPU | Consumo de procesamiento |
| Memoria | Consumo de memoria |

La metodología definitiva deberá distinguir los recursos consumidos por el generador de carga y por los servicios evaluados.

### 17.6. Decisión arquitectónica

Se deberá elaborar un registro de decisión arquitectónica que contemple:

- Contexto.
- Caracterización de demanda.
- Escenarios.
- Objetivos.
- Alternativas.
- Restricciones.
- Resultados experimentales.
- Ventajas y desventajas.
- Decisión final.
- Limitaciones.

La arquitectura no deberá afirmar que gRPC es superior a REST antes de disponer de resultados comparables.

## 18. Recorridos críticos

### 18.1. Recorridos seleccionados

| ID | Recorrido | Objetivo |
|---|---|---|
| F01 | Consulta de catálogo | Demostrar lectura real |
| F02 | Autenticación y acceso protegido | Demostrar seguridad |
| F03 | Registro de pedido | Demostrar persistencia y reservas |
| F04 | Pago y finalización | Demostrar integridad comercial |
| F09 | Consulta agregada | Demostrar integración GraphQL |

### 18.2. F01 — Consulta de catálogo

Componentes principales:

- Frontend.
- Gateway.
- Inventory.

Resultado objetivo:

El usuario consulta productos reales desde el backend y visualiza información coherente.

Escenarios principales:

- Catálogo disponible.
- Catálogo vacío.
- Producto no disponible.
- Error de comunicación.

### 18.3. F02 — Autenticación y acceso protegido

Componentes principales:

- Frontend.
- Gateway.
- Auth.
- Vault.
- Servicios protegidos.

Resultado objetivo:

El usuario autorizado accede a operaciones permitidas y las solicitudes no autorizadas son rechazadas.

Escenarios principales:

- Inicio de sesión válido.
- Credenciales inválidas.
- Token expirado.
- Token revocado.
- Rol insuficiente.
- Acceso a recurso ajeno.

### 18.4. F03 — Registro de pedido

Componentes principales:

- Frontend.
- Gateway.
- Auth.
- Clients.
- Orders.
- Inventory.

Resultado objetivo:

El pedido se registra de forma persistente, con precios autorizados y cantidades reservadas correctamente.

Escenarios principales:

- Pedido válido.
- Stock insuficiente.
- Producto inexistente.
- Solicitud duplicada.
- Solicitudes concurrentes.
- Fallo de persistencia.
- Fallo de dependencia.

### 18.5. F04 — Pago y finalización

Componentes principales:

- Frontend.
- Gateway.
- Payments.
- Orders.
- Inventory.

Resultado objetivo:

El pago simulado y el pedido mantienen estados coherentes, sin duplicar efectos ni perder cantidades de inventario.

Escenarios principales:

- Pago aprobado.
- Pago rechazado.
- Pago duplicado.
- Importe inválido.
- Fallo parcial.
- Resultado incierto.
- Reconciliación.

### 18.6. F09 — Consulta agregada

Componentes principales:

- Frontend.
- Gateway.
- Orders.
- Inventory.
- Payments.
- Componentes de identidad y autorización.

Resultado objetivo:

El cliente visualiza información agregada de su pedido mediante una consulta GraphQL autorizada.

Escenarios principales:

- Consulta válida.
- Pedido inexistente.
- Pedido ajeno.
- Consulta inválida.
- Límite GraphQL.
- Fallo de un subsistema.

### 18.7. Recorridos de apoyo

| ID | Recorrido | Clasificación |
|---|---|---|
| F05 | Detalle de producto | Complementario |
| F06 | Registro de usuario | Dependencia |
| F07 | Carrito | Dependencia |
| F08 | Pedidos propios | Complementario |
| F10 | Cierre de sesión | Dependencia de seguridad |
| F11 | Contacto | Condicional |
| F12 | Administración | Interfaz condicional |

La autorización de operaciones administrativas deberá validarse aunque no se implemente una interfaz administrativa completa.

### 18.8. Evidencias objetivo

Cada recorrido crítico deberá disponer de:

- Identificador de requisito.
- Criterios de aceptación.
- Protocolo de prueba.
- Datos iniciales.
- Resultado esperado.
- Resultado observado.
- Evidencia de interfaz.
- Evidencia de comunicación.
- Evidencia de persistencia cuando corresponda.
- Identificador de ejecución.
- Estado final.
- Incidencias y limitaciones.

Las pruebas deberán considerar ejecuciones independientes y condiciones reproducibles.

## 19. Diagramas de arquitectura objetivo

### 19.1. Arquitectura general propuesta

El siguiente diagrama representa las comunicaciones lógicas previstas.

Las relaciones deberán concretarse durante la definición de contratos y la implementación.

```mermaid
flowchart TD
    U["Usuario / Navegador"]
    FE["Frontend / NGINX"]
    GW["API Gateway"]
    AU["Auth Service"]
    IN["Inventory Service"]
    OR["Orders Service"]
    CL["Clients Service"]
    PA["Payments Service"]
    VA["Vault"]

    DBA[("SQLite Auth")]
    DBI[("SQLite Inventory")]
    DBO[("PostgreSQL Orders")]
    DBC[("SQLite Clients")]
    DBP[("SQLite Payments")]

    U --> FE
    FE -->|REST y GraphQL| GW

    GW -->|Autenticacion| AU
    GW -->|Catalogo y operaciones autorizadas| IN
    GW -->|Pedidos| OR
    GW -->|Clientes| CL
    GW -->|Pagos| PA

    GW -->|Secretos autorizados| VA
    AU -->|Secretos autorizados| VA

    AU -.->|Vinculacion propuesta| CL
    OR -->|Identidad comercial| CL
    OR -->|gRPC CheckStock| IN
    OR -->|Gestion de reservas| IN
    PA -->|Coordinacion de pago| OR

    AU --> DBA
    IN --> DBI
    OR --> DBO
    CL --> DBC
    PA --> DBP
```

El diagrama no representa una configuración física definitiva de redes ni acredita la implementación de TLS.

### 19.2. Registro de pedido

```mermaid
sequenceDiagram
    actor U as Usuario
    participant F as Frontend
    participant G as Gateway
    participant A as Auth
    participant O as Orders
    participant C as Clients
    participant I as Inventory
    participant D as PostgreSQL

    U->>F: Finalizar compra
    F->>G: Solicitar registro de pedido
    G->>A: Validar identidad y sesion
    A-->>G: Resultado de autorizacion

    alt Solicitud autorizada
        G->>O: Registrar pedido
        O->>C: Validar cliente
        C-->>O: Cliente autorizado
        O->>I: Verificar cantidades
        I-->>O: Disponibilidad y precios
        O->>I: Solicitar reserva atomica

        alt Reserva exitosa
            I-->>O: Reserva registrada
            O->>D: Persistir pedido y detalles

            alt Persistencia exitosa
                D-->>O: Pedido registrado
                O-->>G: Resultado del pedido
                G-->>F: Pedido pendiente de pago
                F-->>U: Mostrar pedido registrado
            else Fallo de persistencia
                O->>I: Solicitar compensacion
                I-->>O: Resultado de compensacion
                O-->>G: Error controlado o recuperacion pendiente
                G-->>F: Resultado no exitoso
            end
        else Reserva rechazada
            I-->>O: Stock insuficiente
            O-->>G: Rechazo comercial
            G-->>F: Informar rechazo
        end
    else Solicitud no autorizada
        G-->>F: Acceso rechazado
    end
```

El mecanismo concreto de validación de sesión y el contrato de reserva deberán definirse posteriormente.

### 19.3. Pago y finalización

```mermaid
sequenceDiagram
    actor U as Usuario
    participant F as Frontend
    participant G as Gateway
    participant P as Payments
    participant O as Orders
    participant I as Inventory

    U->>F: Confirmar pago simulado
    F->>G: Solicitar pago
    G->>P: Solicitud autorizada e idempotente
    P->>O: Validar pedido e importe
    O-->>P: Informacion comercial

    alt Pago aprobado
        P->>P: Registrar resultado
        P->>O: Comunicar aprobacion
        O->>I: Consumir reserva

        alt Consumo confirmado
            I-->>O: Reserva consumida
            O->>O: Confirmar pedido
            O-->>P: Finalizacion confirmada
            P-->>G: Resultado consistente
            G-->>F: Compra confirmada
        else Fallo parcial
            O-->>P: Finalizacion pendiente
            P-->>G: Recuperacion requerida
            G-->>F: Resultado pendiente
        end
    else Pago rechazado
        P->>P: Registrar rechazo
        P->>O: Comunicar rechazo
        O->>O: Aplicar politica comercial
        O-->>P: Resultado de tratamiento
        P-->>G: Pago rechazado
        G-->>F: Informar rechazo
    else Resultado incierto
        P->>P: Registrar recuperacion pendiente
        P-->>G: Resultado no confirmado
        G-->>F: Informar estado pendiente
    end
```

La liberación de reservas ante rechazo dependerá de la política de cancelación o reintento seleccionada.

Los estados persistentes y mecanismos de reconciliación deberán garantizar que las operaciones puedan recuperarse sin duplicar efectos.

### 19.4. Consulta agregada

```mermaid
sequenceDiagram
    actor U as Usuario
    participant F as Frontend
    participant G as Gateway
    participant O as Orders
    participant C as Clients
    participant I as Inventory
    participant P as Payments

    U->>F: Consultar detalle de pedido
    F->>G: Consulta GraphQL autorizada
    G->>O: Consultar pedido
    O-->>G: Datos historicos
    G->>C: Verificar identidad comercial
    C-->>G: Resultado de propiedad

    alt Recurso autorizado
        G->>I: Consultar informacion descriptiva
        I-->>G: Datos de productos
        G->>P: Consultar estado de pago
        P-->>G: Informacion de pago
        G->>G: Construir respuesta agregada
        G-->>F: Resultado GraphQL
        F-->>U: Mostrar detalle del pedido
    else Recurso no autorizado
        G-->>F: Rechazar acceso
    end
```

La autenticación deberá validarse antes de permitir el acceso a recursos protegidos.

Los fallos parciales deberán gestionarse según los contratos definitivos, evitando presentar información desconocida como confirmada.

### 19.5. Alcance de los diagramas

Los diagramas representan propuestas lógicas de comportamiento.

No constituyen evidencia de ejecución.

La versión final deberá actualizarse según las decisiones implementadas y los resultados observados.

## 20. Comparación entre arquitectura actual y objetivo

| Área | Arquitectura actual | Arquitectura objetivo |
|---|---|---|
| Frontend | Catálogo principalmente estático | Catálogo real integrado |
| Detalle de producto | Consulta parcial con identificador fijo | Consulta dinámica |
| Carrito | Estado local | Estado local con validación backend |
| Compra | Finalización no integrada | Registro comercial integrado |
| Pago | Servicio independiente | Pago simulado integrado |
| Gateway | Consultas GraphQL existentes | Acceso comercial centralizado |
| Auth | JWT inicial | Identidad, roles y revocación |
| Clients | Registro independiente | Vinculación estable con Auth |
| Inventory | Disponibilidad booleana | Cantidades y reservas |
| Orders | Registro sin reserva efectiva | Registro con reserva e idempotencia |
| Payments | Coordinación parcial | Consistencia y reconciliación |
| Persistencia | Bases independientes | Bases independientes con controles reforzados |
| Idempotencia | Incompleta | Operaciones comerciales idempotentes |
| Compensación | No consolidada | Recuperación de efectos parciales |
| Seguridad | Controles iniciales | Autorización granular |
| Red | Compartida | Segmentación controlada |
| TLS | No acreditado | Protección definida y validada |
| Vault | Configuración básica | Secretos y permisos reforzados |
| GraphQL | Agregación sin vista comercial completa | Agregación integrada |
| gRPC | Disponibilidad sin cantidades reales | Consulta real y justificación experimental |
| Rendimiento | Ensayos históricos de catálogo | Comparación directa y repetible |
| Observabilidad | Información parcial | Trazabilidad de operaciones |
| Pruebas | Cobertura inicial | Protocolos y ejecuciones verificables |
| Documentación | Antecedentes históricos | Documentación actualizada y reproducible |

Esta comparación representa el estado inicial frente al objetivo previsto.

No deberá utilizarse como comparación de resultados finales hasta que las mejoras hayan sido implementadas y validadas.

## 21. Estrategia de implementación incremental

### 21.1. Bloques de trabajo

| ID | Bloque | Objetivo |
|---|---|---|
| BL00 | Línea base y protocolos | Establecer requisitos y condiciones iniciales |
| BL01 | Infraestructura y seguridad | Reforzar configuración y comunicaciones |
| BL02 | Identidad | Consolidar Auth y Clients |
| BL03 | Inventory | Implementar cantidades y reservas |
| BL04 | Catálogo y autenticación | Integrar operaciones iniciales |
| BL05 | Orders | Implementar pedidos consistentes |
| BL06 | Payments | Consolidar pagos y recuperación |
| BL07 | Gateway y GraphQL | Completar contratos y agregación |
| BL08 | Compra integrada | Integrar carrito, pedido y pago |
| BL09 | Experimentación gRPC | Justificar decisiones de comunicación |
| BL10 | Interfaz | Consolidar estados y diseño adaptable |
| BL11 | Validación | Ejecutar pruebas y regresiones |
| BL12 | Informe final | Consolidar resultados y documentación |

### 21.2. Orden de implementación

Los bloques constituyen una planificación preliminar.

El Gateway podrá evolucionar de forma incremental durante los bloques que requieran nuevos contratos.

La seguridad, las pruebas y la documentación deberán considerarse actividades transversales.

No deberán posponerse todos los controles de seguridad hasta el final de la implementación.

### 21.3. Control de cambios

Cada incremento deberá contemplar:

1. Identificación de la necesidad.
2. Revisión de archivos existentes.
3. Definición del cambio.
4. Identificación de dependencias.
5. Modificación controlada.
6. Validación individual.
7. Validación de integración cuando corresponda.
8. Registro de evidencias.
9. Pruebas de regresión.
10. Actualización documental.
11. Revisión del estado de Git.

### 21.4. Restricción de implementación

Antes de modificar un componente se deberá identificar el archivo existente que contiene la responsabilidad correspondiente.

No se deberán crear archivos de código adicionales únicamente para reorganizar funcionalidades que pueden incorporarse en los archivos actuales.

Cualquier excepción deberá justificarse y autorizarse previamente.

### 21.5. Observabilidad

Las operaciones comerciales deberán disponer de mecanismos que permitan relacionar:

- Solicitud del frontend.
- Solicitud recibida por Gateway.
- Operaciones de microservicios.
- Identificador comercial.
- Resultado de persistencia.
- Errores.
- Compensaciones.
- Resultado final.

Se evaluará utilizar identificadores de correlación y operación.

Los registros no deberán incluir credenciales ni secretos.

### 21.6. Decisiones pendientes

| ID | Decisión | Estado |
|---|---|---|
| DP01 | Contratos externos definitivos del Gateway | Pendiente |
| DP02 | Representación de cantidades y reservas | Pendiente |
| DP03 | Mecanismo transaccional de Inventory | Pendiente |
| DP04 | Estrategia de idempotencia | Pendiente |
| DP05 | Compensación y reconciliación | Pendiente |
| DP06 | Vinculación estable entre Auth y Clients | Pendiente |
| DP07 | Persistencia y validación de revocación | Pendiente |
| DP08 | Segmentación de redes y puertos | Pendiente |
| DP09 | Gestión y separación de secretos | Pendiente |
| DP10 | Estrategia TLS | Pendiente |
| DP11 | Comparación experimental REST y gRPC | Pendiente |
| DP12 | Implementación de vistas en archivos existentes | Pendiente |
| DP13 | Política de expiración de reservas | Pendiente |
| DP14 | Política de rechazo y reintento de pagos | Pendiente |
| DP15 | Alcance del contacto y administración | Pendiente |
| DP16 | Migración de esquemas existentes | Pendiente |
| DP17 | Estrategia de almacenamiento de sesión | Pendiente |
| DP18 | Gestión de fallos parciales GraphQL | Pendiente |

Las decisiones deberán resolverse antes de implementar las funcionalidades que dependan de ellas.

### 21.7. Criterios de finalización

Una mejora podrá considerarse completada cuando:

- Se encuentre implementada.
- Respete los contratos definidos.
- Cumpla los criterios de aceptación.
- Disponga de pruebas ejecutadas.
- Disponga de resultados verificables.
- No presente regresiones críticas conocidas.
- Cuente con documentación actualizada.
- Se encuentre asociada a una versión identificable.

La modificación del código por sí sola no constituirá evidencia suficiente de cumplimiento.

## 22. Conclusiones

La arquitectura objetivo de Dulce Hogar busca consolidar la base tecnológica desarrollada durante las evaluaciones anteriores.

La evolución se concentra en la integridad del proceso comercial, la seguridad, la integración del frontend y la validación experimental.

La incorporación de reservas atómicas, idempotencia, compensación y reconciliación permitirá abordar las principales brechas relacionadas con inventario, pedidos y pagos.

El fortalecimiento de Auth, Clients, Gateway y Vault permitirá mejorar la gestión de identidad y el acceso autorizado a recursos.

La integración de GraphQL en vistas reales permitirá demostrar la agregación de información procedente de diferentes subsistemas.

La comparación directa entre REST y gRPC permitirá fundamentar las decisiones de comunicación mediante resultados observables.

La implementación deberá respetar la estructura existente del proyecto y realizar las modificaciones dentro de los archivos actuales, salvo excepciones previamente autorizadas.

La documentación y las evidencias podrán organizarse mediante nuevos archivos destinados exclusivamente a dichos propósitos.

La arquitectura objetivo constituye una guía de implementación y no una declaración de cumplimiento final.

Al finalizar la Evaluación 3 se deberá elaborar una comparación entre:

1. La arquitectura histórica de la Evaluación 2.
2. La línea base técnica de la Evaluación 3.
3. La arquitectura final implementada y validada.

Esta comparación deberá explicar las modificaciones realizadas en el backend, la integración con el frontend, los resultados obtenidos y las limitaciones pendientes.

---

## Documentos relacionados

- [ARQ-01 — Arquitectura actual](01_Arquitectura_Actual.md)

## Control de cambios

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 02-12-2026 | Definición preliminar de la arquitectura objetivo de la Evaluación 3 |
