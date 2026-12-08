# Dulce Hogar - Requisitos y criterios de aceptación

## 1. Identificación del documento

| Campo | Valor |
|---|---|
| Identificador | REQ01 |
| Proyecto | Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Código | DWM-8480 |
| Evaluación | Evaluación 3 |
| Versión | 1.0 |
| Fecha | 02-12-2026 |
| Rama | Cristobal |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Etapa | 2 - Criterios y protocolos de prueba |
| Estado | Propuesta previa a la implementación |

## 2. Objetivo

Establecer criterios de aceptación observables,
medibles y verificables para las funcionalidades,
la seguridad, la persistencia y la integración
del sistema Dulce Hogar.

Los criterios se establecen antes de ejecutar las
pruebas de aceptación.

Su definición no implica que las funcionalidades
se encuentren implementadas o aprobadas.

## 3. Requisitos y trazabilidad inicial

| ID | Requisito | Recorridos asociados |
|---|---|---|
| R01 | Frontend integrado | F01-F10 |
| R02 | API Gateway | F01-F06, F08-F10, F12 |
| R03 | Autenticación | F02, F06 |
| R04 | Gestión autorizada de secretos | Transversal |
| R05 | Inventory Service | F01, F03, F05, F12 |
| R06 | Orders Service | F03, F04, F08, F09 |
| R07 | Clients Service | F02, F03, F06, F08, F09 |
| R08 | Payments Service | F04, F09 |
| R09 | Agregación GraphQL | F09 |
| R10 | Persistencia verificable | F03, F04, F06, F12 |
| R11 | Identidad, sesiones y permisos | F02-F04, F06, F08-F10, F12 |
| R12 | Prevención de duplicados | F03, F04, F06 |
| R13 | Errores y recuperación | Transversal |
| R14 | Escritorio y móvil | Transversal |
| R15 | Aplicación y justificación de gRPC | F03 |
| R16 | Trazabilidad | Transversal |
| R17 | Reproducibilidad y restauración | Transversal |
| R18 | Protocolos y ejecuciones independientes | Transversal |
| R19 | Correcciones y regresión | Transversal |
| R20 | Informe, evidencias y defensa | Transversal |

## 4. Convenciones de aceptación

Cada criterio deberá relacionarse con:

- Requisito.
- Recorrido funcional.
- Condición inicial.
- Acción ejecutada.
- Resultado esperado en la interfaz.
- Resultado esperado del contrato.
- Efecto esperado sobre los datos.
- Protocolo de prueba.
- Evidencia verificable.

Cuando una dimensión no corresponda al criterio,
deberá indicarse como no aplicable y justificarse.

Los códigos HTTP específicos deberán confirmarse
en los contratos definitivos antes de las pruebas.

Una respuesta HTTP 200 no será suficiente para
aprobar una operación GraphQL que contenga errores.

Los criterios se evaluarán mediante resultados
observables y no mediante la sola existencia
de código fuente.

## 5. F01 - Consulta del catálogo

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA01 | Consulta exitosa | La interfaz presenta productos obtenidos mediante Gateway e Inventory, con identificadores, nombres, precios y disponibilidad coherentes con los datos almacenados. |
| CA02 | Consulta inválida | El contrato rechaza argumentos o consultas inválidas; la interfaz no presenta información falsa ni errores técnicos sensibles. |
| CA03 | Catálogo vacío | La interfaz muestra un estado vacío comprensible cuando no existen productos para la consulta. |
| CA04 | Inventory no disponible | La interfaz informa el fallo, finaliza el estado de carga y permite recuperar la consulta cuando se restablece el servicio. |

Verificación independiente:

- Comparar los productos presentados con Inventory.
- Comprobar los precios y disponibilidad.
- Verificar que las consultas no modifican los datos.
- Confirmar que el catálogo no depende exclusivamente
  de arreglos estáticos del frontend.

## 6. F02 - Inicio de sesión

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA05 | Credenciales válidas | Auth autentica al usuario activo mediante Gateway y entrega una sesión válida con identidad y rol autorizados. |
| CA06 | Credenciales incorrectas | La autenticación se rechaza sin emitir una sesión válida ni revelar información sensible. |
| CA07 | Usuario inactivo | El acceso se rechaza incluso cuando las credenciales son correctas. |
| CA08 | Sesión expirada | Una operación protegida se rechaza y la interfaz solicita una nueva autenticación sin conservar acceso indebido. |

Verificación independiente:

- Confirmar la identidad y el rol del usuario.
- Verificar la validez de la sesión.
- Comprobar el rechazo de credenciales incorrectas.
- Confirmar que no se almacenan contraseñas en texto plano.
- Evitar registrar tokens completos en las evidencias.

## 7. F03 - Creación de pedido

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA09 | Pedido válido | El cliente autenticado genera un pedido persistente con sus detalles, identidad, cantidades y total calculado por el backend. |
| CA10 | Stock insuficiente | El pedido se rechaza sin generar reservas inválidas, cantidades negativas ni pedidos comerciales inconsistentes. |
| CA11 | Cantidades inválidas | Se rechazan cantidades nulas, negativas o superiores a los límites establecidos por el contrato. |
| CA12 | Precio manipulado | El backend utiliza el precio autorizado de Inventory e impide que el cliente altere el total comercial. |
| CA13 | Solicitud duplicada | La repetición de una operación con la misma clave de idempotencia no genera pedidos ni reservas adicionales. |
| CA14 | Solicitudes concurrentes | Las operaciones concurrentes no reservan más unidades que las disponibles. |
| CA15 | Fallo parcial | Una operación incompleta se compensa o queda registrada para recuperación, sin comunicar un éxito inexistente. |

Verificación independiente:

- Consultar los pedidos y detalles persistidos.
- Comprobar la identidad del cliente.
- Verificar cantidades y precios unitarios.
- Comparar el total con la suma de subtotales.
- Examinar las reservas antes y después.
- Confirmar la ausencia de duplicados.
- Verificar la recuperación ante fallos.

## 8. F04 - Procesamiento de pago simulado

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA16 | Pago aprobado | El pago se registra una sola vez, el pedido alcanza el estado comercial correspondiente y las unidades reservadas se consumen correctamente. |
| CA17 | Pago rechazado | La interfaz informa el rechazo; el pedido no se confirma y las reservas se liberan según la política comercial definida. |
| CA18 | Monto o método inválido | El backend rechaza pagos incompatibles con las condiciones autorizadas del pedido. |
| CA19 | Pago duplicado | La repetición de una operación idempotente no genera cobros simulados, consumos de stock ni confirmaciones adicionales. |
| CA20 | Fallo de comunicación | El sistema distingue un rechazo definitivo de un resultado incierto y evita repetir efectos comerciales sin reconciliación. |
| CA21 | Consistencia final | Los estados de Payments, Orders e Inventory son compatibles con el resultado comercial y pueden verificarse independientemente. |

Verificación independiente:

- Consultar el registro del pago.
- Comparar el monto con el total del pedido.
- Verificar el método de pago.
- Comprobar el estado comercial del pedido.
- Verificar el consumo o liberación de reservas.
- Confirmar que no existen efectos duplicados.

No se realizarán transacciones financieras reales.

## 9. F09 - Resumen de pedido mediante GraphQL

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA22 | Agregación exitosa | Una pantalla real presenta información obtenida mediante GraphQL desde al menos dos subsistemas, con datos coherentes y autorizados. |
| CA23 | Pedido de otro cliente | La consulta se rechaza sin revelar datos privados ni información comercial de otro usuario. |
| CA24 | Fallo de un subsistema | La respuesta y la interfaz identifican los datos no disponibles conforme a la política de errores parciales o rechazo definida. |
| CA25 | Consulta excesiva | El Gateway rechaza consultas que superen los límites de profundidad o cantidad de campos establecidos. |

Verificación independiente:

- Inspeccionar la solicitud GraphQL.
- Identificar los subsistemas consultados.
- Comparar los datos agregados con su origen.
- Verificar la autorización sobre el pedido.
- Confirmar que los precios históricos no se sustituyen
  por los precios actuales del catálogo.

## 10. Recorridos complementarios

| ID | Recorrido | Resultado esperado |
|---|---|---|
| CA26 | F05 - Detalle de producto | El producto solicitado se obtiene del backend mediante su identificador y se gestionan los productos inexistentes. |
| CA27 | F06 - Registro | El usuario se registra con rol cliente, contraseña protegida e identidad vinculada con Clients, sin registros duplicados. |
| CA28 | F07 - Carrito | La interfaz conserva cantidades válidas, permite modificar productos y no considera el carrito como una reserva efectiva de stock. |
| CA29 | F08 - Pedidos propios | El cliente consulta exclusivamente sus pedidos autorizados y obtiene estados coherentes con la persistencia. |
| CA30 | F10 - Cierre de sesión | La interfaz elimina la sesión local y el backend impide reutilizar el token revocado. |
| CA31 | F12 - Administración | Las operaciones administrativas autorizadas permiten gestionar productos y cantidades; los clientes no pueden ejecutarlas. |

La interfaz administrativa permanece condicionada
al alcance definitivo.

El control de autorización administrativa no es opcional.

F11, formulario de contacto, no constituye un recorrido
crítico. Su implementación queda condicionada al alcance
y no deberá simular un envío exitoso inexistente.

## 11. Seguridad y autorización

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA32 | Ausencia de autenticación | Las operaciones protegidas rechazan solicitudes sin credenciales válidas. |
| CA33 | Token inválido | Se rechazan tokens alterados, mal firmados, expirados o revocados. |
| CA34 | Autorización por rol | Los permisos se comprueban en el backend y no dependen de ocultar elementos visuales. |
| CA35 | Propiedad de recursos | Un cliente no puede consultar ni modificar recursos pertenecientes a otro cliente. |
| CA36 | Secretos internos | Las operaciones privadas rechazan credenciales internas ausentes o incorrectas. |
| CA37 | Vault | Los servicios utilizan credenciales autorizadas y permisos limitados a sus necesidades; los secretos no aparecen en el código ni en las evidencias. |
| CA38 | Aislamiento de red | Los servicios privados no se exponen innecesariamente y las comunicaciones permitidas corresponden a las dependencias justificadas. |
| CA39 | TLS | Las comunicaciones incluidas en el alcance de cifrado utilizan TLS verificable y rechazan conexiones incompatibles con la política establecida. |

Los criterios CA38 y CA39 deberán acompañarse
de una matriz de comunicaciones y una justificación
del alcance efectivo.

Una comunicación TCP exitosa no demuestra TLS.

La presencia de una variable de entorno no demuestra
que sus permisos sean adecuados.

Las limitaciones que permanezcan deberán declararse
como cumplimiento parcial o no demostrado.

## 12. Persistencia e integridad comercial

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA40 | Persistencia de operaciones | Los registros creados permanecen disponibles después de recargar la interfaz y comenzar una nueva sesión autorizada. |
| CA41 | Integridad de datos | Los pedidos, detalles, clientes, productos y pagos mantienen relaciones válidas y cantidades comercialmente coherentes. |
| CA42 | Idempotencia y compensación | Las operaciones repetidas o parcialmente fallidas conservan la integridad de los datos y no duplican efectos. |
| CA43 | Respaldo y recuperación | Los datos pueden respaldarse y restaurarse de forma controlada, comprobando integridad y resultados esperados. |

Las comprobaciones deberán realizarse mediante
consultas independientes sobre las fuentes de datos.

La igualdad de cantidades de registros no constituye,
por sí sola, igualdad completa de contenido.

## 13. Interfaz y experiencia de usuario

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA44 | Escritorio y móvil | Los recorridos críticos son utilizables en las dimensiones definidas para escritorio y móvil, sin impedir el acceso a sus controles esenciales. |
| CA45 | Estados de interfaz | Las operaciones presentan estados de carga, éxito, vacío, rechazo, error de comunicación y recuperación cuando correspondan. |

Dimensiones iniciales propuestas:

- Escritorio: 1366 x 768 píxeles.
- Móvil: 390 x 844 píxeles.

Las dimensiones efectivamente utilizadas deberán
registrarse en cada ejecución.

La emulación móvil no equivale a una prueba
en un dispositivo físico.

## 14. gRPC y rendimiento

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA46 | Equivalencia funcional | Las operaciones REST y gRPC seleccionadas para comparación utilizan datos, entradas y semántica equivalentes. |
| CA47 | Comparación experimental | Se registran latencia, p95, rendimiento y errores mediante ejecuciones repetidas y condiciones controladas; la decisión tecnológica se justifica mediante un ADR. |

La comparación deberá medir directamente la operación
seleccionada y no utilizar exclusivamente consultas
GraphQL de catálogo como sustituto de gRPC.

Escenarios iniciales propuestos:

| Escenario | Solicitudes | Concurrencia |
|---|---:|---:|
| Carga baja | 50 | 5 |
| Carga media | 100 | 10 |
| Carga alta | 200 | 20 |

Se proponen tres repeticiones por escenario
y por protocolo.

Total previsto:

- 18 ejecuciones experimentales.
- 2100 solicitudes medidas.
- Calentamiento separado de las mediciones.

Estos valores constituyen un diseño experimental
inicial, sujeto a revisión antes de las pruebas.

No se establece que gRPC deba ser necesariamente
más rápido que REST.

El resultado deberá fundamentarse en mediciones
comparables y limitaciones explícitas.

Los objetivos cuantitativos de rendimiento deberán
definirse en el protocolo antes de medir.

## 15. Trazabilidad y reproducibilidad

| ID | Escenario | Resultado esperado |
|---|---|---|
| CA48 | Trazabilidad | Una operación puede relacionarse con la acción de interfaz, solicitud, servicios participantes y efecto sobre los datos mediante identificadores verificables. |
| CA49 | Reproducibilidad | El entorno puede prepararse y ejecutarse desde una versión identificada, utilizando instrucciones, configuración y datos ficticios documentados. |
| CA50 | Validación y entrega | Los requisitos cuentan con protocolos, ejecuciones, evidencias, incidencias, regresiones y conclusiones coherentes con los resultados observados. |

Cada recorrido crítico deberá contar con al menos
dos ejecuciones independientes y condiciones
iniciales controladas.

Las repeticiones no se contabilizarán como nuevos
criterios de aceptación.

## 16. Condiciones comerciales de referencia

Se utilizarán datos ficticios controlados.

Ejemplo de reserva:

| Momento | Stock físico | Reservado | Disponible |
|---|---:|---:|---:|
| Inicial | 10 | 0 | 10 |
| Reserva de dos unidades | 10 | 2 | 8 |
| Pago aprobado | 8 | 0 | 8 |

Ejemplo de rechazo definitivo:

| Momento | Stock físico | Reservado | Disponible |
|---|---:|---:|---:|
| Inicial | 10 | 0 | 10 |
| Reserva de dos unidades | 10 | 2 | 8 |
| Rechazo definitivo | 10 | 0 | 10 |

Un resultado incierto no deberá liberar o consumir
reservas automáticamente sin determinar el estado
real de la operación.

La implementación deberá garantizar:

- Stock físico no negativo.
- Cantidad reservada no negativa.
- Cantidad reservada no superior al stock físico.
- Disponibilidad coherente con las reservas.
- Consumo de reservas sin duplicación.
- Totales calculados por el backend.
- Confirmación comercial coherente con el pago.
- Identidad autorizada sobre pedidos y pagos.

Los ejemplos representan resultados esperados,
no registros actualmente existentes.

## 17. Estados de evaluación

| Estado | Definición |
|---|---|
| Pendiente | Criterio todavía no evaluado. |
| Aprobado | Resultado observado coincide con el esperado. |
| Fallido | Resultado observado incumple el criterio. |
| Bloqueado | Una dependencia impide completar la prueba. |
| No ejecutado | La prueba planificada no fue realizada. |

Para la evaluación consolidada de requisitos:

| Estado | Definición |
|---|---|
| Demostrado | Todos los criterios aplicables cuentan con evidencia suficiente. |
| Parcialmente demostrado | Existe evidencia favorable, pero quedan criterios pendientes o incumplidos. |
| No demostrado | No existe evidencia suficiente para acreditar el requisito. |

Los criterios bloqueados o fallidos no se eliminarán
para mejorar artificialmente los indicadores.

Cualquier exclusión deberá justificarse y conservar
su trazabilidad.

## 18. Resumen de criterios

| Grupo | Identificadores | Cantidad |
|---|---|---:|
| Catálogo | CA01-CA04 | 4 |
| Autenticación | CA05-CA08 | 4 |
| Creación de pedido | CA09-CA15 | 7 |
| Pago simulado | CA16-CA21 | 6 |
| GraphQL | CA22-CA25 | 4 |
| Recorridos complementarios | CA26-CA31 | 6 |
| Seguridad | CA32-CA39 | 8 |
| Persistencia | CA40-CA43 | 4 |
| Interfaz | CA44-CA45 | 2 |
| gRPC y rendimiento | CA46-CA47 | 2 |
| Trazabilidad y reproducibilidad | CA48-CA50 | 3 |
| Total | CA01-CA50 | 50 |

Estado inicial:

- Criterios definidos: 50.
- Criterios aprobados: 0.
- Criterios fallidos: 0.
- Criterios pendientes de validación: 50.

## 19. Revisión y control de cambios

Los criterios deberán revisarse antes de comenzar
las pruebas de aceptación.

Las modificaciones posteriores deberán registrar:

- Identificador del criterio.
- Motivo del cambio.
- Versión anterior y nueva.
- Impacto sobre los protocolos.
- Impacto sobre las evidencias existentes.

No se modificarán criterios únicamente para convertir
resultados fallidos en resultados aprobados.

La revisión por otro integrante del equipo permanece
pendiente.

## 20. Documentos relacionados

- [Acta de cierre de la etapa 1](../01_Linea_Base/04_Acta_Cierre_Etapa_1.md)
- [Entorno y configuración](../01_Linea_Base/01_Entorno_y_Configuracion.md)
- [Datos y persistencia](../01_Linea_Base/02_Datos_y_Persistencia.md)
- [Procedimiento reproducible](../01_Linea_Base/03_Procedimiento_Reproducible.md)
- [Arquitectura actual](../02_Arquitectura/01_Arquitectura_Actual.md)
- [Arquitectura objetivo](../02_Arquitectura/02_Arquitectura_Objetivo.md)
- [Dependencias y contratos](../02_Arquitectura/03_Dependencias_y_Contratos.md)

## 21. Conclusión

Se establecen cincuenta criterios iniciales de aceptación
para orientar la implementación y validación de Dulce Hogar.

Los criterios cubren los cinco recorridos críticos,
las funcionalidades complementarias y los controles
transversales de seguridad, persistencia, rendimiento
y reproducibilidad.

El siguiente paso corresponde a la elaboración de
protocolos de prueba y la matriz de trazabilidad.

La aprobación de los criterios dependerá exclusivamente
de los resultados observados y sus evidencias.
