# Procedimiento reproducible de ejecución y recuperación

## 1. Identificación del documento

| Campo | Valor |
|---|---|
| Identificador | LB03 |
| Proyecto | Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Evaluación | Evaluación 3 |
| Versión | 1.0 |
| Fecha | 02-12-2026 |
| Rama | Cristobal |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Estado | Procedimiento de línea base |

## 2. Objetivo

Establecer un procedimiento reproducible para preparar,
iniciar, verificar, detener y recuperar el entorno
tecnológico de Dulce Hogar.

El procedimiento corresponde a la arquitectura existente
antes de implementar las mejoras de la Evaluación 3.

Deberá actualizarse cuando se modifiquen los servicios,
contratos, mecanismos de seguridad o persistencia.

## 3. Requisitos previos

El equipo debe disponer de:

- Git.
- Docker Desktop con Docker Compose.
- Virtualización habilitada.
- Windows PowerShell.
- Visual Studio Code.
- Python 3.12 para comprobaciones locales.
- Ejecutable de HashiCorp Vault.
- Repositorio del proyecto.
- Archivos de configuración existentes.
- Bases de datos iniciales o datos de prueba autorizados.

Las versiones verificadas se encuentran en LB01.

El entorno de referencia corresponde a Windows 11.
La ejecución en otro equipo requiere verificar sus
versiones, recursos y configuración.

## 4. Organización del proyecto

La estructura relevante es:

    Dulce Hogar/
        Backend Dulce Hogar/
            docker-compose.yml
            Dockerfile
            .dockerignore
            requirements.txt
            auth-policy.hcl
            gateway-policy.hcl
            vault.exe
            services/
                auth/
                gateway/
                inventory/
                orders/
                clients/
                payments/
        Frontend Dulce Hogar/
            Dockerfile
            index.html
        docs/
            Evaluacion_3/

El procedimiento debe ejecutarse desde el directorio
Backend Dulce Hogar, salvo indicación contraria.

Las actividades históricas del repositorio no forman
parte de las modificaciones de este procedimiento.

## 5. Identificación de la versión

REP02 - Identificación del código utilizado.

Comandos:

```powershell
git branch --show-current
git log -1 --format="%H %s"
git status --short --branch --untracked-files=all
```

Referencia inicial:

    Rama: Cristobal
    Commit: 33301e662654f7bb64f3dcfe41022ae8aca4e219

Antes de iniciar las pruebas se debe registrar la versión
efectiva del código.

No se deben descartar cambios locales ni cambiar de rama
sin revisar previamente el estado del repositorio.

## 6. Preparación de terminales

Se recomienda utilizar tres terminales PowerShell.

| Terminal | Responsabilidad |
|---|---|
| Terminal 1 | Docker Compose y comprobaciones |
| Terminal 2 | Ejecución de Vault |
| Terminal 3 | Configuración administrativa temporal de Vault |

Docker Desktop debe encontrarse iniciado.

Las terminales 1 y 2 deben permanecer disponibles durante
el trabajo con el entorno.

La terminal administrativa puede cerrarse después de
completar la configuración y eliminar sus variables
privilegiadas.

Las variables de entorno de PowerShell pertenecen al
proceso en el cual fueron definidas.

## 7. Inicio de Vault

REP03 - Inicialización del gestor de secretos.

Si Vault ya se encuentra funcionando, no se debe iniciar
una segunda instancia ni reemplazar sus secretos sin
una razón justificada.

Para comprobar su estado:

```powershell
$env:VAULT_ADDR = "http://127.0.0.1:8200"
.\vault.exe status
```

Cuando sea necesario iniciar una nueva instancia de
desarrollo, utilizar la terminal 2.

```powershell
$env:VAULT_DEV_ROOT_TOKEN_ID = [guid]::NewGuid().ToString("N")

.\vault.exe server -dev
```

El token administrativo debe transferirse mediante un
mecanismo local privado a la terminal administrativa.

No debe publicarse en GitHub, documentos, capturas
de pantalla ni registros de pruebas.

Vault en modo desarrollo utiliza almacenamiento en
memoria y no conserva los secretos después de detenerse.

Esta configuración es exclusivamente académica y local.

## 8. Configuración administrativa de Vault

En la terminal administrativa, establecer VAULT_ADDR y
VAULT_TOKEN utilizando el token administrativo vigente.

Comprobar el estado:

```powershell
.\vault.exe status
```

Crear una clave JWT aleatoria mediante un generador
criptográficamente seguro:

```powershell
$bytesJWT = New-Object byte[] 32

$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()

try {
    $rng.GetBytes($bytesJWT)
} finally {
    $rng.Dispose()
}

$jwtSecret = [Convert]::ToBase64String($bytesJWT)

.\vault.exe kv put secret/auth "jwt_secret_key=$jwtSecret"

Remove-Variable bytesJWT, jwtSecret, rng
```

Esta operación corresponde a una instancia nueva de Vault.

No debe ejecutarse sobre una instancia activa que conserve
sesiones válidas, salvo que se planifique una rotación.

Configurar las políticas existentes:

```powershell
.\vault.exe policy write auth-policy auth-policy.hcl

.\vault.exe policy write gateway-policy gateway-policy.hcl
```

Generar un token de aplicación:

```powershell
$tokenAplicacion = (
    .\vault.exe token create `
        -policy=auth-policy `
        -policy=gateway-policy `
        -no-default-policy `
        -field=token
)
```

El token debe transferirse de forma privada a la terminal 1.

Auth y Gateway utilizan actualmente el mismo token de
aplicación y permisos de lectura sobre secret/data/auth.

Esta condición deberá revisarse durante el fortalecimiento
de la seguridad.

No utilizar el token administrativo como credencial
permanente de los contenedores.

## 9. Variables de entorno

REP04 - Configuración de credenciales y parámetros.

En la terminal 1:

```powershell
$env:VAULT_ADDR = "http://127.0.0.1:8200"
```

VAULT_TOKEN debe contener el token de aplicación generado
en la sección anterior.

Los secretos internos deben conservarse mientras se
mantengan contenedores que dependan de ellos.

Para una inicialización nueva y coordinada:

```powershell
$env:ORDERS_INTERNAL_SECRET = [guid]::NewGuid().ToString("N")

$env:CLIENTS_INTERNAL_SECRET = [guid]::NewGuid().ToString("N")

$env:PAYMENTS_INTERNAL_SECRET = [guid]::NewGuid().ToString("N")
```

POSTGRES_PASSWORD debe corresponder a la contraseña
vigente de PostgreSQL.

Si existe un volumen previamente inicializado, cambiar
solamente la variable de entorno no modifica la contraseña
almacenada por PostgreSQL.

Cuando exista un contenedor PostgreSQL previo, se puede
recuperar su variable de configuración en memoria:

```powershell
$idPostgres = docker compose ps -a -q postgres

if (-not $idPostgres) {
    throw "No existe un contenedor PostgreSQL previo"
}

$variablesPG = docker inspect `
    --format '{{json .Config.Env}}' `
    $idPostgres | ConvertFrom-Json

$entradaPG = $variablesPG |
    Where-Object {
        $_ -like "POSTGRES_PASSWORD=*"
    } |
    Select-Object -First 1

if (-not $entradaPG) {
    throw "No se encontro la variable requerida"
}

$env:POSTGRES_PASSWORD = $entradaPG.Substring(
    "POSTGRES_PASSWORD=".Length
)

Remove-Variable variablesPG, entradaPG
```

La variable recuperada debe validarse mediante una
conexión efectiva. Su presencia no garantiza que
coincida con la contraseña vigente de la base.

Si no existe un contenedor anterior pero sí un volumen
inicializado, recuperar la credencial autorizada antes
de continuar.

No eliminar el volumen para resolver una incidencia
de autenticación.

## 10. Validación previa al inicio

Comprobar la presencia de las variables sin imprimir
sus valores.

```powershell
$variablesRequeridas = @(
    "VAULT_ADDR",
    "VAULT_TOKEN",
    "ORDERS_INTERNAL_SECRET",
    "CLIENTS_INTERNAL_SECRET",
    "PAYMENTS_INTERNAL_SECRET",
    "POSTGRES_PASSWORD"
)

foreach ($nombre in $variablesRequeridas) {

    $valor = [Environment]::GetEnvironmentVariable(
        $nombre,
        "Process"
    )

    [PSCustomObject]@{
        Variable = $nombre
        Definida = -not [string]::IsNullOrWhiteSpace($valor)
    }
}

Remove-Variable valor -ErrorAction SilentlyContinue
```

Validar Docker Compose:

```powershell
docker compose config --quiet
```

Resultado esperado: código de salida 0.

No imprimir la configuración completa cuando pueda
contener secretos interpolados.

## 11. Inicio de Docker Compose

REP05 - Inicio de los contenedores.

Para recuperar el entorno existente:

```powershell
docker compose up -d
```

Verificar:

```powershell
docker compose ps -a
```

Se esperan ocho contenedores en ejecución.

PostgreSQL debe alcanzar el estado healthy.

Cuando existan cambios de código o configuración que
requieran reconstrucción, evaluar previamente el impacto
y conservar los respaldos necesarios.

Comando de reconstrucción previsto:

```powershell
docker compose up -d --build
```

La reconstrucción completa no fue ejecutada durante
el diagnóstico de línea base.

Por lo tanto, su reproducibilidad deberá comprobarse
posteriormente.

## 12. Verificación de disponibilidad

REP06 - Comprobaciones de servicios.

| Servicio | Dirección local |
|---|---|
| Auth | http://localhost:8101/health |
| Inventory | http://localhost:9101/health |
| Orders | http://localhost:9102/health |
| Clients | http://localhost:9103/health |
| Payments | http://localhost:9104/health |
| Gateway GraphQL | http://localhost:8100/graphql |

Comprobación de los cinco servicios:

```powershell
$puertos = @(8101, 9101, 9102, 9103, 9104)

foreach ($puerto in $puertos) {

    try {

        $respuesta = Invoke-WebRequest `
            -Uri "http://localhost:$puerto/health" `
            -UseBasicParsing `
            -TimeoutSec 10

        [PSCustomObject]@{
            Puerto = $puerto
            HTTP = $respuesta.StatusCode
        }

    } catch {

        [PSCustomObject]@{
            Puerto = $puerto
            HTTP = "Error"
        }
    }
}
```

Resultado esperado: HTTP 200 en los cinco servicios.

Comprobación mínima GraphQL:

```powershell
$cuerpo = @{
    query = "{ __typename }"
} | ConvertTo-Json -Compress

Invoke-RestMethod `
    -Uri "http://localhost:8100/graphql" `
    -Method Post `
    -ContentType "application/json" `
    -Body $cuerpo
```

Se espera una respuesta con data.__typename igual a Query
y sin errores GraphQL.

Estas comprobaciones no sustituyen las pruebas de
autenticación, autorización o integración comercial.

## 13. Verificación del frontend

REP07 - Disponibilidad de la interfaz.

Dirección:

    http://localhost:8080

Comprobación:

```powershell
Invoke-WebRequest `
    -Uri "http://localhost:8080" `
    -UseBasicParsing `
    -TimeoutSec 10 |
    Select-Object StatusCode
```

Resultado esperado: HTTP 200.

Abrir la dirección en un navegador para comprobar
la disponibilidad visual de la interfaz.

La disponibilidad de la página no demuestra que
las operaciones comerciales estén integradas.

La incidencia INC-LB-01 de la imagen Docker del
frontend permanece pendiente.

## 14. Preparación de datos de prueba

Antes de ejecutar pruebas funcionales se deberán
establecer las condiciones iniciales.

Consultar las condiciones DTP01 a DTP12 en LB02.

Cada ejecución deberá identificar:

- Usuario y rol de prueba.
- Productos utilizados.
- Cantidades iniciales de stock.
- Identificadores de pedidos y pagos.
- Estado comercial esperado.
- Condiciones de éxito y rechazo.
- Procedimiento de recuperación.

Los datos deberán ser ficticios e identificables.

No se utilizarán pagos financieros reales.

La creación de los registros de prueba deberá realizarse
mediante mecanismos autorizados y documentados.

## 15. Respaldo de SQLite

REP08 - Respaldo previo a modificaciones.

Los respaldos deben almacenarse fuera del repositorio.

Ubicación propuesta:

    %LOCALAPPDATA%\DulceHogar\Respaldos\<fecha>

No copiar directamente archivos SQLite activos como
único mecanismo de respaldo.

Utilizar sqlite3.Connection.backup.

Ejemplo reproducible para Auth:

```powershell
$rutaBackup = Join-Path `
    $env:LOCALAPPDATA `
    ("DulceHogar\Respaldos\" + (Get-Date -Format "yyyyMMdd_HHmmss"))

New-Item -ItemType Directory `
    -Path $rutaBackup -Force | Out-Null

$script = @"
import sqlite3

origen = sqlite3.connect(
    "file:/app/services/auth/auth.db?mode=ro",
    uri=True
)

destino = sqlite3.connect("/tmp/auth_backup.db")

try:
    origen.backup(destino)

    assert destino.execute(
        "PRAGMA integrity_check"
    ).fetchall() == [("ok",)]

finally:
    destino.close()
    origen.close()
"@

$script | docker compose exec -T auth python -

if ($LASTEXITCODE -ne 0) {
    throw "Error generando respaldo SQLite"
}

docker compose cp `
    "auth:/tmp/auth_backup.db" `
    (Join-Path $rutaBackup "auth.db")

if ($LASTEXITCODE -ne 0) {
    throw "Error transfiriendo respaldo SQLite"
}

docker compose exec -T auth rm -f /tmp/auth_backup.db
```

Aplicar el mismo procedimiento a Inventory, Orders
SQLite, Clients y Payments utilizando sus rutas
correspondientes.

Durante el respaldo se deben evitar operaciones que
modifiquen los datos comerciales.

## 16. Respaldo de PostgreSQL

Utilizar pg_dump en formato personalizado.

```powershell
docker compose exec -T postgres pg_dump `
    -U dulcehogar `
    -d dulcehogar_orders `
    -Fc `
    -f /tmp/orders_backup.dump

if ($LASTEXITCODE -ne 0) {
    throw "Error generando respaldo PostgreSQL"
}

docker compose cp `
    "postgres:/tmp/orders_backup.dump" `
    (Join-Path $rutaBackup "postgres_orders.dump")

if ($LASTEXITCODE -ne 0) {
    throw "Error transfiriendo respaldo PostgreSQL"
}

docker compose exec -T postgres rm -f /tmp/orders_backup.dump
```

Registrar tamaños y hashes SHA-256:

```powershell
Get-ChildItem -LiteralPath $rutaBackup -File |
    Get-FileHash -Algorithm SHA256
```

El respaldo inicial validado corresponde a:

    BK-20261202-214632

Los resultados completos se encuentran en LB02.

Los respaldos individuales no representan una
instantánea atómica de todos los servicios.

## 17. Restauración aislada de SQLite

REP09 - Validación de recuperación.

La restauración de comprobación debe realizarse
sin sobrescribir las bases activas.

Ejemplo:

```powershell
$script = @"
import sqlite3
import sys
from pathlib import Path

ruta = Path(sys.argv[1])

origen = sqlite3.connect(
    ruta.resolve().as_uri() + "?mode=ro",
    uri=True
)

restaurada = sqlite3.connect(":memory:")

try:
    origen.backup(restaurada)

    assert restaurada.execute(
        "PRAGMA integrity_check"
    ).fetchall() == [("ok",)]

    print("Restauracion correcta")

finally:
    restaurada.close()
    origen.close()
"@

$script | py -3.12 - (Join-Path $rutaBackup "auth.db")
```

Repetir para los cinco archivos SQLite.

La prueba inicial también verificó las cantidades
de registros de todas las tablas recuperadas.

## 18. Restauración aislada de PostgreSQL

Utilizar una base temporal con un identificador único.

```powershell
$id = [guid]::NewGuid().ToString("N").Substring(0,12)

$bdPrueba = "dh_restore_$id"
$dumpPrueba = "/tmp/dh_restore_$id.dump"

$creada = $false

try {

    docker compose cp `
        (Join-Path $rutaBackup "postgres_orders.dump") `
        "postgres:${dumpPrueba}"

    if ($LASTEXITCODE -ne 0) {
        throw "Error copiando respaldo"
    }

    docker compose exec -T postgres createdb `
        -U dulcehogar $bdPrueba

    if ($LASTEXITCODE -ne 0) {
        throw "Error creando base temporal"
    }

    $creada = $true

    docker compose exec -T postgres pg_restore `
        -U dulcehogar `
        -d $bdPrueba `
        --no-owner `
        --no-privileges `
        --exit-on-error `
        $dumpPrueba

    if ($LASTEXITCODE -ne 0) {
        throw "Error restaurando respaldo"
    }

    docker compose exec -T postgres psql `
        -U dulcehogar `
        -d $bdPrueba `
        -v ON_ERROR_STOP=1 `
        -c "SELECT COUNT(*) FROM pedidos"

    if ($LASTEXITCODE -ne 0) {
        throw "Error verificando pedidos"
    }

    docker compose exec -T postgres psql `
        -U dulcehogar `
        -d $bdPrueba `
        -v ON_ERROR_STOP=1 `
        -c "SELECT COUNT(*) FROM detalle_pedidos"

    if ($LASTEXITCODE -ne 0) {
        throw "Error verificando detalles"
    }

} finally {

    if ($creada -and $bdPrueba -match '^dh_restore_[a-f0-9]{12}$') {

        docker compose exec -T postgres dropdb `
            -U dulcehogar $bdPrueba

        if ($LASTEXITCODE -ne 0) {
            Write-Warning "Revisar limpieza de base temporal"
        }
    }

    docker compose exec -T postgres rm -f $dumpPrueba
}
```

La prueba inicial recuperó siete pedidos y ocho detalles.

La eliminación se limita exclusivamente a la base
temporal creada para la comprobación.

No utilizar este procedimiento para eliminar o
sobrescribir dulcehogar_orders.

## 19. Recuperación ante incidencias

| Incidencia | Acción inicial |
|---|---|
| Docker Desktop detenido | Iniciar Docker Desktop |
| Vault detenido | Reiniciar y reconfigurar secretos |
| Token de aplicación inválido | Generar token autorizado |
| Variables de entorno ausentes | Recuperar configuración |
| PostgreSQL no saludable | Revisar estado y registros |
| Error de autenticación PostgreSQL | Verificar credencial vigente |
| Frontend no disponible | Revisar contenedor y NGINX |
| Servicio no disponible | Revisar estado y registros |
| Error de persistencia | Proteger datos y validar respaldo |
| Imagen frontend inconsistente | Reconstrucción controlada |

Comandos iniciales de diagnóstico:

```powershell
docker compose ps -a

docker compose logs --tail 100

docker compose config --quiet
```

Los registros deben revisarse antes de compartirlos,
porque podrían contener información sensible.

No eliminar volúmenes, archivos de datos ni imágenes
como primera medida de recuperación.

La restauración sobre bases activas requiere un
procedimiento específico, autorización, detención
controlada de escrituras y un respaldo adicional.

## 20. Detención segura

REP10 - Cierre del entorno.

Antes de detener los servicios:

- Finalizar las operaciones comerciales.
- Registrar el estado del repositorio.
- Guardar documentación y evidencias.
- Generar respaldos cuando corresponda.
- Confirmar que no existen pruebas en ejecución.

Detener los contenedores:

```powershell
docker compose stop
```

Verificar:

```powershell
docker compose ps -a
```

Después de detener los contenedores, se puede detener
Vault mediante Ctrl+C en su terminal.

Vault perderá los secretos almacenados en memoria.

Al volver a iniciar el entorno se deberán recrear
sus secretos, políticas y tokens.

Los contenedores deberán recibir las credenciales
vigentes antes de utilizarse nuevamente.

No utilizar docker compose down -v como procedimiento
habitual de cierre, porque elimina volúmenes administrados
por Compose.

No se realizó una nueva detención completa durante
la validación final de la línea base.

## 21. Recuperación después de reiniciar Vault

Cuando Vault haya perdido su estado:

1. Iniciar una nueva instancia de desarrollo.
2. Generar la clave JWT.
3. Configurar las políticas existentes.
4. Generar un token de aplicación.
5. Recuperar las credenciales internas necesarias.
6. Recuperar la contraseña vigente de PostgreSQL.
7. Validar Docker Compose.
8. Actualizar los contenedores afectados.
9. Comprobar los servicios y GraphQL.
10. Iniciar una nueva sesión de usuario.

Si cambió la clave JWT, los tokens anteriores
dejarán de ser válidos.

Si cambian los secretos internos, todos los servicios
que los utilizan deben actualizarse coordinadamente.

Un reinicio simple de un contenedor no garantiza que
reciba nuevas variables de entorno.

Docker Compose debe aplicar la configuración actualizada.

## 22. Matriz de reproducibilidad

| ID | Actividad | Estado de línea base |
|---|---|---|
| REP01 | Requisitos tecnológicos | Verificados |
| REP02 | Identificación de versión Git | Verificada |
| REP03 | Inicio y configuración de Vault | Ejecutado |
| REP04 | Configuración de variables | Verificada |
| REP05 | Inicio Docker Compose | Ejecutado sin reconstrucción |
| REP06 | Disponibilidad de servicios | Verificada |
| REP07 | Acceso al frontend | Verificado |
| REP08 | Respaldo de bases | Ejecutado |
| REP09 | Restauración aislada | Ejecutada |
| REP10 | Detención segura | Documentada, no revalidada |

La matriz diferencia las actividades ejecutadas de
las actividades únicamente documentadas.

Los ejemplos de comandos de este documento sintetizan
las operaciones realizadas y deberán verificarse como
procedimiento completo durante la entrega final.

## 23. Limitaciones

- No se realizó una instalación completa en otro equipo.
- No se ejecutó una reconstrucción integral desde cero.
- No se acreditó recuperación ante pérdida del equipo.
- Vault funciona en modo desarrollo.
- No se restauraron las bases activas.
- No se verificó igualdad individual de todos los registros.
- La imagen activa del frontend requiere revisión.
- Las comunicaciones examinadas no acreditan TLS.
- No se acredita todavía integración comercial completa.
- Los datos ficticios definitivos están pendientes.
- Los comandos documentados deberán adaptarse a la
  arquitectura final.

## 24. Relación con otros documentos

- [Entorno y configuración](01_Entorno_y_Configuracion.md)
- [Datos y persistencia](02_Datos_y_Persistencia.md)
- [Arquitectura actual](../02_Arquitectura/01_Arquitectura_Actual.md)
- [Arquitectura objetivo](../02_Arquitectura/02_Arquitectura_Objetivo.md)
- [Dependencias y contratos](../02_Arquitectura/03_Dependencias_y_Contratos.md)

## 25. Conclusión

El procedimiento reúne las actividades necesarias para
recuperar y verificar el entorno inicial de Dulce Hogar.

Se dispone de evidencias de arranque, disponibilidad,
configuración, respaldo y restauración aislada.

La reproducibilidad integral desde cero permanece
pendiente de acreditación.

Este documento constituye una referencia inicial que
deberá actualizarse después de implementar las mejoras
de seguridad, persistencia e integración correspondientes
a la Evaluación 3.
