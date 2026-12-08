"""Pruebas de persistencia y recuperacion de rechazos de Clients."""

from collections import Counter
from unittest.mock import patch

from sqlalchemy import select, func, text

from simuladores import (
    ServiciosSimulados,
    InterrupcionSimulada
)


def ejecutar(entorno):

    comprobaciones = {}

    coordinador = entorno.coordinador

    clients = entorno.clients

    estado = entorno.paquete.estado_operacion

    Operacion = entorno.modelos.OperacionPedido

    Pedido = entorno.modelos.Pedido

    Detalle = entorno.modelos.DetallePedido

    servicios = ServiciosSimulados(entorno)

    def comprobar(nombre, resultado):

        assert nombre not in comprobaciones, (
            f"Comprobacion duplicada: {nombre}"
        )

        comprobaciones[nombre] = bool(resultado)

        print(f"{nombre}: {bool(resultado)}")

        assert resultado, nombre

    def esperar_error(funcion, excepcion):

        try:

            funcion()

        except excepcion:

            return True

        return False

    def buscar(clave, cliente_id=1):

        with entorno.sesiones() as db:

            return db.execute(
                select(
                    Operacion.identificador_operacion
                ).where(
                    Operacion.clave_idempotencia == clave,
                    Operacion.cliente_id == cliente_id
                )
            ).scalar_one()

    def consultar(identificador):

        return estado.consultar_operacion(
            entorno.sesiones,
            identificador
        )

    def sin_pedido(identificador):

        with entorno.sesiones() as db:

            return db.execute(
                select(Pedido.id).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none() is None

    def verificar_iniciada(nombre, identificador):

        actual = consultar(identificador)

        comprobar(
            f"{nombre}: estado iniciada",
            actual["estado"] == "iniciada"
        )

        comprobar(
            f"{nombre}: sin fase de reconciliacion",
            actual["fase_reconciliacion"] is None
        )

        comprobar(
            f"{nombre}: sin codigo terminal",
            actual["codigo_resultado"] is None
        )

        comprobar(
            f"{nombre}: sin resultado terminal",
            actual["resultado"] is None
        )

        comprobar(
            f"{nombre}: sin pedido comercial",
            sin_pedido(identificador)
        )

    def verificar_rechazada(
        nombre,
        resultado,
        cliente_id
    ):

        identificador = resultado[
            "identificador_operacion"
        ]

        actual = consultar(identificador)

        esperado = {
            "identificador_operacion": identificador,
            "motivo": "cliente_no_encontrado",
            "cliente_id": cliente_id,
            "mensaje": "Cliente no encontrado"
        }

        comprobar(
            f"{nombre}: estado rechazada",
            resultado["estado"] == "rechazada"
        )

        comprobar(
            f"{nombre}: codigo 404",
            resultado["codigo_resultado"] == 404
        )

        comprobar(
            f"{nombre}: contenido exacto",
            resultado["resultado"] == esperado
        )

        comprobar(
            f"{nombre}: estado persistido",
            actual["estado"] == "rechazada"
        )

        comprobar(
            f"{nombre}: codigo persistido",
            actual["codigo_resultado"] == 404
        )

        comprobar(
            f"{nombre}: resultado persistido",
            actual["resultado"] == esperado
        )

        comprobar(
            f"{nombre}: sin reconciliacion",
            actual["fase_reconciliacion"] is None
        )

        comprobar(
            f"{nombre}: sin pedido comercial",
            sin_pedido(identificador)
        )

    def verificar_completada(
        nombre,
        resultado,
        identificador
    ):

        actual = consultar(identificador)

        comprobar(
            f"{nombre}: identificador conservado",
            resultado["identificador_operacion"]
            == identificador
        )

        comprobar(
            f"{nombre}: estado completada",
            resultado["estado"] == "completada"
        )

        comprobar(
            f"{nombre}: codigo 201",
            resultado["codigo_resultado"] == 201
        )

        comprobar(
            f"{nombre}: total correcto",
            resultado["resultado"]["total"] == 8000
        )

        comprobar(
            f"{nombre}: resultado persistido",
            actual["estado"] == "completada"
            and actual["codigo_resultado"] == 201
            and actual["resultado"]
            == resultado["resultado"]
            and actual["fase_reconciliacion"] is None
        )

        with entorno.sesiones() as db:

            pedido = db.execute(
                select(Pedido).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one()

            comprobar(
                f"{nombre}: pedido asociado correcto",
                pedido.id
                == resultado["resultado"]["pedido_id"]
                and pedido.total == 8000
                and pedido.cliente_id == 1
            )

            comprobar(
                f"{nombre}: estados comerciales correctos",
                pedido.estado == "pendiente"
                and pedido.estado_pago == "pendiente"
            )

            detalles = db.execute(
                select(Detalle).where(
                    Detalle.pedido_id == pedido.id
                )
            ).scalars().all()

            comprobar(
                f"{nombre}: dos detalles exactos",
                sorted(
                    (
                        item.producto_id,
                        item.cantidad,
                        item.precio_unitario,
                        item.subtotal
                    )
                    for item in detalles
                ) == [
                    (1, 2, 1000, 2000),
                    (2, 3, 2000, 6000)
                ]
            )

    with servicios.activar():

        print("\n--- Rechazo definitivo confirmado ---")

        antes = servicios.inventory.contadores()

        resultado = servicios.ejecutar(
            "clients-rechazo-definitivo",
            cliente_id=999
        )

        verificar_rechazada(
            "rechazo-confirmado",
            resultado,
            999
        )

        comprobar(
            "Rechazo sin llamadas a Inventory",
            servicios.inventory.contadores()
            == antes
        )

        comprobar(
            "Una validacion de Clients",
            servicios.clients.validaciones == 1
        )

        contadores = servicios.contadores()

        repetido = servicios.ejecutar(
            "clients-rechazo-definitivo",
            cliente_id=999
        )

        comprobar(
            "Reintento devuelve resultado exacto",
            repetido == resultado
        )

        comprobar(
            "Reintento sin llamadas externas",
            servicios.contadores() == contadores
        )

        comprobar(
            "Conflicto con metodo diferente",
            esperar_error(
                lambda: servicios.ejecutar(
                    "clients-rechazo-definitivo",
                    metodo="transferencia",
                    cliente_id=999
                ),
                entorno.idempotencia.ConflictoIdempotencia
            )
        )

        comprobar(
            "Conflicto sin llamadas externas",
            servicios.contadores() == contadores
        )

        print("\n--- Errores tecnicos y recuperacion ---")

        errores = (
            clients.ClientsNoDisponible,
            clients.ClientsNoConfigurado,
            clients.RespuestaClientsInvalida,
            clients.ErrorClients
        )

        for numero, excepcion in enumerate(
            errores,
            start=1
        ):

            clave = f"clients-tecnico-{numero}"

            nombre = f"tecnico-{numero}"

            servicios.clients.error_cliente = (
                excepcion("Error tecnico simulado")
            )

            antes = servicios.inventory.contadores()

            comprobar(
                f"{nombre}: error propagado",
                esperar_error(
                    lambda: servicios.ejecutar(clave),
                    excepcion
                )
            )

            identificador = buscar(clave)

            verificar_iniciada(
                nombre,
                identificador
            )

            comprobar(
                f"{nombre}: sin llamadas a Inventory",
                servicios.inventory.contadores()
                == antes
            )

            servicios.clients.error_cliente = None

            recuperado = servicios.ejecutar(clave)

            verificar_completada(
                f"{nombre}-recuperado",
                recuperado,
                identificador
            )

            comprobar(
                f"{nombre}: una reserva efectiva",
                servicios.inventory.creaciones_efectivas
                == antes[3] + 1
            )

            contadores = servicios.contadores()

            comprobar(
                f"{nombre}: reintento terminal exacto",
                servicios.ejecutar(clave)
                == recuperado
            )

            comprobar(
                f"{nombre}: reintento sin llamadas externas",
                servicios.contadores()
                == contadores
            )

        print("\n--- Identidades inconsistentes ---")

        for numero, cliente_erroneo in enumerate(
            (2, True, "1", None),
            start=1
        ):

            clave = f"clients-identidad-{numero}"

            nombre = f"identidad-{numero}"

            servicios.clients.error_cliente = (
                clients.ClienteNoEncontrado(
                    cliente_erroneo
                )
            )

            antes = servicios.inventory.contadores()

            comprobar(
                f"{nombre}: respuesta invalida detectada",
                esperar_error(
                    lambda: servicios.ejecutar(clave),
                    clients.RespuestaClientsInvalida
                )
            )

            identificador = buscar(clave)

            verificar_iniciada(
                nombre,
                identificador
            )

            comprobar(
                f"{nombre}: sin llamadas a Inventory",
                servicios.inventory.contadores()
                == antes
            )

        servicios.clients.error_cliente = None

        print("\n--- Rollback del rechazo definitivo ---")

        clave = "clients-rollback-rechazo"

        transicion_original = (
            coordinador.aplicar_transicion
        )

        interrupciones = []

        def interrumpir_transicion(*args, **kwargs):

            transicion_original(
                *args,
                **kwargs
            )

            interrupciones.append(True)

            raise InterrupcionSimulada(
                "Interrupcion antes del commit"
            )

        antes = servicios.inventory.contadores()

        with patch.object(
            coordinador,
            "aplicar_transicion",
            side_effect=interrumpir_transicion
        ):

            comprobar(
                "Rollback: interrupcion propagada",
                esperar_error(
                    lambda: servicios.ejecutar(
                        clave,
                        cliente_id=998
                    ),
                    InterrupcionSimulada
                )
            )

        comprobar(
            "Rollback: transicion alcanzada",
            interrupciones == [True]
        )

        identificador = buscar(
            clave,
            cliente_id=998
        )

        verificar_iniciada(
            "rollback",
            identificador
        )

        recuperado = servicios.ejecutar(
            clave,
            cliente_id=998
        )

        verificar_rechazada(
            "rollback-recuperado",
            recuperado,
            998
        )

        comprobar(
            "Rollback: identificador conservado",
            recuperado["identificador_operacion"]
            == identificador
        )

        comprobar(
            "Rollback: sin llamadas a Inventory",
            servicios.inventory.contadores()
            == antes
        )

        contadores = servicios.contadores()

        comprobar(
            "Rollback: reintento terminal exacto",
            servicios.ejecutar(
                clave,
                cliente_id=998
            ) == recuperado
        )

        comprobar(
            "Rollback: reintento sin llamadas externas",
            servicios.contadores() == contadores
        )

    print("\n--- Integridad global ---")

    with entorno.sesiones() as db:

        operaciones = db.execute(
            select(Operacion)
        ).scalars().all()

        pedidos = db.execute(
            select(Pedido)
        ).scalars().all()

        detalles = db.execute(
            select(Detalle)
        ).scalars().all()

        comprobar(
            "Diez operaciones persistidas",
            len(operaciones) == 10
        )

        comprobar(
            "Distribucion exacta de estados",
            Counter(
                operacion.estado
                for operacion in operaciones
            ) == {
                "rechazada": 2,
                "completada": 4,
                "iniciada": 4
            }
        )

        comprobar(
            "Sin fases de reconciliacion",
            all(
                operacion.fase_reconciliacion is None
                for operacion in operaciones
            )
        )

        comprobar(
            "Cuatro pedidos comerciales",
            len(pedidos) == 4
        )

        comprobar(
            "Ocho detalles comerciales",
            len(detalles) == 8
        )

        comprobar(
            "Sin claves idempotentes duplicadas",
            len({
                (
                    operacion.cliente_id,
                    operacion.clave_idempotencia
                )
                for operacion in operaciones
            }) == len(operaciones)
        )

        comprobar(
            "Sin pedidos duplicados por operacion",
            len({
                pedido.identificador_operacion
                for pedido in pedidos
            }) == len(pedidos)
        )

        comprobar(
            "Pedidos asociados solo a operaciones completadas",
            {
                pedido.identificador_operacion
                for pedido in pedidos
            } == {
                operacion.identificador_operacion
                for operacion in operaciones
                if operacion.estado == "completada"
            }
        )

        comprobar(
            "Sin detalles huerfanos",
            {
                detalle.pedido_id
                for detalle in detalles
            } == {
                pedido.id
                for pedido in pedidos
            }
        )

    comprobar(
        "Cuatro reservas efectivas",
        servicios.inventory.creaciones_efectivas == 4
    )

    comprobar(
        "Sin liberaciones indebidas",
        servicios.inventory.liberaciones == 0
        and servicios.inventory.liberaciones_efectivas == 0
    )

    comprobar(
        "Reservas comerciales activas",
        len(servicios.inventory.reservas) == 4
        and all(
            reserva["estado"] == "activa"
            for reserva in servicios.inventory.reservas.values()
        )
    )

    with entorno.motor.connect() as conexion:

        bloqueos = conexion.execute(
            text(
                "SELECT count(*) FROM pg_locks "
                "WHERE locktype = 'advisory' "
                "AND database = "
                "(SELECT oid FROM pg_database "
                "WHERE datname = current_database())"
            )
        ).scalar_one()

        comprobar(
            "Sin bloqueos consultivos residuales",
            bloqueos == 0
        )

    comprobar(
        "Sin conexiones de persistencia ocupadas",
        entorno.motor.pool.checkedout() == 0
    )

    comprobar(
        "Sin conexiones de bloqueo ocupadas",
        entorno.recursos.motor_bloqueos
        .pool.checkedout() == 0
    )

    aprobadas = sum(comprobaciones.values())

    total = len(comprobaciones)

    print("\n--- Resultado final ---")

    print(
        f"Comprobaciones aprobadas: {aprobadas}/{total}"
    )

    assert total == 148

    assert aprobadas == total

    print("Operaciones persistidas: 10")
    print("Operaciones rechazadas: 2")
    print("Operaciones completadas: 4")
    print("Operaciones iniciadas: 4")
    print("Pedidos comerciales: 4")
    print("Detalles comerciales: 8")
    print("Reservas efectivas: 4")
    print("Rechazos definitivos de Clients validados.")
    print("Recuperacion de errores tecnicos validada.")
    print("Rollback y reintentos validados.")
    print("Sin solicitudes HTTP reales.")

    return True
