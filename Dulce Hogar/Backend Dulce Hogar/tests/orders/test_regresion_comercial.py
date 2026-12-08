'''Regresion comercial del coordinador de Orders.'''

from collections import Counter

from sqlalchemy import select, text

from simuladores import ServiciosSimulados


def ejecutar(entorno):

    comprobaciones = {}

    servicios = ServiciosSimulados(entorno)

    inventario = servicios.inventory

    coordinador = entorno.coordinador

    Operacion = entorno.modelos.OperacionPedido

    Pedido = entorno.modelos.Pedido

    Detalle = entorno.modelos.DetallePedido

    estado = entorno.paquete.estado_operacion

    def comprobar(nombre, condicion):

        assert nombre not in comprobaciones, nombre

        comprobaciones[nombre] = bool(condicion)

        print(f"{nombre}: {bool(condicion)}")

        assert condicion, nombre

    def esperar_error(funcion, excepcion):

        try:

            funcion()

        except excepcion:

            return True

        return False

    def buscar(clave):

        with entorno.sesiones() as db:

            return db.execute(
                select(
                    Operacion.identificador_operacion
                ).where(
                    Operacion.cliente_id == 1,
                    Operacion.clave_idempotencia == clave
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

    def verificar_completada(nombre, resultado, metodo):

        identificador = resultado[
            "identificador_operacion"
        ]

        comprobar(
            nombre + ": estado completada",
            resultado["estado"] == "completada"
        )

        comprobar(
            nombre + ": codigo 201",
            resultado["codigo_resultado"] == 201
        )

        comprobar(
            nombre + ": total correcto",
            resultado["resultado"]["total"] == 8000
        )

        persistido = consultar(identificador)

        comprobar(
            nombre + ": resultado persistido",
            persistido["resultado"]
            == resultado["resultado"]
        )

        comprobar(
            nombre + ": sin reconciliacion",
            persistido["fase_reconciliacion"] is None
        )

        with entorno.sesiones() as db:

            pedido = db.execute(
                select(Pedido).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one()

            comprobar(
                nombre + ": pedido asociado",
                pedido.id
                == resultado["resultado"]["pedido_id"]
            )

            comprobar(
                nombre + ": datos comerciales",
                pedido.cliente_id == 1
                and pedido.total == 8000
                and pedido.metodo_pago == metodo
            )

            comprobar(
                nombre + ": estados comerciales",
                pedido.estado == "pendiente"
                and pedido.estado_pago == "pendiente"
                and pedido.codigo_transaccion is None
            )

            detalles = db.execute(
                select(Detalle).where(
                    Detalle.pedido_id == pedido.id
                ).order_by(
                    Detalle.producto_id
                )
            ).scalars().all()

            comprobar(
                nombre + ": detalles exactos",
                [
                    (
                        d.producto_id,
                        d.cantidad,
                        d.precio_unitario,
                        d.subtotal
                    )
                    for d in detalles
                ] == [
                    (1, 2, 1000, 2000),
                    (2, 3, 2000, 6000)
                ]
            )

        comprobar(
            nombre + ": reserva activa",
            inventario.reservas[
                identificador
            ]["estado"] == "activa"
        )

    def verificar_reconciliacion(
        nombre,
        identificador
    ):

        actual = consultar(identificador)

        comprobar(
            nombre + ": estado reconciliacion",
            actual["estado"] == "reconciliacion"
        )

        comprobar(
            nombre + ": fase reservando",
            actual["fase_reconciliacion"]
            == "reservando"
        )

        comprobar(
            nombre + ": sin resultado terminal",
            actual["codigo_resultado"] is None
            and actual["resultado"] is None
        )

        comprobar(
            nombre + ": sin pedido",
            sin_pedido(identificador)
        )

    with servicios.activar():

        print("\n--- Creacion normal e idempotencia ---")

        for metodo in ("tarjeta", "transferencia"):

            clave = "reg-normal-" + metodo

            antes = inventario.creaciones_efectivas

            resultado = servicios.ejecutar(
                clave,
                metodo=metodo
            )

            verificar_completada(
                clave,
                resultado,
                metodo
            )

            comprobar(
                clave + ": una reserva efectiva",
                inventario.creaciones_efectivas
                == antes + 1
            )

            contadores = servicios.contadores()

            repetido = servicios.ejecutar(
                clave,
                metodo=metodo,
                items=[
                    {"producto_id": 1, "cantidad": 2},
                    {"producto_id": 2, "cantidad": 3}
                ]
            )

            comprobar(
                clave + ": reintento exacto",
                repetido == resultado
            )

            comprobar(
                clave + ": reintento sin efectos",
                servicios.contadores() == contadores
            )

            comprobar(
                clave + ": conflicto de datos",
                esperar_error(
                    lambda: servicios.ejecutar(
                        clave,
                        metodo=metodo,
                        items=[
                            {
                                "producto_id": 1,
                                "cantidad": 9
                            }
                        ]
                    ),
                    entorno.idempotencia.ConflictoIdempotencia
                )
            )

            comprobar(
                clave + ": conflicto sin efectos",
                servicios.contadores() == contadores
            )

        print("\n--- Rechazos definitivos de Inventory ---")

        contratos = (
            (
                404,
                "Producto 1 no encontrado",
                "producto_no_encontrado"
            ),
            (
                409,
                "Producto 1 no habilitado",
                "producto_no_habilitado"
            ),
            (
                409,
                "Producto 1 con precio invalido",
                "precio_invalido"
            ),
            (
                409,
                "Stock insuficiente para producto 1",
                "stock_insuficiente"
            )
        )

        for numero, contrato in enumerate(
            contratos,
            start=1
        ):

            codigo, mensaje, motivo = contrato

            clave = f"reg-rechazo-{numero}"

            inventario.error_reserva = (
                entorno.inventory.RechazoInventory(
                    codigo,
                    mensaje
                )
            )

            antes = inventario.creaciones_efectivas

            try:

                resultado = servicios.ejecutar(clave)

            finally:

                inventario.error_reserva = None

            identificador = resultado[
                "identificador_operacion"
            ]

            esperado = {
                "mensaje": mensaje,
                "identificador_operacion": identificador,
                "motivo": motivo,
                "producto_id": 1
            }

            comprobar(
                clave + ": estado rechazada",
                resultado["estado"] == "rechazada"
            )

            comprobar(
                clave + ": codigo exacto",
                resultado["codigo_resultado"] == codigo
            )

            comprobar(
                clave + ": resultado exacto",
                resultado["resultado"] == esperado
            )

            actual = consultar(identificador)

            comprobar(
                clave + ": estado persistido",
                actual["estado"] == "rechazada"
            )

            comprobar(
                clave + ": codigo persistido",
                actual["codigo_resultado"] == codigo
            )

            comprobar(
                clave + ": resultado persistido",
                actual["resultado"] == esperado
            )

            comprobar(
                clave + ": sin reconciliacion",
                actual["fase_reconciliacion"] is None
            )

            comprobar(
                clave + ": sin pedido",
                sin_pedido(identificador)
            )

            comprobar(
                clave + ": sin reserva efectiva",
                inventario.creaciones_efectivas == antes
                and identificador not in inventario.reservas
            )

            contadores = servicios.contadores()

            comprobar(
                clave + ": reintento exacto",
                servicios.ejecutar(clave) == resultado
            )

            comprobar(
                clave + ": reintento sin efectos",
                servicios.contadores() == contadores
            )

            comprobar(
                clave + ": conflicto de metodo",
                esperar_error(
                    lambda: servicios.ejecutar(
                        clave,
                        metodo="transferencia"
                    ),
                    entorno.idempotencia.ConflictoIdempotencia
                )
            )

            comprobar(
                clave + ": conflicto sin efectos",
                servicios.contadores() == contadores
            )

        print("\n--- Rechazos ambiguos de Inventory ---")

        ambiguos = (
            entorno.inventory.RechazoInventory(
                404,
                "Producto 99 no encontrado"
            ),
            entorno.inventory.RechazoInventory(
                409,
                "Conflicto de integridad al registrar la reserva"
            ),
            entorno.inventory.RechazoInventory(
                404,
                "Stock insuficiente para producto 1"
            ),
            entorno.inventory.RechazoInventory(
                422,
                "Solicitud invalida"
            ),
            entorno.inventory.InventoryNoDisponible(
                "Inventory temporalmente no disponible"
            ),
            entorno.inventory.RespuestaInventoryInvalida(
                "Respuesta ambigua"
            )
        )

        for numero, error in enumerate(
            ambiguos,
            start=1
        ):

            clave = f"reg-ambiguo-{numero}"

            inventario.error_reserva = error

            antes = inventario.creaciones_efectivas

            try:

                comprobar(
                    clave + ": reconciliacion requerida",
                    esperar_error(
                        lambda: servicios.ejecutar(clave),
                        coordinador.ReservaPendienteReconciliacion
                    )
                )

            finally:

                inventario.error_reserva = None

            identificador = buscar(clave)

            verificar_reconciliacion(
                clave,
                identificador
            )

            comprobar(
                clave + ": sin reserva efectiva",
                inventario.creaciones_efectivas == antes
                and identificador not in inventario.reservas
            )

        print("\n--- Rechazos durante recuperacion ---")

        for numero, contrato in enumerate(
            contratos,
            start=1
        ):

            codigo, mensaje, motivo = contrato

            clave = f"reg-recuperacion-{numero}"

            inventario.fallo_antes_reserva = True

            try:

                comprobar(
                    clave + ": fallo inicial",
                    esperar_error(
                        lambda: servicios.ejecutar(clave),
                        coordinador.ReservaPendienteReconciliacion
                    )
                )

            finally:

                inventario.fallo_antes_reserva = False

            identificador = buscar(clave)

            verificar_reconciliacion(
                clave + "-inicial",
                identificador
            )

            inventario.error_reserva = (
                entorno.inventory.RechazoInventory(
                    codigo,
                    mensaje
                )
            )

            try:

                comprobar(
                    clave + ": rechazo no definitivo",
                    esperar_error(
                        lambda: servicios.ejecutar(clave),
                        coordinador.ReservaPendienteReconciliacion
                    )
                )

            finally:

                inventario.error_reserva = None

            verificar_reconciliacion(
                clave + "-posterior",
                identificador
            )

            comprobar(
                clave + ": identificador conservado",
                buscar(clave) == identificador
            )

            comprobar(
                clave + ": sin reserva efectiva",
                identificador not in inventario.reservas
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
            "Dieciseis operaciones persistidas",
            len(operaciones) == 16
        )

        comprobar(
            "Distribucion exacta de estados",
            Counter(
                op.estado for op in operaciones
            ) == {
                "completada": 2,
                "rechazada": 4,
                "reconciliacion": 10
            }
        )

        comprobar(
            "Fases de reconciliacion correctas",
            all(
                op.fase_reconciliacion
                == (
                    "reservando"
                    if op.estado == "reconciliacion"
                    else None
                )
                for op in operaciones
            )
        )

        comprobar(
            "Dos pedidos comerciales",
            len(pedidos) == 2
        )

        comprobar(
            "Cuatro detalles comerciales",
            len(detalles) == 4
        )

        comprobar(
            "Sin claves idempotentes duplicadas",
            len({
                (op.cliente_id, op.clave_idempotencia)
                for op in operaciones
            }) == len(operaciones)
        )

        ids_completados = {
            op.identificador_operacion
            for op in operaciones
            if op.estado == "completada"
        }

        comprobar(
            "Pedidos asociados solo a completadas",
            {
                pedido.identificador_operacion
                for pedido in pedidos
            } == ids_completados
        )

        comprobar(
            "Sin pedidos duplicados",
            len({
                pedido.identificador_operacion
                for pedido in pedidos
            }) == len(pedidos)
        )

        ids_pedidos = {
            pedido.id for pedido in pedidos
        }

        comprobar(
            "Sin detalles huerfanos",
            all(
                detalle.pedido_id in ids_pedidos
                for detalle in detalles
            )
        )

    comprobar(
        "Dos reservas efectivas",
        inventario.creaciones_efectivas == 2
    )

    comprobar(
        "Sin liberaciones indebidas",
        inventario.liberaciones_efectivas == 0
        and inventario.liberaciones == 0
    )

    comprobar(
        "Reservas activas exactas",
        set(inventario.reservas) == ids_completados
        and all(
            reserva["estado"] == "activa"
            for reserva in inventario.reservas.values()
        )
    )

    with entorno.motor.connect() as conexion:

        bloqueos = conexion.execute(
            text(
                "SELECT count(*) FROM pg_locks "
                "WHERE locktype = 'advisory' "
                "AND database = ("
                "SELECT oid FROM pg_database "
                "WHERE datname = current_database()"
                ")"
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
        entorno.recursos.motor_bloqueos.pool.checkedout()
        == 0
    )

    total = len(comprobaciones)

    aprobadas = sum(comprobaciones.values())

    print("\n--- Resultado final ---")

    print(
        f"Comprobaciones aprobadas: {aprobadas}/{total}"
    )

    assert total == 181, (
        f"Cantidad inesperada de comprobaciones: {total}"
    )

    assert aprobadas == total

    print("Operaciones persistidas: 16")
    print("Operaciones completadas: 2")
    print("Operaciones rechazadas: 4")
    print("Operaciones en reconciliacion: 10")
    print("Pedidos comerciales: 2")
    print("Detalles comerciales: 4")
    print("Reservas efectivas: 2")
    print("Regresion comercial validada.")
    print("Sin solicitudes HTTP reales.")

    return True
