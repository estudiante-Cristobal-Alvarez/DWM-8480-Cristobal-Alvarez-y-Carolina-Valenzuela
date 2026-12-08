# Dulce Hogar - Evaluacion 3

# Cierre tecnico de Orders Service

Fecha: 2026-12-07

Asignatura: Desarrollo Web y Movil

Etapa 3 - Apartado 3.2

## 1. Objetivo

Documentar las mejoras de Orders Service, su relacion
con Payments Service y las evidencias que respaldan
el cierre tecnico del alcance evaluado.

## 2. Comparacion con la linea base EV3

Commit de referencia: 33301e662654f7bb64f3dcfe41022ae8aca4e219

| Indicador | Cantidad |
|---|---:|
| Fuentes Python iniciales Orders y Payments | 12 |
| Fuentes Python actuales Orders y Payments | 25 |
| Fuentes Python incorporadas | 13 |
| Fuentes Python eliminadas | 0 |

La comparacion se realiza entre el commit de referencia
y el directorio de trabajo actual, incluyendo fuentes
todavia no incorporadas mediante Git.

La version actual no constituye un nuevo commit.

### Fuentes incorporadas desde la linea base

- Dulce Hogar/Backend Dulce Hogar/services/orders/bloqueo_operacion.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/calculo_pedido.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/clients_client.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/conexiones_operacion.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/coordinador_pedido.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/estado_comercial.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/estado_operacion.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/idempotencia.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/idempotencia_comercial.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/integridad_comercial.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/integridad_reserva.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/inventory_client.py
- Dulce Hogar/Backend Dulce Hogar/services/orders/persistencia_comercial.py

### Fuentes eliminadas
- Ninguna.

### Estadisticas Git de archivos rastreados
```text
 Dulce Hogar/Backend Dulce Hogar/.dockerignore      |  29 +-
 Dulce Hogar/Backend Dulce Hogar/docker-compose.yml |   7 +-
 .../services/orders/grpc_client.py                 |  57 +-
 .../Backend Dulce Hogar/services/orders/main.py    | 723 ++++++++++++++++-----
 .../Backend Dulce Hogar/services/orders/models.py  | 255 +++++++-
 .../services/orders/proto/inventory.proto          |   3 +-
 .../services/orders/proto/inventory_pb2.py         |  22 +-
 .../services/orders/proto/inventory_pb2_grpc.py    |  16 +-
 .../Backend Dulce Hogar/services/payments/main.py  | 444 +++++++++++--
 9 files changed, 1324 insertions(+), 232 deletions(-)
```

## 3. Arquitectura y responsabilidades

Orders Service es responsable de la gestion de pedidos,
la coordinacion de operaciones comerciales y el registro
persistente de sus estados.

La arquitectura evaluada utiliza FastAPI, SQLAlchemy,
PostgreSQL y contenedores Docker.

Payments Service conserva su persistencia SQLite y
participa en la coordinacion de los estados de pago.

Relaciones principales:

- API Gateway: punto de acceso previsto para consumidores externos.
- Clients Service: validacion de clientes.
- Inventory Service: consultas, reservas, liberacion y consumo.
- Orders Service: creacion, consulta y estados de pedidos.
- Payments Service: creacion y actualizacion de pagos.
- PostgreSQL: persistencia operacional de Orders.
- SQLite: persistencia de Payments y respaldo historico de Orders.

La coordinacion entre las aplicaciones fue validada
en aislamiento con transporte simulado.
La integracion comercial HTTP operacional permanece pendiente.

## 4. Funcionalidades implementadas y evaluadas

- Creacion y consulta de pedidos.
- Validacion de clientes y productos.
- Calculo de montos.
- Coordinacion de reservas de inventario.
- Idempotencia en la creacion de pedidos.
- Registro persistente de operaciones.
- Compensacion ante fallos.
- Cancelacion de pedidos.
- Verificacion de elegibilidad para pagos.
- Confirmacion y rechazo de pagos.
- Control de transiciones comerciales.
- Recuperacion mediante reintentos compatibles.
- Prevencion de duplicados en escenarios evaluados.

## 5. Contratos HTTP de Orders Service

| Metodo | Ruta | Proteccion |
|---|---|---|
| GET | /health | Publica |
| GET | /orders | Secreto interno Orders |
| GET | /orders/{order_id} | Secreto interno Orders |
| POST | /orders | Secreto interno Orders |
| PATCH | /orders/{order_id}/estado | Secreto interno Orders |
| PATCH | /orders/{order_id}/pago | Secreto interno Payments |
| GET | /orders/{order_id}/payment-eligibility | Secreto interno Orders |

La creacion requiere Idempotency-Key.
La elegibilidad de pago verifica las condiciones comerciales
del pedido y su reserva.

## 6. Estados comerciales

| Operacion | Pedido | Pago | Reserva |
|---|---|---|---|
| Creacion satisfactoria | pendiente | pendiente | activa |
| Cancelacion | cancelado | pendiente | liberada |
| Pago aprobado | confirmado | aprobado | consumida |
| Pago rechazado | cancelado | rechazado | liberada |

Las transiciones incompatibles se rechazan.
Los reintentos compatibles se verifican antes de confirmar
el resultado persistente.

## 7. Seguridad y manejo de errores

Las rutas comerciales evaluadas utilizan secretos internos
diferenciados para Orders y Payments.

Se emplea comparacion de secretos mediante compare_digest.
Los valores de los secretos no se incluyen en este documento.

Se verificaron diez rutas comerciales protegidas entre
Orders y Payments, ademas de dos rutas publicas de salud.

Los contratos contemplan respuestas controladas para:

- 400: solicitud comercial incompatible.
- 403: acceso interno rechazado.
- 404: recurso inexistente.
- 409: conflicto de estado u operacion.
- 422: datos de entrada invalidos.
- 500: fallo interno controlado, segun el escenario.
- 502: respuesta externa inesperada o inconsistente.
- 503: servicio no disponible o recuperacion pendiente.

Payments restringe la propagacion dinamica de estados
HTTP externos y valida los segundos numericos de Retry-After.

La seguridad operacional se comprobo mediante solicitudes
autorizadas y rechazadas. Las operaciones comerciales de
escritura se evaluaron en ambientes aislados.

## 8. Persistencia y migracion

Orders utiliza PostgreSQL como persistencia operacional.

La estructura consolidada de la migracion contiene:

| Elemento | Cantidad |
|---|---:|
| Tablas | 4 |
| Columnas | 35 |
| Restricciones | 19 |
| Indices | 12 |
| Secuencias | 3 |

Tablas principales:

- pedidos
- detalle_pedidos
- operaciones_pedido
- operaciones_comerciales

Se conservaron los registros historicos durante
la migracion y el despliegue evaluados.

Ultimo estado historico de persistencia comprobado:

- PostgreSQL: 7 pedidos y 8 detalles.
- operaciones_pedido: 0 registros operacionales.
- operaciones_comerciales: 0 registros operacionales.
- SQLite historico Orders: 7 pedidos y 8 detalles.
- SQLite Payments: 4 pagos.

Estos valores corresponden a comprobaciones anteriores.
No representan una nueva consulta de bases de datos.

Se conservaron cuatro respaldos verificados mediante SHA256.
Los respaldos permanecen fuera del repositorio.

## 9. Despliegue y recuperacion

Orders y Payments fueron desplegados utilizando
la imagen candidata validada durante el comando 134.

Se conservaron las imagenes anteriores para reversion.

Los escenarios aislados de recuperacion incluyeron
fallos de consulta, rollback, confirmacion de persistencia
y respuestas remotas satisfactorias seguidas de fallos locales.

Se verificaron reintentos compatibles sin duplicacion
de decisiones comerciales en los escenarios ejecutados.

La reconciliacion automatica operacional no se declara
demostrada.

## 10. Pruebas y evidencias

| Evidencia | Actividad | Controles |
|---|---|---:|
| 134.1.4.2.3.2 | Migracion PostgreSQL | 143/143 |
| 134.1.4.3.2.2 | Validacion estructural | 510/510 |
| 134.1.4.6.2.3 | Consolidacion del despliegue | 125/125 |
| 134.2.4 | Seguridad interna | 48/48 |
| 134.3.4 | Creacion y lectura | 107/107 |
| 134.4.5 | Estados comerciales | 134/134 |
| 134.5.2.3 | Idempotencia Orders | 138/138 Python |
| 134.5.3 | Idempotencia Payments | 246/246 Python |
| 134.5.4.1 | Recuperacion ante fallos | 141/141 Python |
| 134.5.5.2 | Recuperacion coordinada | 226/226 Python |
| 134.5.6 | Consolidacion de persistencia | 220/220 |
| 134.6.2 | Regresion general | Aprobada con limitacion documental |
| 137 | Correcciones y observaciones | 69/69 |
| 140 | Contratos y errores | 260/260 |
| 141 | Consolidacion de despliegue | 290/290 |

Los resultados corresponden a controles de distinta
naturaleza y alcance. No deben sumarse como si todos
fueran casos funcionales independientes.

Se distinguen tres tipos de validacion:

1. Comprobaciones operacionales de seguridad y conservacion.
2. Pruebas funcionales aisladas con bases temporales.
3. Consolidaciones documentales de evidencias anteriores.

Las incidencias recuperadas se mantienen registradas
en sus evidencias originales.

## 11. Limitaciones pendientes

- LIMITACION-01: transporte HTTP comercial operacional no evaluado.
- LIMITACION-02: Inventory real no evaluado en pruebas coordinadas.
- LIMITACION-03: reconciliacion automatica operacional no demostrada.
- LIMITACION-04: integracion frontend-backend fuera de este cierre.
- LIMITACION-05: contraste historico independiente 134.5.2 no demostrado.

## 12. Observaciones no bloqueantes

- OBS-REG-01: PagoEstado ignora campos adicionales.
- OBS-CON-01: Orders no declara response_model explicito
  en las rutas inspeccionadas.
- StarletteDeprecationWarning: advertencia conservada
  sin actualizar dependencias.

Estas observaciones no se consideran corregidas.
Su tratamiento definitivo depende del alcance y
los criterios de evaluacion aplicables.

## 13. Reproducibilidad

Entorno de trabajo: Windows 11, PowerShell y Docker Compose.

Desde Backend Dulce Hogar pueden realizarse
las siguientes consultas de estado:

```powershell
docker compose ps -a
git status --short
git rev-parse HEAD
git branch --show-current
```

Los servicios operacionales utilizan configuraciones
y secretos que deben prepararse antes de su ejecucion.

Vault en modo desarrollo requiere reconfiguracion
de secretos, politicas y tokens despues de reiniciarse.

No debe ejecutarse una migracion nueva sobre datos
operacionales sin verificar previamente los respaldos,
el esquema existente y el procedimiento correspondiente.

## 14. Alcance del cierre

Se documenta el cierre tecnico del bloque 3.2
dentro del alcance efectivamente evaluado.

Los criterios originales detallados del plan no fueron
recuperados completamente.

La integracion comercial operacional, Inventory real,
la reconciliacion automatica y la integracion
frontend-backend conservan sus limitaciones pendientes.

Este documento no constituye el informe final completo
de la Evaluacion 3.


## 15. Referencias de integridad

| Evidencia | SHA256 |
|---|---|
| 134_1_4_2_3_2 | 72E35A8320DFCF50DC96D7B0BC2BF131B693046A029CF32CF193B148B7A4C8E6 |
| 134_1_4_3_2_2 | C502F567D1FEACDBE5DED2AE4F4EE01F928BA859F5C0903E8312B23FB97656C9 |
| 134_1_4_6_2_3 | 1C8986A8415F4004284D702CF641C142194FC1816185FDA7D85075614C4BCDDD |
| 134_2_4 | D4FD49013824E82B0C154DDDC07A1652179FDBED84938B3ED967F770FAC37E25 |
| 134_3_4 | 288B87DAFCBDB61D8E8026C2E3B5A04079096221E89084862DE6A8440471DD74 |
| 134_4_5 | 651D80A2F4BB406A8326CBDE4CF59D52ABDCC36768C819D34011E9A2C2F6EA40 |
| 134_5_2_3 | 6600D2AF65703592785FE68F86E70426F6D08445936BF044FA39B480F3C269DD |
| 134_5_3 | 3AB7B72A8FF04C2DF8943AE35AA645D80A0A7FC4E5AF1C588E3548742D4E27BB |
| 134_5_4_1 | 11E72D71B45289433420FF36CE6228BA1B4296D8D3BEC924695BDE9690AA5C53 |
| 134_5_5_2 | BA3726ED4FF7DA6412CD533B9C1C0A7C54F1F0DC74147DD9A85FF4DF5530E5F9 |
| 134_5_6 | 115AC777A2BCA619609FCB0D0120C1AA41E925A78B3299F86A3E0BC1220544CC |
| 134_6_2 | 6927E426BA16C5E32A687FD779F43EE029536E40E6B0F84246EFFBA50C01303C |
| 135 | 86D36D1B7DB0AF301148FAB63A4253ADF70082227740C134D955EBC9D20A9A25 |
| 137 | 018EDA07506498B3CFD9E0F3E96D717E6C95D745F730DFDE338618EAA5770A9D |
| 138 | 2F4AEEF4D71AF94DECE7F1AF83A8A5B040CB613C9EFB7AF2334CE4D8F7B4279B |
| 140 | D178747EADBA82D5C63223A2A4E0D04CAAC8A582C7C6A0D807CC907B84C40E29 |
| 141 | E89FFB8F62F5C2CDF9C845BB5EB72D1A51CE18B4C52B528F28C0145BC6E3B012 |

Las evidencias originales se conservan en el entorno local.

## 16. Inventario de fuentes verificadas

| Archivo | SHA256 |
|---|---|
| services/orders/__init__.py | E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855 |
| services/orders/bloqueo_operacion.py | C699B010BA70201ED1E7560F29E85F9962A11F06CD6CBD39D8855A8B6A5726E5 |
| services/orders/calculo_pedido.py | A45CE383CFD0845A1933302E4C29567672B55B0A5253FA02A46BF299327DA5C4 |
| services/orders/clients_client.py | DF2AD29FC8E0E09733FFBE3D78AC18829A2266153BD37D9547BC5497C3EAC7E1 |
| services/orders/conexiones_operacion.py | 4931E8E593DFD1444219925345F0264681E540B032C6D83A0898BACC406E5262 |
| services/orders/coordinador_pedido.py | E7C46760132E955CDB466DCAD8F145BE31E6F2FE98CF010BA77D7A4ED3F797A7 |
| services/orders/database.py | D27AC0427BD016E935E4D632D51D892FFCCD1C677A78A1CAA93C802A7E1D8A58 |
| services/orders/estado_comercial.py | 5D4FC082EAC2C6F0C25B50FC75200E166A5D9943C10E2081413AE5DC84439D92 |
| services/orders/estado_operacion.py | 6CA041301A825D33068DACAF82A63963E9395A6F44CA0824273EADF98975ED73 |
| services/orders/grpc_client.py | 46EA6295358285552C518408D166F7ACE7F5223FC97B78959F3D11BDD30EC91E |
| services/orders/idempotencia.py | E5E0C39F606B9F4F2FAE78E17EB79B12A1C7C2B76D806D45D54F22A6D0970CAA |
| services/orders/idempotencia_comercial.py | AD4F63A9D39DD4DF2F7C7BDE7040CF463FF6A662A85524427FB5FC52572FF7DC |
| services/orders/integridad_comercial.py | 815ECFF92B56C2D73F0A8EF05B71D83AAC338B59494C8336F9A4298B1459CB6A |
| services/orders/integridad_reserva.py | B6E54D25915539D9EB0D9C9E5757306E816C2A082179E659FC739BE676677E94 |
| services/orders/inventory_client.py | 09546092B3BD0F570C3ECA366D9C39BD4C0655075B4877590CB2CB3A821D12C9 |
| services/orders/main.py | D52E66EA1D25A4AF535329EBD39890E646D9B3F9878C615322ACA350FDFE2A1C |
| services/orders/migrar_postgresql.py | 158C9C1521AC02A95E8EBA61CEC95D3453CA2C4D74B797EE583E8ED9A804C878 |
| services/orders/models.py | 92A2443CE754D646591CDD3F0FD01BE629F5023765027EE3D758ABBA7BD7EE6C |
| services/orders/persistencia_comercial.py | E2935EFEC3CE7C231C27A80F88309E6CE395D3E185965817F4A0CEFE11F86F0B |
| services/orders/proto/inventory_pb2.py | 7C0D5D313F46A22266CD4FAD3EDE447A38D69F35CC87B3CD85BF0069395D2A29 |
| services/orders/proto/inventory_pb2_grpc.py | 5F1A62E7CA215827ED9925B89B4AF30B21A632E5DC2DC9441428F049AFDD7AB6 |
| services/payments/__init__.py | E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855 |
| services/payments/database.py | DE7179B488E9CF1D31F518B940699AEF5D622CADA16E68907A5101DD380336A7 |
| services/payments/main.py | 7B0667565C85D6199FE8D67E08DFBBEB0ACFFC37AE063E25E1FCC93F729E3A2D |
| services/payments/models.py | 8553D62C38B2652B19A0CA3FC2A676A9F288C59B9F94300F87490E9F4B4E6C39 |

## 17. Estado de cierre

Cierre tecnico propuesto para el alcance evaluado.
Sujeto a la aprobacion final del comando 142.2.
