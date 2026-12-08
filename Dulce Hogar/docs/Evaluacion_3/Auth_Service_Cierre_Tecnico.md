# Auth Service - Cierre tecnico

**Proyecto:** Dulce Hogar\
**Asignatura:** Desarrollo Web y Movil (DWM-8480)\
**Evaluacion:** 3\
**Fecha:** 7 de diciembre de 2026\
**Rama de trabajo:** Cristobal\
**Estado:** validacion funcional completada; cierre documental pendiente del comando 158.3.

## 1. Resumen ejecutivo

Auth Service centraliza el registro y la autenticacion de usuarios.
La revision tecnica identifico 14 hallazgos iniciales, agrupados
en G01-G05, y tres hallazgos adicionales de seguridad, agrupados
en G06.

Los 17 hallazgos fueron corregidos y validados mediante pruebas
aisladas. La imagen candidata fue desplegada de forma controlada
y posteriormente verificada en el entorno operacional.

El trabajo funcional se concentro en services/auth/main.py.
No se incorporaron archivos nuevos de codigo para estas
correcciones.

## 2. Arquitectura y responsabilidades

Auth Service utiliza FastAPI, Pydantic, SQLAlchemy, SQLite,
pwdlib con Argon2, PyJWT y httpx.

Sus responsabilidades son:

- Validar los datos de registro y autenticacion.
- Almacenar usuarios y hashes de contrasenas.
- Verificar credenciales y estado de las cuentas.
- Obtener la clave de firma JWT desde Vault.
- Emitir tokens de acceso cuando corresponde.
- Gestionar errores sin revelar informacion sensible.

Flujo general:

Frontend -> Auth Service -> SQLite

Auth Service -> Vault -> clave de firma JWT

Auth Service -> JWT -> cliente autenticado

La implementacion frontend inspeccionada utiliza el puerto
8101 para comunicarse directamente con Auth Service.
La integracion completa con los restantes componentes
se evaluara posteriormente.

## 3. Comparacion con la linea base EV3

Commit de referencia:

33301e662654f7bb64f3dcfe41022ae8aca4e219

La comparacion siguiente se obtiene directamente del arbol Git
del commit de referencia y de los archivos locales finales.

| Archivo | Linea base EV3 | Version final | Diferencias de lineas |
|---|---|---:|---|
| main.py | 240 lineas | 406 | Adiciones: 203; eliminaciones: 37 |
| models.py | 42 lineas | 42 | Sin diferencias registradas por Git |
| database.py | 26 lineas | 26 | Sin diferencias registradas por Git |
| __init__.py | 0 lineas | 0 | Sin diferencias registradas por Git |

La ausencia de una fuente en la ruta comparada no implica
que no existiera una implementacion equivalente en otra ruta
del repositorio historico.

Las adiciones y eliminaciones corresponden a git diff --numstat.
No deben interpretarse como cantidad de funcionalidades.

## 4. Estado previo a las correcciones

Antes de las correcciones G01-G06, Auth Service ya contaba con:

- Registro y autenticacion.
- Persistencia SQLite.
- Hash de contrasenas.
- Emision de JWT.
- Lectura de secretos desde Vault.
- Configuracion CORS.
- Identificacion de usuarios activos e inactivos.

El diagnostico inicial encontro problemas relacionados con
validacion, tratamiento de errores, verificacion de credenciales
y consistencia de las transacciones.

SHA256 de main.py previo a las correcciones:

F7A1FCC8DA451C1285545ECA47811BE0D89AFB509DB77CCD71AABAA67D16B716

SHA256 posterior a G01-G05:

1E279C45DF06CEF6A4476F4195C5138265EE8F2565D1D3DBB7507F6E9EC7DA7B

SHA256 final posterior a G06:

9F4FE56BD502026526DBF8CB12BD03B1FE00E3E17B066DC53FAA776B01839BC6

## 5. Correcciones implementadas

| Grupo | Hallazgos | Correccion |
|---|---:|---|
| G01 | 5 | Validacion y normalizacion de entradas |
| G02 | 2 | Verificacion uniforme y tratamiento de hashes invalidos |
| G03 | 2 | Validacion de secretos obtenidos desde Vault |
| G04 | 2 | Consistencia de transacciones y rollback |
| G05 | 3 | Gestion de errores de persistencia y duplicados |
| G06 | 3 | Respuestas 422 sin reflejar datos sensibles |
| Total | 17 | Validados mediante pruebas aisladas |

### 5.1. G01 - Validacion de entradas

Se incorporaron restricciones de longitud, normalizacion
de nombres y correos y rechazo de campos adicionales.

El registro exige un nombre valido, correo con formato
admitido y contrasena de entre 8 y 128 caracteres.

La autenticacion exige correo valido y contrasena no vacia,
con longitud maxima de 128 caracteres.

### 5.2. G02 - Verificacion de credenciales

Se incorporo un hash ficticio para ejecutar una verificacion
tambien cuando el usuario no existe.

Las credenciales incorrectas y los usuarios inexistentes
reciben una respuesta 401 uniforme.

Los hashes invalidos reciben un tratamiento controlado.

Esta medida reduce diferencias en el trabajo de verificacion,
pero no constituye una certificacion de resistencia frente
a ataques de temporizacion.

### 5.3. G03 - Vault

La clave JWT debe ser una cadena no vacia.

Los errores de comunicacion, estructura o contenido del
secreto se gestionan mediante una respuesta controlada.

La clave y el token de Vault no se incluyen en las evidencias.

### 5.4. G04 - Transacciones

Se reorganizo la persistencia del registro utilizando flush,
construccion de respuesta y commit.

Se incorporo rollback ante errores para reducir inconsistencias
entre la respuesta HTTP y la persistencia.

### 5.5. G05 - Errores de persistencia

Se incorporo tratamiento de IntegrityError, SQLAlchemyError
y errores inesperados.

Los conflictos de correo duplicado se gestionan mediante 409
cuando corresponde. Otros fallos reciben respuestas controladas
sin exponer detalles internos.

### 5.6. G06 - Proteccion de respuestas de validacion

Se incorporo un manejador de RequestValidationError.

Las respuestas 422 conservan una estructura detail con
tipos, ubicaciones y mensajes controlados.

No reproducen contrasenas, valores originales, nombres
arbitrarios de campos adicionales ni contextos sensibles.

## 6. Contrato HTTP

| Ruta | Metodo | Respuestas relevantes |
|---|---|---|
| /health | GET | 200 |
| /register | POST | 201, 409, 422, 503 |
| /login | POST | 200, 401, 403, 422, 503 |

Las respuestas exitosas de registro no incluyen el hash
de la contrasena.

Los tokens se emiten solamente cuando se cumplen las
condiciones de autenticacion.

## 7. Seguridad y JWT

La implementacion utiliza JWT firmado mediante HS256,
con una duracion de 30 minutos (1800 segundos).

Los claims incluyen identificador de usuario, correo,
rol, fecha de emision y expiracion.

Las contrasenas se almacenan mediante hash Argon2,
no como texto plano.

Las cuentas inactivas no reciben tokens de acceso.

La configuracion CORS admite los origenes locales
autorizados para el frontend.

Estas medidas no sustituyen una auditoria de seguridad
integral ni una configuracion productiva con TLS.

## 8. Integracion con Vault

Auth Service utiliza las variables de entorno VAULT_ADDR
y VAULT_TOKEN.

El secreto se obtiene mediante:

GET /v1/secret/data/auth

Campo requerido: jwt_secret_key.

La verificacion operacional acredito acceso a Vault
con respuesta HTTP 200 y una clave valida no vacia.

Vault funciona externamente al conjunto de contenedores
revisado. En modo desarrollo, sus datos no persisten
tras finalizar el proceso.

La revision integral de Vault se realiza en una etapa
posterior.

## 9. Persistencia SQLite

La base operacional se encuentra en:

services/auth/auth.db

Ruta dentro del contenedor:

/app/services/auth/auth.db

La base contiene nueve usuarios historicos, seis columnas
y dos indices, segun las verificaciones realizadas.

Columnas:

- id
- nombre
- correo
- password_hash
- rol
- activo

Las verificaciones de integridad y claves foraneas
fueron satisfactorias.

Huella logica utilizada en las verificaciones finales:

F080DE92E02A2477935394977D2CC36FC8439211CFC26B984297807E1192D1E3

La huella logica corresponde a una serializacion
determinista del esquema y los datos, no a la huella
fisica del archivo SQLite operacional.

## 10. Pruebas aisladas

El comando 155.1 identifico 47 escenarios originales:
33 conformes y 14 hallazgos.

El comando 156 detecto tres hallazgos adicionales
relacionados con respuestas de validacion.

El comando 156.2 acredito:

- 17/17 hallazgos corregidos.
- 47/47 escenarios originales aprobados.
- 33/33 regresiones originales conservadas.
- 34/34 pruebas adicionales aprobadas.
- 14/14 escenarios de seguridad G06 aprobados.
- 65/65 comprobaciones PowerShell.
- 117/117 comprobaciones Python.
- 182/182 comprobaciones combinadas.
- 67 solicitudes ASGI aisladas.
- 14 consultas simuladas a Vault.

Las pruebas utilizaron datos sinteticos y mecanismos
aislados, sin modificar la base operacional.

## 11. Imagen candidata y despliegue

La imagen candidata se construyo y verifico mediante
el comando 157.2.1.

Identificador de imagen candidata:

sha256:b838649e85f2a33de0a035b2c1c79ff1e4f7f5d9309fa7edce203f2cd6736286

Etiqueta candidata:

dulcehogar-auth-candidato:ev3-1572

El despliegue controlado se realizo mediante 157.3.2.

Resultado:

- 151/151 comprobaciones PowerShell.
- 38/38 comprobaciones Python.
- 189/189 comprobaciones combinadas.
- 7/7 restantes contenedores conservados.
- Fuentes desplegadas verificadas.
- Persistencia y acceso a Vault comprobados.

Puerto publicado de Auth Service: 8101.
Puerto interno: 8001.

## 12. Verificacion operacional

El comando 157.4 acredito:

- 130/130 comprobaciones PowerShell.
- 133/133 comprobaciones Python.
- 263/263 comprobaciones combinadas.
- 31 solicitudes HTTP operacionales.
- 3 respuestas HTTP 200.
- 25 respuestas HTTP 422.
- 3 respuestas HTTP 401.
- 4/4 fuentes desplegadas verificadas.
- 9/9 usuarios historicos conservados.
- 8/8 contenedores conservados durante la verificacion.
- Huella logica SQLite conservada.
- Acceso real a Vault verificado.

Las solicitudes operacionales no incluyeron registros
exitosos ni autenticaciones exitosas con cuentas reales.

Las pruebas exitosas de registro y emision JWT se
realizaron en aislamiento.

## 13. Respaldo y reversion

Se preparo un respaldo SQLite previo al despliegue.

SHA256 fisico del respaldo:

CF225235CFDBE7D650C08F0B6E9CCE5C1433AB38F75EF153FD609A879927128F

Tamano registrado: 16384 bytes.

Imagen anterior:

sha256:df1513405306844823012db5e475372e03a58dd62206d0e9fcacbdc5dbaf8bdd

Etiqueta de reversion:

dulcehogar-auth-reversion:ev3-1571

La reversion requiere autorizacion, verificacion del
respaldo y comprobacion de las etiquetas de imagen.

El procedimiento previsto consiste en reasignar la
etiqueta operacional a la imagen de reversion y
recrear exclusivamente Auth Service.

La restauracion de SQLite solo debe considerarse
si existe una necesidad acreditada, evitando perder
datos posteriores al respaldo.

La reversion operacional no fue ejecutada.

## 14. Incidencias tecnicas

| Incidencia | Descripcion | Tratamiento |
|---|---|---|
| INC-AUTH-01 | Contexto de ejecucion y codificacion | Recuperado |
| INC-AUTH-02 | Ruta incorrecta de API Gateway | Corregido |
| INC-AUTH-03 | Deteccion incorrecta de BOM UTF-8 | Corregido |
| INC-AUTH-04 | Transporte de argumentos Docker | Recuperado |
| INC-AUTH-05 | Acceso fisico a SQLite bloqueado | Recuperado |
| INC-AUTH-06 | Salida asincrona PowerShell no suprimida | Recuperado |
| INC-AUTH-07 | Interrupcion del procedimiento documental | Registrado |
| INC-AUTH-08 | Formatos heterogeneos de contadores y recuperacion de referencias | Recopilacion recuperada |
| INC-AUTH-09 | Advertencia Git interpretada como error por PowerShell | Captura separada de stdout y stderr |

Los fallos de procedimiento documental no demuestran
por si mismos defectos del microservicio desplegado.

Los tres hallazgos funcionales G06 detectados durante
las pruebas fueron corregidos y posteriormente validados.

## 15. Estadisticas historicas

| Comando | Aprobadas | Totales | Fallidas |
|---|---:|---:|---:|
| 155.1 | 68 | 68 | 0 |
| 155.2.1 | 32 | 32 | 0 |
| 155.2.2 | 53 | 53 | 0 |
| 156 | 140 | 145 | 5 |
| 156.1 | 31 | 32 | 1 |
| 156.1.1 | 33 | 34 | 1 |
| 156.1.2 | 175 | 175 | 0 |
| 156.2 | 182 | 182 | 0 |
| 157.1 | 44 | 45 | 1 |
| 157.1.1 | 214 | 214 | 0 |
| 157.2 | 45 | 47 | 2 |
| 157.2.1 | 348 | 348 | 0 |
| 157.3.1 | 135 | 135 | 0 |
| 157.3.2 | 189 | 189 | 0 |
| 157.4 | 263 | 263 | 0 |
| 158.1 | 57 | 61 | 4 |
| 158.1.1 | 45 | 47 | 2 |
| 158.1.2 | 315 | 315 | 0 |
| 158.2 | 308 | 312 | 4 |
| 158.2.1 | 500 | 504 | 4 |
| 158.2.2 | 121 | 122 | 1 |
| 158.2.3 | 29 | 29 | 0 |
| Total | 3327 | 3352 | 25 |

Porcentaje historico contabilizado: 99,25 %.

El comando 158.2.3 obtuvo 29/29 controles aprobados,
pero se interrumpio por una advertencia de Git.
La interrupcion no fue contabilizada como control
fallido y se registra separadamente en INC-AUTH-09.

La tabla corresponde a la reconstruccion documental
de los contadores hasta 158.2.3.

Incluye controles funcionales, controles de integridad,
diagnosticos y procedimientos documentales.

No representa 3323 casos funcionales independientes.

Los comandos compuestos incluyen sus respectivas
etapas de preparacion, diagnostico, recuperacion
y verificacion cuando corresponde.

El comando 158.2.2.1 recupero 27/27 evidencias sin
incidencias registradas, pero no utilizo un contador
formal de comprobaciones.

La reextraccion automatica original no se completo.
Los valores se reconstruyeron a partir de los
encabezados recuperados y los criterios historicos
de contabilizacion.

## 16. Evidencias y trazabilidad

Las siguientes evidencias fueron verificadas mediante
SHA256 durante la elaboracion documental.

| Evidencia | SHA256 |
|---|---|
| DulceHogar_Comando_155_1.txt | 40BE3A751E6F2AC875EFA31E046C0EB0342F21465893868B4AFA9AEC6192A460 |
| DulceHogar_Comando_155_2_1.txt | 5542C029393C3D406FE125ACB2C44411FEEE40C5A9476C4CFC2BE944E009F18F |
| DulceHogar_Comando_155_2_2_20261207_151651_865.txt | 282B0E3C839E458D13E32FDF00E9D44E21DE70864CDA8310D40F6A23B51ED731 |
| DulceHogar_Comando_156_20261207_152035_555.txt | D16B9DA6C70DF3E7FB1DB202762DD9661FF6F6FBE762DA36942C7DFD5E0ADCDC |
| DulceHogar_Comando_156_1_20261207_152428_104.txt | F82BBC5D29E4C40D1AF2569B2C10599755043765F26BEFF9D196F7F5D36813F2 |
| DulceHogar_Comando_156_1_1_20261207_152722_799.txt | 45AB254F30C5BDA1B9739F54D2547339258F685109BE68A918A0F3E7E1E9499E |
| DulceHogar_Comando_156_1_2_20261207_153053_534.txt | 7305B347E5A99F21FF52BFA664FD3DCC7FF98BF18A0F639A3B32FD70487F6258 |
| DulceHogar_Comando_156_2_20261207_153437_768.txt | 2DE7C56173660AD4277E96EE3EAB3DDD5765E32FE46C100AFA0E1A385BB9426C |
| DulceHogar_Comando_157_1_20261207_153752_522.txt | 5D19099451AE524E2543E4FDD8462B9A49C9BF0304EAA1170FA8FD79300A135D |
| DulceHogar_Diagnostico_157_1_1_20261207_153945_545.txt | D8D09E961CB97E9F0F4A2D4B1ABBF3D3654FC7BE745CEA6949B6AE85CC9181DB |
| DulceHogar_Comando_157_1_1_20261207_153946_205.txt | C72FBB26910B6847C37F9C5EC1418754F6ADE32A7F158E27CE752B2487F92F49 |
| DulceHogar_Comando_157_2_20261207_154325_484.txt | 2C20830B7651C928C025FF4585857969E52E08F6A8C451E295A94B9C0DB16AB0 |
| DulceHogar_Diagnostico_157_2_1_20261207_155157_684.txt | C519ED075250876D482C45A09C591AD93C6337E0C8778E55774D8B6FAA32F9F9 |
| DulceHogar_Comando_157_2_1_20261207_155158_291.txt | 057A7B73789290ECA0E8B4E6A30ED3CF3A60E93A8C493BA1FE30C4FCF1340347 |
| DulceHogar_Comando_157_3_1_20261207_164658_120.txt | 7CABD19860DE89D4CDE66C5CA9DFFA215EB05ABF2DFC1C2B4056B157E3E4E428 |
| DulceHogar_Comando_157_3_2_20261207_165051_621.txt | BCFF83530D5702897AE6E5132D8F829A4FCD36FEC221F58EA2BFD3B575B0B09E |
| DulceHogar_Comando_157_4_20261207_165512_585.txt | 54D89BCC093A1A779EEE142E13CE4FA61569747929575FBFF744D668496DE4EE |
| DulceHogar_Comando_158_1_20261207_165910_761.txt | D5F011ED5FD4D5EF44E3850BDD095CB64B48C7DDA0EE3749E16DF0FFC3F30C28 |
| DulceHogar_Diagnostico_158_1_1_20261207_170241_688.txt | 91F655C3C2EC80E4B5BC22F46B24B1FA37FFF46630F7FF596D7743346BCB993C |
| DulceHogar_Comando_158_1_2_20261207_170450_484.txt | F08EBC713A2A14A48FB9263AD4CC1E51B4CD92B053901BBBA223D2ABAD2FE5C6 |
| DulceHogar_Comando_158_2_1_20261207_171157_959.txt | 5A4A44E66849C636618F7FDC12FAC0533F00A98F8B5A33176BFC040D0FAA8D65 |
| DulceHogar_Comando_158_2_20261207_170908_255.txt | F14E284E1569A15B3B77B3089F8A91C9538869B5D914F67EB930B193290BF4E9 |
| DulceHogar_Diagnostico_158_2_2_20261207_171409_224.txt | 3AB39241DD0D482A60C3C14633693C487A7092F78D73DDFF36B2F82D296FF2AD |
| DulceHogar_Preparacion_158_1_2_20261207_170449_649.txt | D9ADFFBBD95F8185D992CDD4FE5C364CDE36B078661523A37FBB43F1E4670691 |
| DulceHogar_Preparacion_158_2_1_20261207_171156_988.txt | 443726F18F60F3AA133523881A97AAC3A51ACC9CDD2FA11C4EE299E5532677C8 |
| DulceHogar_Verificacion_158_1_2_20261207_170449_649.txt | 9997410F2F0759C0F4379C11575966ED32CFC0A40F0C762FC1E8E1F7C56321C9 |
| DulceHogar_Verificacion_158_2_1_20261207_171156_988.txt | 6BCA4E5C10D81B82658920068EF37932EE4AA31F396483A4765390D52F675362 |
| DulceHogar_Diagnostico_158_2_2_1_20261207_171613_251.txt | C0414A8240260048F11C6E8EF4E3D3BEEB9B3A12A028790D99A93B4715AFC04D |
| DulceHogar_Comando_158_2_3_20261207_171957_596.txt | 3B1C9A8FFCE42FC0EEB022600297E80A984F0CC40BAB03B8313953F2577CA515 |

Los archivos originales se encuentran en el directorio
temporal del equipo utilizado para las pruebas.

La conservacion permanente de estas evidencias debera
considerarse al preparar la entrega final.

No se incluyen tokens, contrasenas ni claves JWT.

## 17. Limitaciones y actividades pendientes

- No se realizaron pruebas reales de concurrencia.
- No se certifico resistencia a ataques de temporizacion.
- No se ejecuto una reversion operacional.
- No se realizo una auditoria completa de capas de imagen.
- No se realizaron registros exitosos en SQLite operacional.
- No se realizaron autenticaciones exitosas con cuentas reales.
- Las pruebas aisladas utilizaron Vault simulado.
- El acceso real a Vault fue verificado por separado.
- La integracion completa frontend-backend sigue pendiente.
- La revision integral de Vault, API Gateway y Docker
  corresponde a etapas posteriores.
- Las evidencias temporales deben conservarse para la entrega.

## 18. Conclusion

Auth Service cuenta con las correcciones G01-G06
implementadas, verificadas en aislamiento y desplegadas.

Las comprobaciones operacionales realizadas acreditan
el funcionamiento de las rutas evaluadas, la conservacion
de usuarios y la comunicacion con Vault.

El componente queda preparado para su cierre tecnico
definitivo mediante el comando 158.3, sin perjuicio
de las limitaciones y pruebas de integracion pendientes.
