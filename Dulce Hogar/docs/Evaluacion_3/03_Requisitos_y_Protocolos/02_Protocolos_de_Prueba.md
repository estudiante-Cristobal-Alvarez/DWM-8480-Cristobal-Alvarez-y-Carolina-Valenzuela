# Dulce Hogar - Protocolos de prueba

## 1. Identificación del documento

| Campo | Valor |
|---|---|
| Identificador | PRU01 |
| Proyecto | Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Código | DWM-8480 |
| Evaluación | Evaluación 3 |
| Versión | 1.0 |
| Fecha | 02-12-2026 |
| Rama | Cristobal |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Etapa | 2 - Criterios y protocolos de prueba |
| Estado | Planificado, pendiente de ejecución |

## 2. Objetivo

Definir procedimientos reproducibles para verificar
los criterios de aceptación establecidos en REQ01.

Las pruebas deberán relacionar:

- Acción del usuario.
- Solicitud al backend.
- Contrato utilizado.
- Servicios participantes.
- Resultado de la interfaz.
- Efecto sobre la persistencia.
- Evidencia obtenida.

Los protocolos no representan pruebas ejecutadas.

## 3. Condiciones generales

Antes de ejecutar los protocolos se deberá:

1. Identificar la versión del código.
2. Verificar la configuración del entorno.
3. Preparar datos ficticios controlados.
4. Confirmar los contratos implementados.
5. Registrar las condiciones iniciales.
6. Generar respaldos cuando corresponda.
7. Identificar al responsable de la ejecución.
8. Confirmar la disponibilidad de los servicios.

Las rutas, códigos HTTP y estructuras definitivas
de las solicitudes deberán corresponder a los
contratos implementados y revisados.

No se utilizarán datos personales reales ni
credenciales expuestas en las evidencias.

## 4. Entorno de ejecución

| Componente | Referencia inicial |
|---|---|
| Frontend | localhost:8080 |
| API Gateway | localhost:8100 |
| Auth | Puerto interno 8001 |
| Inventory | Puerto interno 9001 |
| Orders | Puerto interno 9002 |
| Clients | Puerto interno 9003 |
| Payments | Puerto interno 9004 |
| gRPC Inventory | Puerto interno 50051 |
| PostgreSQL | Puerto interno 5432 |
| Vault | Puerto 8200 |
| Escritorio | 1366 x 768 |
| Móvil | 390 x 844 |

Los puertos corresponden a la línea base y podrán
cambiar mediante decisiones justificadas.

Las pruebas de acceso privado deberán realizarse
desde contextos de red autorizados y no exigir
la publicación innecesaria de puertos.

Registrar navegador, versión, dimensiones,
sistema operativo y tipo de dispositivo o emulación.

## 5. Datos ficticios de referencia

| ID | Dato previsto |
|---|---|
| DTP01 | Cliente activo A |
| DTP02 | Cliente activo B |
| DTP03 | Usuario administrador |
| DTP04 | Usuario inactivo |
| DTP05 | Producto disponible con stock físico 10 y precio 1000 |
| DTP06 | Producto sin stock |
| DTP07 | Producto con una unidad disponible |
| DTP08 | Producto deshabilitado |
| DTP09 | Pedido pendiente con reserva activa |
| DTP10 | Pedido confirmado con pago aprobado |
| DTP11 | Pedido con pago rechazado |
| DTP12 | Operación pendiente de reconciliación |

Los identificadores DTP son referencias lógicas.

Su correspondencia con los identificadores reales
de las bases de datos deberá documentarse durante
la preparación de los datos de prueba.

No se presupone que estos registros existan.

Los datos históricos no deberán eliminarse ni
sobrescribirse para preparar las pruebas.

## 6. Inventario de protocolos

| ID | Protocolo | Criterios |
|---|---|---|
| P01 | Catálogo y detalle | CA01, CA02, CA03, CA04, CA26 |
| P02 | Autenticación | CA05, CA06, CA07, CA08 |
| P03 | Creación de pedido | CA09, CA10, CA11, CA12 |
| P04 | Idempotencia y concurrencia de pedidos | CA13, CA14 |
| P05 | Compensación de pedidos | CA15, CA42 |
| P06 | Pago aprobado y consistencia | CA16, CA21 |
| P07 | Pago rechazado e inválido | CA17, CA18 |
| P08 | Idempotencia y recuperación de pagos | CA19, CA20, CA42 |
| P09 | Agregación GraphQL | CA22, CA24 |
| P10 | Autorización y límites GraphQL | CA23, CA25 |
| P11 | Registro y carrito | CA27, CA28 |
| P12 | Pedidos propios y cierre de sesión | CA29, CA30 |
| P13 | Autorización administrativa | CA31, CA34 |
| P14 | Autenticación y propiedad de recursos | CA32, CA33, CA35 |
| P15 | Secretos internos y Vault | CA36, CA37 |
| P16 | Aislamiento de red y TLS | CA38, CA39 |
| P17 | Persistencia, integridad y recuperación | CA40, CA41, CA43 |
| P18 | Interfaz responsiva y estados | CA44, CA45 |
| P19 | Equivalencia y rendimiento REST-gRPC | CA46, CA47 |
| P20 | Trazabilidad, reproducibilidad y entrega | CA48, CA49, CA50 |

## 7. P01 - Catálogo y detalle

Criterios: CA01, CA02, CA03, CA04, CA26.
Recorridos: F01, F05.

Precondiciones:

- Gateway e Inventory disponibles.
- Productos ficticios identificados.
- Datos iniciales registrados.

Procedimiento:

1. Abrir el catálogo desde el frontend.
2. Inspeccionar la solicitud al Gateway.
3. Comparar los productos con Inventory.
4. Abrir el detalle de un producto existente.
5. Consultar un identificador inexistente.
6. Ejecutar una consulta inválida.
7. Consultar una categoría o conjunto sin resultados.
8. Simular indisponibilidad controlada de Inventory.
9. Restablecer el servicio y repetir la consulta.

Resultados esperados:

- Productos y precios obtenidos del backend.
- Detalle correspondiente al identificador solicitado.
- Rechazo de consultas inválidas.
- Estado vacío cuando no existen resultados.
- Error comprensible ante indisponibilidad.
- Recuperación después del restablecimiento.

Verificación independiente:

- Consultar los registros de Inventory.
- Comparar identificadores, precios y disponibilidad.
- Confirmar ausencia de modificaciones provocadas
  por las operaciones de lectura.

Evidencias:

- Capturas de interfaz.
- Solicitudes y respuestas sanitizadas.
- Consultas independientes de Inventory.
- Registro de recuperación.

## 8. P02 - Autenticación

Criterios: CA05, CA06, CA07, CA08.
Recorrido: F02.

Precondiciones:

- Auth, Gateway y Vault disponibles.
- Usuarios DTP01 y DTP04 preparados.

Procedimiento:

1. Iniciar sesión con credenciales válidas.
2. Comprobar el acceso a una operación protegida.
3. Cerrar la sesión de prueba.
4. Intentar iniciar sesión con contraseña incorrecta.
5. Intentar iniciar sesión con un usuario inactivo.
6. Utilizar una sesión expirada obtenida mediante
   un procedimiento controlado de prueba.
7. Intentar acceder a un recurso protegido.

Resultados esperados:

- Sesión válida únicamente para el usuario autorizado.
- Identidad y rol correctos.
- Rechazo de credenciales incorrectas.
- Rechazo de usuarios inactivos.
- Rechazo de sesiones expiradas.
- Interfaz solicita nueva autenticación.

Verificación independiente:

- Consultar identidad, rol y estado del usuario.
- Verificar almacenamiento protegido de contraseñas.
- Confirmar ausencia de acceso indebido.

No registrar contraseñas, hashes completos ni tokens.

## 9. P03 - Creación de pedido

Criterios: CA09, CA10, CA11, CA12.
Recorrido: F03.

Precondiciones:

- Cliente DTP01 autenticado.
- Producto DTP05 con diez unidades disponibles.
- Precio unitario de referencia: 1000.
- Estado inicial de pedidos y reservas registrado.

Procedimiento:

1. Agregar dos unidades al carrito.
2. Confirmar el pedido desde el frontend.
3. Inspeccionar la solicitud al Gateway.
4. Verificar las comunicaciones con Clients e Inventory.
5. Consultar el pedido y sus detalles.
6. Intentar comprar más unidades que las disponibles.
7. Intentar enviar cantidades cero y negativas.
8. Probar el límite máximo definido por el contrato.
9. Manipular el precio enviado por el cliente.

Resultados esperados:

- Pedido válido con total 2000.
- Stock físico 10, reservado 2 y disponible 8.
- Identidad del cliente obtenida de una fuente autorizada.
- Rechazo de cantidades inválidas o stock insuficiente.
- Precio determinado por el backend.
- Ningún efecto comercial indebido.

Verificación independiente:

- Consultar Orders, detalles e Inventory.
- Comparar cantidades, precios y subtotales.
- Confirmar las reservas asociadas al pedido.
- Comprobar que los rechazos no generan efectos
  comerciales persistentes no autorizados.

## 10. P04 - Idempotencia y concurrencia de pedidos

Criterios: CA13, CA14.
Recorrido: F03.

Precondiciones:

- Cliente autorizado.
- Producto DTP07 con una unidad disponible.
- Claves de idempotencia controladas.

Procedimiento:

1. Crear un pedido válido.
2. Repetir la solicitud con la misma clave y contenido.
3. Repetir la clave con contenido diferente.
4. Preparar un escenario independiente con una unidad.
5. Ejecutar dos solicitudes concurrentes que intenten
   reservar esa misma unidad.

Resultados esperados:

- Una sola operación comercial por clave válida.
- Rechazo del uso incompatible de una clave.
- Como máximo una reserva exitosa de la última unidad.
- Stock disponible nunca negativo.
- Ausencia de pedidos o reservas duplicados.

Verificación independiente:

- Consultar pedidos, claves y reservas.
- Comparar los registros antes y después.
- Registrar el resultado de ambas solicitudes concurrentes.

## 11. P05 - Compensación de pedidos

Criterios: CA15, CA42.
Recorrido: F03.

Precondiciones:

- Datos ficticios y respaldo disponible.
- Mecanismo de fallo controlado identificado.
- Estado inicial de reservas registrado.

Procedimiento:

1. Iniciar una operación de creación de pedido.
2. Provocar un fallo controlado después de una reserva
   y antes de completar la operación comercial.
3. Registrar la respuesta y el estado intermedio.
4. Restablecer la dependencia afectada.
5. Ejecutar el procedimiento de recuperación.
6. Verificar el resultado final.

Resultados esperados:

- No comunicar un éxito inexistente.
- Compensación efectiva o estado recuperable.
- Ausencia de reservas abandonadas sin seguimiento.
- Recuperación sin duplicar efectos.

Verificación independiente:

- Consultar pedidos, reservas y estado de recuperación.
- Comparar el resultado con las condiciones iniciales.

Si no es posible inducir el fallo en el punto requerido,
el escenario deberá registrarse como bloqueado.

Detener un servicio antes de iniciar la operación no
demuestra compensación posterior a una reserva.

## 12. P06 - Pago aprobado y consistencia

Criterios: CA16, CA21.
Recorrido: F04.

Precondiciones:

- Cliente autenticado.
- Pedido DTP09 con dos unidades reservadas.
- Total autorizado de referencia: 2000.
- Stock físico 10, reservado 2 y disponible 8.

Procedimiento:

1. Abrir el proceso de pago desde el frontend.
2. Seleccionar un método permitido.
3. Ejecutar un pago simulado aprobado.
4. Consultar el resultado desde la interfaz.
5. Consultar Payments, Orders e Inventory.

Resultados esperados:

- Un único pago aprobado por 2000.
- Pedido confirmado conforme a la política comercial.
- Stock físico 8, reservado 0 y disponible 8.
- Identificador de transacción asociado.
- Resultado visible y coherente entre servicios.

Verificación independiente:

- Consultar el pago y su pedido asociado.
- Confirmar el monto, método y estados.
- Comprobar consumo único de las reservas.

No utilizar medios de pago reales.

## 13. P07 - Pago rechazado e inválido

Criterios: CA17, CA18.
Recorrido: F04.

Precondiciones:

- Pedido pendiente con reserva activa.
- Estado inicial registrado.

Procedimiento:

1. Intentar pagar con un monto incorrecto.
2. Intentar utilizar un método incompatible.
3. Verificar que los intentos inválidos no aprueban el pago.
4. Ejecutar un rechazo definitivo simulado.
5. Consultar los estados finales.

Resultados esperados:

- Rechazo de montos o métodos incompatibles.
- Pedido no confirmado.
- Interfaz informa el rechazo.
- Liberación de reservas según la política comercial.
- Stock físico 10, reservado 0 y disponible 10
  en el escenario de referencia.

Verificación independiente:

- Consultar pagos, pedidos y reservas.
- Confirmar que no existe consumo indebido de stock.

## 14. P08 - Idempotencia y recuperación de pagos

Criterios: CA19, CA20, CA42.
Recorrido: F04.

Precondiciones:

- Pedido autorizado y pendiente.
- Clave de idempotencia identificada.
- Mecanismo de fallo controlado disponible.

Procedimiento:

1. Ejecutar un pago simulado.
2. Repetir la solicitud con la misma clave.
3. Verificar que no existen efectos adicionales.
4. Preparar un escenario independiente.
5. Provocar un fallo de comunicación durante el pago.
6. Registrar si el resultado es definitivo o incierto.
7. Restablecer la dependencia.
8. Reconciliar la operación y repetir la consulta.

Resultados esperados:

- Ausencia de pagos y consumos duplicados.
- Distinción entre rechazo y resultado incierto.
- No liberar ni consumir reservas indebidamente.
- Recuperación coherente con el resultado persistido.

Verificación independiente:

- Consultar pagos, pedidos, reservas y claves.
- Confirmar que el resultado final es consistente.

Si el punto de fallo no puede controlarse,
registrar la limitación sin declarar éxito.

## 15. P09 - Agregación GraphQL

Criterios: CA22, CA24.
Recorrido: F09.

Precondiciones:

- Cliente autenticado.
- Pedido propio con detalles y datos relacionados.
- Gateway y subsistemas disponibles.

Procedimiento:

1. Abrir el resumen de pedido desde el frontend.
2. Inspeccionar la consulta GraphQL.
3. Identificar los subsistemas consultados.
4. Comparar los campos con sus fuentes de datos.
5. Simular la indisponibilidad de un subsistema.
6. Observar la respuesta y la interfaz.
7. Restablecer el servicio y repetir la consulta.

Resultados esperados:

- Agregación real de al menos dos subsistemas.
- Datos autorizados y coherentes.
- Conservación de precios históricos.
- Tratamiento explícito del fallo parcial o total.
- Recuperación de la consulta.

Verificación independiente:

- Consultar Orders y los subsistemas participantes.
- Comparar los campos agregados.
- Revisar data y errors de la respuesta GraphQL.

HTTP 200 no acredita por sí solo una consulta exitosa.

## 16. P10 - Autorización y límites GraphQL

Criterios: CA23, CA25.
Recorrido: F09.

Precondiciones:

- Dos clientes diferentes.
- Pedido perteneciente al cliente B.
- Límites GraphQL definitivos documentados.

Procedimiento:

1. Autenticar al cliente A.
2. Consultar un pedido propio.
3. Intentar consultar el pedido del cliente B.
4. Ejecutar consultas dentro del límite permitido.
5. Superar el límite de profundidad.
6. Superar el límite de campos.
7. Examinar consultas con alias y fragmentos.

Resultados esperados:

- Acceso autorizado al pedido propio.
- Rechazo del acceso al pedido ajeno.
- Consultas válidas dentro de los límites.
- Rechazo de consultas excesivas.
- Ausencia de datos privados en errores.

Verificación independiente:

- Comprobar la propiedad de los pedidos.
- Examinar las respuestas GraphQL.
- Confirmar que las lecturas no modifican datos.

Los límites iniciales de referencia son profundidad 5
y cantidad de campos 50.

Su semántica exacta deberá confirmarse antes de ejecutar.

## 17. P11 - Registro y carrito

Criterios: CA27, CA28.
Recorridos: F06, F07.

Procedimiento:

1. Registrar un usuario ficticio nuevo.
2. Comprobar su rol cliente.
3. Verificar su correspondencia con Clients.
4. Repetir el registro con el mismo correo.
5. Intentar solicitar un rol administrativo.
6. Agregar productos al carrito.
7. Modificar y eliminar cantidades.
8. Recargar la interfaz.
9. Examinar cantidades inválidas y datos manipulados.

Resultados esperados:

- Identidad vinculada sin duplicados.
- Rol cliente asignado por el backend.
- Contraseña almacenada de forma protegida.
- Carrito coherente con las reglas definidas.
- Ninguna reserva efectiva por agregar al carrito.

Verificación independiente:

- Consultar Auth y Clients.
- Confirmar ausencia de duplicados.
- Comparar Inventory antes y después del carrito.

## 18. P12 - Pedidos propios y cierre de sesión

Criterios: CA29, CA30.
Recorridos: F08, F10.

Procedimiento:

1. Autenticar al cliente A.
2. Consultar sus pedidos.
3. Comparar los resultados con Orders.
4. Cerrar sesión desde la interfaz.
5. Intentar reutilizar el token revocado.
6. Iniciar una sesión nueva.
7. Verificar nuevamente los pedidos autorizados.

Resultados esperados:

- Solo pedidos correspondientes al cliente.
- Eliminación de la sesión local.
- Rechazo del token revocado.
- Nueva sesión válida e independiente.

Verificación independiente:

- Consultar propiedad de pedidos.
- Comprobar la revocación mediante una operación
  protegida posterior al cierre de sesión.

## 19. P13 - Autorización administrativa

Criterios: CA31, CA34.
Recorrido: F12.

Precondiciones:

- Usuario administrador ficticio.
- Usuario cliente ficticio.
- Producto de prueba identificado.

Procedimiento:

1. Ejecutar una operación administrativa autorizada.
2. Verificar el cambio persistente.
3. Repetir la operación con un usuario cliente.
4. Intentar modificar el rol desde el frontend.
5. Consultar el estado final del producto.

Resultados esperados:

- Operaciones permitidas al administrador.
- Rechazo de operaciones administrativas del cliente.
- Permisos verificados por el backend.
- Ausencia de cambios no autorizados.

Verificación independiente:

- Consultar roles y estado del producto.
- Comparar los datos antes y después.

Si no existe interfaz administrativa dentro del alcance,
utilizar el contrato autorizado del Gateway y justificarlo.

## 20. P14 - Autenticación y propiedad de recursos

Criterios: CA32, CA33, CA35.
Alcance: operaciones protegidas.

Procedimiento:

1. Ejecutar una operación sin token.
2. Ejecutar con un token alterado.
3. Ejecutar con firma inválida.
4. Ejecutar con token expirado.
5. Ejecutar con token revocado.
6. Consultar recursos de otro cliente.
7. Intentar modificar recursos de otro cliente.
8. Repetir con una identidad autorizada.

Resultados esperados:

- Rechazo de todas las solicitudes no autorizadas.
- Ausencia de filtración de información privada.
- Ausencia de modificaciones indebidas.
- Operaciones legítimas disponibles.

Verificación independiente:

- Comparar registros antes y después.
- Confirmar propiedad de los recursos.
- Examinar respuestas sin exponer credenciales.

## 21. P15 - Secretos internos y Vault

Criterios: CA36, CA37.
Alcance: comunicaciones privadas.

Procedimiento:

1. Identificar las operaciones internas protegidas.
2. Ejecutar solicitudes sin secreto interno.
3. Ejecutar solicitudes con secreto incorrecto.
4. Ejecutar desde un contexto autorizado.
5. Verificar permisos efectivos de Vault.
6. Intentar acceder a una ruta no autorizada.
7. Revisar archivos versionados y evidencias.
8. Verificar el comportamiento ante indisponibilidad
   controlada de Vault cuando corresponda.

Resultados esperados:

- Rechazo de credenciales internas inválidas.
- Acceso autorizado a secretos necesarios.
- Rechazo de accesos fuera de los permisos.
- Ausencia de secretos expuestos.
- Fallos controlados sin omitir autenticación.

Verificación independiente:

- Examinar políticas y permisos efectivos.
- Registrar únicamente estados y resultados booleanos.
- Confirmar que los rechazos no modifican datos.

No utilizar tokens administrativos para demostrar
el funcionamiento de permisos mínimos.

## 22. P16 - Aislamiento de red y TLS

Criterios: CA38, CA39.
Alcance: infraestructura y comunicaciones.

Procedimiento:

1. Inventariar redes y puertos publicados.
2. Comparar las conexiones con la arquitectura objetivo.
3. Verificar conexiones internas autorizadas.
4. Intentar accesos desde contextos no autorizados.
5. Examinar las conexiones incluidas en el alcance TLS.
6. Verificar certificados y negociación efectiva.
7. Comprobar el rechazo de conexiones incompatibles.
8. Registrar excepciones y limitaciones.

Resultados esperados:

- Exposición limitada a los componentes justificados.
- Comunicaciones internas necesarias disponibles.
- Accesos no autorizados rechazados.
- TLS verificable en el alcance definido.

Verificación independiente:

- Inspeccionar redes, puertos y configuraciones.
- Examinar resultados de conexiones reales.
- Registrar la matriz de comunicaciones.

No considerar una conexión TCP como evidencia de TLS.

No declarar aislamiento completo únicamente porque
un puerto no se encuentra publicado.

## 23. P17 - Persistencia, integridad y recuperación

Criterios: CA40, CA41, CA43.

Procedimiento:

1. Registrar los datos iniciales.
2. Ejecutar operaciones comerciales válidas.
3. Recargar el frontend.
4. Iniciar una nueva sesión autorizada.
5. Consultar los datos persistidos.
6. Verificar relaciones y totales comerciales.
7. Generar respaldos controlados.
8. Restaurar en un entorno aislado.
9. Comparar integridad y registros de referencia.

Resultados esperados:

- Datos disponibles después de recargar y autenticar.
- Relaciones comerciales coherentes.
- Totales correctos y ausencia de stock negativo.
- Respaldos utilizables.
- Restauración sin sobrescribir bases activas.

Verificación independiente:

- Consultas directas de lectura sobre las bases.
- Comparación de registros seleccionados.
- Comprobaciones de integridad.
- Registro de hashes de los respaldos.

Los respaldos deberán permanecer fuera del repositorio
si contienen datos o información sensible.

## 24. P18 - Interfaz responsiva y estados

Criterios: CA44, CA45.
Recorridos: F01, F02, F03, F04, F09.

Procedimiento:

1. Ejecutar los recorridos críticos en escritorio.
2. Repetirlos en dimensiones móviles.
3. Examinar navegación y controles esenciales.
4. Verificar formularios y ventanas modales.
5. Comprobar estados de carga.
6. Comprobar estados de éxito y vacío.
7. Comprobar rechazos y errores de comunicación.
8. Verificar recuperación después de un fallo.

Resultados esperados:

- Controles esenciales visibles y utilizables.
- Ausencia de desbordamientos que impidan operar.
- Estados de interfaz comprensibles.
- Recuperación sin duplicar operaciones.

Verificación independiente:

- Relacionar las acciones visuales con las solicitudes.
- Comprobar los efectos comerciales correspondientes.

Registrar las dimensiones efectivamente utilizadas.

La emulación deberá identificarse como tal.

## 25. P19 - Equivalencia y rendimiento REST-gRPC

Criterios: CA46, CA47.
Recorrido relacionado: F03.

Objetivo:

Comparar directamente una operación equivalente
de consulta de disponibilidad mediante REST y gRPC.

La operación será de lectura y no modificará stock.

Condiciones de equivalencia:

- Mismo producto y cantidad solicitada.
- Mismos datos de Inventory.
- Misma lógica de disponibilidad.
- Mismo entorno y recursos asignados.
- Mismo cliente generador de carga.
- Política comparable de reutilización de conexiones.
- Mismos límites de tiempo.
- Condiciones de seguridad equivalentes o diferencias
  expresamente documentadas.

La existencia de una operación REST equivalente deberá
confirmarse durante la implementación.

No comparar una consulta GraphQL de catálogo con
CheckStock como si fueran operaciones equivalentes.

### Diseño experimental

| Escenario | Solicitudes | Concurrencia | Repeticiones |
|---|---:|---:|---:|
| Baja | 50 | 5 | 3 |
| Media | 100 | 10 | 3 |
| Alta | 200 | 20 | 3 |

Cada escenario se ejecutará mediante REST y gRPC.

Total:

- 9 ejecuciones REST.
- 9 ejecuciones gRPC.
- 18 ejecuciones medidas.
- 2100 solicitudes medidas.

### Objetivos cuantitativos iniciales

| Indicador | Objetivo propuesto |
|---|---|
| Equivalencia funcional | 100 por ciento de casos comparables |
| Errores inesperados | 0 por ciento en cada ejecución |
| Timeout por solicitud | 5 segundos |
| Latencia p95 carga baja | Hasta 250 ms |
| Latencia p95 carga media | Hasta 500 ms |
| Latencia p95 carga alta | Hasta 1000 ms |
| Rendimiento | Medir solicitudes exitosas por segundo |
| Repeticiones | 3 por escenario y protocolo |

Los objetivos de latencia son metas académicas
provisionales para una operación interna de lectura.

No constituyen resultados medidos ni garantías
de rendimiento del sistema.

Deberán revisarse y aprobarse antes de las mediciones.

### Procedimiento

1. Confirmar equivalencia funcional.
2. Registrar versión y configuración.
3. Ejecutar 20 solicitudes de calentamiento por protocolo
   antes de cada ejecución medida.
4. Excluir el calentamiento de los resultados.
5. Ejecutar la carga definida.
6. Registrar latencias individuales y errores.
7. Alternar el orden de REST y gRPC.
8. Evitar cargas externas durante las mediciones.
9. Repetir cada escenario tres veces.
10. Comparar resultados y documentar el ADR.

El calentamiento se contabilizará por separado.

### Métricas

- Solicitudes planificadas y completadas.
- Solicitudes exitosas.
- Errores y timeouts.
- Latencia mínima, media y máxima.
- Percentiles p50 y p95.
- Rendimiento en solicitudes exitosas por segundo.
- Duración de la ejecución.
- Recursos del generador y del servicio, cuando
  puedan medirse de forma diferenciada.

El p95 se calculará mediante rango más próximo:

    Posición = techo(0.95 * N)

Las latencias deberán ordenarse de menor a mayor.

Se calculará sobre solicitudes exitosas y se informará
por separado el número de errores y timeouts.

Si no existen solicitudes exitosas, el p95 será
no calculable.

El rendimiento se calculará como:

    Solicitudes exitosas / duración medida en segundos

La tasa de errores se calculará como:

    Solicitudes fallidas / solicitudes ejecutadas * 100

### Criterio de decisión

No se exige que gRPC sea necesariamente superior.

La decisión deberá considerar:

- Latencia.
- Rendimiento.
- Errores.
- Variabilidad entre repeticiones.
- Complejidad de implementación.
- Contratos y mantenimiento.
- Seguridad.
- Necesidades del escenario comercial.

Conservar todas las ejecuciones, incluyendo fallos.

No cambiar los objetivos después de medir únicamente
para obtener resultados favorables.

## 26. P20 - Trazabilidad, reproducibilidad y entrega

Criterios: CA48, CA49, CA50.

Procedimiento:

1. Seleccionar una versión identificada del proyecto.
2. Preparar el entorno siguiendo LB03 actualizado.
3. Configurar secretos y datos ficticios.
4. Construir e iniciar los componentes.
5. Ejecutar un recorrido crítico.
6. Relacionar interfaz, solicitud y servicios.
7. Verificar el efecto sobre los datos.
8. Examinar la matriz de trazabilidad.
9. Revisar incidencias, correcciones y regresiones.
10. Revisar los entregables y preparar la defensa.

Resultados esperados:

- Entorno reproducible desde instrucciones documentadas.
- Operaciones relacionadas con identificadores verificables.
- Evidencias localizables.
- Resultados coherentes con las conclusiones.
- Limitaciones y contribuciones identificadas.

La reproducción deberá distinguir entre:

- Reinicio de contenedores existentes.
- Reconstrucción de imágenes.
- Preparación de un entorno limpio.
- Restauración de datos.

No se considerarán equivalentes.

## 27. Plan de ejecuciones independientes

Cada recorrido crítico deberá ejecutarse al menos
dos veces bajo condiciones iniciales controladas.

| Recorrido | Ejecución inicial | Repetición independiente |
|---|---|---|
| F01 | Escritorio | Móvil |
| F02 | Escritorio | Móvil |
| F03 | Escritorio | Móvil |
| F04 | Escritorio | Móvil |
| F09 | Escritorio | Móvil |

La tabla representa un mínimo de diez ejecuciones
de recorridos críticos, no el total de pruebas.

Los escenarios negativos, de seguridad, concurrencia,
recuperación y rendimiento tendrán registros propios.

Para considerar una repetición independiente:

- Preparar nuevamente las condiciones iniciales.
- Utilizar datos o estados controlados.
- Registrar un identificador RUN diferente.
- No reutilizar evidencias como si fueran nuevas.
- Verificar nuevamente los resultados persistentes.

Las pruebas podrán compartir preparación y contexto,
pero cada escenario deberá conservar su resultado.

## 28. Registro de ejecuciones

Cada ejecución deberá incluir:

| Campo | Descripción |
|---|---|
| RUN | Identificador único |
| P | Protocolo asociado |
| CA | Criterios evaluados |
| F | Recorrido asociado |
| Fecha | Fecha, hora y zona horaria |
| Responsable | Integrante que ejecuta |
| Versión | Rama y commit |
| Entorno | Configuración utilizada |
| Navegador | Nombre y versión |
| Dimensiones | Resolución o viewport |
| Datos | Identificadores ficticios utilizados |
| Condición inicial | Estado previo |
| Acción | Operación ejecutada |
| Contrato | Método, ruta o consulta |
| Correlación | Identificador de operación o solicitud |
| Esperado | Resultado definido previamente |
| Observado | Resultado realmente obtenido |
| Persistencia | Verificación independiente |
| Evidencias | Identificadores E asociados |
| Estado | Aprobado, fallido, bloqueado o no ejecutado |
| Incidencia | Identificador INC cuando corresponda |
| Limitaciones | Restricciones de la ejecución |

Ejemplo de nomenclatura:

    RUN01
    E01
    INC01

Los identificadores se asignarán de manera consecutiva
durante la ejecución real.

## 29. Gestión de evidencias

Las evidencias deberán conservarse en el directorio:

    04_Evidencias

Cada evidencia deberá identificar:

- Ejecución asociada.
- Protocolo y criterio.
- Fecha y versión.
- Resultado esperado y observado.
- Fuente de información.
- Identificador de correlación, cuando corresponda.

Tipos de evidencia:

- Captura de interfaz.
- Solicitud y respuesta sanitizadas.
- Registro de servicio.
- Consulta independiente de datos.
- Resultado de prueba automatizada.
- Resultado de carga.
- Verificación de configuración.

No registrar secretos, contraseñas, tokens completos,
datos financieros reales ni información personal.

Una captura aislada sin contexto no será suficiente
para demostrar una operación persistente.

## 30. Gestión de incidencias y regresión

Cuando una prueba falle:

1. Registrar el resultado original.
2. Crear un identificador INC.
3. Describir el síntoma y su impacto.
4. Documentar las condiciones de reproducción.
5. Diferenciar causa comprobada de hipótesis.
6. Identificar la corrección realizada.
7. Registrar la versión corregida.
8. Repetir el protocolo afectado.
9. Ejecutar pruebas de regresión relacionadas.
10. Conservar las evidencias originales y posteriores.

No eliminar ejecuciones fallidas.

No modificar los criterios de aceptación para
ocultar defectos.

## 31. Condiciones de seguridad de las pruebas

Las pruebas de indisponibilidad, concurrencia,
restauración y fallos parciales se realizarán
exclusivamente sobre el entorno controlado del proyecto.

Antes de provocar fallos:

- Identificar el componente afectado.
- Confirmar que no existen operaciones ajenas activas.
- Registrar las condiciones iniciales.
- Preparar el procedimiento de recuperación.
- Conservar respaldos cuando corresponda.

No eliminar volúmenes ni bases activas.

No ejecutar pruebas destructivas sin autorización.

No incorporar servicios o archivos de código nuevos
sin aprobación expresa.

Se utilizarán los archivos de pruebas y rendimiento
existentes cuando resulte técnicamente viable.

## 32. Criterios de consolidación

Cada escenario tendrá un resultado independiente.

Un protocolo se considerará completamente aprobado
solo cuando todos sus escenarios aplicables
cumplan los resultados esperados.

Las ejecuciones bloqueadas, fallidas o no realizadas
deberán mantenerse visibles.

Los criterios asociados a varios protocolos requerirán
la evidencia conjunta que corresponda.

No se contabilizarán repeticiones como criterios nuevos.

Estado inicial:

- Protocolos definidos: 20.
- Criterios cubiertos por diseño: 50.
- Protocolos ejecutados: 0.
- Protocolos aprobados: 0.
- Criterios aprobados: 0.

La cobertura por diseño no equivale a cobertura
demostrada mediante pruebas.

## 33. Documentos relacionados

- [Requisitos y criterios](01_Requisitos_y_Criterios_de_Aceptacion.md)
- [Acta de cierre de etapa 1](../01_Linea_Base/04_Acta_Cierre_Etapa_1.md)
- [Datos y persistencia](../01_Linea_Base/02_Datos_y_Persistencia.md)
- [Procedimiento reproducible](../01_Linea_Base/03_Procedimiento_Reproducible.md)
- [Arquitectura objetivo](../02_Arquitectura/02_Arquitectura_Objetivo.md)
- [Dependencias y contratos](../02_Arquitectura/03_Dependencias_y_Contratos.md)

## 34. Conclusión

Se establecen veinte protocolos para evaluar
los cincuenta criterios de aceptación de Dulce Hogar.

Los procedimientos cubren funcionalidad, integración,
seguridad, persistencia, recuperación, rendimiento,
trazabilidad y reproducibilidad.

La revisión de los protocolos, sus objetivos
cuantitativos y la matriz de trazabilidad deberá
completarse antes de las pruebas de aceptación.

Los resultados permanecen pendientes de ejecución.
