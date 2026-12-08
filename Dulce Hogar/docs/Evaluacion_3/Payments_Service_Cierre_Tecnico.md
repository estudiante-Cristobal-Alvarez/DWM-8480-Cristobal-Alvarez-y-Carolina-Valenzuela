# Payments Service - Cierre Tecnico

**Proyecto:** Dulce Hogar\
**Asignatura:** Desarrollo Web y Movil (DWM-8480)\
**Evaluacion:** Evaluacion 3\
**Apartado:** 3.3 - Payments Service\
**Fecha:** 7 de diciembre de 2026\
**Rama:** Cristobal\
**Linea base EV3:** 33301e6\

## 1. Objetivo y alcance

El presente documento registra el desarrollo, las correcciones,
las validaciones y el despliegue individual de Payments Service
durante la Evaluacion 3 del proyecto Dulce Hogar.

El objetivo es disponer de un microservicio de pagos simulados
capaz de validar solicitudes, consultar condiciones comerciales
de pedidos, controlar transiciones de estado y recuperar
operaciones ante fallos de comunicacion o persistencia.

El cierre comprende el funcionamiento individual del servicio,
las pruebas aisladas, la coordinacion controlada mediante
simuladores y las verificaciones operacionales documentadas.

No constituye una certificacion de la integracion comercial
completa del sistema ni de una pasarela bancaria real.

## 2. Comparacion con la linea base EV3

La referencia inicial corresponde al commit:

`33301e662654f7bb64f3dcfe41022ae8aca4e219`

| Indicador | Linea base | Version actual |
|---|---:|---:|
| Archivos Python | 4 | 4 |
| Lineas de main.py | 320 | 672 |
| Rutas HTTP | 5 | 5 |
| Archivos Python agregados | 0 | 0 |
| Archivos Python eliminados | 0 | 0 |

El archivo services/payments/main.py registra 399 inserciones,
47 eliminaciones y una variacion neta de 352 lineas,
equivalente a un crecimiento del 110 por ciento.

El unico archivo funcional de Payments modificado respecto
de la linea base es services/payments/main.py.

Los archivos database.py, models.py y __init__.py conservan
su estructura y contenido verificados.

La mejora no consiste en aumentar la cantidad de rutas,
sino en fortalecer sus contratos, validaciones, seguridad,
persistencia y comportamiento ante fallos.

## 3. Arquitectura y responsabilidades

Payments Service utiliza FastAPI, Pydantic, SQLAlchemy y SQLite.

El servicio se ejecuta mediante Docker Compose, con puerto
interno 9004 y publicacion local 9104.

Su responsabilidad es administrar pagos simulados y comunicar
a Orders Service los resultados comerciales correspondientes.

Distribucion de responsabilidades:

- Payments: creacion, consulta y actualizacion de pagos.
- Orders: elegibilidad, estado comercial del pedido y
  coordinacion de las decisiones sobre reservas.
- Inventory: administracion de existencias y reservas.
- API Gateway: frontera de acceso del sistema.
- Frontend: interaccion del usuario, fuera de este cierre.

La comunicacion interna de Payments hacia Orders utiliza
la direccion http://orders:9002.

Payments no modifica directamente las existencias de Inventory.

La coordinacion comercial aislada fue evaluada con aplicaciones
y dependencias controladas. La ejecucion integral con todos
los servicios reales permanece fuera del cierre individual.

## 4. Funcionalidades implementadas

Las mejoras funcionales comprenden:

- Validacion estricta del identificador del pedido.
- Validacion de los metodos tarjeta y transferencia.
- Consulta de elegibilidad comercial del pedido.
- Obtencion del monto desde informacion autorizada de Orders.
- Rechazo de respuestas remotas invalidas o inconsistentes.
- Control de pagos asociados al mismo pedido.
- Consultas individuales y generales de pagos.
- Validacion de transiciones hacia estados terminales.
- Reintentos compatibles con decisiones comerciales previas.
- Identificador estable de transaccion PAGO-id.
- Manejo de fallos de comunicacion y persistencia.
- Rechazo de campos adicionales en los modelos de entrada.
- Conservacion de los registros historicos existentes.

El cliente no determina directamente el monto comercial
mediante el cuerpo de creacion del pago.

## 5. Contratos HTTP

| Metodo | Ruta | Acceso |
|---|---|---|
| GET | /health | Publico |
| GET | /payments | Interno protegido |
| GET | /payments/{payment_id} | Interno protegido |
| POST | /payments | Interno protegido |
| PATCH | /payments/{payment_id}/estado | Interno protegido |

Modelo de creacion:

```json
{
  "pedido_id": 1,
  "metodo_pago": "tarjeta"
}
```

El identificador debe ser un entero estricto positivo,
con limite superior de 2147483647.

Los metodos admitidos son tarjeta y transferencia.

Modelo de actualizacion:

```json
{
  "estado": "aprobado"
}
```

Los estados de actualizacion admitidos son aprobado y rechazado.

Los modelos PagoCrear y PagoEstado utilizan:

```python
model_config = ConfigDict(extra="forbid")
```

La respuesta comercial contiene los campos id, pedido_id,
monto, metodo_pago y estado.

Codigos HTTP evaluados en los escenarios correspondientes:

| Codigo | Significado |
|---:|---|
| 200 | Consulta o actualizacion satisfactoria |
| 201 | Creacion satisfactoria |
| 400 | Incompatibilidad comercial evaluada |
| 403 | Acceso interno no autorizado |
| 404 | Recurso no encontrado |
| 409 | Conflicto comercial o de estado |
| 422 | Solicitud invalida |
| 502 | Respuesta remota invalida |
| 503 | Dependencia o persistencia no disponible |

La disponibilidad de cada codigo depende de la ruta
y del escenario evaluado.

Las pruebas operacionales de contratos invalidos no deben
confundirse con una nueva ejecucion comercial exitosa.

## 6. Estados comerciales

El pago puede encontrarse pendiente, aprobado o rechazado.

| Estado inicial | Solicitud | Comportamiento esperado |
|---|---|---|
| Pendiente | Aprobar | Procesar decision comercial |
| Pendiente | Rechazar | Procesar decision comercial |
| Aprobado | Aprobar | Reintento compatible |
| Rechazado | Rechazar | Reintento compatible |
| Aprobado | Rechazar | Conflicto |
| Rechazado | Aprobar | Conflicto |

La coordinacion evaluada establece que la aprobacion del
pago corresponde a un pedido confirmado y una reserva
consumida.

El rechazo corresponde a un pedido cancelado y una reserva
liberada.

Estos efectos fueron evaluados mediante coordinacion aislada.
No se afirma su comprobacion integral sobre Inventory real
en el entorno operacional.

## 7. Seguridad

La ruta /health permanece disponible para comprobaciones
de disponibilidad.

Las cuatro rutas comerciales utilizan la dependencia
verificar_payments_interno.

La autenticacion interna utiliza el encabezado
X-Payments-Secret y la configuracion PAYMENTS_INTERNAL_SECRET.

La comparacion de secretos utiliza secrets.compare_digest.

La ausencia de una configuracion interna requerida se trata
como una condicion de servicio no disponible.

Las solicitudes sin autorizacion valida son rechazadas.

La comunicacion hacia Orders utiliza los encabezados y
secretos internos correspondientes al contrato de destino.

No se incluyen valores reales de secretos en este documento.

La seguridad integral del Gateway, Vault y Frontend debe
validarse en sus respectivos apartados.

## 8. Idempotencia y recuperacion

La implementacion controla repeticiones compatibles y evita
transiciones incompatibles sobre estados terminales.

El codigo estable PAGO-id permite conservar la identidad
comercial de una transaccion durante los reintentos.

Se evaluaron fallos de consulta, rollback, commit,
comunicacion remota y resultados de persistencia inciertos.

Cuando corresponde, los fallos recuperables se comunican
mediante HTTP 503 y Retry-After.

Se evaluaron escenarios en los que Orders procesa una
decision comercial y posteriormente falla la persistencia
local de Payments.

Los reintentos compatibles permitieron recuperar la
coherencia en los escenarios aislados documentados.

La idempotencia evaluada no equivale a demostrar el uso
de una clave explicita de idempotencia de Payments.

Tampoco demuestra un proceso automatico de reconciliacion
continua en el entorno operacional.

## 9. Persistencia SQLite

Payments conserva SQLite como mecanismo de persistencia.

Archivo utilizado:

`services/payments/payments.db`

Ruta interna:

`/app/services/payments/payments.db`

El archivo se mantiene mediante un montaje persistente
de Docker Compose.

Antes del despliegue de la correccion INC-PAY-01 se verificaron:

- Cuatro registros historicos.
- Cinco columnas de la tabla pagos.
- Dos indices asociados.
- Integridad de la base de datos.
- Respaldo mediante la API de SQLite.
- Equivalencia logica del respaldo.

El respaldo fue verificado antes del despliegue.

La evidencia posterior respalda la conservacion de los
registros historicos evaluados.

No se requiere una migracion adicional de SQLite para
la correccion de los modelos Pydantic.

No se realizaron nuevas escrituras SQL durante los
comandos documentales 146 y 147.1.

## 10. Despliegue y reversion

El despliegue individual de la correccion INC-PAY-01 se
realizo mediante los comandos 145.4.1 a 145.4.4.

Secuencia documentada:

1. Verificacion previa y respaldo.
2. Conservacion de la imagen anterior.
3. Construccion de una imagen candidata.
4. Validacion aislada de la imagen.
5. Despliegue individual de Payments.
6. Verificacion operacional posterior.

Imagen operacional:

`backenddulcehogar-payments`

Imagen candidata:

`dulcehogar-payments-candidato:ev3-14542`

Identificador de ambas referencias:

`sha256:18b80e0d6aba726de0ee7c67b91f1d4a089d16ccd5398693424c73dc5d50c3f9`

Imagen de reversion:

`dulcehogar-payments-reversion:ev3-14541`

Identificador de la imagen de reversion:

`sha256:dfb92b74af83df6b76b8a18f1ea1932dc49e9c10a763a6a5a7e8b4b6687af808`

El comando 147.1 confirmo que Payments permanece activo
con cero reinicios registrados en su contenedor actual.

Las tres referencias de imagen fueron verificadas.

La reversion permanece disponible como mecanismo de
recuperacion y no se ejecuta durante el cierre documental.

Una restauracion de datos requiere una evaluacion
independiente y autorizacion expresa.

## 11. Pruebas y evidencias

| Comando | Cobertura |
|---|---|
| 134.2.3 | Seguridad HTTP operacional |
| 134.2.4 | Configuracion interna ausente o invalida |
| 134.3.3 | Creacion y consultas aisladas |
| 134.4.3 | Actualizacion de estados aislada |
| 134.4.4 | Coordinacion aislada Orders-Payments |
| 134.5.3 | Idempotencia y estados terminales |
| 134.5.4.1 | Recuperacion ante fallos de persistencia |
| 134.5.5.2 | Recuperacion coordinada aislada |
| 134.5.6 | Consolidacion de recuperacion |
| 134.6.2 | Regresion funcional general |
| 145.2 | Correccion de modelos de entrada |
| 145.3 | Regresion HTTP aislada de contratos |
| 145.4.1 | Respaldo previo al despliegue |
| 145.4.2 | Construccion de imagen candidata |
| 145.4.3 | Despliegue individual |
| 145.4.4 | Validacion HTTP operacional |
| 146 | Consolidacion tecnica y contraste P08 |
| 147.1 | Integridad previa al cierre documental |

Resultados destacados:

- Comando 145.2: 174/174 comprobaciones aprobadas.
- Comando 145.3: 168/168 controles PowerShell.
- Comando 145.3: 91/91 controles Python.
- Comando 145.3: 23/23 solicitudes ASGI evaluadas.
- Comando 146: 280/280 controles aprobados.
- Comando 147.1: 288/288 controles aprobados.
- Comando 147.1: 67/67 archivos protegidos.
- Comando 147.1: 25/25 evidencias verificadas.
- Comando 147.1: 8/8 contenedores conservados.

Los resultados de diferentes niveles de validacion no
deben sumarse como si fueran pruebas funcionales unicas.

La consolidacion documental verifica evidencias existentes
y no constituye una nueva ejecucion de todos los escenarios.

## 12. Cierre de INC-PAY-01

INC-PAY-01 corresponde a la aceptacion de campos adicionales
no declarados en los modelos de entrada de Payments.

La correccion consistio en incorporar la configuracion
extra="forbid" en PagoCrear y PagoEstado.

Se mantuvieron los restantes contratos y funcionalidades.

La regresion HTTP aislada verifico diez solicitudes con
campos adicionales rechazadas mediante HTTP 422.

Tambien se verificaron solicitudes invalidas, controles
de acceso y disponibilidad del servicio.

Posteriormente se construyo y desplego la imagen corregida,
conservando los respaldos y las referencias de reversion.

El comando 145.4.4 registro la validacion operacional.

El comando 146 consolido la correccion y el comando 147.1
verifico nuevamente la integridad de sus evidencias.

**Estado de INC-PAY-01: CERRADA.**

## 13. Contraste del protocolo P08

P08 corresponde a la idempotencia y recuperacion de pagos,
asociada al recorrido F04 y a los criterios CA19, CA20 y CA42.

| Criterio | Descripcion | Estado |
|---|---|---|
| CA19 | Pago duplicado | Respaldado parcialmente |
| CA20 | Fallo de comunicacion | Respaldado parcialmente |
| CA42 | Idempotencia y compensacion | Respaldado parcialmente |

Contraste de los pasos del protocolo:

| Paso | Cobertura |
|---|---|
| 1. Ejecutar pago simulado | Validado en aislamiento |
| 2. Repetir con misma clave | Reintentos evaluados; clave explicita no acreditada |
| 3. Verificar efectos adicionales | Respaldado en aislamiento |
| 4. Preparar escenario independiente | Validado |
| 5. Provocar fallo de comunicacion | Validado en aislamiento |
| 6. Distinguir resultado definitivo o incierto | Respaldado en aislamiento |
| 7. Restablecer dependencia | Recuperacion simulada evaluada |
| 8. Reconciliar y repetir consulta | Reintentos evaluados; reconciliacion operacional pendiente |

El respaldo funcional disponible es suficiente para
documentar las capacidades individuales evaluadas.

No es suficiente para declarar aprobado integralmente P08.

**Estado de P08: PARCIALMENTE DEMOSTRADO.**

## 14. Limitaciones pendientes

LIMITACION-PAY-01:

No se acredita una clave explicita de idempotencia de
Payments en los escenarios documentados de P08.

LIMITACION-PAY-02:

No se acredita la verificacion independiente integral
de los efectos comerciales sobre Inventory real.

LIMITACION-PAY-03:

No se demuestra una reconciliacion automatica continua
en el entorno operacional.

LIMITACION-PAY-04:

No se acredita el recorrido comercial completo mediante
todos los microservicios reales en funcionamiento conjunto.

LIMITACION-PAY-05:

La integracion completa Frontend-Gateway-Backend queda
fuera del cierre individual de Payments.

OBSERVACION-PAY-01:

Las pruebas aisladas registraron una advertencia de
deprecacion de Starlette relacionada con httpx.
No impidio la aprobacion de los escenarios evaluados.

No se modificaron dependencias para resolver esa
advertencia durante esta intervencion.

Estas limitaciones deben mantenerse visibles en el
informe final y en la planificacion de pruebas integrales.

## 15. Procedimiento reproducible

Entorno documentado:

- Windows 11 en el equipo utilizado para estas validaciones.
- PowerShell.
- Git.
- Docker y Docker Compose.
- Python dentro de la imagen del servicio.
- SQLite para Payments.

Desde el directorio Backend Dulce Hogar:

```powershell
git rev-parse HEAD
git branch --show-current
git status --porcelain=v1 --untracked-files=all
docker compose ps -a
docker compose ps -q payments
```

Comprobacion de disponibilidad, cuando el servicio este activo:

```powershell
Invoke-RestMethod http://localhost:9104/health
```

Verificacion del archivo funcional:

```powershell
Get-FileHash services/payments/main.py -Algorithm SHA256
```

Comparacion con la linea base:

```powershell
git diff --numstat 33301e6 -- services/payments/main.py
```

Verificacion de las imagenes:

```powershell
docker image inspect --format '{{.Id}}' backenddulcehogar-payments
docker image inspect --format '{{.Id}}' dulcehogar-payments-candidato:ev3-14542
docker image inspect --format '{{.Id}}' dulcehogar-payments-reversion:ev3-14541
```

Estos comandos son referencias de reproduccion y no se
ejecutan automaticamente al crear este documento.

Para reproducir pruebas comerciales se deben utilizar
bases temporales y dependencias controladas.

No ejecutar solicitudes comerciales de escritura sobre
los registros historicos sin autorizacion.

Los procedimientos que involucren Vault deben considerar
que su modo de desarrollo no conserva los secretos
despues de reiniciar el servidor.

## 16. Referencias de integridad

Las huellas SHA256 permiten verificar la correspondencia
de las fuentes, evidencias y respaldos registrados.

Las evidencias se encuentran en el directorio TEMP del
equipo utilizado durante las validaciones.

Los respaldos persistentes se conservan fuera del
repositorio, en el directorio local autorizado.

Las referencias siguientes corresponden al manifiesto
verificado mediante el comando 147.1.

| Tipo | Referencia | SHA256 o identificador |
|---|---|---|
| EVIDENCIA | 146 | DD3213E01ACFCFD0CC69A5504FBA76A3CB0D97FCA329037564F26D63838F9A24 |
| EVIDENCIA | 145_4_4 | 9CA2F5A75909B61A8B95EFAFB4C35F4F2BA1980C575FE4F717460F74BF27DA43 |
| EVIDENCIA | 145_4_3 | 627C9432F96698CA446928536EEE944AB071399808BEEF1CD9344793FCF4D7B2 |
| EVIDENCIA | 145_4_2 | 3403AA7BA221324C436FBC71957312DEDB192F6496C0F1F58D13A310D0A1E481 |
| EVIDENCIA | 145_4_1 | 15D6AA2F1210672F7B0907D7FCEA0DE9BD4CF707A3F4BF06577D640BC0024336 |
| EVIDENCIA | 145_3 | 895A1310E39929D0B03D598018D005A605B25B0D5BC70A9A8C5B80B542C5A494 |
| EVIDENCIA | 145_2 | 8C2D68F02FF5DEF84D293D58E33BD8921D4D98CE517D73164E241A71857384F4 |
| EVIDENCIA | 145_1 | B05A7B950948E7D308702573459BDE55702BB0320808E601A70F5C048AC4D6E9 |
| EVIDENCIA | 145 | 7B9DE1B44664E2F17BC6A951EEA0223F233EFA2D8E7A2B41B851468E068F717E |
| EVIDENCIA | 144 | 4CB78BA7F49B85BCBF657ED5F8CC47A6C3A8FF155FC7D51201ABBB7B9065AE63 |
| EVIDENCIA | 138 | 2F4AEEF4D71AF94DECE7F1AF83A8A5B040CB613C9EFB7AF2334CE4D8F7B4279B |
| EVIDENCIA | 135 | 86D36D1B7DB0AF301148FAB63A4253ADF70082227740C134D955EBC9D20A9A25 |
| EVIDENCIA | 134_6_2 | 6927E426BA16C5E32A687FD779F43EE029536E40E6B0F84246EFFBA50C01303C |
| EVIDENCIA | 134_5_6 | 115AC777A2BCA619609FCB0D0120C1AA41E925A78B3299F86A3E0BC1220544CC |
| EVIDENCIA | 134_5_5_2 | BA3726ED4FF7DA6412CD533B9C1C0A7C54F1F0DC74147DD9A85FF4DF5530E5F9 |
| EVIDENCIA | 134_5_4_1 | 11E72D71B45289433420FF36CE6228BA1B4296D8D3BEC924695BDE9690AA5C53 |
| EVIDENCIA | 134_5_3 | 3AB7B72A8FF04C2DF8943AE35AA645D80A0A7FC4E5AF1C588E3548742D4E27BB |
| EVIDENCIA | 134_4_5 | 651D80A2F4BB406A8326CBDE4CF59D52ABDCC36768C819D34011E9A2C2F6EA40 |
| EVIDENCIA | 134_4_4 | F1D4C12839F469D9748845EB9E2D5EE591D3C087EFAF7EEDC0262F11B52BEE89 |
| EVIDENCIA | 134_4_3 | 36944D144BD425E7E207160167DE6F529138604EF0F91A4BA42B18AD43E17A0F |
| EVIDENCIA | 134_3_4 | 288B87DAFCBDB61D8E8026C2E3B5A04079096221E89084862DE6A8440471DD74 |
| EVIDENCIA | 134_3_3 | 80117A99AA47F865C12FFBDDD0EF20FD0EBB44AB1A42E0E6AB2867490BEB2139 |
| EVIDENCIA | 134_2_4 | D4FD49013824E82B0C154DDDC07A1652179FDBED84938B3ED967F770FAC37E25 |
| EVIDENCIA | 134_2_3 | AA4C33A5DF0AEBE471B2D61CF2472B7C58031C735B76971AB4D351D21A41CA3E |
| EVIDENCIA | 134_1_4_5_3 | 7818F868230A0AA487DFCDAC6FE4BE666CF229C1E761B7663111684CD11C16FF |
| FUENTE | services/payments/__init__.py | E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855 |
| FUENTE | services/payments/database.py | DE7179B488E9CF1D31F518B940699AEF5D622CADA16E68907A5101DD380336A7 |
| FUENTE | services/payments/main.py | AAC4741B5BE14F9D528B0C4BAE538BC91882FC96450F0BF7834251EF33BABB5E |
| FUENTE | services/payments/models.py | 8553D62C38B2652B19A0CA3FC2A676A9F288C59B9F94300F87490E9F4B4E6C39 |
| CONFIGURACION | .dockerignore | 05224C01A7B78EB460E83ADE0C4D031C023CE0A62B07A0692FAB301AE72C5A66 |
| CONFIGURACION | Dockerfile | 542AE54B913C67C33AE171D4B45557936AD113184FA4B8EBE399E404AB12BB78 |
| CONFIGURACION | docker-compose.yml | AB97432B63B9E3B4F192BAEA645DD93AE69B663466802BB1866C0B562F19ED8F |
| RESPALDO | DulceHogar_Payments_Main_Antes_145_2.py.bak | 7B0667565C85D6199FE8D67E08DFBBEB0ACFFC37AE063E25E1FCC93F729E3A2D |
| RESPALDO | payments_pre_despliegue.sqlite | D89C066802C2B0CD7DFB44C2770E8217145ACDCA3DE4CBBF863C2B10469FA57B |
| IMAGEN | backenddulcehogar-payments | sha256:18b80e0d6aba726de0ee7c67b91f1d4a089d16ccd5398693424c73dc5d50c3f9 |
| IMAGEN | dulcehogar-payments-candidato:ev3-14542 | sha256:18b80e0d6aba726de0ee7c67b91f1d4a089d16ccd5398693424c73dc5d50c3f9 |
| IMAGEN | dulcehogar-payments-reversion:ev3-14541 | sha256:dfb92b74af83df6b76b8a18f1ea1932dc49e9c10a763a6a5a7e8b4b6687af808 |
| EVIDENCIA | 147_1 | CFE703B8CEFE8B299528ED71FF832B51010A3F5EAF1BCC309A408894406C79C6 |

Las rutas completas de los respaldos se encuentran
registradas en las evidencias locales.

El almacenamiento en TEMP no garantiza conservacion
permanente. Las evidencias deben preservarse antes de
la entrega definitiva.

Las huellas no sustituyen los archivos originales ni
permiten reconstruir su contenido.

## 17. Estado de cierre tecnico

El desarrollo funcional de Payments Service se encuentra
completado dentro del alcance individual evaluado.

La correccion INC-PAY-01 fue implementada, validada,
desplegada y consolidada.

El protocolo P08 permanece parcialmente demostrado,
con las limitaciones identificadas expresamente.

El comando 147.2 corresponde a la creacion del documento
tecnico y a la conservacion de los elementos protegidos.

La validacion documental definitiva corresponde al
comando 147.3.

Estado funcional: COMPLETADO EN EL ALCANCE EVALUADO.

Estado de INC-PAY-01: CERRADA.

Estado de P08: PARCIALMENTE DEMOSTRADO.

Estado documental: PENDIENTE DE VALIDACION FINAL 147.3.

El cierre individual no equivale al cierre integral de
la Evaluacion 3 ni a la aprobacion de todos sus criterios.
