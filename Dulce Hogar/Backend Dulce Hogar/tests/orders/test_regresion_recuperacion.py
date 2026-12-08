'''Regresion de recuperacion y compensacion de Orders.'''

from collections import Counter
from unittest.mock import patch

from sqlalchemy import select, text

from simuladores import (
    ServiciosSimulados,
    InterrupcionSimulada
)


def ejecutar(entorno):

    comprobaciones = {}

    servicios = ServiciosSimulados(entorno)

    inventario = servicios.inventory

    coordinador = entorno.coordinador

    estado = entorno.paquete.estado_operacion

    Operacion = entorno.modelos.OperacionPedido

    Pedido = entorno.modelos.Pedido

    Detalle = entorno.modelos.DetallePedido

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

    def verificar_pendiente(
        nombre,
        identificador,
        situacion,
        fase
    ):

        actual = consultar(identificador)

        comprobar(
            nombre + ": estado esperado",
            actual["estado"] == situacion
        )

        comprobar(
            nombre + ": fase esperada",
            actual["fase_reconciliacion"] == fase
        )

        comprobar(
            nombre + ": sin codigo terminal",
            actual["codigo_resultado"] is None
        )

        comprobar(
            nombre + ": sin resultado terminal",
            actual["resultado"] is None
        )

        comprobar(
            nombre + ": sin pedido comercial",
            sin_pedido(identificador)
        )

    def verificar_completada(
        nombre,
        identificador,
        resultado
    ):

        comprobar(
            nombre + ": identificador conservado",
            resultado["identificador_operacion"]
            == identificador
        )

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

        actual = consultar(identificador)

        comprobar(
            nombre + ": resultado persistido",
            actual["resultado"]
            == resultado["resultado"]
        )

        comprobar(
            nombre + ": sin reconciliacion",
            actual["fase_reconciliacion"] is None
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
                and pedido.metodo_pago == "tarjeta"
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

    def verificar_compensada(
        nombre,
        identificador,
        resultado
    ):

        comprobar(
            nombre + ": identificador conservado",
            resultado["identificador_operacion"]
            == identificador
        )

        comprobar(
            nombre + ": estado compensada",
            resultado["estado"] == "compensada"
        )

        comprobar(
            nombre + ": codigo 422",
            resultado["codigo_resultado"] == 422
        )

        esperado = {
            "mensaje":
                "No fue posible crear el pedido: importe comercial fuera de rango.",
            "identificador_operacion": identificador,
            "motivo": "importe_fuera_de_rango",
            "reserva_liberada": True
        }

        comprobar(
            nombre + ": resultado exacto",
            resultado["resultado"] == esperado
        )

        actual = consultar(identificador)

        comprobar(
            nombre + ": estado persistido",
            actual["estado"] == "compensada"
        )

        comprobar(
            nombre + ": codigo persistido",
            actual["codigo_resultado"] == 422
        )

        comprobar(
            nombre + ": resultado persistido",
            actual["resultado"] == esperado
        )

        comprobar(
            nombre + ": sin reconciliacion",
            actual["fase_reconciliacion"] is None
        )

        comprobar(
            nombre + ": sin pedido comercial",
            sin_pedido(identificador)
        )

        comprobar(
            nombre + ": reserva liberada",
            inventario.reservas[
                identificador
            ]["estado"] == "liberada"
        )

        comprobar(
            nombre + ": detalles liberados",
            all(
                item["estado"] == "liberada"
                for item in inventario.reservas[
                    identificador
                ]["reservas"]
            )
        )

    def verificar_reintento(
        nombre,
        clave,
        resultado
    ):

        antes = servicios.contadores()

        comprobar(
            nombre + ": reintento terminal exacto",
            servicios.ejecutar(clave) == resultado
        )

        comprobar(
            nombre + ": reintento sin efectos",
            servicios.contadores() == antes
        )

    with servicios.activar():

        print("\n--- REC-01: Fallo antes de reservar ---")

        clave = "rec-antes-reserva"

        antes = inventario.creaciones_efectivas

        inventario.fallo_antes_reserva = True

        try:

            comprobar(
                clave + ": fallo detectado",
                esperar_error(
                    lambda: servicios.ejecutar(clave),
                    coordinador.ReservaPendienteReconciliacion
                )
            )

        finally:

            inventario.fallo_antes_reserva = False

        identificador = buscar(clave)

        verificar_pendiente(
            clave,
            identificador,
            "reconciliacion",
            "reservando"
        )

        comprobar(
            clave + ": sin reserva efectiva",
            identificador not in inventario.reservas
            and inventario.creaciones_efectivas == antes
        )

        consultas = inventario.consultas

        resultado = servicios.ejecutar(clave)

        verificar_completada(
            clave + "-recuperado",
            identificador,
            resultado
        )

        comprobar(
            clave + ": consulta de recuperacion",
            inventario.consultas == consultas + 1
        )

        comprobar(
            clave + ": una reserva efectiva",
            inventario.creaciones_efectivas == antes + 1
        )

        verificar_reintento(clave, clave, resultado)

        print("\n--- REC-02 y REC-03: Respuesta perdida y consulta fallida ---")

        clave = "rec-despues-reserva"

        antes = inventario.creaciones_efectivas

        inventario.fallo_despues_reserva = True

        try:

            comprobar(
                clave + ": fallo detectado",
                esperar_error(
                    lambda: servicios.ejecutar(clave),
                    coordinador.ReservaPendienteReconciliacion
                )
            )

        finally:

            inventario.fallo_despues_reserva = False

        identificador = buscar(clave)

        verificar_pendiente(
            clave,
            identificador,
            "reconciliacion",
            "reservando"
        )

        comprobar(
            clave + ": reserva efectiva conservada",
            inventario.creaciones_efectivas == antes + 1
            and inventario.reservas[
                identificador
            ]["estado"] == "activa"
        )

        solicitudes = inventario.solicitudes_reserva

        inventario.error_consulta = (
            entorno.inventory.InventoryNoDisponible(
                "Consulta temporalmente no disponible."
            )
        )

        try:

            comprobar(
                clave + ": fallo de consulta detectado",
                esperar_error(
                    lambda: servicios.ejecutar(clave),
                    coordinador.ReservaPendienteReconciliacion
                )
            )

        finally:

            inventario.error_consulta = None

        verificar_pendiente(
            clave + "-consulta-fallida",
            identificador,
            "reconciliacion",
            "reservando"
        )

        comprobar(
            clave + ": sin nueva solicitud de reserva",
            inventario.solicitudes_reserva == solicitudes
        )

        resultado = servicios.ejecutar(clave)

        verificar_completada(
            clave + "-recuperado",
            identificador,
            resultado
        )

        comprobar(
            clave + ": sin duplicar reserva",
            inventario.creaciones_efectivas == antes + 1
            and inventario.solicitudes_reserva == solicitudes
        )

        verificar_reintento(clave, clave, resultado)

        print("\n--- REC-04: Rollback de creacion del pedido ---")

        clave = "rec-rollback-pedido"

        antes = inventario.creaciones_efectivas

        transicion_original = coordinador.aplicar_transicion

        alcanzada = []

        def interrumpir_transicion(
            db,
            identificador,
            estado_anterior,
            estado_nuevo,
            *args,
            **kwargs
        ):

            resultado = transicion_original(
                db,
                identificador,
                estado_anterior,
                estado_nuevo,
                *args,
                **kwargs
            )

            if estado_nuevo == "completada":

                alcanzada.append(identificador)

                raise InterrupcionSimulada(
                    "Interrupcion antes del commit comercial."
                )

            return resultado

        with patch.object(
            coordinador,
            "aplicar_transicion",
            side_effect=interrumpir_transicion
        ):

            comprobar(
                clave + ": interrupcion propagada",
                esperar_error(
                    lambda: servicios.ejecutar(clave),
                    InterrupcionSimulada
                )
            )

        identificador = buscar(clave)

        comprobar(
            clave + ": transicion alcanzada",
            alcanzada == [identificador]
        )

        verificar_pendiente(
            clave,
            identificador,
            "reservada",
            None
        )

        comprobar(
            clave + ": reserva activa conservada",
            inventario.reservas[
                identificador
            ]["estado"] == "activa"
        )

        solicitudes = inventario.solicitudes_reserva

        resultado = servicios.ejecutar(clave)

        verificar_completada(
            clave + "-recuperado",
            identificador,
            resultado
        )

        comprobar(
            clave + ": sin duplicar reserva",
            inventario.creaciones_efectivas == antes + 1
            and inventario.solicitudes_reserva == solicitudes
        )

        verificar_reintento(clave, clave, resultado)

        print("\n--- REC-05: Compensacion directa ---")

        clave = "rec-compensacion-directa"

        antes_reservas = inventario.creaciones_efectivas

        antes_liberaciones = inventario.liberaciones_efectivas

        inventario.desbordamiento = True

        try:

            resultado = servicios.ejecutar(clave)

        finally:

            inventario.desbordamiento = False

        identificador = buscar(clave)

        verificar_compensada(
            clave,
            identificador,
            resultado
        )

        comprobar(
            clave + ": una reserva efectiva",
            inventario.creaciones_efectivas
            == antes_reservas + 1
        )

        comprobar(
            clave + ": una liberacion efectiva",
            inventario.liberaciones_efectivas
            == antes_liberaciones + 1
        )

        verificar_reintento(clave, clave, resultado)

        print("\n--- REC-06: Fallo antes de liberar ---")

        clave = "rec-antes-liberacion"

        antes_reservas = inventario.creaciones_efectivas

        antes_liberaciones = inventario.liberaciones_efectivas

        inventario.desbordamiento = True

        inventario.error_liberacion = (
            entorno.inventory.InventoryNoDisponible(
                "Liberacion temporalmente no disponible."
            )
        )

        try:

            comprobar(
                clave + ": fallo detectado",
                esperar_error(
                    lambda: servicios.ejecutar(clave),
                    coordinador.CompensacionPendienteReconciliacion
                )
            )

        finally:

            inventario.desbordamiento = False

            inventario.error_liberacion = None

        identificador = buscar(clave)

        verificar_pendiente(
            clave,
            identificador,
            "reconciliacion",
            "compensando"
        )

        comprobar(
            clave + ": reserva activa conservada",
            inventario.reservas[
                identificador
            ]["estado"] == "activa"
        )

        comprobar(
            clave + ": sin liberacion efectiva",
            inventario.liberaciones_efectivas
            == antes_liberaciones
        )

        resultado = servicios.ejecutar(clave)

        verificar_compensada(
            clave + "-recuperado",
            identificador,
            resultado
        )

        comprobar(
            clave + ": sin duplicar reserva",
            inventario.creaciones_efectivas
            == antes_reservas + 1
        )

        comprobar(
            clave + ": una liberacion efectiva",
            inventario.liberaciones_efectivas
            == antes_liberaciones + 1
        )

        verificar_reintento(clave, clave, resultado)

        print("\n--- REC-07: Respuesta de liberacion perdida ---")

        clave = "rec-despues-liberacion"

        antes_reservas = inventario.creaciones_efectivas

        antes_liberaciones = inventario.liberaciones_efectivas

        inventario.desbordamiento = True

        inventario.fallo_despues_liberacion = True

        try:

            comprobar(
                clave + ": fallo detectado",
                esperar_error(
                    lambda: servicios.ejecutar(clave),
                    coordinador.CompensacionPendienteReconciliacion
                )
            )

        finally:

            inventario.desbordamiento = False

            inventario.fallo_despues_liberacion = False

        identificador = buscar(clave)

        verificar_pendiente(
            clave,
            identificador,
            "reconciliacion",
            "compensando"
        )

        comprobar(
            clave + ": reserva ya liberada",
            inventario.reservas[
                identificador
            ]["estado"] == "liberada"
        )

        comprobar(
            clave + ": liberacion efectiva conservada",
            inventario.liberaciones_efectivas
            == antes_liberaciones + 1
        )

        solicitudes = inventario.liberaciones

        resultado = servicios.ejecutar(clave)

        verificar_compensada(
            clave + "-recuperado",
            identificador,
            resultado
        )

        comprobar(
            clave + ": sin duplicar reserva",
            inventario.creaciones_efectivas
            == antes_reservas + 1
        )

        comprobar(
            clave + ": sin duplicar liberacion",
            inventario.liberaciones_efectivas
            == antes_liberaciones + 1
            and inventario.liberaciones == solicitudes
        )

        verificar_reintento(clave, clave, resultado)

    print("\n--- REC-08: Integridad global ---")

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
            "Seis operaciones persistidas",
            len(operaciones) == 6
        )

        comprobar(
            "Distribucion exacta de estados",
            Counter(
                op.estado for op in operaciones
            ) == {
                "completada": 3,
                "compensada": 3
            }
        )

        comprobar(
            "Sin fases de reconciliacion pendientes",
            all(
                op.fase_reconciliacion is None
                for op in operaciones
            )
        )

        comprobar(
            "Tres pedidos comerciales",
            len(pedidos) == 3
        )

        comprobar(
            "Seis detalles comerciales",
            len(detalles) == 6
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

        ids_compensados = {
            op.identificador_operacion
            for op in operaciones
            if op.estado == "compensada"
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
        "Seis reservas efectivas",
        inventario.creaciones_efectivas == 6
    )

    comprobar(
        "Tres liberaciones efectivas",
        inventario.liberaciones_efectivas == 3
    )

    comprobar(
        "Reservas activas exactas",
        {
            identificador
            for identificador, reserva
            in inventario.reservas.items()
            if reserva["estado"] == "activa"
        } == ids_completados
    )

    comprobar(
        "Reservas liberadas exactas",
        {
            identificador
            for identificador, reserva
            in inventario.reservas.items()
            if reserva["estado"] == "liberada"
        } == ids_compensados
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

    assert total == 149

    assert aprobadas == total

    print("Operaciones persistidas: 6")
    print("Operaciones completadas: 3")
    print("Operaciones compensadas: 3")
    print("Pedidos comerciales: 3")
    print("Detalles comerciales: 6")
    print("Reservas efectivas: 6")
    print("Liberaciones efectivas: 3")
    print("Regresion de recuperacion validada.")
    print("Sin solicitudes HTTP reales.")

    return True
