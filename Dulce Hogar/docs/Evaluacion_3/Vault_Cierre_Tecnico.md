# Vault - Cierre técnico

**Proyecto:** Dulce Hogar\
**Asignatura:** Desarrollo Web y Móvil (DWM-8480)\
**Evaluación:** 3\
**Fecha:** 7 de diciembre de 2026\
**Estado:** Corrección operacional verificada. Cierre documental pendiente de validación 162.4.

## 1. Identificación y objetivo

Vault administra el secreto JWT utilizado por Auth Service y API Gateway.

El objetivo de esta revisión fue verificar su configuración, las políticas de acceso, la gestión de credenciales y la conservación de la disponibilidad del backend.

La intervención comprendió los comandos 159 a 162.2. El comando 162.3 consolida sus resultados sin modificar código funcional.

## 2. Alcance técnico

Se evaluaron:

- Vault local y su estado de disponibilidad.
- Políticas auth-policy y gateway-policy.
- Acceso al motor KV versión 2.
- Configuración de Docker Compose.
- Credenciales de Auth y Gateway.
- Separación y revocación de tokens.
- Conservación del secreto JWT.
- Persistencia SQLite de Auth.
- Disponibilidad de los servicios.
- Integridad de archivos y evidencias.

No constituye una auditoría exhaustiva de seguridad, infraestructura productiva ni integración funcional completa.

## 3. Entorno de ejecución

| Componente | Configuración |
|---|---|
| Sistema operativo | Windows 11 Home Single Language, 64 bits |
| PowerShell | 5.1 |
| Vault | 2.2.2 |
| Modalidad Vault | Desarrollo |
| Almacenamiento | inmem |
| Sellado | Shamir |
| Puerto Vault | 8200 |
| Orquestación | Docker Compose |
| Rama | Cristobal |
| Commit de referencia EV3 | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |

Vault se ejecuta como proceso externo a Docker Compose.

Los ocho contenedores del proyecto corresponden a Auth, Gateway, Inventory, Orders, Clients, Payments, Frontend y PostgreSQL.

La configuración documentada corresponde al equipo Windows 11 utilizado durante estas pruebas. No se certifica su ejecución en el segundo equipo Windows 10.

## 4. Arquitectura de Vault

```mermaid
flowchart TD
    V["Vault local - puerto 8200"]
    KV["KV v2: secret/data/auth"]
    A["Auth Service"]
    G["API Gateway"]
    TA["Credencial Auth"]
    TG["Credencial Gateway"]
    PA["auth-policy"]
    PG["gateway-policy"]

    A --> TA
    G --> TG
    TA --> PA
    TG --> PG
    PA --> V
    PG --> V
    V --> KV
```

El diagrama representa relaciones de acceso operacional, no la jerarquía interna de creación de tokens.

Desde los contenedores se utiliza:

    http://host.docker.internal:8200

Vault entrega el secreto requerido para la emisión y validación de JWT.

## 5. Línea base del backend

La referencia Git inicial de EV3 corresponde al commit:

    33301e662654f7bb64f3dcfe41022ae8aca4e219

Al comenzar la revisión específica de Vault, Auth y Gateway utilizaban una credencial compartida.

Las políticas locales existían y restringían el acceso a secret/data/auth.

La existencia de políticas diferentes no implicaba que cada servicio utilizara una identidad de token diferente.

El comando 160 confirmó el hallazgo VLT-G01: ambos contenedores compartían la misma credencial.

Debe distinguirse el commit inicial de EV3 del estado operacional observado inmediatamente antes de la corrección de Vault.

## 6. Comparación antes y después

| Aspecto | Antes de la corrección Vault | Después |
|---|---|---|
| Credenciales operacionales | Token compartido | Dos tokens diferentes |
| Política Auth | Incluida en token compartido | auth-policy |
| Política Gateway | Incluida en token compartido | gateway-policy |
| Identidad administrativa | Compartida entre consumidores | Accessors diferenciados |
| Variable host Auth | VAULT_TOKEN compartida | VAULT_AUTH_TOKEN |
| Variable host Gateway | VAULT_TOKEN compartida | VAULT_GATEWAY_TOKEN |
| Token compartido anterior | Válido | Revocado |
| Secreto JWT | Existente | Conservado |
| Motor KV | Versión 2 | Conservado |
| Persistencia Vault | En memoria | En memoria |
| Transporte | HTTP | HTTP |

La separación permite administrar individualmente las credenciales de los dos servicios.

No representa una reducción del conjunto de rutas efectivamente accesibles por cada servicio, pues ambos necesitan leer el mismo secreto JWT.

## 7. Archivos involucrados

| Archivo | Función |
|---|---|
| docker-compose.yml | Inyección de credenciales independientes |
| auth-policy.hcl | Política de Auth |
| gateway-policy.hcl | Política de Gateway |
| services/auth/main.py | Consumo del secreto JWT |
| services/gateway/main.py | Consumo del secreto JWT |

Durante la corrección específica de Vault se modificó exclusivamente docker-compose.yml.

Se conservaron los archivos Python y las políticas existentes.

Las dos referencias configuradas en Docker Compose son:

```yaml
# Entorno de Auth
VAULT_TOKEN: ${VAULT_AUTH_TOKEN:?VAULT_AUTH_TOKEN requerido}

# Entorno de Gateway
VAULT_TOKEN: ${VAULT_GATEWAY_TOKEN:?VAULT_GATEWAY_TOKEN requerido}
```

Los ejemplos anteriores corresponden a las referencias de variables; no constituyen el archivo Compose completo.

Los consumidores Python conservan el nombre interno VAULT_TOKEN.

## 8. Gestión de secretos

Vault utiliza el motor KV versión 2.

Ruta lógica:

    secret/auth

Ruta HTTP:

    /v1/secret/data/auth

Nombre de la clave:

    jwt_secret_key

Auth y Gateway consultan el secreto mediante el encabezado X-Vault-Token.

Las verificaciones confirmaron que la clave JWT y la versión KV permanecieron iguales durante el despliegue y la revocación.

No se publican valores de tokens, credenciales administrativas ni secretos JWT en este documento.

## 9. Políticas y capacidades

Las políticas locales y remotas verificadas contienen:

```hcl
path "secret/data/auth" {
  capabilities = ["read"]
}
```

Las pruebas consolidadas del comando 162.1.2 verificaron 39 de 39 capacidades esperadas, correspondientes a tres credenciales y trece rutas por credencial.

| Ruta | Capacidad esperada |
|---|---|
| secret/data/auth | read |
| secret/data/__ev3_permission_probe__ | deny |
| secret/metadata/auth | deny |
| secret/metadata | deny |
| secret/delete/auth | deny |
| secret/undelete/auth | deny |
| secret/destroy/auth | deny |
| auth/token/create | deny |
| auth/token/revoke | deny |
| sys/mounts | deny |
| sys/seal | deny |
| sys/policies/acl/auth-policy | deny |
| sys/policies/acl/gateway-policy | deny |

Los resultados corresponden exclusivamente a las rutas evaluadas.

## 10. Separación de credenciales

El comando 161.2.4 creó dos tokens de servicio:

- Token Auth con auth-policy.
- Token Gateway con gateway-policy.

Ambos fueron configurados como renovables, con vigencia inicial aproximada de 24 horas y sin límite de usos.

No se les asignaron las políticas root ni default.

Se comprobaron identidades y accessors diferentes.

Los valores se mantuvieron en variables de entorno de la sesión de PowerShell.

La independencia operacional no demuestra independencia jerárquica respecto de otros tokens.

## 11. Despliegue operacional

La configuración de Docker Compose se preparó antes de recrear los consumidores.

El primer intento de despliegue fue revertido preventivamente por una comprobación HTTP realizada contra un puerto host incorrecto.

La recuperación posterior confirmó los puertos publicados reales.

El comando 161.3.2.2 recreó únicamente Auth y Gateway utilizando las credenciales independientes.

Se conservaron las imágenes, los volúmenes, los puertos y los otros seis contenedores.

El respaldo SQLite previo al despliegue fue validado.

El token compartido anterior permaneció temporalmente válido hasta completar la consolidación de seguridad.

## 12. Revocación definitiva

El comando 162.2 ejecutó una revocación administrativa controlada mediante:

    POST /v1/auth/token/revoke-orphan

Se seleccionó este mecanismo para evitar la revocación en cascada de posibles descendientes.

La intervención fue precedida por verificaciones de disponibilidad, persistencia, credenciales y confirmación manual.

| Comprobación | Resultado |
|---|---|
| Revocación administrativa | HTTP 204 |
| Acceso anterior al secreto | HTTP 403 |
| Consulta lookup-self anterior | HTTP 403 |
| Consulta del accessor anterior | HTTP 400 |
| Lectura desde Auth | HTTP 200 |
| Lectura desde Gateway | HTTP 200 |
| Tokens objetivo revocados | 1 |
| Tokens nuevos creados en 162.2 | 0 |

Las dos credenciales operacionales conservaron sus accessors y políticas.

La variable VAULT_TOKEN obsoleta fue retirada de la sesión actual de PowerShell.

La configuración resuelta de Docker Compose permaneció idéntica después de retirar dicha variable.

La revocación es irreversible. El procedimiento no permite recuperar el token anterior mediante un respaldo SQLite.

## 13. Persistencia y regresión operacional

Durante la revocación se comprobó la disponibilidad antes y después de intervenir.

| Servicio | Puerto host | Antes | Después |
|---|---:|---:|---:|
| Auth | 8101 | 200 | 200 |
| API Gateway | 8100 | 200 | 200 |
| Inventory | 9101 | 200 | 200 |
| Orders | 9102 | 200 | 200 |
| Clients | 9103 | 200 | 200 |
| Payments | 9104 | 200 | 200 |
| Frontend | 8080 | 200 | 200 |
| PostgreSQL | Interno | Activo | Activo |

La consulta GraphQL de tipo Query fue satisfactoria.

Se conservaron ocho de ocho contenedores durante la revocación.

SQLite de Auth conservó:

- Integridad de la base de datos.
- Nueve usuarios.
- Seis columnas.
- Huella lógica coincidente.

SHA256 lógico SQLite:

    900F89F96A9DAB60A3A33DAE01512199C7E689A4CC4777852AFEFF340E3FE762

SHA256 del respaldo SQLite:

    CF225235CFDBE7D650C08F0B6E9CCE5C1433AB38F75EF153FD609A879927128F

La huella lógica se obtuvo mediante una representación iterdump de SQLite, no mediante el hash binario del archivo activo.

Estas pruebas no sustituyen las pruebas funcionales completas de integración.

## 14. Hallazgos e incidencias

| Identificador | Descripción | Estado |
|---|---|---|
| VLT-G01 | Token compartido entre Auth y Gateway | Corrección definitiva verificada |
| INC-VLT-01 | Detección restrictiva de interpolación Compose | Recuperada |
| INC-VLT-02 | Diferencia en construcción del candidato Compose | Recuperada |
| INC-VLT-03 | Defectos del procedimiento de diagnóstico | Subsanada |
| INC-VLT-04 | Comprobación Inventory en puerto host incorrecto | Subsanada |
| INC-VLT-05 | Comprobación Orders en puerto host incorrecto | Subsanada |
| INC-VLT-06 | Comprobación Payments en puerto host incorrecto | Subsanada |
| INC-VLT-07 | Conflicto de nombre de función con alias PowerShell | Subsanada |
| INC-VLT-08 | Interrupción durante acceso administrativo | Recuperación consolidada |

La causa histórica exacta de INC-VLT-08 no quedó demostrada.

Las incidencias procedimentales no se presentan como vulnerabilidades de los microservicios.

Se conservaron los resultados fallidos históricos para mantener la trazabilidad.

El intento 161.3.1.1 se interrumpió antes de generar comprobaciones contabilizables. Su recuperación se documentó en 161.3.1.2.

## 15. Estadísticas acumuladas

Corte histórico: finalización del comando 162.2.

| Indicador | Resultado |
|---|---:|
| Comprobaciones operacionales | 2173 |
| Comprobaciones aprobadas | 2164 |
| Comprobaciones fallidas históricas | 9 |
| Aprobación operacional | 99.59 % |
| Controles adicionales de recuperación | 74/74 |
| Comprobaciones combinadas | 2238/2247 |
| Aprobación combinada | 99.6 % |
| Incidencias recuperadas o subsanadas | 8/8 |
| Hallazgo funcional corregido | 1/1 |
| Comando de revocación | 196/196 |

### Desglose operacional

| Comando | Aprobadas | Total | Fallidas |
|---|---:|---:|---:|
| 159 | 47 | 47 | 0 |
| 160 | 74 | 75 | 1 |
| 161.1 | 66 | 66 | 0 |
| 161.1.1 | 100 | 100 | 0 |
| 161.2 | 47 | 48 | 1 |
| 161.2.1 | 123 | 123 | 0 |
| 161.2.2 | 68 | 69 | 1 |
| 161.2.3 | 124 | 127 | 3 |
| 161.2.3.1 | 136 | 136 | 0 |
| 161.2.4 | 239 | 239 | 0 |
| 161.3 | 164 | 165 | 1 |
| 161.3.1 | 117 | 119 | 2 |
| 161.3.1.2 | 124 | 124 | 0 |
| 161.3.2.1 | 99 | 99 | 0 |
| 161.3.2.2 | 156 | 156 | 0 |
| 162.1 | 55 | 55 | 0 |
| 162.1.1 | 55 | 55 | 0 |
| 162.1.2 | 174 | 174 | 0 |
| 162.2 | 196 | 196 | 0 |

Las comprobaciones corresponden a controles automatizados ejecutados durante el proceso de diagnóstico, corrección y validación.

No representan casos funcionales únicos ni una medida de cobertura de código.

Los controles de recuperación se contabilizan por separado para distinguirlos de las comprobaciones operacionales.

## 16. Configuración reproducible

El siguiente procedimiento es una guía de recuperación del entorno de desarrollo después de un reinicio de Vault.

No debe ejecutarse sobre la instancia actualmente operativa como parte del cierre documental.

### 16.1 Inicio de Vault

Desde el directorio Backend Dulce Hogar, iniciar Vault en una terminal dedicada:

```powershell
.\vault.exe server -dev -dev-listen-address="0.0.0.0:8200"
```

Esta configuración permite el acceso desde los contenedores, pero expone un servicio de desarrollo sin TLS. Utilizar únicamente en un entorno local controlado.

Mantener abierta la terminal de Vault.

### 16.2 Configuración administrativa

En otra terminal PowerShell:

```powershell
$env:VAULT_ADDR = "http://127.0.0.1:8200"
```

Autenticarse administrativamente mediante una entrada protegida, evitando escribir el token root literalmente en comandos o archivos.

El motor KV secret/ normalmente se encuentra habilitado en modo desarrollo. Comprobarlo antes de intentar habilitarlo.

Cargar las políticas existentes:

```powershell
.\vault.exe policy write auth-policy auth-policy.hcl
.\vault.exe policy write gateway-policy gateway-policy.hcl
```

Estos comandos requieren una sesión administrativa válida.

### 16.3 Recuperación del secreto JWT

Crear o restaurar secret/auth con la clave jwt_secret_key mediante un mecanismo administrativo protegido.

No introducir la clave literal en comandos almacenados en el historial.

Si se genera una clave JWT diferente, los JWT emitidos anteriormente pueden dejar de ser válidos.

La recuperación de una clave anterior exige disponer de una copia segura independiente de Vault.

### 16.4 Credenciales independientes

Crear dos tokens de servicio utilizando la API administrativa de Vault.

Parámetros para Auth:

```json
{
  "policies": ["auth-policy"],
  "no_default_policy": true,
  "renewable": true,
  "ttl": "24h",
  "num_uses": 0
}
```

Para Gateway utilizar los mismos parámetros, sustituyendo auth-policy por gateway-policy.

La API correspondiente es:

    POST /v1/auth/token/create

Capturar cada token de respuesta en memoria sin imprimirlo.

Asignar los valores a VAULT_AUTH_TOKEN y VAULT_GATEWAY_TOKEN, respectivamente.

Verificar que ambas credenciales son diferentes y tienen únicamente las políticas previstas.

### 16.5 Configuración de Docker Compose

Desde una sesión con las variables independientes correctamente configuradas:

```powershell
docker compose config --quiet
docker compose up -d
docker compose ps
```

No imprimir la configuración resuelta completa, ya que puede contener credenciales.

Si únicamente se sustituyen las credenciales de una instalación existente, evaluar la recreación controlada de Auth y Gateway, con respaldo previo de SQLite.

### 16.6 Verificaciones

Comprobar el estado de Vault:

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8200/v1/sys/health"
```

Comprobar la disponibilidad de Auth:

```powershell
Invoke-WebRequest `
  -UseBasicParsing `
  -Uri "http://127.0.0.1:8101/health"
```

Comprobar GraphQL:

```powershell
Invoke-RestMethod `
  -Uri "http://127.0.0.1:8100/graphql" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"query":"{ __typename }"}'
```

Además, verificar las lecturas reales de Vault desde ambos contenedores, las políticas, la vigencia de los tokens y la persistencia de Auth.

Esta guía combina la configuración observada y recomendaciones de recuperación. Su ejecución completa desde una instancia nueva no forma parte de las pruebas de cierre 162.2.

## 17. Limitaciones y recomendaciones

### OBS-VLT-01: almacenamiento en memoria

Vault funciona en modo desarrollo con almacenamiento inmem.

Al detener el proceso pueden perderse los secretos, políticas y tokens configurados.

Para producción se recomienda almacenamiento persistente, inicialización segura y un procedimiento formal de recuperación.

### OBS-VLT-02 y OBS-VLT-03: transporte HTTP

Auth y Gateway se comunican con Vault mediante HTTP.

Para producción se recomienda TLS y una configuración de red restringida.

### Vigencia de credenciales

Los tokens operacionales tienen una vigencia limitada.

Al finalizar la revocación, Auth y Gateway conservaban aproximadamente 23 horas y 17 minutos de vigencia.

Debe planificarse su renovación o sustitución antes del vencimiento.

### Jerarquía y consumidores externos

No se demostró la identidad exacta de los tokens padre.

El mecanismo revoke-orphan conserva posibles descendientes.

No se realizó una auditoría exhaustiva de consumidores externos ni de todos los posibles descendientes.

### Alcance de seguridad

Las verificaciones de exposición de secretos se limitaron al alcance de archivos evaluado.

No constituyen una auditoría completa del historial Git, capas de imágenes Docker, archivos ignorados o sistemas externos.

### Variables de entorno

La retirada de VAULT_TOKEN se realizó en la sesión actual de PowerShell.

No se certificó la eliminación de variables persistentes de usuario o sistema.

### Alcance académico

Las mejoras de producción se presentan como recomendaciones y no como funcionalidades implementadas.

La integración funcional completa se evaluará en su etapa correspondiente.

## 18. Evidencias y conclusión técnica

### Evidencias históricas

Las siguientes evidencias originales se verificaron mediante SHA256 durante el comando 162.3.

| Comando | Archivo | SHA256 |
|---|---|---|
| 159 | DulceHogar_Comando_159_20261207_172908_371.txt | D4F32313034BB41E5B71341904C0EFD5B02066834B1C128181273570F26A7F7E |
| 160 | DulceHogar_Comando_160_20261207_173234_007.txt | 3F402CE5EC5E38E320F1469BF7C83AF6A9F21E2D22F127A60F67434FDEDCC48A |
| 161.1 | DulceHogar_Comando_161_1_20261207_173604_992.txt | 449B44308AEC55B9D4EFFC02916DA8DB0396E68BE37956FE0141DE55C2C6F52B |
| 161.1.1 | DulceHogar_Comando_161_1_1_20261207_173843_817.txt | BA4181DBF8BF4274C936D49E006E407CB6EF19BCBF87A083AEF5AD1E688636DE |
| 161.2 | DulceHogar_Comando_161_2_20261207_174304_676.txt | 8DBCE7679972025C86E4E4C3A4EE545B7AD9A564189FCFAFC9B9935C7032D619 |
| 161.2.1 | DulceHogar_Diagnostico_161_2_1_20261207_174549_633.txt | 16D051A91BE6D3DEE63FAF62E5839E7EBDD8686DDE8164EB321697A6B56B4C0E |
| 161.2.2 | DulceHogar_Comando_161_2_2_20261207_174946_750.txt | D1C4A893C5F42A552776DA5B57FA6482968ACC717389D234228C2B4460EEB104 |
| 161.2.3 | DulceHogar_Diagnostico_161_2_3_20261207_175309_374.txt | 464FD5E623DE993A4BC8478A4EEB3B91EFD8C152245EE349F99E061FBFEE81E4 |
| 161.2.3.1 | DulceHogar_Diagnostico_161_2_3_1_20261207_175627_943.txt | EDABB97F1225AB8F51800214BBA49F60B9EF55EC1FA1ED8C4FBC790C5816F375 |
| 161.2.4 | DulceHogar_Comando_161_2_4_20261207_180018_079.txt | 72125610512F928796CE32CA066BB2F53362ED523C18286FA8EB0883A39B0446 |
| 161.3 | DulceHogar_Comando_161_3_20261207_180442_371.txt | 7DF1015ACF95B7F6C27E71BC64CC9C3744C8F98E9F4B7B229926F556A4F9D899 |
| 161.3.1 | DulceHogar_Comando_161_3_1_20261207_180924_074.txt | 5D6726E820CFFACDE34587035E027754ABB870E89A9D75DAEEECCC66F076FD44 |
| 161.3.1.2 | DulceHogar_Comando_161_3_1_2_20261207_181454_907.txt | 5B77EB9C9D1F340DFEA0BD0E0D914EEA59B5B84BD95FF768BC5EFD0B326FE00D |
| 161.3.1.2 Recuperacion | DulceHogar_Recuperacion_161_3_1_2_20261207_181453_351.txt | D64A7ADFF755F78E94B4773D84A1A2086458627D1CA85028520A2B6107322350 |
| 161.3.2.1 | DulceHogar_Comando_161_3_2_1_20261207_181745_741.txt | 999BBA0BE63372E531419867CB3FFC2A153E8A817C490874A20104CDA85D3F9A |
| 161.3.2.2 | DulceHogar_Comando_161_3_2_2_20261207_182054_064.txt | 638A1D906CDB5FE297174D7F4D4ACBADD1AC056867F44AB261CE426CFC3A5C26 |
| 162.1 | DulceHogar_Comando_162_1_20261207_182955_097.txt | AD17BF6F086C117373037FB28561BD4B694FBC450ACA1E749D11BF6BA72C4D17 |
| 162.1.1 | DulceHogar_Comando_162_1_1_20261207_183347_828.txt | 14C1050B6FC51CB4DEC76DBB51870505AD5E217A658080E8F2246C3EFC250308 |
| 162.1.2 | DulceHogar_Comando_162_1_2_20261207_183704_829.txt | 95235D91BA20AF5C8F763EBE92C6421F04D665073BBA57243C2311BCBE2844BC |
| 162.2 | DulceHogar_Comando_162_2_20261207_184124_227.txt | 3C5260765287D3DE3208614DF378F2D7BAE12C0B4189BBC26B3955ED4C96750F |

Las rutas originales corresponden al directorio temporal de Windows. Su conservación permanente requiere una copia controlada como parte de la gestión de evidencias del proyecto.

### Huellas de archivos funcionales

| Archivo | SHA256 |
|---|---|
| auth-policy.hcl | 9332A22D68D770FE057F58BC84A9AF6ED3259C16509FC19F55F95A9565B3EB3B |
| docker-compose.yml | 492F268CBDF721EC3C0D9984B507A75EF16907BDB19600C0DFEDD7826397C4B7 |
| gateway-policy.hcl | 9332A22D68D770FE057F58BC84A9AF6ED3259C16509FC19F55F95A9565B3EB3B |
| services\auth\main.py | 9F4FE56BD502026526DBF8CB12BD03B1FE00E3E17B066DC53FAA776B01839BC6 |
| services\gateway\main.py | 88320755438494921412C6E300F0620E3A50FFCF9956FA328C44829C0C97B55A |

### Conclusión

El hallazgo VLT-G01 fue corregido mediante la separación de las credenciales operacionales de Auth y Gateway y la revocación definitiva del token compartido anterior.

La intervención conservó el secreto JWT, la versión KV, las políticas, la persistencia SQLite y la disponibilidad comprobada de los servicios.

El comando 162.2 finalizó con 196 de 196 comprobaciones aprobadas, sin fallos ni interrupciones.

El cierre operacional se considera satisfactorio dentro del alcance evaluado.

La aprobación documental definitiva queda sujeta al comando 162.4.
