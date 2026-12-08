
# Dulce Hogar — Dependencias y contratos del sistema

## 1. Identificación del documento

| Campo | Descripción |
|---|---|
| Proyecto | Dulce Hogar |
| Caso de estudio | Caso 19 — Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Código | DWM-8480 |
| Evaluación | Evaluación 3 |
| Documento | Dependencias y contratos |
| Identificador | ARQ-03 |
| Versión documental | 1.0 |
| Fecha de elaboración | 02-12-2026 |
| Etapa | Etapa 1 — Línea base y alcance |
| Estado | Identificación inicial y propuesta de contratos |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Documentos relacionados | ARQ-01 y ARQ-02 |

## 2. Propósito y alcance

El presente documento identifica las dependencias técnicas, funcionales y comerciales del sistema Dulce Hogar.

Su finalidad es establecer una referencia para la evolución controlada de los contratos existentes y la incorporación de las operaciones necesarias para la Evaluación 3.

Los objetivos específicos son:

- Identificar dependencias entre componentes.
- Documentar las operaciones existentes.
- Identificar contratos que requieren modificaciones.
- Proponer contratos para la integración comercial.
- Establecer condiciones de autenticación y autorización.
- Identificar dependencias de persistencia.
- Definir criterios preliminares de gestión de errores.
- Identificar mecanismos de idempotencia y compensación.
- Relacionar contratos con recorridos críticos.
- Orientar el orden de implementación.
- Facilitar la elaboración de protocolos de prueba.

### 2.1. Clasificación de contratos

| Clasificación | Descripción |
|---|---|
| Existente | Operación identificada durante la revisión de la línea base |
| Existente con mejoras | Operación actual que requiere modificaciones |
| Propuesto | Operación prevista, pendiente de implementación |
| Condicional | Operación dependiente de una decisión de alcance |
| Pendiente de verificación | Contrato que requiere confirmación directa en el código |

La existencia de una operación en el código no implica que su funcionamiento integral haya sido validado.

### 2.2. Restricciones

La implementación deberá respetar los archivos existentes del backend y frontend.

No se deberán crear nuevos archivos de código sin autorización previa.

Los contratos propuestos no implican la incorporación de nuevos microservicios.

Las rutas, estructuras JSON, códigos de respuesta y mecanismos internos propuestos deberán confirmarse antes de su implementación.

## 3. Dependencias entre componentes

### 3.1. Identificación de componentes

| ID | Componente |
|---|---|
| CT01 | Frontend |
| CT02 | API Gateway |
| CT03 | Auth Service |
| CT04 | Inventory Service |
| CT05 | Orders Service |
| CT06 | Clients Service |
| CT07 | Payments Service |
| CT08 | Vault |
| CT09 | PostgreSQL |
| CT10 | NGINX |
| CT11 | Docker Compose |

### 3.2. Dependencias actuales

| ID | Origen | Destino | Mecanismo | Finalidad |
|---|---|---|---|---|
| DC01 | Navegador | Frontend | HTTP | Obtener interfaz |
| DC02 | Frontend | Gateway | GraphQL sobre HTTP | Consulta parcial de productos |
| DC03 | Frontend | Auth | REST | Registro e inicio de sesión |
| DC04 | Gateway | Vault | HTTP API | Obtener secreto JWT |
| DC05 | Auth | Vault | HTTP API | Obtener secreto JWT |
| DC06 | Gateway | Inventory | REST | Consultar productos |
| DC07 | Gateway | Orders | REST | Consultar pedidos |
| DC08 | Gateway | Clients | REST | Verificar identidad comercial |
| DC09 | Orders | Clients | REST | Validar cliente |
| DC10 | Orders | Inventory | gRPC | Consultar disponibilidad |
| DC11 | Payments | Orders | REST | Validar pedido |
| DC12 | Payments | Orders | REST | Actualizar estado de pago |
| DC13 | Orders | PostgreSQL | SQL | Persistir pedidos en Docker |
| DC14 | Auth | SQLite | SQL | Persistir usuarios |
| DC15 | Inventory | SQLite | SQL | Persistir productos |
| DC16 | Clients | SQLite | SQL | Persistir clientes |
| DC17 | Payments | SQLite | SQL | Persistir pagos |
| DC18 | NGINX | Archivos frontend | Sistema de archivos | Publicar interfaz |
| DC19 | Docker Compose | Contenedores | Configuración | Coordinar ejecución |

Orders también dispone de una configuración SQLite para ejecución local fuera de Docker.

### 3.3. Dependencias objetivo

| ID | Origen | Destino | Finalidad | Estado |
|---|---|---|---|---|
| DO01 | Frontend | Gateway | Centralizar operaciones comerciales | Propuesto |
| DO02 | Gateway | Auth | Registro, autenticación y sesiones | Propuesto |
| DO03 | Gateway | Inventory | Catálogo y administración autorizada | Existente con mejoras |
| DO04 | Gateway | Orders | Registro y consulta de pedidos | Existente con mejoras |
| DO05 | Gateway | Clients | Identidad comercial | Existente con mejoras |
| DO06 | Gateway | Payments | Registro y consulta de pagos | Propuesto |
| DO07 | Gateway | Vault | Gestión autorizada de secretos | Existente con mejoras |
| DO08 | Auth | Vault | Gestión de secretos de autenticación | Existente con mejoras |
| DO09 | Auth | Clients | Vinculación de identidad | Propuesto |
| DO10 | Orders | Clients | Validación comercial | Existente con mejoras |
| DO11 | Orders | Inventory | Consulta real de cantidades | Existente con mejoras |
| DO12 | Orders | Inventory | Reserva atómica | Propuesto |
| DO13 | Orders | Inventory | Liberación de reserva | Propuesto |
| DO14 | Orders | Inventory | Consumo de reserva | Propuesto |
| DO15 | Payments | Orders | Validación de pedido e importe | Existente con mejoras |
| DO16 | Payments | Orders | Coordinación de resultados | Existente con mejoras |
| DO17 | Gateway | Auth | Verificación de revocación | Propuesto |
| DO18 | Gateway | Servicios privados | Autorización interna | Existente con mejoras |
| DO19 | NGINX | Gateway | Intermediación de solicitudes | Condicional |

La dependencia directa entre Auth y Clients representa una alternativa preliminar.

La coordinación también podría realizarse mediante otro componente existente, siempre que se garantice la integridad de la identidad comercial.

### 3.4. Dependencias funcionales y técnicas

| ID | Dependencia | Impacto principal |
|---|---|---|
| DEP01 | Disponibilidad del Gateway | Acceso comercial |
| DEP02 | Disponibilidad de Vault | Autenticación y secretos |
| DEP03 | Identidad autenticada | Operaciones protegidas |
| DEP04 | Vinculación Auth-Clients | Identidad comercial |
| DEP05 | Identificadores de catálogo | Selección de productos |
| DEP06 | Reserva atómica | Prevención de sobreventa |
| DEP07 | Persistencia de pedidos | Integridad comercial |
| DEP08 | Consistencia de pagos | Finalización de compra |
| DEP09 | Comunicación gRPC | Consulta de cantidades |
| DEP10 | Agregación GraphQL | Consulta integrada |
| DEP11 | Idempotencia | Prevención de duplicaciones |
| DEP12 | Compensación y reconciliación | Recuperación de fallos |
| DEP13 | Autorización por rol | Control de privilegios |
| DEP14 | Revocación | Invalidación de sesiones |
| DEP15 | Almacenamiento del navegador | Estado provisional |
| DEP16 | Redes y secretos internos | Aislamiento |
| DEP17 | Identificadores de trazabilidad | Evidencias y diagnóstico |
| DEP18 | Entorno reproducible | Validación independiente |

### 3.5. Diagrama de dependencias objetivo

```mermaid
flowchart TD
    FE["Frontend"]
    GW["API Gateway"]
    AU["Auth"]
    CL["Clients"]
    IN["Inventory"]
    OR["Orders"]
    PA["Payments"]
    VA["Vault"]

    FE --> GW

    GW --> AU
    GW --> CL
    GW --> IN
    GW --> OR
    GW --> PA

    GW --> VA
    AU --> VA

    AU -.-> CL
    OR --> CL
    OR -->|Consulta y reservas| IN
    PA -->|Validacion y coordinacion| OR
```

El diagrama representa dependencias lógicas propuestas y no una configuración física definitiva.

## 4. Contratos REST actuales

### 4.1. Inventario de operaciones

Durante la revisión de la línea base se identificaron 26 operaciones REST correspondientes a los cinco microservicios.

| Servicio | Operaciones identificadas |
|---|---:|
| Auth | 3 |
| Inventory | 6 |
| Orders | 6 |
| Clients | 6 |
| Payments | 5 |
| Total | 26 |

El inventario no incluye las consultas GraphQL del Gateway ni la operación gRPC de Inventory.

### 4.2. Auth Service

| ID | Método | Operación |
|---|---|---|
| RA01 | GET | Comprobación de salud |
| RA02 | POST | Registro de usuario |
| RA03 | POST | Inicio de sesión |

Características actuales:

- Persistencia de usuarios en SQLite.
- Contraseñas protegidas mediante Argon2.
- Emisión de JWT.
- Rol cliente asignado durante el registro público.
- Verificación de usuario activo durante la autenticación.
- Obtención de secreto JWT desde Vault.

Limitaciones identificadas:

- No existe revocación efectiva de tokens.
- No existe una vinculación comercial consolidada con Clients.
- El frontend realiza solicitudes directas hacia Auth.
- La autorización granular requiere mejoras.

### 4.3. Inventory Service

| ID | Método | Operación |
|---|---|---|
| RI01 | GET | Comprobación de salud |
| RI02 | GET | Listar productos |
| RI03 | GET | Consultar producto por identificador |
| RI04 | POST | Registrar producto |
| RI05 | PUT | Actualizar producto |
| RI06 | DELETE | Eliminar producto |

Características actuales:

- Persistencia independiente en SQLite.
- Identificador, nombre, categoría, precio y disponibilidad.
- Consulta de disponibilidad mediante gRPC.
- Operaciones de mantenimiento de productos.

Limitaciones identificadas:

- No administra cantidades reales de stock.
- No administra reservas.
- No dispone de controles internos equivalentes a los servicios privados protegidos.
- La disponibilidad booleana no acredita cantidades suficientes.

### 4.4. Orders Service

| ID | Método | Operación |
|---|---|---|
| RO01 | GET | Comprobación de salud |
| RO02 | GET | Listar pedidos |
| RO03 | GET | Consultar pedido por identificador |
| RO04 | POST | Registrar pedido |
| RO05 | PATCH | Actualizar estado de pedido |
| RO06 | PATCH | Actualizar estado de pago |

Características actuales:

- Persistencia de pedidos y detalles.
- PostgreSQL en Docker.
- SQLite como alternativa local.
- Validación de clientes mediante REST.
- Consulta de disponibilidad mediante gRPC.
- Cálculo de importes desde precios obtenidos del backend.
- Protección mediante secretos internos.

Limitaciones identificadas:

- No existe reserva efectiva de cantidades.
- No existe idempotencia comercial consolidada.
- No existe compensación integral.
- La confirmación del pedido requiere controles comerciales adicionales.
- Los fallos de dependencias requieren una clasificación más precisa.

### 4.5. Clients Service

| ID | Método | Operación |
|---|---|---|
| RC01 | GET | Comprobación de salud |
| RC02 | GET | Listar clientes |
| RC03 | GET | Consultar cliente por identificador |
| RC04 | POST | Buscar cliente por correo |
| RC05 | POST | Registrar cliente |
| RC06 | PUT | Actualizar cliente |

Características actuales:

- Persistencia independiente en SQLite.
- Correo electrónico único.
- Protección mediante secreto interno.
- Datos comerciales del cliente.

Limitaciones identificadas:

- Vinculación incompleta con Auth.
- Dependencia del correo electrónico para relacionar identidades.
- Ausencia de coordinación integral ante fallos de registro.
- Necesidad de reforzar la autorización por recurso.

### 4.6. Payments Service

| ID | Método | Operación |
|---|---|---|
| RP01 | GET | Comprobación de salud |
| RP02 | GET | Listar pagos |
| RP03 | GET | Consultar pago por identificador |
| RP04 | POST | Registrar pago |
| RP05 | PATCH | Actualizar estado de pago |

Características actuales:

- Persistencia independiente en SQLite.
- Asociación del pago con un pedido.
- Validación del importe y método de pago.
- Protección mediante secreto interno.
- Comunicación REST con Orders.
- Estados pendiente, aprobado y rechazado.
- Simulación académica de pagos.

Limitaciones identificadas:

- Ausencia de idempotencia comercial completa.
- Posibilidad de inconsistencias ante fallos parciales.
- Ausencia de reconciliación consolidada.
- Integración comercial pendiente con el frontend.

### 4.7. Alcance del inventario

Los identificadores RA, RI, RO, RC y RP son identificadores documentales.

No representan nombres de funciones ni rutas HTTP.

Las rutas exactas, parámetros, esquemas y códigos de respuesta deberán contrastarse directamente con los archivos existentes antes de implementar modificaciones.

No se deberán asumir contratos a partir de nombres de operaciones.

## 5. Contratos REST propuestos

### 5.1. Criterios generales

Las operaciones externas deberán centralizarse mediante el Gateway.

Las operaciones de escritura deberán validar:

- Identidad autenticada cuando corresponda.
- Autorización por rol.
- Autorización por recurso.
- Formato de solicitud.
- Reglas comerciales.
- Idempotencia cuando corresponda.
- Disponibilidad de dependencias.
- Resultado de persistencia.

### 5.2. Operaciones externas candidatas

Las siguientes rutas constituyen propuestas de diseño.

No representan rutas actualmente implementadas.

| ID | Método | Ruta candidata | Finalidad |
|---|---|---|---|
| CP01 | POST | /api/auth/register | Registro |
| CP02 | POST | /api/auth/login | Autenticación |
| CP03 | POST | /api/auth/logout | Revocación |
| CP04 | POST | /api/orders | Registro de pedido |
| CP05 | POST | /api/payments | Registro o ejecución de pago |
| CP06 | POST | /api/admin/products | Registrar producto |
| CP07 | PUT | /api/admin/products/{id} | Actualizar producto |
| CP08 | PATCH | /api/admin/products/{id}/stock | Modificar cantidades |
| CP09 | DELETE | /api/admin/products/{id} | Retirar producto |

Las operaciones administrativas requieren autorización efectiva aunque su interfaz visual permanezca condicionada al alcance.

La eliminación física de productos deberá evaluarse frente a la conservación de información histórica.

### 5.3. Registro de usuario

Solicitud conceptual:

```json
{
  "nombre": "Cliente de prueba",
  "correo": "cliente@example.com",
  "password": "VALOR_FICTICIO"
}
```

La denominación definitiva del campo de contraseña deberá conservar compatibilidad con el contrato existente o modificarse de manera coordinada.

Condiciones:

- Validar datos de entrada.
- Normalizar correo electrónico.
- Proteger contraseña.
- Asignar exclusivamente rol cliente.
- Evitar registros duplicados.
- Establecer identidad comercial.
- Gestionar fallos parciales.

Respuesta conceptual exitosa:

```json
{
  "usuario_id": 101,
  "cliente_id": 201,
  "nombre": "Cliente de prueba",
  "rol": "cliente"
}
```

Los identificadores son exclusivamente ilustrativos.

No deberá devolverse la contraseña ni su hash.

### 5.4. Inicio de sesión

Solicitud conceptual:

```json
{
  "correo": "cliente@example.com",
  "password": "VALOR_FICTICIO"
}
```

Respuesta conceptual:

```json
{
  "access_token": "TOKEN_FICTICIO",
  "token_type": "bearer",
  "expires_in": 1800
}
```

La estructura definitiva deberá revisarse frente al contrato actual.

Condiciones:

- Credenciales válidas.
- Usuario activo.
- Identidad comercial coherente.
- Secreto de firma disponible.
- Token con expiración definida.

### 5.5. Cierre de sesión

Solicitud conceptual:

```http
POST /api/auth/logout
Authorization: Bearer TOKEN_FICTICIO
```

Resultado esperado:

- Identificar sesión o token.
- Registrar revocación.
- Invalidar accesos posteriores.
- Limpiar estado de sesión del frontend.

La repetición de una solicitud de cierre de sesión deberá producir un comportamiento seguro y documentado.

### 5.6. Registro de pedido

Solicitud conceptual:

```http
POST /api/orders
Authorization: Bearer TOKEN_FICTICIO
Idempotency-Key: OPERACION-FICTICIA-001
Content-Type: application/json
```

```json
{
  "metodo_pago": "tarjeta",
  "productos": [
    {
      "producto_id": 1,
      "cantidad": 2
    }
  ]
}
```

El identificador del cliente deberá derivarse de la identidad autorizada.

Los precios y el total deberán calcularse en el backend.

El nombre definitivo de la colección de productos deberá ajustarse al contrato de Orders.

Respuesta conceptual:

```json
{
  "pedido_id": 501,
  "estado": "pendiente",
  "estado_pago": "pendiente",
  "total": 6000
}
```

Condiciones:

- Cliente autorizado.
- Productos existentes.
- Cantidades válidas.
- Disponibilidad suficiente.
- Reserva atómica.
- Persistencia del pedido.
- Prevención de duplicaciones.

Los valores monetarios del ejemplo son ficticios.

### 5.7. Registro de pago

Solicitud conceptual:

```http
POST /api/payments
Authorization: Bearer TOKEN_FICTICIO
Idempotency-Key: OPERACION-FICTICIA-002
Content-Type: application/json
```

```json
{
  "pedido_id": 501,
  "metodo_pago": "tarjeta"
}
```

El importe deberá obtenerse desde el pedido autorizado.

Respuesta conceptual:

```json
{
  "pago_id": 701,
  "pedido_id": 501,
  "estado_pago": "aprobado",
  "estado_pedido": "confirmado",
  "total": 6000
}
```

La respuesta anterior representa una finalización comercial exitosa.

No deberá devolverse un estado confirmado si la reserva no ha sido consumida o existen inconsistencias pendientes.

### 5.8. Operaciones internas de inventario

| ID | Operación candidata | Finalidad |
|---|---|---|
| CI01 | Consultar cantidades | Verificar disponibilidad real |
| CI02 | Reservar productos | Apartar cantidades |
| CI03 | Consultar reserva | Recuperar estado |
| CI04 | Liberar reserva | Compensar o cancelar |
| CI05 | Consumir reserva | Consolidar compra |
| CI06 | Modificar stock | Administración autorizada |

La selección definitiva de REST o gRPC para cada operación deberá justificarse.

### 5.9. Solicitud conceptual de reserva

```json
{
  "operacion_id": "RESERVA-FICTICIA-001",
  "productos": [
    {
      "producto_id": 1,
      "cantidad": 2
    },
    {
      "producto_id": 2,
      "cantidad": 1
    }
  ]
}
```

Condiciones:

- Identificador estable de operación.
- Productos válidos.
- Cantidades positivas.
- Disponibilidad suficiente.
- Ejecución atómica.
- Protección contra concurrencia.
- Prevención de duplicaciones.

El identificador de operación deberá permitir recuperar una reserva incluso si la respuesta original se pierde.

### 5.10. Respuesta conceptual de reserva

```json
{
  "reserva_id": "RESERVA-FICTICIA-001",
  "estado": "activa",
  "productos": [
    {
      "producto_id": 1,
      "cantidad": 2,
      "precio_unitario": 3000
    },
    {
      "producto_id": 2,
      "cantidad": 1,
      "precio_unitario": 2500
    }
  ]
}
```

La reserva deberá conservar o proporcionar información suficiente para determinar los precios autorizados del pedido.

Los contratos definitivos deberán evitar inconsistencias entre la consulta previa de disponibilidad y la operación efectiva de reserva.

## 6. Contratos GraphQL

### 6.1. Operaciones existentes

| ID | Consulta | Acceso actual |
|---|---|---|
| GQ01 | productos | Público |
| GQ02 | producto | Público |
| GQ03 | pedido | Protegido |
| GQ04 | resumenPedido | Protegido |

Durante la revisión inicial se identificaron cuatro consultas y ninguna mutación GraphQL.

### 6.2. Consulta de catálogo

La consulta productos deberá utilizarse para obtener información comercial desde Inventory.

Ejemplo conceptual:

```graphql
query {
  productos {
    id
    nombre
    categoria
    precio
    disponible
  }
}
```

Los campos deberán confirmarse frente al esquema existente.

La evolución del contrato podrá incorporar cantidades disponibles cuando resulte apropiado para el frontend.

### 6.3. Consulta individual

Ejemplo conceptual:

```graphql
query {
  producto(productId: 1) {
    id
    nombre
    categoria
    precio
    disponible
  }
}
```

El identificador deberá corresponder al producto seleccionado por el usuario.

No deberá mantenerse una consulta asociada permanentemente a un identificador fijo.

### 6.4. Consulta protegida de pedido

La consulta pedido deberá validar:

- Token.
- Expiración.
- Revocación.
- Rol autorizado.
- Identidad comercial.
- Propiedad del recurso.

El conocimiento del identificador de un pedido no deberá otorgar acceso a su información.

### 6.5. Consulta agregada

La consulta resumenPedido deberá integrar información procedente de diferentes subsistemas.

| Información | Fuente autorizada |
|---|---|
| Identificador del pedido | Orders |
| Estado comercial | Orders |
| Cantidades históricas | Orders |
| Precios históricos | Orders |
| Total histórico | Orders |
| Información descriptiva actual | Inventory |
| Estado de pago | Payments |
| Validación de propiedad | Identidad comercial y Orders |

La agregación deberá presentarse en una vista real del frontend.

### 6.6. Consulta de pedidos propios

Se propone incorporar una consulta GraphQL que permita recuperar los pedidos correspondientes al cliente autenticado.

El identificador del cliente deberá obtenerse desde la identidad validada.

No se deberá permitir que el navegador determine arbitrariamente el cliente cuyos pedidos serán consultados.

La denominación definitiva de la consulta deberá establecerse durante la implementación.

### 6.7. Límites GraphQL

La línea base contempla los siguientes límites:

| Control | Valor identificado |
|---|---:|
| Profundidad máxima | 5 |
| Cantidad máxima de campos | 50 |

Estos valores deberán validarse mediante pruebas reales.

Se deberán considerar:

- Consultas válidas.
- Consultas demasiado profundas.
- Exceso de campos.
- Alias.
- Fragmentos.
- Argumentos inválidos.
- Consultas múltiples.
- Recursos no autorizados.

La existencia de reglas de validación en el código no acredita por sí sola su comportamiento frente a todas las variantes de consulta.

### 6.8. Fallos parciales

Cuando un subsistema no responda, el Gateway deberá aplicar una política explícita.

Las alternativas incluyen:

- Rechazar completamente la consulta.
- Devolver información parcial autorizada.
- Informar campos no disponibles.
- Indicar un estado pendiente de recuperación.

La alternativa seleccionada deberá considerar la importancia comercial de los datos afectados.

No deberá presentarse un pago como aprobado cuando su estado no haya podido consultarse.

## 7. Contratos gRPC

### 7.1. Operación existente

| Campo | Descripción |
|---|---|
| Operación | CheckStock |
| Servicio consumidor | Orders |
| Servicio proveedor | Inventory |
| Transporte actual | gRPC |
| Puerto interno identificado | 50051 |
| Protección TLS actual | No acreditada |

### 7.2. Solicitud identificada

| Campo | Tipo |
|---|---|
| product_id | int32 |
| cantidad_solicitada | int32 |

### 7.3. Respuesta identificada

| Campo | Tipo |
|---|---|
| disponible | bool |
| mensaje | string |
| precio_unitario | float |

### 7.4. Comportamiento actual

La operación permite consultar el estado comercial de un producto y obtener su precio.

La disponibilidad actual no representa una comprobación efectiva de cantidades reales de inventario.

Por lo tanto, una respuesta positiva no constituye una reserva.

### 7.5. Comportamiento objetivo

La operación deberá considerar:

- Identificador válido.
- Cantidad solicitada positiva.
- Existencia del producto.
- Estado comercial.
- Cantidad física.
- Cantidad reservada.
- Cantidad disponible.

La consulta deberá continuar siendo una operación de lectura.

La reserva efectiva deberá ejecutarse mediante un contrato transaccional independiente.

### 7.6. Clasificación propuesta de errores

| Estado gRPC | Aplicación candidata |
|---|---|
| OK | Consulta procesada |
| INVALID_ARGUMENT | Identificador o cantidad inválida |
| NOT_FOUND | Recurso inexistente, si se adopta esta política |
| PERMISSION_DENIED | Solicitud no autorizada |
| UNAUTHENTICATED | Credenciales ausentes o inválidas |
| UNAVAILABLE | Dependencia no disponible |
| DEADLINE_EXCEEDED | Tiempo de espera agotado |
| INTERNAL | Fallo interno inesperado |

La falta de stock podrá representarse mediante una respuesta comercial negativa sin convertirla necesariamente en un error de transporte.

La política definitiva deberá conservar coherencia entre REST y gRPC.

### 7.7. Representación monetaria

La respuesta actual utiliza un campo float para el precio unitario.

Se deberá evaluar su compatibilidad con los importes enteros utilizados por los modelos comerciales.

Los cálculos monetarios no deberán depender de redondeos imprecisos.

Si se modifica el contrato Protocol Buffers, deberán conservarse las reglas de compatibilidad de campos y actualizarse los archivos generados correspondientes.

No se deberán reutilizar números de campos incompatibles.

### 7.8. Equivalencia experimental

La comparación REST frente a gRPC deberá utilizar operaciones equivalentes.

| Variable | Condición |
|---|---|
| Producto | Mismo identificador |
| Cantidad | Misma cantidad solicitada |
| Resultado | Misma regla de disponibilidad |
| Precio | Misma fuente de datos |
| Persistencia | Mismo estado inicial |
| Concurrencia | Mismo nivel |
| Solicitudes | Misma cantidad |
| Repeticiones | Mismo número |
| Conexiones | Política comparable |
| Errores | Criterios equivalentes |

La comparación no deberá enfrentar una consulta GraphQL agregada con una consulta gRPC individual como si ambas realizaran exactamente el mismo trabajo.

## 8. Autenticación y autorización

### 8.1. Identidad externa

Las operaciones protegidas deberán recibir una identidad verificable.

El mecanismo actual utiliza JWT.

Ejemplo conceptual:

```http
Authorization: Bearer TOKEN_FICTICIO
```

El token deberá validarse en el backend.

La decodificación realizada por JavaScript no constituye una validación criptográfica.

### 8.2. Atributos de token

| Atributo | Finalidad |
|---|---|
| sub | Identidad del usuario |
| rol | Rol autorizado |
| iat | Fecha de emisión |
| exp | Fecha de expiración |
| jti | Identificador individual candidato |
| iss | Emisor candidato |
| aud | Audiencia candidata |

Los atributos jti, iss y aud constituyen posibles mejoras.

Su incorporación deberá coordinarse con los mecanismos de emisión y validación.

### 8.3. Autorización por rol

| Operación | Visitante | Cliente | Administrador |
|---|---|---|---|
| Consultar catálogo | Permitido | Permitido | Permitido |
| Registrar usuario | Permitido | No requerido | No requerido |
| Registrar pedido propio | Denegado | Permitido | No por defecto |
| Registrar pago propio | Denegado | Permitido | No por defecto |
| Consultar pedido propio | Denegado | Permitido | No por defecto |
| Consultar pedido ajeno | Denegado | Denegado | Solo autorización explícita |
| Modificar inventario | Denegado | Denegado | Permitido |
| Revocar sesión propia | Denegado | Permitido | Permitido |

### 8.4. Autorización por recurso

La propiedad de pedidos y pagos deberá verificarse utilizando datos autorizados.

No deberá confiarse exclusivamente en:

- Identificador enviado por el navegador.
- Correo recibido en una solicitud.
- Rol almacenado en el frontend.
- Información contenida en un token no validado.
- Visibilidad de botones administrativos.

### 8.5. Revocación

El contrato de cierre de sesión deberá permitir verificar que un token previamente válido deja de ser aceptado.

La estrategia deberá considerar:

- Identificación del token.
- Persistencia de revocación.
- Expiración.
- Disponibilidad de Auth.
- Verificación desde Gateway.
- Limpieza de registros expirados.
- Comportamiento ante fallos de validación.

Las operaciones protegidas no deberán autorizarse automáticamente cuando no pueda verificarse una condición de seguridad necesaria.

## 9. Gestión de secretos

### 9.1. Secretos internos identificados

| Encabezado | Finalidad |
|---|---|
| X-Orders-Secret | Autorizar operaciones internas de Orders |
| X-Clients-Secret | Autorizar operaciones internas de Clients |
| X-Payments-Secret | Autorizar operaciones internas de Payments y operaciones específicas relacionadas con pagos |

La utilización exacta de cada encabezado deberá verificarse por ruta antes de modificar los contratos.

### 9.2. Variables de entorno identificadas

| Variable | Finalidad |
|---|---|
| VAULT_ADDR | Dirección de Vault |
| VAULT_TOKEN | Token autorizado |
| ORDERS_INTERNAL_SECRET | Secreto interno de Orders |
| CLIENTS_INTERNAL_SECRET | Secreto interno de Clients |
| PAYMENTS_INTERNAL_SECRET | Secreto interno de Payments |
| POSTGRES_PASSWORD | Credencial de PostgreSQL |

El documento no deberá contener valores reales de estas variables.

### 9.3. Vault

La línea base utiliza la ruta:

secret/data/auth

Esta ruta permite acceder al secreto de firma JWT mediante la API KV correspondiente.

Se deberá revisar:

- Separación de políticas.
- Separación de tokens.
- Permisos de lectura.
- Acceso a secretos internos.
- Restauración de configuración.
- Rotación de credenciales.
- Limitaciones del modo desarrollo.

### 9.4. Protección objetivo

Los secretos internos deberán mantenerse fuera del navegador.

Los servicios deberán rechazar solicitudes internas que no cumplan las condiciones de autorización.

Inventory deberá incorporar controles de protección para las operaciones que lo requieran.

Los secretos no deberán aparecer en:

- Código fuente.
- Repositorio Git.
- Documentos.
- Capturas de pantalla.
- Registros de solicitudes.
- Respuestas de errores.
- Variables JavaScript públicas.

## 10. Dependencias de persistencia

### 10.1. Bases de datos

| ID | Servicio | Motor |
|---|---|---|
| BD01 | Auth | SQLite |
| BD02 | Inventory | SQLite |
| BD03 | Orders | PostgreSQL en Docker |
| BD04 | Clients | SQLite |
| BD05 | Payments | SQLite |

Orders mantiene una alternativa SQLite para ejecución local.

### 10.2. Entidades existentes

| ID | Entidad | Propietario |
|---|---|---|
| ENT01 | Usuario | Auth |
| ENT02 | Producto | Inventory |
| ENT03 | Pedido | Orders |
| ENT04 | DetallePedido | Orders |
| ENT05 | Cliente | Clients |
| ENT06 | Pago | Payments |

### 10.3. Relaciones comerciales

| Entidad de origen | Entidad relacionada | Tipo de relación |
|---|---|---|
| Usuario | Cliente | Vinculación lógica propuesta |
| Pedido | Cliente | Referencia lógica entre servicios |
| Pedido | DetallePedido | Relación dentro de Orders |
| DetallePedido | Producto | Referencia lógica entre servicios |
| Pago | Pedido | Referencia lógica entre servicios |
| Reserva propuesta | Producto | Relación dentro de Inventory |
| Reserva propuesta | Pedido | Referencia lógica entre servicios |

Las referencias entre bases independientes no constituyen claves foráneas físicas entre microservicios.

Su integridad deberá gestionarse mediante contratos y operaciones autorizadas.

### 10.4. Estructuras candidatas

| ID | Estructura | Finalidad |
|---|---|---|
| ENT07 | Reserva | Control de cantidades |
| ENT08 | Idempotencia de pedidos | Evitar duplicaciones |
| ENT09 | Idempotencia de pagos | Evitar duplicaciones |
| ENT10 | Revocación | Invalidar sesiones |
| ENT11 | Intentos de pago | Gestionar resultados |
| ENT12 | Operaciones pendientes | Recuperación y reconciliación |

Estas estructuras podrán implementarse mediante modificaciones de modelos existentes o nuevas entidades dentro de archivos existentes.

La decisión definitiva deberá considerar simplicidad, persistencia e integridad.

### 10.5. Reglas de persistencia

- Cada servicio administra sus propios datos.
- No se deberán modificar directamente bases de datos ajenas como mecanismo de integración.
- Las operaciones comerciales deberán conservar información histórica.
- Los identificadores deberán permanecer coherentes.
- Las restricciones de unicidad deberán responder a reglas comerciales.
- Las operaciones transaccionales deberán protegerse frente a concurrencia.
- Los cambios de esquema deberán considerar migraciones.
- Los datos existentes deberán respaldarse antes de modificaciones de riesgo.

### 10.6. Integridad monetaria

Los importes deberán calcularse utilizando información autorizada.

El total del pedido deberá corresponder a la suma de sus subtotales.

Los subtotales deberán corresponder a cantidades y precios unitarios históricos.

El importe del pago deberá corresponder al importe autorizado del pedido.

La representación monetaria deberá evitar errores de precisión.

## 11. Gestión de errores

### 11.1. Clasificación

| ID | Tipo de error | Ejemplo |
|---|---|---|
| ER01 | Validación | Cantidad inválida |
| ER02 | Autenticación | Token ausente |
| ER03 | Autorización | Rol insuficiente |
| ER04 | Recurso | Producto inexistente |
| ER05 | Conflicto comercial | Stock insuficiente |
| ER06 | Duplicación | Operación repetida incompatible |
| ER07 | Persistencia | Fallo de base de datos |
| ER08 | Comunicación | Servicio no disponible |
| ER09 | Tiempo de espera | Dependencia sin respuesta |
| ER10 | Consistencia | Pago y pedido descoordinados |
| ER11 | Configuración | Secreto interno ausente |
| ER12 | Resultado incierto | Respuesta perdida después de escritura |

### 11.2. Códigos HTTP candidatos

| Código | Aplicación prevista |
|---|---|
| 200 | Consulta o actualización exitosa |
| 201 | Recurso creado |
| 202 | Operación aceptada y pendiente |
| 204 | Operación exitosa sin contenido |
| 400 | Solicitud comercial inválida |
| 401 | Autenticación requerida o inválida |
| 403 | Acceso no autorizado |
| 404 | Recurso inexistente o no revelable |
| 409 | Conflicto de estado o idempotencia |
| 422 | Error de validación de datos |
| 429 | Límite de solicitudes, si se implementa |
| 500 | Error interno inesperado |
| 502 | Respuesta inválida de dependencia |
| 503 | Servicio o dependencia no disponible |
| 504 | Tiempo de espera de dependencia agotado |

La tabla constituye una propuesta de normalización.

No representa una afirmación sobre los códigos utilizados actualmente por todas las rutas.

### 11.3. Respuesta conceptual de error

```json
{
  "codigo": "STOCK_INSUFICIENTE",
  "mensaje": "No existen cantidades suficientes.",
  "correlation_id": "CORRELACION-FICTICIA-001"
}
```

El formato definitivo deberá considerar compatibilidad con FastAPI y los contratos existentes.

No deberán exponerse detalles internos sensibles.

### 11.4. Errores GraphQL

Los errores GraphQL deberán evaluarse considerando tanto el estado HTTP como el contenido de la respuesta.

Una respuesta HTTP 200 no implica necesariamente que la operación GraphQL haya sido exitosa.

Se deberán revisar:

- Campo data.
- Campo errors.
- Información parcial.
- Códigos de error definidos.
- Campos afectados.
- Autorización.

### 11.5. Fallos de dependencias

| Dependencia afectada | Comportamiento objetivo |
|---|---|
| Vault | Rechazar operaciones que requieran secretos no disponibles |
| Auth | No autorizar sesiones que no puedan validarse |
| Clients | No asumir identidad comercial |
| Inventory | No registrar pedidos sin reserva acreditada |
| Orders | No ejecutar pagos sobre pedidos no verificables |
| Payments | No afirmar aprobación desconocida |
| PostgreSQL | No confirmar persistencia no realizada |

### 11.6. Tiempos de espera

Las comunicaciones deberán disponer de tiempos de espera controlados.

Los valores definitivos deberán establecerse según:

- Naturaleza de la operación.
- Dependencias involucradas.
- Latencia observada.
- Impacto comercial.
- Política de reintentos.
- Capacidad de recuperación.

Los tiempos de espera deberán medirse y documentarse.

No deberán presentarse valores arbitrarios como resultados experimentales.

## 12. Idempotencia y compensación

### 12.1. Operaciones prioritarias

| ID | Operación | Servicio responsable |
|---|---|---|
| IDP01 | Registro de pedido | Orders |
| IDP02 | Reserva de cantidades | Inventory |
| IDP03 | Registro de pago | Payments |
| IDP04 | Actualización de pago | Payments y Orders |
| IDP05 | Liberación de reserva | Inventory |
| IDP06 | Consumo de reserva | Inventory |
| IDP07 | Vinculación comercial | Componente coordinador por definir |

### 12.2. Contrato conceptual de idempotencia

Se propone evaluar el encabezado:

```http
Idempotency-Key: OPERACION-FICTICIA-001
```

La clave deberá asociarse con:

- Identidad autorizada.
- Tipo de operación.
- Datos normalizados de la solicitud.
- Estado de procesamiento.
- Resultado persistente.

Una misma clave no deberá utilizarse para operaciones diferentes sin una política explícita.

### 12.3. Comportamiento esperado

| Escenario | Resultado |
|---|---|
| Clave nueva y solicitud válida | Ejecutar |
| Clave existente y solicitud equivalente | Recuperar resultado |
| Clave existente y solicitud diferente | Rechazar conflicto |
| Solicitudes concurrentes equivalentes | Evitar duplicación |
| Resultado pendiente | Informar estado controlado |
| Respuesta original perdida | Recuperar resultado persistente |

La estrategia deberá evitar que la persistencia del registro de idempotencia quede descoordinada respecto de los efectos comerciales.

### 12.4. Compensaciones

| ID | Escenario | Acción objetivo |
|---|---|---|
| CO01 | Reserva realizada y pedido no persistido | Liberar o recuperar reserva |
| CO02 | Registro Auth sin cliente comercial | Completar o compensar |
| CO03 | Pago rechazado definitivamente | Aplicar política de reserva |
| CO04 | Pago aprobado y pedido no actualizado | Reconciliar |
| CO05 | Reserva consumida y confirmación incompleta | Recuperar sin consumir nuevamente |
| CO06 | Compensación fallida | Registrar recuperación pendiente |
| CO07 | Resultado desconocido por timeout | Consultar estado antes de repetir |

### 12.5. Estados de reserva candidatos

| Estado | Significado |
|---|---|
| activa | Cantidades apartadas |
| consumida | Cantidades consolidadas en compra |
| liberada | Cantidades devueltas a disponibilidad |

La expiración podrá incorporarse como estado o condición adicional según la política seleccionada.

### 12.6. Reglas de transición de reservas

| Estado inicial | Estado objetivo | Condición |
|---|---|---|
| activa | consumida | Compra autorizada |
| activa | liberada | Cancelación o compensación |
| consumida | consumida | Repetición equivalente |
| liberada | liberada | Repetición equivalente |

Una reserva consumida no deberá liberarse como si todavía estuviera activa.

Una reserva liberada no deberá consumirse sin una nueva operación comercial válida.

### 12.7. Estados comerciales

| Pedido | Pago | Reserva | Interpretación |
|---|---|---|---|
| pendiente | pendiente | activa | Compra pendiente |
| confirmado | aprobado | consumida | Compra finalizada |
| cancelado | rechazado | liberada | Rechazo definitivo |
| pendiente | aprobado | activa | Reconciliación pendiente |
| pendiente | aprobado | consumida | Confirmación pendiente |

La tabla representa escenarios conceptuales.

La política definitiva deberá considerar cancelaciones, reintentos, resultados inciertos y estados técnicos adicionales.

### 12.8. Recuperación

La recuperación deberá utilizar identificadores persistentes.

El sistema deberá poder distinguir entre:

- Operación no ejecutada.
- Operación ejecutada correctamente.
- Operación parcialmente ejecutada.
- Operación compensada.
- Operación pendiente de reconciliación.

Un timeout no deberá interpretarse automáticamente como ausencia de efectos.

## 13. Trazabilidad de recorridos críticos

### 13.1. Recorridos seleccionados

| ID | Recorrido |
|---|---|
| F01 | Consulta de catálogo |
| F02 | Autenticación y acceso protegido |
| F03 | Registro de pedido |
| F04 | Pago y finalización |
| F09 | Consulta agregada |

### 13.2. Matriz de componentes

| Recorrido | Frontend | Gateway | Auth | Inventory | Orders | Clients | Payments |
|---|---|---|---|---|---|---|---|
| F01 | Sí | Sí | No requerido | Sí | No | No | No |
| F02 | Sí | Sí | Sí | Según recurso | Según recurso | Según recurso | Según recurso |
| F03 | Sí | Sí | Sí | Sí | Sí | Sí | No requerido |
| F04 | Sí | Sí | Sí | Sí | Sí | Según validación | Sí |
| F09 | Sí | Sí | Sí | Sí | Sí | Según validación | Sí |

La participación de Auth puede consistir en validación de identidad o sesión y no necesariamente en una solicitud independiente por cada operación.

### 13.3. Matriz de contratos

| Recorrido | Contratos principales | Dependencias |
|---|---|---|
| F01 | GQ01 y RI02 | DEP01, DEP05 |
| F02 | CP02, CP03 y operaciones protegidas | DEP02, DEP03, DEP13, DEP14 |
| F03 | CP04, RO04, CheckStock, CI02 | DEP04, DEP06, DEP07, DEP09, DEP11, DEP12 |
| F04 | CP05, RP04, RP05, RO06, CI04, CI05 | DEP06, DEP08, DEP11, DEP12 |
| F09 | GQ04 y consultas internas autorizadas | DEP03, DEP04, DEP10, DEP13 |

Los contratos candidatos deberán actualizarse según la implementación definitiva.

### 13.4. Matriz de persistencia

| Recorrido | Lectura principal | Escritura principal |
|---|---|---|
| F01 | Inventory | No requerida |
| F02 | Auth | Revocación cuando corresponda |
| F03 | Auth, Clients, Inventory | Inventory y Orders |
| F04 | Orders, Inventory, Payments | Payments, Orders e Inventory |
| F09 | Orders, Inventory, Payments | No requerida |

### 13.5. Recorridos de apoyo

| ID | Recorrido | Contratos relacionados |
|---|---|---|
| F05 | Detalle de producto | GQ02 |
| F06 | Registro de usuario | CP01, RA02, RC05 |
| F07 | Carrito | Estado local y consulta autorizada de catálogo |
| F08 | Pedidos propios | Consulta GraphQL propuesta |
| F10 | Cierre de sesión | CP03 |
| F11 | Contacto | Contrato condicional |
| F12 | Administración | CP06, CP07, CP08 y CP09 |

### 13.6. Requisitos relacionados

| ID | Requisito preliminar | Contratos asociados |
|---|---|---|
| R01 | Frontend integrado | Contratos externos |
| R02 | Gateway centralizado | CP01 a CP09 y GraphQL |
| R03 | Autenticación | CP01, CP02 y CP03 |
| R04 | Gestión de secretos | Vault y autorización interna |
| R05 | Inventory | RI01 a RI06 y CI01 a CI06 |
| R06 | Orders | RO01 a RO06 y CP04 |
| R07 | Clients | RC01 a RC06 |
| R08 | Payments | RP01 a RP05 y CP05 |
| R09 | Agregación GraphQL | GQ04 |
| R10 | Persistencia verificable | Contratos de escritura |
| R11 | Identidad y permisos | Contratos protegidos |
| R12 | Prevención de duplicaciones | IDP01 a IDP07 |
| R13 | Gestión de errores | ER01 a ER12 |
| R14 | Diseño adaptable | Contratos consumidos por frontend |
| R15 | Comunicación gRPC | CheckStock |
| R16 | Trazabilidad | Identificadores de correlación |
| R17 | Restauración reproducible | Configuración y persistencia |
| R18 | Protocolos de prueba | Contratos priorizados |
| R19 | Correcciones y regresiones | Contratos afectados |
| R20 | Informe final | Consolidación documental |

Los identificadores corresponden a la planificación interna del proyecto.

No constituyen una reproducción literal de la rúbrica.

### 13.7. Evidencias esperadas

| Recorrido | Evidencia de interfaz | Evidencia técnica | Evidencia de datos |
|---|---|---|---|
| F01 | Catálogo real | Consulta GraphQL y servicio Inventory | Productos consultados |
| F02 | Acceso permitido o rechazado | Validación de identidad | Sesión o revocación cuando corresponda |
| F03 | Pedido registrado | Solicitudes y reserva | Pedido, detalles y cantidades |
| F04 | Resultado comercial | Pago, coordinación y consumo | Pago, pedido y reserva |
| F09 | Detalle agregado | Consulta GraphQL y subsistemas | Información histórica y estado de pago |

### 13.8. Identificadores de trazabilidad

Se deberán relacionar los siguientes elementos:

| Identificador | Finalidad |
|---|---|
| R | Requisito |
| F | Recorrido funcional |
| CA | Criterio de aceptación |
| P | Protocolo de prueba |
| RUN | Ejecución |
| E | Evidencia |
| INC | Incidencia |
| correlation_id | Relación entre solicitudes |
| operacion_id | Identificación comercial |
| pedido_id | Identificación de pedido |
| pago_id | Identificación de pago |
| reserva_id | Identificación de reserva |

La nomenclatura definitiva deberá mantenerse coherente en los documentos posteriores.

Los identificadores de correlación no deberán confundirse con claves de idempotencia.

## 14. Orden de implementación

### 14.1. Dependencias de implementación

| Orden preliminar | Componente o bloque | Dependencia principal |
|---|---|---|
| 1 | Línea base y protocolos | Documentación inicial |
| 2 | Infraestructura y seguridad | Configuración reproducible |
| 3 | Auth y Clients | Identidad comercial |
| 4 | Inventory | Cantidades y reservas |
| 5 | Gateway inicial | Identidad y catálogo |
| 6 | Frontend inicial | Contratos de lectura y autenticación |
| 7 | Orders | Identidad y reservas |
| 8 | Payments | Pedidos consistentes |
| 9 | Gateway comercial | Contratos de pedidos y pagos |
| 10 | Compra integrada | Operaciones comerciales disponibles |
| 11 | GraphQL agregado | Orders, Inventory y Payments |
| 12 | Experimentación gRPC | Operaciones equivalentes |
| 13 | Validación integral | Recorridos implementados |
| 14 | Informe final | Resultados y evidencias |

El orden podrá ajustarse cuando existan dependencias técnicas que requieran implementación incremental.

### 14.2. Diagrama de precedencia

```mermaid
flowchart TD
    LB["Linea base y protocolos"]
    SE["Infraestructura y seguridad"]
    ID["Auth y Clients"]
    IN["Inventory y reservas"]
    GW["Gateway inicial"]
    FE["Catalogo y autenticacion"]
    OR["Orders"]
    PA["Payments"]
    GC["Gateway comercial"]
    CO["Compra integrada"]
    GQ["GraphQL agregado"]
    GR["Comparacion REST y gRPC"]
    VA["Validacion integral"]
    IF["Informe final"]

    LB --> SE
    SE --> ID
    SE --> IN
    ID --> GW
    IN --> GW
    GW --> FE
    ID --> OR
    IN --> OR
    OR --> PA
    OR --> GC
    PA --> GC
    GC --> CO
    GC --> GQ
    IN --> GR
    FE --> VA
    CO --> VA
    GQ --> VA
    GR --> VA
    VA --> IF
```

El diagrama representa dependencias principales y no una planificación temporal definitiva.

### 14.3. Restricción de archivos

Antes de modificar cada contrato se deberá identificar:

- Archivo existente responsable.
- Función o clase existente.
- Modelo afectado.
- Dependencias directas.
- Configuración relacionada.
- Pruebas existentes.
- Impacto sobre otros contratos.

No se deberán crear archivos de código adicionales sin autorización.

### 14.4. Control de modificaciones

Cada cambio deberá registrar:

- Identificador de requisito.
- Contrato afectado.
- Comportamiento anterior.
- Comportamiento objetivo.
- Archivo modificado.
- Resultado de prueba.
- Incidencias.
- Correcciones.
- Versión correspondiente.

Esta información facilitará la explicación del antes y después del backend.

### 14.5. Validación incremental

Las modificaciones deberán validarse progresivamente.

Se deberán distinguir:

1. Validación del componente individual.
2. Validación del contrato.
3. Validación de persistencia.
4. Validación de seguridad.
5. Validación de integración.
6. Validación del recorrido funcional.
7. Pruebas de regresión.

No se deberá considerar completado un recorrido únicamente porque sus servicios respondan a comprobaciones de salud.

## 15. Decisiones pendientes

| ID | Decisión | Estado |
|---|---|---|
| DP01 | Rutas externas definitivas del Gateway | Pendiente |
| DP02 | Representación de cantidades y reservas | Pendiente |
| DP03 | Atomicidad y concurrencia en Inventory | Pendiente |
| DP04 | Persistencia de idempotencia | Pendiente |
| DP05 | Compensación y reconciliación | Pendiente |
| DP06 | Vinculación estable Auth-Clients | Pendiente |
| DP07 | Revocación y validación de sesiones | Pendiente |
| DP08 | Redes y exposición de puertos | Pendiente |
| DP09 | Separación de secretos y políticas | Pendiente |
| DP10 | Protección TLS | Pendiente |
| DP11 | Metodología REST frente a gRPC | Pendiente |
| DP12 | Vistas dentro de archivos HTML existentes | Pendiente |
| DP13 | Expiración de reservas | Pendiente |
| DP14 | Rechazo y reintentos de pagos | Pendiente |
| DP15 | Alcance de contacto y administración | Pendiente |
| DP16 | Migraciones de esquemas | Pendiente |
| DP17 | Almacenamiento de sesión | Pendiente |
| DP18 | Fallos parciales GraphQL | Pendiente |

### 15.1. Criterios para resolver decisiones

Cada decisión deberá considerar:

- Requisitos académicos.
- Observaciones del docente.
- Arquitectura existente.
- Integridad comercial.
- Seguridad.
- Complejidad.
- Compatibilidad.
- Reproducibilidad.
- Restricción de archivos existentes.
- Evidencias disponibles.

### 15.2. Condiciones de aprobación

Una decisión técnica deberá quedar documentada antes de implementar las funcionalidades que dependan de ella.

Cuando corresponda, deberá incluir:

- Alternativas consideradas.
- Justificación.
- Impacto esperado.
- Riesgos.
- Limitaciones.
- Archivos afectados.
- Criterios de aceptación.
- Estrategia de validación.

### 15.3. Contratos pendientes de confirmación

Antes de implementar cambios se deberán contrastar directamente con el código:

- Rutas REST exactas.
- Esquemas de solicitudes.
- Esquemas de respuestas.
- Nombres de campos.
- Códigos HTTP.
- Definiciones GraphQL.
- Archivos Protocol Buffers.
- Mecanismos de autenticación.
- Variables de entorno.
- Restricciones de persistencia.

Los ejemplos conceptuales de este documento no deberán utilizarse como solicitudes ejecutables hasta confirmar su compatibilidad.

## 16. Conclusiones

El sistema Dulce Hogar dispone de una base de comunicaciones REST, GraphQL y gRPC distribuida entre los componentes existentes.

La evolución prevista requiere reforzar los contratos relacionados con identidad, inventario, pedidos y pagos.

La reserva atómica constituye una dependencia fundamental para garantizar la integridad comercial.

La idempotencia y la compensación deberán permitir controlar solicitudes repetidas y fallos parciales.

La autorización deberá considerar tanto los roles como la propiedad de los recursos.

La integración GraphQL deberá demostrar una agregación real de información procedente de diferentes subsistemas.

La comunicación gRPC deberá evolucionar hacia una comprobación efectiva de cantidades y justificarse mediante una comparación experimental equivalente.

Los contratos definitivos deberán validarse antes de realizar modificaciones.

La implementación deberá respetar los archivos existentes del proyecto, salvo excepciones previamente autorizadas.

Los documentos y evidencias podrán incorporarse como archivos nuevos destinados exclusivamente a esos propósitos.

Al finalizar el proyecto se deberán actualizar los contratos para reflejar el comportamiento realmente implementado.

La documentación final deberá distinguir claramente:

1. Contratos históricos de la Evaluación 2.
2. Contratos existentes en la línea base de la Evaluación 3.
3. Contratos propuestos.
4. Contratos finalmente implementados.
5. Contratos validados mediante evidencias.
6. Limitaciones y decisiones descartadas.

Esta información permitirá explicar la evolución del backend y su integración con el frontend.

---

## Documentos relacionados

- [ARQ-01 — Arquitectura actual](01_Arquitectura_Actual.md)
- [ARQ-02 — Arquitectura objetivo](02_Arquitectura_Objetivo.md)

## Control de cambios

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 02-12-2026 | Identificación inicial de dependencias y propuesta de contratos para la Evaluación 3 |
