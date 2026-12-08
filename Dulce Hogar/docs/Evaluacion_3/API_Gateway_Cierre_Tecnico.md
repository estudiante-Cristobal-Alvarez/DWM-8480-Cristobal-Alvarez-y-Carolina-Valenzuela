# API Gateway - Cierre tecnico

Proyecto Dulce Hogar - Evaluacion 3
Asignatura Desarrollo Web y Movil - DWM-8480

## 1. Objetivo y alcance

Consolidar la revision, correccion, despliegue y validacion
del API Gateway realizada entre los comandos 163 y 166.

El documento distingue pruebas aisladas, pruebas operacionales,
incidencias de evaluacion y limitaciones pendientes.

## 2. Linea base

Commit de referencia:

33301e662654f7bb64f3dcfe41022ae8aca4e219

Rama de trabajo: Cristobal.

La comparacion corresponde al arbol de trabajo actual respecto
del commit base. No representa un nuevo commit final.

## 3. Arquitectura

El API Gateway utiliza FastAPI, Strawberry GraphQL,
graphql-core, HTTPX y PyJWT.

El puerto publicado es 8100 y el puerto interno es 8000.

La interfaz GraphQL se encuentra en /graphql.

El Gateway recibe consultas, valida identidad cuando corresponde,
aplica controles GraphQL y realiza solicitudes HTTP internas
a Inventory, Orders y Clients.

Vault proporciona la clave utilizada para validar JWT.

Auth Service emite los JWT. El Gateway valida estos tokens;
no reemplaza el servicio de autenticacion.

Payments Service no se consulta directamente desde los
resolvers GraphQL examinados.

## 4. Situacion anterior a las correcciones

La revision inicial identifico oportunidades de mejora en:

- Validacion de la clave JWT recuperada desde Vault.
- Validacion de atributos de identidad.
- Interpretacion del encabezado Authorization.
- Manejo de indisponibilidad de Vault.
- Rechazo temprano de identidades invalidas.
- Comprobacion de secretos internos.
- Validacion de contratos HTTP y JSON.
- Correspondencia de identificadores recibidos.
- Manejo controlado de errores internos.
- Seleccion de operaciones GraphQL.
- Conteo de campos mediante fragmentos.

Estas observaciones corresponden al diagnostico de la
implementacion previa a las correcciones del Gateway.
No se atribuyen automaticamente todas al commit base.

## 5. Situacion final

La implementacion final incorpora:

- Validacion de la estructura y contenido de la clave JWT.
- Validacion de firma, expiracion y atributos requeridos.
- Validacion estricta de identidad.
- Interpretacion controlada de Bearer.
- Restriccion al rol cliente.
- Rechazo de identidades invalidas antes de consultar pedidos.
- Verificacion de secretos internos antes de solicitudes.
- Validacion de respuestas de servicios internos.
- Comprobacion de identificadores de pedidos y clientes.
- Comparacion normalizada del correo del propietario.
- Manejo controlado de respuestas HTTP y JSON invalidas.
- Validacion de productos y detalles de pedidos.
- Middleware HTTP para seleccion de operaciones GraphQL.
- Conteo de campos expandidos mediante fragmentos.

## 6. Autenticacion y Vault

El Gateway obtiene jwt_secret_key desde secret/data/auth.

El token de Vault es independiente del utilizado por Auth Service.

La evidencia 166 verifica lectura autorizada del secreto,
coincidencia de clave y denegacion de una lectura ajena.

Los JWT utilizan HS256 y requieren sub, correo, rol, iat y exp.

Los JWT sinteticos validos con rol cliente fueron aceptados.
Los roles admin y unknown, firmas invalidas y tokens expirados
fueron rechazados en las pruebas correspondientes.

No se almacenan tokens ni claves activas en este documento.

## 7. Autorizacion de pedidos

La autorizacion se basa en la identidad autenticada y la
correspondencia del correo con el cliente propietario.

El Gateway consulta Orders y posteriormente Clients para
comprobar la relacion de propiedad.

La validacion de identidad no equivale por si sola a comprobar
la existencia de un usuario registrado.

Las pruebas aisladas verificaron escenarios de propietario,
usuario ajeno, identificadores inconsistentes y secretos ausentes.

La evidencia 166 verifica cinco escenarios de denegacion
sobre el Gateway desplegado.

No se ha completado en este procedimiento una consulta real
de un pedido autenticado por su propietario.

## 8. Comunicacion interna

Las consultas de catalogo utilizan Inventory Service.

Las consultas protegidas de pedidos utilizan Orders y Clients.

El resumen de pedido puede consultar Inventory para recuperar
informacion de los productos asociados.

Las solicitudes internas emplean los encabezados de seguridad
correspondientes a cada servicio.

Se validan respuestas HTTP, estructuras JSON, tipos de datos
e identificadores antes de construir las respuestas GraphQL.

Los contratos fueron examinados mediante pruebas aisladas.
La compatibilidad operacional de catalogo y producto fue
confirmada en el comando 166.

## 9. Controles GraphQL

Operaciones expuestas:

- productos
- producto
- pedido
- resumenPedido

El limite configurado de campos es 50.

El conteo considera campos expandidos mediante fragmentos.

Se rechazan fragmentos ciclicos y documentos que superan
los limites implementados.

Se conserva el limite de profundidad configurado de 5.

La evidencia de profundidad procede de pruebas aisladas;
no representa una cobertura exhaustiva de introspeccion.

El middleware HTTP rechaza operaciones ambiguas y nombres
de operacion inexistentes.

Las operaciones nombradas validas A y B permanecen disponibles.

La correccion se verifico mediante GET y POST.

## 10. CORS

Se conservan los origenes locales autorizados del frontend.

Las pruebas operacionales verificaron respuestas publicas,
respuestas de error y solicitudes preflight.

Un origen externo no autorizado fue rechazado en preflight.

CORS no reemplaza la autenticacion ni la autorizacion.

## 11. Hallazgos y correcciones

Los registros historicos conservan las comprobaciones fallidas.

Las correcciones se aplicaron sobre archivos existentes.

Los comandos 165.2.1 y 165.2.2 consolidaron las mejoras de
identidad, comunicacion interna y limites GraphQL.

El comando 165.3.2 intento corregir la seleccion de operaciones
mediante una extension, pero produjo regresiones en operaciones
nombradas y no aplico el candidato.

El comando 165.3.3 implemento una alternativa mediante
middleware HTTP y aprobo 144 de 144 comprobaciones.

GW-G10 fue corregido y posteriormente validado en operacion.

OBS-GW-03 fue atendida mediante la restriccion al rol cliente,
coherente con los roles existentes examinados en SQLite.

OBS-GW-04 conserva el alcance de compatibilidad de contratos:
catalogo y producto reales verificados; pedido real autenticado
por propietario pendiente de regresion integral.

## 12. Incidencias de evaluacion

Se registraron falsos negativos y problemas instrumentales
durante la revision.

Entre ellos:

- Clasificacion de excepciones JWT esperadas.
- Interrupcion de ejecucion de pruebas extensas.
- Inspeccion de rutas incluidas de FastAPI.
- Diferencias de formato entre fuentes locales y desplegadas.

Las recuperaciones no eliminan las fallas originales.

Los contadores historicos representan comprobaciones ejecutadas,
no necesariamente escenarios funcionales independientes.

## 13. Despliegue operacional

El comando 166 reconstruyo exclusivamente la imagen del Gateway
y recreo exclusivamente su contenedor.

Resultado: 152/152 comprobaciones aprobadas.

PowerShell: 97/97.
Python: 55/55.
Interrupciones: 0.

Duracion: 15,62 segundos.

Los otros siete contenedores permanecieron conservados.

Las fuentes desplegadas coinciden exactamente con las huellas
SHA256 de main.py y graphql_limits.py.

La imagen anterior permanece respaldada mediante la etiqueta:

dulcehogar-gateway-respaldo:pre-166-20261207_201715_132

No fue necesario ejecutar una reversion.

## 14. Resultados operacionales

La evidencia 166 confirma:

- Lectura autorizada de Vault.
- Denegacion de lectura de un secreto ajeno.
- Validacion JWT.
- Cinco escenarios de acceso indebido a pedidos rechazados.
- Diez escenarios de seleccion de operaciones GET y POST.
- Limites de campos y fragmentos.
- Rechazo de sintaxis invalida.
- Rechazo de mutaciones no soportadas.
- Controles CORS.
- Catalogo real con dos productos.
- Consulta individual de producto real.
- Disponibilidad de los servicios comprobados.

Estas pruebas no constituyen una auditoria exhaustiva
ni una certificacion de seguridad para produccion.

## 15. Comparacion cuantitativa con el commit base

| Archivo | Lineas base | Lineas finales | Agregadas | Eliminadas |
|---|---:|---:|---:|---:|
| main.py | 448 | 715 | 444 | 177 |
| graphql_limits.py | 36 | 89 | 79 | 26 |
| __init__.py | 0 | 0 | 0 | 0 |

Huellas y objetos Git de referencia:

- Archivo: main.py
  - Blob Git base: c191a5fee3e53d8b93bf1b0bc36ddc77e94956bc
  - SHA256 final: 7E5572D4DC0F00C8C01CD8BEB4EBAB1E63C28F2A79B0B16EE0540985FC706C4B
- Archivo: graphql_limits.py
  - Blob Git base: 26eff637acaf4bbe48695a2bc8480b7774f32733
  - SHA256 final: 7686926C9C6C33232481E300C92198823BFE5E7D38A04D7EDDCF6BC69F534686
- Archivo: __init__.py
  - Blob Git base: e69de29bb2d1d6434b8b29ae775ad8c2e48c5391
  - SHA256 final: E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855

## 16. Estadisticas y trazabilidad

| Comando | Aprobadas | Totales | Fallidas | Metodo |
|---|---:|---:|---:|---|
| 163 | 88 | 88 | 0 | Contador general |
| 164.1 | 130 | 130 | 0 | Contador general |
| 164.2 | 138 | 156 | 18 | PowerShell y Python |
| 164.2.1 | N/D | N/D | N/D | Sin contador formal reconocido |
| 164.2.2 | 120 | 135 | 15 | PowerShell y Python |
| 164.3 | N/D | N/D | N/D | Sin contador formal reconocido |
| 164.3.1 | 31 | 31 | 0 | PowerShell y Python |
| 164.3.1.1 | 166 | 205 | 39 | PowerShell y Python |
| 164.4 | 140 | 145 | 5 | PowerShell y Python |
| 165.1 | 55 | 56 | 1 | Contador general |
| 165.1.1 | 90 | 90 | 0 | Contador general |
| 165.2.1 | 60 | 60 | 0 | PowerShell y Python |
| 165.2.2 | 68 | 68 | 0 | PowerShell y Python |
| 165.3 | 236 | 238 | 2 | Total explicito |
| 165.3.1 | 63 | 65 | 2 | Contador general |
| 165.3.2 | 24 | 27 | 3 | PowerShell y Python |
| 165.3.3 | 144 | 144 | 0 | Total explicito |
| 166 | 152 | 152 | 0 | Total explicito |

- Comprobaciones historicas aprobadas: 1705/1790.
- Comprobaciones historicas fallidas: 85.
- Porcentaje historico: 95.25 %.
- Recuperacion instrumental adicional: 47/47.
- Los registros sin contador reconocido se excluyen del acumulado.
- No se reclasifican automaticamente las fallas historicas.

### Registro de evidencias

- Comando 163
  - Archivo: DulceHogar_Comando_163_20261207_185743_651.txt
  - SHA256: C655E82E04BB08C7EA81A9A82A42B560BD047C82812C96534E888E422586868D
  - Verificacion: Calculada en comando 167
- Comando 164.1
  - Archivo: DulceHogar_Comando_164_1_20261207_192357_188.txt
  - SHA256: 48AB36F8494AD57135A520ED5C3B80BF287CE4098FDC04E49AA6014BE5F53E1D
  - Verificacion: Calculada en comando 167
- Comando 164.2
  - Archivo: DulceHogar_Comando_164_2_20261207_192810_697.txt
  - SHA256: 28C3F9C84FF6415656FA3A7ABB2D35D8E810876492342767F50548441E242B22
  - Verificacion: Contrastada con registro previo
- Comando 164.2.1
  - Archivo: DulceHogar_Comando_164_2_1_20261207_193118_748.txt
  - SHA256: 510CA7B7D23B72D2AAAFC3F08A93FAE7ACD4311235166B988FDDD7C17FB21004
  - Verificacion: Contrastada con registro previo
- Comando 164.2.2
  - Archivo: DulceHogar_Comando_164_2_2_20261207_193350_073.txt
  - SHA256: 419EA77DD7A0634BDC881FB1D97D7D1E511A883B2767B578030C5A2078A5A855
  - Verificacion: Contrastada con registro previo
- Comando 164.3
  - Archivo: DulceHogar_Comando_164_3_20261207_193627_532.txt
  - SHA256: DAD71EEB128F2FC170B20F4EEB3ECD1BB064EBBCBE0B3AC430C86829C1EC516F
  - Verificacion: Contrastada con registro previo
- Comando 164.3.1
  - Archivo: DulceHogar_Comando_164_3_1_20261207_194001_210.txt
  - SHA256: 68AAFC90A7E60929F570F1FD96ED3FF43190363EE351B36849E1D160F6250EAF
  - Verificacion: Contrastada con registro previo
- Comando 164.3.1.1
  - Archivo: DulceHogar_Comando_164_3_1_1_20261207_194337_746.txt
  - SHA256: 3BA1E47B5C057625AC666FCE75F85A9F4C08F5023539616B5C001E2A11C72C22
  - Verificacion: Contrastada con registro previo
- Comando 164.4
  - Archivo: DulceHogar_Comando_164_4_20261207_194718_095.txt
  - SHA256: 15311960A0B3A4824D694DE534B142D8DACC4FD8803C4D742FB7E79A06014269
  - Verificacion: Contrastada con registro previo
- Comando 165.1
  - Archivo: DulceHogar_Comando_165_1_20261207_195054_574.txt
  - SHA256: EA28568810036E4A194C21B92BD81167323CF2A4DCA07882C0BF63FFAF7B734A
  - Verificacion: Contrastada con registro previo
- Comando 165.1.1
  - Archivo: DulceHogar_Comando_165_1_1_20261207_195356_871.txt
  - SHA256: E0B45DE5C079690326E7A11B4126DD1D5C8947091B0E770959C97C7900E66C0D
  - Verificacion: Contrastada con registro previo
- Comando 165.2.1
  - Archivo: DulceHogar_Comando_165_2_1_20261207_195650_694.txt
  - SHA256: 6174EDC2251239D75606A0E690873CA7B1172FB0F7F05145597D981638954BD7
  - Verificacion: Contrastada con registro previo
- Comando 165.2.2
  - Archivo: DulceHogar_Comando_165_2_2_20261207_200024_285.txt
  - SHA256: 8A9E3E1F0CA79A302124F613FBC4453DDF80D873D4EB893831309DF1702FE1FC
  - Verificacion: Contrastada con registro previo
- Comando 165.3
  - Archivo: DulceHogar_Comando_165_3_20261207_200416_028.txt
  - SHA256: CE629600315C08101CA9E152738A2FFB114B77D8E5653FBD14D5A7BCC6852F55
  - Verificacion: Contrastada con registro previo
- Comando 165.3.1
  - Archivo: DulceHogar_Comando_165_3_1_20261207_200737_923.txt
  - SHA256: EC1DA05172374AF60F82AF9A19B308F1BB0E86F9CA992CA91C2FECEFA9CF9A8B
  - Verificacion: Calculada en comando 167
- Comando 165.3.2
  - Archivo: DulceHogar_Comando_165_3_2_20261207_201056_873.txt
  - SHA256: 6B798591BEFD3FF7615D41C412B7B8848A99B837EFC5C060D9966431EF5587B4
  - Verificacion: Contrastada con registro previo
- Comando 165.3.3
  - Archivo: DulceHogar_Comando_165_3_3_20261207_201353_090.txt
  - SHA256: 863EB1ACE087CA392C69C9F5B0F6ECA07C44173B0E912E62A5720613A03D9982
  - Verificacion: Contrastada con registro previo
- Comando 166
  - Archivo: DulceHogar_Comando_166_20261207_201715_132.txt
  - SHA256: BFAAE13B20BCE25DB38F76C4BF09BE850256307500AB371C7E7F15DEA1B58238
  - Verificacion: Contrastada con registro previo

- Recuperacion instrumental 164.3.1.1
  - Archivo: DulceHogar_Recuperacion_164_3_1_1_20261207_194337_455.txt
  - SHA256: 8C3F776B10D9B8EA66B11EEBC01337EB55556D0B32DE8AC7357C636A383D86ED

## 17. Integridad, reproducibilidad y limitaciones

El comando 167 verifica nuevamente las fuentes desplegadas,
la integridad logica de SQLite y los roles existentes.

El documento no contiene registros personales de usuarios.

Para reproducir el entorno deben conservarse las configuraciones
Docker Compose, las variables de entorno y las politicas Vault.

Vault opera en modo dev y sus secretos y politicas no persisten
tras detener el proceso.

La imagen anterior del Gateway permanece disponible como
alternativa de recuperacion local.

Limitaciones:

- No se prueba una reversion efectiva de la imagen respaldada.
- No se prueba una consulta real de pedido por su propietario.
- No se valida el transporte WebSocket ni las llamadas directas
  al esquema para el control de operaciones ambiguas.
- No se realiza una auditoria exhaustiva de seguridad.
- No se demuestra persistencia integral de todas las bases
  de datos mediante este procedimiento.
- No se inspecciono el contenido de STDERR del build y up
  del comando 166, cuyos codigos de salida fueron cero.
- La integracion con la interfaz frontend queda pendiente
  de su etapa correspondiente.
- Las evidencias historicas se encuentran en el directorio
  temporal de Windows y deben preservarse para la entrega.

## 18. Criterio de cierre tecnico

El alcance previsto del API Gateway comprende diagnostico,
correcciones, pruebas aisladas, despliegue, regresion
operacional y consolidacion documental.

El cierre queda condicionado al resultado final del comando 167
y a su evidencia de integridad.

Las limitaciones documentadas se mantienen para la etapa
de integracion y el informe final.

No se afirma que todos los escenarios posibles hayan sido
evaluados ni que el entorno este preparado para produccion.
