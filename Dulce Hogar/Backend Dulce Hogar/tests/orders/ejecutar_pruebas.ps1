param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^test_[a-z0-9_]+\.py$')]
    [string]$Prueba
)

$ErrorActionPreference = "Stop"

$raiz = (
    Resolve-Path (
        Join-Path $PSScriptRoot "../.."
    )
).Path

Push-Location $raiz

try {

    Write-Host "`n--- Ejecutor automatizado de Orders ---"

    $modulos = @(
        "models",
        "idempotencia",
        "inventory_client",
        "clients_client",
        "calculo_pedido",
        "bloqueo_operacion",
        "conexiones_operacion",
        "estado_operacion",
        "idempotencia_comercial",
        "estado_comercial",
        "persistencia_comercial",
        "integridad_comercial",
        "integridad_reserva",
        "coordinador_pedido"
    )

    $archivosPrueba = @(
        "infraestructura.py",
        "simuladores.py",
        $Prueba
    )

    $fuentes = @{}

    $pruebas = @{}

    $huellas = @{}

    foreach ($modulo in $modulos) {

        $archivo = (
            Resolve-Path `
                "services/orders/$modulo.py"
        ).Path

        $fuentes[$modulo] = (
            [Convert]::ToBase64String(
                [IO.File]::ReadAllBytes($archivo)
            )
        )

        $huellas[$archivo] = (
            Get-FileHash `
                -LiteralPath $archivo `
                -Algorithm SHA256
        ).Hash
    }

    foreach ($nombre in $archivosPrueba) {

        $archivo = (
            Resolve-Path `
                "tests/orders/$nombre"
        ).Path

        $pruebas[$nombre] = (
            [Convert]::ToBase64String(
                [IO.File]::ReadAllBytes($archivo)
            )
        )

        $huellas[$archivo] = (
            Get-FileHash `
                -LiteralPath $archivo `
                -Algorithm SHA256
        ).Hash
    }

    $fuentesBase64 = (
        [Convert]::ToBase64String(
            [Text.Encoding]::UTF8.GetBytes(
                ($fuentes | ConvertTo-Json -Compress)
            )
        )
    )

    $pruebasBase64 = (
        [Convert]::ToBase64String(
            [Text.Encoding]::UTF8.GetBytes(
                ($pruebas | ConvertTo-Json -Compress)
            )
        )
    )

    $baseTemporal = (
        "orders_test_" +
        [guid]::NewGuid().ToString("N").Substring(0,12)
    )

    if (
        $baseTemporal -cnotmatch
        '^orders_test_[a-f0-9]{12}$'
    ) {
        throw "Nombre de base temporal invalido."
    }

    Write-Host "Modulos funcionales preparados: $($fuentes.Count)"
    Write-Host "Archivos de pruebas preparados: $($pruebas.Count)"
    Write-Host "Prueba seleccionada: $Prueba"
    Write-Host "Base temporal: $baseTemporal"

    $programa = @"
import base64
import json
import sys
import types

fuentes = "$fuentesBase64"

nombre_base = "$baseTemporal"

archivos = json.loads(
    base64.b64decode(
        "$pruebasBase64",
        validate=True
    ).decode("utf-8")
)

nombre_prueba = "$Prueba"

esperados = {
    "infraestructura.py",
    "simuladores.py",
    nombre_prueba
}

assert set(archivos) == esperados

compilados = {
    nombre: compile(
        base64.b64decode(
            contenido,
            validate=True
        ).decode("utf-8-sig"),
        nombre,
        "exec"
    )
    for nombre, contenido in archivos.items()
}

for nombre in (
    "infraestructura",
    "simuladores"
):

    modulo = types.ModuleType(nombre)

    sys.modules[nombre] = modulo

    exec(
        compilados[nombre + ".py"],
        modulo.__dict__
    )

import infraestructura

prueba = types.ModuleType("prueba_orders")

sys.modules[prueba.__name__] = prueba

exec(
    compilados[nombre_prueba],
    prueba.__dict__
)

if not callable(
    getattr(prueba, "ejecutar", None)
):

    raise RuntimeError(
        "La prueba debe definir ejecutar(entorno)."
    )

with infraestructura.preparar_entorno(
    nombre_base,
    fuentes
) as entorno:

    resultado = prueba.ejecutar(entorno)

    if resultado is not True:

        raise RuntimeError(
            "La prueba no confirmo su aprobacion."
        )

print("Entorno de pruebas cerrado correctamente.")
print("Prueba finalizada correctamente.")
"@

    $baseCreada = $false

    $limpiezaCorrecta = $false

    $codigoSalida = -1

    $archivosConservados = $false

    try {

        Write-Host "`n--- Creacion de base temporal ---"

        docker compose exec -T postgres sh -c `
            'PGPASSWORD="$POSTGRES_PASSWORD" createdb -U "$POSTGRES_USER" "$1"' `
            sh $baseTemporal

        if ($LASTEXITCODE -ne 0) {
            throw "No se pudo crear la base temporal."
        }

        $baseCreada = $true

        Write-Host "Base temporal creada: True"

        Write-Host "`n--- Ejecucion de pruebas ---"

        $programa |
            docker compose exec -T orders python -

        $codigoSalida = $LASTEXITCODE

    }
    finally {

        Write-Host "`n--- Limpieza del entorno ---"

        if ($baseCreada) {

            if (
                $baseTemporal -cnotmatch
                '^orders_test_[a-f0-9]{12}$'
            ) {
                throw "Nombre de base no autorizado para limpieza."
            }

            docker compose exec -T postgres sh -c `
                'PGPASSWORD="$POSTGRES_PASSWORD" dropdb -U "$POSTGRES_USER" "$1"' `
                sh $baseTemporal

            $limpiezaCorrecta = (
                $LASTEXITCODE -eq 0
            )

            Write-Host "Base temporal eliminada: $limpiezaCorrecta"

        }

        $archivosConservados = $true

        foreach ($archivo in $huellas.Keys) {

            $actual = (
                Get-FileHash `
                    -LiteralPath $archivo `
                    -Algorithm SHA256
            ).Hash

            if ($actual -ne $huellas[$archivo]) {

                $archivosConservados = $false

                Write-Warning "Archivo modificado: $archivo"
            }
        }

        Write-Host "Archivos fuente conservados: $archivosConservados"
    }

    Write-Host "`n--- Resultado del ejecutor ---"

    Write-Host "Codigo de salida: $codigoSalida"

    if (
        $codigoSalida -ne 0 -or
        -not $limpiezaCorrecta -or
        -not $archivosConservados
    ) {
        throw "La ejecucion de pruebas no fue satisfactoria."
    }

    Write-Host "Pruebas aprobadas."
    Write-Host "Limpieza completada."
    Write-Host "Sin dependencia del historial de PowerShell."

}
finally {

    Pop-Location
}
