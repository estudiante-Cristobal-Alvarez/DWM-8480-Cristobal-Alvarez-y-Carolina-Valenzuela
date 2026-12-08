# Dulce Hogar - Evaluacion 3

# Clients Service - Cierre Tecnico

## 1. Objetivo y alcance

Documentar la evolucion, correcciones, validaciones y despliegue
individual de Clients Service en la Evaluacion 3 del proyecto
Dulce Hogar, correspondiente a Desarrollo Web y Movil (DWM-8480).

El cierre comprende el funcionamiento individual del microservicio.
No constituye una certificacion de la integracion completa entre
frontend, Gateway, Auth, Orders y Clients.

Fecha de consolidacion: 2026-12-07.

## 2. Comparacion con la linea base EV3

Commit de referencia:

33301e662654f7bb64f3dcfe41022ae8aca4e219

Rama de trabajo: Cristobal.

La comparacion corresponde al contenido del directorio de trabajo
respecto del commit base. La version corregida aun no se identifica
mediante un nuevo commit.

| Archivo | Lineas base | Lineas actuales | Diferencia | Estado |
|---|---:|---:|---:|---|
| main.py | 216 | 330 | +114 | Modificado |
| models.py | 35 | 35 | 0 | Conservado |
| database.py | 26 | 26 | 0 | Conservado |
| __init__.py | 0 | 0 | 0 | Conservado |
| Total | 277 | 391 | +114 | |

Git numstat:

- 159 lineas agregadas.
- 45 lineas eliminadas.
- Incremento neto de 114 lineas.
- Un archivo Python modificado.
- Tres archivos Python con contenido normalizado identico.
- Ninguna fuente Python nueva dentro de Clients Service.

Las diferencias LF/CRLF fueron consideradas durante la comparacion
sin modificar archivos ni configuracion de Git.

### 2.1. Antes y despues funcional

| Aspecto | Linea base EV3 | Version corregida |
|---|---|---|
| Correo | Normalizacion parcial en busqueda | Normalizacion centralizada |
| Nombre | Limites de longitud | Limpieza previa y limites de longitud |
| Campos adicionales | Sin prohibicion explicita | extra="forbid" |
| Valores nulos | Sin control especifico en actualizacion | Rechazo explicito para nombre y correo |
| Identificadores | Enteros sin limites explicitos | Rango positivo hasta 2147483647 |
| Duplicados | Restriccion de persistencia | Comprobacion normalizada previa y restriccion |
| Ambiguedad | Primera coincidencia | Conflicto HTTP 409 |
| Persistencia | Manejo limitado de IntegrityError | Manejo centralizado de SQLAlchemyError |
| Rollback | Manejo limitado | Recuperacion centralizada |
| Respuesta | Refresh posterior al commit | Flush y validacion antes del commit |
| Seguridad interna | Existente | Conservada y validada |
| Modelo y conexion | Existentes | Conservados |

## 3. Arquitectura y responsabilidades

Clients Service es un microservicio HTTP implementado mediante
FastAPI, Pydantic, SQLAlchemy y SQLite.

Responsabilidades:

- Registrar clientes.
- Consultar clientes.
- Buscar clientes mediante correo electronico.
- Consultar clientes por identificador.
- Actualizar informacion de clientes.
- Validar solicitudes comerciales.
- Proteger las operaciones mediante credenciales internas.
- Gestionar errores de persistencia.

Organizacion:

- main.py: API, contratos, validaciones y operaciones.
- models.py: modelo de persistencia Cliente.
- database.py: conexion, sesiones y configuracion de persistencia.
- __init__.py: identificacion del paquete Python.

Despliegue individual mediante Docker Compose.

Puerto HTTP interno: 9003.
Puerto publicado en el equipo anfitrion: 9103.

## 4. Funcionalidades implementadas

### 4.1. Normalizacion de correo

La funcion normalizar_correo centraliza la eliminacion de espacios
externos, conversion mediante casefold y validacion de longitud
entre 1 y 150 caracteres.

### 4.2. Validacion de solicitudes

ClienteCrear, ClienteActualizar y ClienteBuscarPorCorreo rechazan
campos adicionales mediante ConfigDict(extra="forbid").

Los nombres se limpian antes de validar su longitud.

La actualizacion distingue campos omitidos de campos enviados
explicitamente con valor nulo.

Nombre y correo no admiten valores nulos explicitos en actualizacion.

Los identificadores se limitan al rango de 1 a 2147483647.

### 4.3. Duplicados y ambiguedad

buscar_por_correo_normalizado compara correos normalizados.

Durante una actualizacion puede excluir el identificador del cliente
que esta siendo modificado.

La existencia de multiples coincidencias normalizadas produce
HTTP 409 en lugar de seleccionar arbitrariamente un cliente.

La creacion y actualizacion verifican duplicados antes de persistir.

### 4.4. Recuperacion de persistencia

error_persistencia centraliza el tratamiento de errores SQLAlchemy.

La funcion intenta ejecutar rollback y diferencia conflictos
de unicidad del correo de otros errores de persistencia.

Los errores no recuperables se representan mediante HTTP 503.

### 4.5. Construccion de respuestas

La creacion y actualizacion ejecutan flush y construyen
ClienteRespuesta antes del commit.

Este orden reduce el riesgo de confirmar una transaccion antes
de detectar problemas en la construccion de la respuesta.

No constituye una garantia absoluta frente a fallos posteriores
al commit o a interrupciones externas.

## 5. Contratos HTTP

Las rutas siguientes fueron extraidas de las declaraciones
del archivo main.py verificado:

| Metodo | Ruta | Alcance |
|---|---|---|
| GET | /health | Comprobacion de salud |
| GET | /clients | Operacion comercial protegida |
| POST | /clients/buscar-por-correo | Operacion comercial protegida |
| GET | /clients/{client_id} | Operacion comercial protegida |
| POST | /clients | Operacion comercial protegida |
| PUT | /clients/{client_id} | Operacion comercial protegida |

La ruta de salud se distingue de las cinco rutas comerciales.

### Codigos HTTP relevantes

| Codigo | Significado |
|---|---|
| 200 | Consulta o actualizacion satisfactoria, segun contrato |
| 201 | Creacion satisfactoria |
| 403 | Credencial interna rechazada |
| 404 | Cliente no encontrado |
| 409 | Correo duplicado o coincidencia ambigua |
| 422 | Solicitud invalida |
| 503 | Error de persistencia o recuperacion |

La tabla describe el contrato implementado. No implica que todos
los codigos hayan sido provocados en la base operacional.

## 6. Seguridad interna

La dependencia verificar_credencial_interna se conserva respecto
de la linea base EV3.

Las cinco rutas comerciales fueron verificadas operacionalmente.

El comando 152.4 registro:

- Cinco de cinco rutas comerciales protegidas.
- Quince de quince rechazos HTTP 403.
- Diez rechazos de validacion HTTP 422.

No se incorporan valores de secretos, tokens ni credenciales
en este documento.

La seguridad interna de Clients no sustituye la autenticacion
de usuarios finales ni la validacion integral del Gateway.

## 7. Persistencia SQLite

Se conservaron models.py y database.py.

La base operacional mantuvo los tres clientes historicos.

Resultados registrados en 152.4:

- Tres de tres clientes historicos conservados.
- Tres de tres fuentes funcionales desplegadas coincidentes.
- Persistencia SQLite conservada.
- Integridad SQLite satisfactoria segun evidencia operacional.

Las pruebas funcionales de escritura y rollback se realizaron
en escenarios aislados.

No se realizaron escrituras comerciales exitosas sobre la base
operacional durante la validacion ampliada.

## 8. Despliegue y reversion

El comando 152.1 preparo un respaldo SQLite y mecanismos de
reversion antes del despliegue.

El comando 152.2 construyo y valido una imagen candidata.

El comando 152.3 realizo el despliegue individual controlado.

El comando 152.4 verifico el servicio desplegado.

Imagen operacional:

- backenddulcehogar-clients

Imagenes de apoyo registradas:

- dulcehogar-clients-candidato:ev3-1522
- dulcehogar-clients-reversion:ev3-1521

La reversion operacional fue preparada, pero no ejecutada
como parte del despliegue satisfactorio.

No debe confundirse el rollback de una transaccion SQLAlchemy
con la reversion de una imagen Docker.

## 9. Pruebas funcionales aisladas

Comando 151.2:

- PowerShell: 124/124 comprobaciones aprobadas.
- Python: 152/152 comprobaciones aprobadas.
- Total: 276/276 comprobaciones aprobadas.
- Solicitudes ASGI aisladas: 97.
- Solicitudes HTTP de escritura operacionales: 0.
- G01, G02 y G03 validados en aislamiento.
- Persistencia y rollback validados en los escenarios ejecutados.

Comando 152.2:

- 174/174 comprobaciones aprobadas.
- Seis solicitudes ASGI aisladas.
- Cinco de cinco solicitudes no autorizadas rechazadas.

## 10. Validacion operacional

Comando 152.4:

| Indicador | Resultado |
|---|---:|
| Comprobaciones PowerShell | 159/159 |
| Comprobaciones Python | 68/68 |
| Total | 227/227 |
| Solicitudes HTTP | 33 |
| Rechazos HTTP 403 | 15 |
| Rechazos HTTP 422 | 10 |
| Respuestas HTTP 200 | 7 |
| Respuestas HTTP 404 | 1 |
| Consultas autorizadas | 5 |
| Rutas comerciales protegidas | 5/5 |
| Fuentes desplegadas coincidentes | 3/3 |
| Clientes historicos conservados | 3/3 |
| Archivos protegidos | 84/84 |
| Contenedores conservados | 8/8 |
| Imagenes conservadas | 3/3 |
| Entradas Git conservadas | 54/54 |

Las consultas autorizadas constituyen una categoria de pruebas,
no una cantidad adicional que deba sumarse a las respuestas HTTP.

## 11. Historial de comandos

| Comando | Resultado | Alcance |
|---|---|---|
| 150 | 88/88 | Recopilacion y diagnostico |
| 151.1 | 28/29 | Revision inicial con incidencia |
| 151.1.1 | 135/135 | Recuperacion e implementacion |
| 151.2 | 276/276 | Pruebas aisladas |
| 152.1 | 152/152 | Respaldo y preparacion |
| 152.2 | 174/174 | Imagen candidata |
| 152.3 | 191/191 | Despliegue individual |
| 152.4 | 227/227 | Validacion operacional |
| 153.1 | Interrumpido | Consolidacion inicial |
| 153.1.1 | 73/74 | Correccion de rutas y contadores |
| 153.1.2 | 120/120 | Consolidacion y comparacion |

Los resultados historicos se conservan sin sustituir los registros
originales por los resultados de comandos posteriores.

Las comprobaciones de distintos comandos pueden superponerse.
Por ello, no se interpretan como casos funcionales independientes.

## 12. Hallazgos e incidencias

### 12.1. Hallazgos funcionales

| Hallazgo | Implementacion | Validacion |
|---|---|---|
| G01 | Implementado | Validado en aislamiento |
| G02 | Implementado | Validado en aislamiento |
| G03 | Implementado | Validado en aislamiento |

Fuentes: comandos 151.1.1 y 151.2.

Los marcadores historicos acreditan implementacion y validacion.

La correspondencia descriptiva individual entre G01, G02 y G03
y cada cambio de codigo requiere contraste con los antecedentes
originales. No se asignan descripciones por inferencia.

### 12.2. Incidencias de ejecucion

- INC-CLI-01: incidencia historica de 151.1, recuperada en 151.1.1.
- INC-CLI-02: resolucion incorrecta de rutas.
- INC-CLI-03: contadores PowerShell incorrectos.
- INC-CLI-04: tratamiento incorrecto de stderr.

INC-CLI-02, INC-CLI-03 e INC-CLI-04 fueron declaradas resueltas
en el comando 153.1.2.

La advertencia Git sobre LF/CRLF fue registrada sin considerarla
un fallo cuando el codigo de salida fue cero.

## 13. Limitaciones pendientes

- Integracion efectiva frontend-backend pendiente.
- Integracion efectiva con Auth, Orders y Gateway pendiente.
- Validacion integral de Vault fuera del alcance de este cierre.
- Escrituras comerciales exitosas sobre SQLite operacional
  no ejecutadas en la validacion ampliada.
- Busqueda operacional exitosa por correo no acreditada
  por el comando 152.4.
- Algunos cuerpos invalidos contienen varias causas de rechazo;
  no todos permiten atribuir HTTP 422 exclusivamente al campo extra.
- Reversion Docker operacional preparada, pero no ejecutada.
- Las comprobaciones aisladas no certifican todos los escenarios
  posibles de concurrencia, fallos o recuperacion.

### Observaciones tecnicas no bloqueantes para el cierre individual

La busqueda normalizada utiliza una consulta seguida de comparacion
en Python. Su coste puede aumentar con el volumen de clientes.

La comprobacion previa de duplicados no demuestra por si sola
unicidad normalizada atomica bajo concurrencia.

El manejo de errores de unicidad depende del mensaje SQLite
identificado por la implementacion actual.

Estas observaciones deben considerarse durante futuras mejoras
y no se presentan como escenarios ya corregidos o certificados.

## 14. Reproducibilidad

Entorno de validacion:

- Windows 11.
- PowerShell.
- Git.
- Docker Compose.
- Clients Service publicado en el puerto 9103.

Desde el directorio Backend Dulce Hogar:

```powershell
docker compose ps
Invoke-RestMethod -Uri "http://localhost:9103/health"
```

Estas consultas permiten revisar el estado del despliegue sin
realizar escrituras comerciales.

Desde la raiz del repositorio:

```powershell
git rev-parse HEAD
git status --porcelain=v1
git diff --numstat 33301e6 -- "Dulce Hogar/Backend Dulce Hogar/services/clients"
```

Para repetir las pruebas comerciales protegidas se deben utilizar
las credenciales autorizadas del entorno correspondiente.

Las pruebas de escritura deben realizarse primero en aislamiento.

## 15. Referencias de integridad

Las siguientes huellas SHA256 identifican las evidencias historicas.

Los archivos de evidencia se mantienen localmente en el directorio
temporal utilizado durante las validaciones.

Su conservacion definitiva debe considerarse antes de la entrega.

| Comando | SHA256 |
|---|---|
| 150 | 05BD548091663640C65679EE7C92AED09158D888760987090F17DB6642FAC75E |
| 151.1 | 091EC64BC434E730EA2BCCC5DCF690C0925C0565B069F5ABF24BDAA7376E1970 |
| 151.1.1 | E187C47E768E7E4B4C6696747A29B784D50F7320246129095E7F7E920D6777E0 |
| 151.2 | A8AB34D2E739594F9A05B3F3000BB862B4E719290AB50BAF7DFD40777178090E |
| 152.1 | 87B1F9CF9F9D681394CC05A47E0D672CA79FAFAFEB2CA1DBA54314839481F636 |
| 152.2 | 5A7C88C489BF794E72CD961B8F4DBF09E8714E36FAA3987420641AB8F8EA0D13 |
| 152.3 | D2CB84A6FDE8C3ABE310416934D149FAAE6C2B8858EE9B5E0AD21947961868A1 |
| 152.4 | 2D23E73FCFBDC7DC8F25D775DB0D44505117BD578BE4F2E2E0669B38D888E21A |
| 153.1 | 4A3CC88E99D14348DD7139676C73FAAAE26948225B114A65473A9C3F41F659A9 |
| 153.1.1 | E926E3B6A60B54907CDA365B7E7A1838F360B9290BE5D87032092D7DEFE04425 |
| 153.1.2 | 5AB6604C2571A905FF549A389863E40FBC32FEFA0BAC7F04B3CEEABAB164B7B4 |

### Respaldo SQLite

Archivo: clients_pre_despliegue.sqlite

SHA256:

6B7C6D01690B9CB4A826A943C90998D375184E7EB69E32F2821E3E31E89BADEE

El respaldo contiene datos operacionales y no debe incorporarse
automaticamente al repositorio publico.

## 16. Inventario de fuentes verificadas

Directorio:

Dulce Hogar/Backend Dulce Hogar/services/clients

| Archivo | SHA256 |
|---|---|
| main.py | 34975E5198ABDB2682CB75B70D934DC0F2B517074C08AF69D87F1185E8CBE4AF |
| models.py | 53F3789A278CCABA429AD8EE1DA01C16029BF4907B80F5C76DD442D92EF34642 |
| database.py | 3078F013C86A78A51B3E70AD3E467298E738572001F0659AF3EE79221622E822 |
| __init__.py | E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855 |

## 17. Estado de cierre tecnico

- Correcciones funcionales: implementadas.
- Pruebas funcionales aisladas: aprobadas.
- Despliegue individual: aprobado.
- Validacion operacional ampliada: aprobada.
- Persistencia historica: conservada.
- Comparacion con linea base EV3: aprobada.
- Consolidacion de evidencias: aprobada.
- Documento tecnico: generado mediante comando 153.2.
- Validacion documental definitiva: pendiente de comando 153.3.
- Integracion completa del sistema: pendiente.

El cierre individual definitivo queda condicionado a la
validacion documental del comando 153.3.
