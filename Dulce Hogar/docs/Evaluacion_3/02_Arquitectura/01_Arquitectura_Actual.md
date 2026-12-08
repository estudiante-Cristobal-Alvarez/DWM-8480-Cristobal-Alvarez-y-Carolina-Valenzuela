
# Dulce Hogar — Arquitectura actual del sistema

## 1. Identificación del documento

| Campo | Descripción |
|---|---|
| Proyecto | Dulce Hogar |
| Caso de estudio | Caso 19 — Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Código | DWM-8480 |
| Evaluación | Evaluación 3 |
| Documento | Arquitectura actual |
| Identificador | ARQ-01 |
| Versión documental | 1.0 |
| Fecha de elaboración | 02-12-2026 |
| Etapa | Etapa 1 — Línea base y alcance |
| Estado | Línea base técnica |

## 2. Propósito y alcance

El presente documento describe la arquitectura existente del sistema Dulce Hogar antes de implementar las mejoras correspondientes a la Evaluación 3.

Sus objetivos son:

- Identificar los componentes tecnológicos existentes.
- Documentar las responsabilidades de cada componente.
- Registrar los mecanismos de comunicación.
- Identificar las bases de datos y mecanismos de persistencia.
- Describir los controles de seguridad existentes.
- Establecer las limitaciones de la arquitectura inicial.
- Facilitar la planificación de la integración.
- Establecer una referencia para la comparación del antes y después del backend.
- Facilitar la reproducción y validación posterior del sistema.

La documentación distingue entre funcionalidades existentes, funcionalidades parcialmente implementadas y funcionalidades pendientes.

La existencia de código fuente no constituye por sí sola evidencia de funcionamiento integral.

## 3. Versión de referencia

La arquitectura descrita corresponde a la siguiente versión del repositorio:

| Elemento | Valor |
|---|---|
| Rama | Cristobal |
| Commit completo | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Commit abreviado | 33301e6 |
| Fecha | 2026-12-01 21:36:29 -0300 |
| Descripción | fix: corregir CORS, scripts duplicados y finales de linea LF |
| Estado inicial del repositorio | Limpio |
| Referencia remota local | origin/Cristobal |

Esta versión constituye la línea base técnica de la Evaluación 3.

Debe distinguirse de la versión histórica entregada durante la Evaluación 2, debido a las modificaciones realizadas posteriormente.

Las futuras comparaciones considerarán:

1. Versión histórica de la Evaluación 2.
2. Línea base técnica de la Evaluación 3.
3. Versión final implementada y validada.

## 4. Arquitectura general

Dulce Hogar utiliza una arquitectura distribuida basada en microservicios.

El sistema está compuesto por:

- Frontend web.
- API Gateway.
- Auth Service.
- Inventory Service.
- Orders Service.
- Clients Service.
- Payments Service.
- HashiCorp Vault.
- Bases de datos SQLite.
- Base de datos PostgreSQL.
- NGINX.
- Docker Compose.

La arquitectura contempla separación de responsabilidades, persistencia independiente por servicio y comunicación mediante interfaces definidas.

### 4.1. Componentes principales

| ID | Componente | Responsabilidad |
|---|---|---|
| CT01 | Frontend | Interfaz de usuario |
| CT02 | API Gateway | Consultas GraphQL y acceso protegido |
| CT03 | Auth Service | Registro y autenticación |
| CT04 | Inventory Service | Gestión y consulta de productos |
| CT05 | Orders Service | Gestión de pedidos |
| CT06 | Clients Service | Gestión de clientes |
| CT07 | Payments Service | Gestión de pagos simulados |
| CT08 | Vault | Gestión de secretos |
| CT09 | PostgreSQL | Persistencia de Orders en Docker |
| CT10 | NGINX | Publicación del frontend |
| CT11 | Docker Compose | Orquestación del entorno local |

### 4.2. Tecnologías utilizadas

| Capa | Tecnologías |
|---|---|
| Presentación | HTML, CSS, JavaScript y Bootstrap |
| Backend | Python y FastAPI |
| API Gateway | GraphQL |
| Comunicación HTTP | REST |
| Comunicación interna | REST y gRPC |
| Persistencia | SQLite y PostgreSQL |
| Autenticación | JWT |
| Protección de contraseñas | Argon2 |
| Gestión de secretos | HashiCorp Vault |
| Contenedores | Docker |
| Orquestación local | Docker Compose |
| Servidor web | NGINX |
| Control de versiones | Git y GitHub |

## 5. Arquitectura del frontend

El frontend corresponde a una aplicación web desarrollada mediante HTML, CSS, JavaScript y Bootstrap.

Su publicación dentro del entorno Docker se realiza mediante NGINX.

### 5.1. Pantallas existentes

| ID | Archivo | Funcionalidad |
|---|---|---|
| PAN01 | index.html | Página principal |
| PAN02 | panaderia.html | Catálogo de panadería |
| PAN03 | pasteleria.html | Catálogo de pastelería |
| PAN04 | bolleria.html | Catálogo de bollería |
| PAN05 | producto.html | Detalle de producto |
| PAN06 | contacto.html | Formulario de contacto |

### 5.2. Funcionalidades existentes

- Navegación entre categorías.
- Visualización de productos.
- Visualización de precios.
- Consulta de detalles de productos.
- Carrito de compras local.
- Registro de usuarios desde la interfaz principal.
- Inicio de sesión.
- Almacenamiento temporal de sesión.
- Cierre de sesión local.
- Consulta GraphQL parcial.
- Diseño adaptable a distintos tamaños de pantalla.

### 5.3. Catálogo existente

| Categoría | Productos definidos estáticamente |
|---|---:|
| Panadería | 26 |
| Pastelería | 12 |
| Bollería | 5 |
| Total | 43 |

Los productos se encuentran definidos mediante estructuras estáticas del frontend.

La información también presenta duplicación entre las páginas de categorías y la página de detalle.

La fuente principal del catálogo todavía no corresponde a Inventory Service.

### 5.4. Carrito de compras

El carrito utiliza almacenamiento local del navegador mediante localStorage.

La información almacenada incluye identificadores, nombres, categorías, imágenes, precios y cantidades.

El carrito permite:

- Agregar productos.
- Incrementar cantidades.
- Disminuir cantidades.
- Eliminar productos.
- Vaciar el carrito.
- Calcular subtotales.
- Calcular el total.
- Actualizar el contador de productos.

El carrito no constituye una reserva efectiva de inventario.

Los precios y cantidades almacenados en el navegador no deben considerarse información comercial definitiva.

### 5.5. Sesión de usuario

El frontend utiliza sessionStorage para almacenar temporalmente información de autenticación.

Las claves existentes incluyen:

- dulceHogarToken.
- dulceHogarUsuario.

El frontend realiza solicitudes de autenticación directamente hacia Auth Service.

El cierre de sesión elimina información local, pero no acredita la revocación del token en el backend.

### 5.6. Limitaciones del frontend

- Catálogo principalmente estático.
- Identificadores de productos no completamente unificados con Inventory.
- Consulta GraphQL de detalle asociada a un identificador fijo.
- Autenticación directa hacia Auth Service.
- Carrito sin reserva de stock.
- Compra y pago no integrados.
- Botón de finalización de compra deshabilitado.
- Ausencia de historial de pedidos integrado.
- Formulario de contacto sin integración efectiva.
- Manejo incompleto de errores y estados de comunicación.
- Validación integral de escritorio y móvil pendiente.

## 6. API Gateway

El API Gateway constituye el componente de acceso GraphQL y agregación de información.

Se encuentra desarrollado mediante Python y FastAPI.

### 6.1. Consultas existentes

| Consulta | Acceso | Responsabilidad |
|---|---|---|
| productos | Público | Obtener productos |
| producto | Público | Obtener un producto por identificador |
| pedido | Protegido | Obtener información de un pedido |
| resumenPedido | Protegido | Obtener información agregada de un pedido |

La línea base contiene cuatro consultas GraphQL y no contempla mutaciones GraphQL.

### 6.2. Dependencias directas

El Gateway mantiene comunicaciones con:

- Inventory Service.
- Orders Service.
- Clients Service.
- Vault.

La autenticación del frontend se realiza directamente contra Auth Service.

Payments Service todavía no se encuentra integrado directamente con el Gateway.

### 6.3. Seguridad existente

El Gateway contempla:

- Validación de tokens JWT.
- Obtención de la clave de validación desde Vault.
- Verificación de expiración del token.
- Protección de consultas de pedidos.
- Verificación de propiedad mediante la información del cliente.
- Secretos internos para determinadas comunicaciones.
- Restricciones CORS.
- Limitación de profundidad GraphQL.
- Limitación de cantidad de campos GraphQL.

La configuración existente establece una profundidad máxima de cinco niveles y un límite de cincuenta campos.

La eficacia de estos controles frente a todos los escenarios de consulta deberá verificarse posteriormente.

### 6.4. Agregación de información

La consulta resumenPedido obtiene información de Orders Service y consulta productos asociados mediante Inventory Service.

La información histórica de cantidades y precios pertenece al pedido.

La información descriptiva consultada desde Inventory corresponde al estado disponible al momento de realizar la consulta.

La agregación todavía no incorpora información directa de Payments Service ni se encuentra integrada en una pantalla comercial completa.

### 6.5. Limitaciones

- Ausencia de mutaciones GraphQL.
- Ausencia de acceso comercial unificado para todas las operaciones.
- Ausencia de integración directa con Payments Service.
- Control granular de roles incompleto.
- Revocación de tokens pendiente.
- Manejo limitado de fallos parciales.
- Comunicaciones HTTP internas síncronas.
- Ausencia de un endpoint de salud específico del Gateway.
- Validación integral de límites GraphQL pendiente.

## 7. Auth Service

Auth Service administra el registro y la autenticación de usuarios.

### 7.1. Responsabilidades

- Registrar usuarios.
- Validar credenciales.
- Proteger contraseñas mediante Argon2.
- Emitir tokens JWT.
- Consultar secretos desde Vault.
- Verificar el estado activo de los usuarios.

### 7.2. Entidad Usuario

| Atributo | Descripción |
|---|---|
| id | Identificador del usuario |
| nombre | Nombre del usuario |
| correo | Correo electrónico único |
| password_hash | Contraseña protegida |
| rol | Rol asignado |
| activo | Estado del usuario |

### 7.3. Autenticación

La autenticación utiliza tokens JWT firmados mediante HS256.

La duración configurada del token es de treinta minutos.

Entre los datos incorporados al token se encuentran:

- Identidad del usuario.
- Rol.
- Fecha de emisión.
- Fecha de expiración.

El registro público asigna el rol cliente.

### 7.4. Persistencia

Auth Service utiliza una base de datos SQLite independiente denominada auth.db.

### 7.5. Limitaciones

- Revocación de tokens no implementada.
- Control granular de permisos incompleto.
- Ausencia de renovación de sesión.
- Vinculación automática con Clients Service pendiente.
- Identificación comercial basada parcialmente en el correo electrónico.
- Gestión del ciclo de vida de sesiones pendiente de consolidación.

## 8. Inventory Service

Inventory Service administra la información de los productos.

### 8.1. Responsabilidades

- Consultar productos.
- Consultar productos individuales.
- Registrar productos.
- Modificar productos.
- Eliminar productos.
- Consultar disponibilidad mediante gRPC.

### 8.2. Entidad Producto

| Atributo | Descripción |
|---|---|
| id | Identificador del producto |
| nombre | Nombre comercial |
| categoria | Categoría |
| precio | Precio unitario |
| disponible | Indicador de disponibilidad |

### 8.3. Comunicación gRPC

Inventory Service implementa la operación CheckStock.

La operación recibe:

- Identificador del producto.
- Cantidad solicitada.

La respuesta incluye:

- Indicador de disponibilidad.
- Mensaje.
- Precio unitario.

La operación verifica la existencia del producto y su indicador de disponibilidad.

No verifica una cantidad real de stock, debido a que la entidad Producto todavía no contempla cantidades de inventario.

Por lo tanto, CheckStock no constituye una reserva efectiva.

### 8.4. Persistencia

Inventory Service utiliza una base de datos SQLite denominada inventory.db.

### 8.5. Limitaciones

- Ausencia de cantidades reales de stock.
- Ausencia de reservas atómicas.
- Ausencia de liberación y consumo de reservas.
- Ausencia de control de concurrencia comercial.
- Ausencia de compensación de inventario.
- Operaciones de modificación sin autorización interna suficiente.
- Comunicación gRPC sin TLS.
- Catálogo no integrado completamente con el frontend.

## 9. Orders Service

Orders Service administra el registro y la gestión de pedidos.

### 9.1. Responsabilidades

- Registrar pedidos.
- Consultar pedidos.
- Validar clientes.
- Consultar disponibilidad mediante gRPC.
- Calcular precios y subtotales.
- Persistir pedidos y detalles.
- Actualizar estados de pedidos.
- Actualizar estados de pago.

### 9.2. Entidad Pedido

| Atributo | Descripción |
|---|---|
| id | Identificador del pedido |
| cliente_id | Identificador lógico del cliente |
| estado | Estado comercial del pedido |
| total | Importe total |
| metodo_pago | Método de pago |
| estado_pago | Estado del pago |
| codigo_transaccion | Referencia de transacción |

### 9.3. Entidad DetallePedido

| Atributo | Descripción |
|---|---|
| id | Identificador del detalle |
| pedido_id | Identificador del pedido |
| producto_id | Identificador lógico del producto |
| cantidad | Cantidad solicitada |
| precio_unitario | Precio registrado |
| subtotal | Importe del detalle |

### 9.4. Registro de pedidos

El servicio realiza las siguientes operaciones generales:

1. Recibe la solicitud de registro.
2. Valida los datos recibidos.
3. Consulta la existencia del cliente.
4. Consulta los productos mediante gRPC.
5. Obtiene los precios desde Inventory Service.
6. Calcula los subtotales y el total.
7. Persiste el pedido y sus detalles.
8. Devuelve el resultado de la operación.

El pedido se registra inicialmente con estado pendiente y estado de pago pendiente.

### 9.5. Estados existentes

Estados comerciales:

- pendiente.
- confirmado.
- cancelado.

Estados de pago:

- pendiente.
- aprobado.
- rechazado.

### 9.6. Persistencia

Orders Service contempla dos configuraciones de persistencia:

- SQLite para ejecución local alternativa.
- PostgreSQL para ejecución mediante Docker Compose.

La configuración Docker utiliza PostgreSQL como base de datos activa.

Existe un procedimiento de migración desde SQLite hacia PostgreSQL.

### 9.7. Limitaciones

- Ausencia de reservas efectivas de stock.
- Ausencia de idempotencia en el registro.
- Ausencia de compensación distribuida.
- Coordinación incompleta entre estados de pedido y pago.
- Riesgo de duplicación ante reintentos.
- Validación insuficiente de concurrencia.
- Consultas gRPC secuenciales por producto.
- Manejo limitado de fallos técnicos de dependencias.
- Ausencia de integración comercial completa con el frontend.

## 10. Clients Service

Clients Service administra la información comercial de los clientes.

### 10.1. Responsabilidades

- Registrar clientes.
- Consultar clientes.
- Consultar clientes por identificador.
- Buscar clientes mediante correo electrónico.
- Actualizar información comercial.

### 10.2. Entidad Cliente

| Atributo | Descripción |
|---|---|
| id | Identificador del cliente |
| nombre | Nombre del cliente |
| correo | Correo electrónico único |
| telefono | Teléfono opcional |
| direccion | Dirección opcional |

### 10.3. Seguridad

Las operaciones comerciales del servicio utilizan un secreto interno transmitido mediante el encabezado X-Clients-Secret.

La validación contempla la comparación segura del secreto recibido.

### 10.4. Persistencia

Clients Service utiliza una base de datos SQLite denominada clients.db.

### 10.5. Limitaciones

- Vinculación automática entre usuarios y clientes pendiente.
- Identificación comercial dependiente del correo electrónico.
- Sincronización de modificaciones entre Auth y Clients pendiente.
- Autorización granular incompleta.
- Protección de datos personales pendiente de consolidación.
- Ausencia de integración comercial completa con el frontend.

## 11. Payments Service

Payments Service administra pagos simulados asociados a pedidos.

No existe integración con una entidad bancaria o proveedor real de pagos.

### 11.1. Responsabilidades

- Registrar pagos.
- Consultar pagos.
- Consultar pagos individuales.
- Validar la existencia del pedido.
- Validar el importe y método de pago.
- Actualizar el estado del pago.
- Comunicar resultados de pago a Orders Service.

### 11.2. Entidad Pago

| Atributo | Descripción |
|---|---|
| id | Identificador del pago |
| pedido_id | Identificador lógico del pedido |
| monto | Importe del pago |
| metodo | Método de pago |
| estado | Estado del pago |

### 11.3. Estados existentes

- pendiente.
- aprobado.
- rechazado.

La entidad contempla una restricción de unicidad sobre pedido_id.

Esta restricción limita la creación de múltiples registros de pago asociados al mismo pedido, pero no constituye por sí sola un mecanismo completo de idempotencia.

### 11.4. Seguridad

Las operaciones comerciales utilizan el encabezado interno X-Payments-Secret.

Payments Service también utiliza secretos internos para comunicarse con Orders Service.

### 11.5. Persistencia

Payments Service utiliza una base de datos SQLite denominada payments.db.

### 11.6. Limitaciones

- Ausencia de idempotencia completa.
- Ausencia de reconciliación de pagos.
- Riesgo de inconsistencia ante fallos parciales.
- Ausencia de compensación de inventario.
- Coordinación incompleta entre pagos y pedidos.
- Ausencia de integración directa con Gateway.
- Ausencia de integración con el frontend.

## 12. Bases de datos y persistencia

La arquitectura utiliza persistencia independiente por servicio.

### 12.1. Inventario de bases de datos

| ID | Servicio | Motor activo en Docker | Base de datos |
|---|---|---|---|
| BD01 | Auth | SQLite | auth.db |
| BD02 | Inventory | SQLite | inventory.db |
| BD03 | Orders | PostgreSQL | dulcehogar_orders |
| BD04 | Clients | SQLite | clients.db |
| BD05 | Payments | SQLite | payments.db |

Orders Service mantiene SQLite como alternativa para ejecución local.

### 12.2. Entidades existentes

| ID | Entidad | Servicio |
|---|---|---|
| ENT01 | Usuario | Auth |
| ENT02 | Producto | Inventory |
| ENT03 | Pedido | Orders |
| ENT04 | DetallePedido | Orders |
| ENT05 | Cliente | Clients |
| ENT06 | Pago | Payments |

### 12.3. Relaciones

Las relaciones entre entidades de diferentes servicios se representan mediante identificadores lógicos.

No existen claves foráneas distribuidas entre las bases de datos de distintos microservicios.

La relación entre Pedido y DetallePedido se administra dentro de la persistencia de Orders Service.

### 12.4. Limitaciones de persistencia

- Consistencia distribuida pendiente.
- Ausencia de entidad de reserva de inventario.
- Ausencia de persistencia específica para revocación.
- Ausencia de mecanismos completos de idempotencia.
- Recuperación ante fallos parciales pendiente.
- Procedimientos de restauración reproducible pendientes de validación.

## 13. Protocolos y mecanismos de comunicación

### 13.1. Inventario

| ID | Protocolo o mecanismo | Utilización |
|---|---|---|
| PRO01 | HTTP | Comunicación web y entre servicios |
| PRO02 | REST | Operaciones de microservicios |
| PRO03 | GraphQL | Consultas y agregación |
| PRO04 | gRPC | Consulta interna de disponibilidad |
| PRO05 | SQL | Persistencia |
| PRO06 | JWT | Autenticación y autorización |
| PRO07 | Vault HTTP API | Obtención de secretos |
| PRO08 | Secretos internos | Protección entre servicios |
| PRO09 | TLS | Protección de transporte pendiente |
| PRO10 | Web Storage | Carrito y sesión del navegador |

### 13.2. Comunicaciones existentes

| Origen | Destino | Mecanismo |
|---|---|---|
| Navegador | NGINX | HTTP |
| Frontend | Auth Service | REST |
| Frontend | API Gateway | GraphQL parcial |
| API Gateway | Inventory Service | REST |
| API Gateway | Orders Service | REST |
| API Gateway | Clients Service | REST |
| API Gateway | Vault | HTTP API |
| Auth Service | Vault | HTTP API |
| Orders Service | Clients Service | REST |
| Orders Service | Inventory Service | gRPC |
| Payments Service | Orders Service | REST |
| Orders Service | PostgreSQL | Conexión de base de datos |

La existencia de estas comunicaciones se identifica mediante la inspección del código y la configuración.

Su validación integral mediante recorridos comerciales permanece pendiente.

## 14. Arquitectura de seguridad

### 14.1. Controles existentes

- Protección de contraseñas mediante Argon2.
- Emisión de tokens JWT.
- Validación de expiración.
- Obtención de claves desde Vault.
- Verificación de propiedad de pedidos.
- Secretos internos entre determinados servicios.
- Comparación segura de secretos.
- Restricciones CORS.
- Límites de consultas GraphQL.
- Registro público con rol cliente.

### 14.2. Encabezados internos

| Encabezado | Finalidad |
|---|---|
| X-Orders-Secret | Protección de operaciones de Orders |
| X-Clients-Secret | Protección de operaciones de Clients |
| X-Payments-Secret | Protección de operaciones de Payments y actualización de pagos en Orders |
| Authorization | Transporte de tokens Bearer |

### 14.3. Limitaciones

- Autorización granular por roles incompleta.
- Ausencia de revocación efectiva.
- Protección insuficiente de operaciones de Inventory.
- Aislamiento de red insuficiente.
- Puertos privados publicados en el host.
- TLS no acreditado en la arquitectura actual.
- Separación insuficiente de determinados secretos.
- Manejo de expiración y errores de sesión pendiente.
- Limitación de solicitudes pendiente de consolidación.

No se incorporan valores reales de tokens, contraseñas o secretos en este documento.

## 15. Infraestructura Docker y Vault

### 15.1. Docker Compose

El entorno Docker contempla ocho contenedores correspondientes a:

1. Frontend.
2. API Gateway.
3. Auth Service.
4. Inventory Service.
5. Orders Service.
6. Clients Service.
7. Payments Service.
8. PostgreSQL.

Vault se ejecuta externamente a Docker Compose durante el desarrollo local.

### 15.2. Frontend

El frontend utiliza una imagen basada en NGINX.

Los archivos estáticos se publican mediante el servidor web del contenedor.

### 15.3. Backend

Los componentes backend utilizan una imagen basada en Python 3.12.

Las dependencias se instalan mediante el archivo requirements.txt.

Los servicios HTTP se ejecutan mediante Uvicorn.

Inventory Service utiliza un script de inicio para ejecutar el servidor gRPC y el servicio HTTP.

### 15.4. PostgreSQL

La infraestructura utiliza una imagen PostgreSQL 16 Alpine.

La persistencia se conserva mediante un volumen Docker denominado postgres_orders_data.

PostgreSQL dispone de una comprobación de salud configurada en Docker Compose.

### 15.5. Vault

HashiCorp Vault se ejecuta en modo desarrollo.

Sus responsabilidades incluyen la gestión de la clave utilizada para la firma y validación de JWT.

Las políticas existentes incluyen:

- auth-policy.
- gateway-policy.

El modo desarrollo utiliza almacenamiento no persistente.

Por lo tanto, al reiniciar Vault deben restaurarse los secretos, políticas y tokens necesarios para el funcionamiento del entorno.

Esta configuración corresponde a un entorno académico local y no debe interpretarse como una configuración endurecida de producción.

### 15.6. Limitaciones de infraestructura

- Red Docker compartida.
- Segmentación insuficiente.
- Exposición de puertos de servicios privados.
- Ausencia de TLS acreditado.
- Dependencia de Vault externo.
- Restauración manual de Vault.
- Comprobaciones de salud incompletas a nivel de contenedores.
- Configuración de producción no implementada.

## 16. Puertos y comunicaciones

### 16.1. Entorno Docker

| Componente | Puerto interno | Puerto publicado |
|---|---:|---:|
| Frontend | 80 | 8080 |
| API Gateway | 8000 | 8100 |
| Auth Service | 8001 | 8101 |
| Inventory Service HTTP | 9001 | 9101 |
| Orders Service | 9002 | 9102 |
| Clients Service | 9003 | 9103 |
| Payments Service | 9004 | 9104 |
| Inventory Service gRPC | 50051 | No publicado |
| PostgreSQL | 5432 | No publicado |

### 16.2. Servicio externo

| Componente | Puerto |
|---|---:|
| Vault | 8200 |

### 16.3. Direcciones de referencia

| Componente | Dirección desde el host |
|---|---|
| Frontend | http://localhost:8080 |
| API Gateway | http://localhost:8100/graphql |
| Auth Service | http://localhost:8101 |
| Inventory Service | http://localhost:9101 |
| Orders Service | http://localhost:9102 |
| Clients Service | http://localhost:9103 |
| Payments Service | http://localhost:9104 |
| Vault | http://127.0.0.1:8200 |

Las comunicaciones internas de Docker utilizan los nombres de los servicios y sus respectivos puertos internos.

El acceso a Vault desde los contenedores utiliza host.docker.internal.

Los puertos descritos corresponden a la línea base de la Evaluación 3 y pueden diferir de los utilizados durante la Evaluación 2.

## 17. Estado de integración

### 17.1. Recorridos funcionales

| ID | Recorrido | Estado inicial |
|---|---|---|
| F01 | Consulta de catálogo | Parcial |
| F02 | Autenticación y acceso protegido | Parcial |
| F03 | Registro de pedido | Integración comercial pendiente |
| F04 | Pago y finalización | Integración comercial pendiente |
| F05 | Detalle de producto | Parcial |
| F06 | Registro de usuario | Parcial |
| F07 | Carrito | Funcionamiento local |
| F08 | Consulta de pedidos propios | Integración frontend pendiente |
| F09 | Consulta agregada | Integración frontend pendiente |
| F10 | Cierre de sesión | Funcionamiento local |
| F11 | Contacto | Incompleto y condicional |
| F12 | Administración | Interfaz condicional |

### 17.2. Recorridos críticos seleccionados

| ID | Recorrido |
|---|---|
| F01 | Consulta de catálogo |
| F02 | Autenticación y acceso protegido |
| F03 | Registro de pedido |
| F04 | Pago y finalización de compra |
| F09 | Consulta agregada de pedido |

Los recorridos críticos deberán contar con criterios de aceptación, protocolos, ejecuciones independientes y evidencias verificables.

### 17.3. Estado operativo de referencia

Durante la recuperación del entorno se verificó:

- Inicio de los ocho contenedores.
- Disponibilidad de PostgreSQL.
- Respuestas HTTP satisfactorias de los cinco endpoints de salud de los microservicios.
- Respuesta básica del endpoint GraphQL.
- Acceso a los secretos requeridos desde Auth y Gateway.
- Publicación del frontend.
- Verificación visual del frontend.
- Estado limpio del repositorio.
- Coincidencia de los archivos corregidos seleccionados.

Estas verificaciones acreditan disponibilidad operativa básica.

No acreditan por sí solas la integración comercial completa, la consistencia distribuida ni la seguridad integral del sistema.

## 18. Limitaciones y brechas identificadas

### 18.1. Matriz de brechas

| ID | Área | Brecha principal |
|---|---|---|
| B01 | Inventory | Cantidades y reservas efectivas |
| B02 | Orders | Idempotencia y compensación |
| B03 | Payments | Consistencia y reconciliación |
| B04 | Seguridad | Roles, revocación y protección |
| B05 | Infraestructura | Aislamiento, TLS y secretos |
| B06 | gRPC | Justificación y experimentación directa |
| B07 | Frontend | Integración comercial |
| B08 | GraphQL | Agregación integrada y autorización |
| B09 | Identidad | Vinculación Auth y Clients |
| B10 | Pruebas | Cobertura y repetibilidad |
| B11 | Observabilidad | Trazabilidad y correlación |
| B12 | Reproducibilidad | Configuración y restauración |
| B13 | Interfaz | Coherencia, estados y accesibilidad |
| B14 | Documentación | Consolidación y trazabilidad |

### 18.2. Prioridades derivadas de la Evaluación 2

Las principales líneas de mejora corresponden a:

- Implementar reservas atómicas.
- Incorporar mecanismos de idempotencia.
- Implementar compensación ante fallos.
- Reforzar roles y secretos.
- Incorporar revocación efectiva.
- Mejorar el aislamiento de red.
- Evaluar la protección mediante TLS.
- Elaborar una justificación técnica de gRPC.
- Comparar directamente REST y gRPC.
- Repetir los ensayos de rendimiento.
- Integrar las operaciones de compra y pago.

Estas líneas de mejora constituyen objetivos pendientes y no funcionalidades acreditadas de la línea base.

### 18.3. Rendimiento histórico

Los resultados históricos de la Evaluación 2 registraron valores p95 de 478,09 ms en una ejecución con cinco usuarios y hasta 1.307,76 ms en una ejecución con veinte usuarios.

Los ensayos corresponden a consultas de catálogo.

No constituyen una comparación experimental directa entre REST y gRPC.

La Evaluación 3 deberá establecer condiciones comparables y ejecutar mediciones específicas cuando corresponda.

## 19. Diagramas de arquitectura

### 19.1. Representación de la arquitectura actual

El siguiente diagrama representa las principales comunicaciones identificadas en la línea base.

No representa una arquitectura objetivo ni acredita que todos los recorridos comerciales se encuentren integrados.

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
    VA["Vault externo"]

    DBA[("SQLite Auth")]
    DBI[("SQLite Inventory")]
    DBO[("PostgreSQL Orders")]
    DBC[("SQLite Clients")]
    DBP[("SQLite Payments")]

    U -->|HTTP| FE
    FE -.->|GraphQL parcial| GW
    FE -->|REST autenticacion| AU

    GW -->|REST| IN
    GW -->|REST| OR
    GW -->|REST| CL
    GW -->|HTTP API| VA

    AU -->|HTTP API| VA

    OR -->|REST| CL
    OR -->|gRPC CheckStock| IN

    PA -->|REST| OR

    AU --> DBA
    IN --> DBI
    OR --> DBO
    CL --> DBC
    PA --> DBP
```

### 19.2. Documentación arquitectónica histórica

Los siguientes archivos se conservan como antecedentes de la arquitectura desarrollada previamente.

| Documento | Referencia |
|---|---|
| Contexto C4 | [C1_Contexto.png](../../C1_Contexto.png) |
| Contenedores C4 | [C2_Contenedores.png](../../C2_Contenedores.png) |
| Componentes Gateway C4 | [C3_Gateway.png](../../C3_Gateway.png) |
| Arquitectura Structurizr | [DulceHogar_Arquitectura.dsl](../../DulceHogar_Arquitectura.dsl) |
| Diagrama UML | [Diagrama UML de clases](../../Dulce%20Hogar%20-%20Diagrama%20UML%20de%20Clases.png) |
| Consulta protegida | [D_Consulta_Protegida.png](../../D_Consulta_Protegida.png) |
| Registro de pedido | [D_Registro_Pedido.png](../../D_Registro_Pedido.png) |

Los diagramas históricos deberán contrastarse con la configuración y el código de la línea base.

Su conservación no implica que representen completamente las modificaciones posteriores.

## 20. Conclusiones de la arquitectura actual

Dulce Hogar dispone de una arquitectura distribuida basada en microservicios, con separación de responsabilidades, persistencia independiente y mecanismos de comunicación REST, GraphQL y gRPC.

El sistema incorpora controles iniciales de autenticación, protección de contraseñas, gestión de secretos y acceso protegido a determinados recursos.

La infraestructura Docker permite ejecutar los principales componentes del proyecto dentro de un entorno local.

Sin embargo, la arquitectura todavía presenta limitaciones relacionadas con la integridad comercial, la gestión de inventario, la coordinación entre pedidos y pagos, la autorización granular, la revocación de sesiones y la integración del frontend.

La prioridad de la Evaluación 3 consiste en consolidar estas funcionalidades y demostrar su comportamiento mediante pruebas reproducibles, criterios de aceptación y evidencias verificables.

La incorporación de nuevas tecnologías deberá justificarse mediante necesidades funcionales o técnicas concretas.

Este documento establece la referencia inicial para:

- La definición de la arquitectura objetivo.
- La planificación de requisitos.
- La elaboración de protocolos de prueba.
- La implementación incremental.
- La validación de recorridos críticos.
- La identificación y corrección de incidencias.
- La comparación del antes y después del backend.
- La elaboración del informe técnico final.

La arquitectura descrita corresponde al estado inicial identificado y no constituye una declaración de cumplimiento final de la Evaluación 3.

---

## Control de cambios

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 02-12-2026 | Documentación inicial de la arquitectura correspondiente a la línea base técnica |
