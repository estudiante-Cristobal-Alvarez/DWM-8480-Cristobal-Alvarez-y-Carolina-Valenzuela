'''Regresion de concurrencia e idempotencia de Orders.'''

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Lock, Barrier
from unittest.mock import patch

from sqlalchemy import select, text

from simuladores import ServiciosSimulados


def ejecutar(entorno):

    comprobaciones = {}

    servicios = ServiciosSimulados(entorno)

    inventario = servicios.inventory

    coordinador = entorno.coordinador

    bloqueo = entorno.paquete.bloqueo_operacion

    estado = entorno.paquete.estado_operacion

    Operacion = entorno.modelos.OperacionPedido

    Pedido = entorno.modelos.Pedido

    Detalle = entorno.modelos.DetallePedido

    clave_principal = "conc-principal"

    clave_independiente = "conc-independiente"

    reserva_alcanzada = Event()

    continuar_reserva = Event()

    control = Lock()

    primera_llamada = []

    def comprobar(nombre, condicion):

        assert nombre not in comprobaciones, nombre

        comprobaciones[nombre] = bool(condicion)

        print(f"{nombre}: {bool(condicion)}")

        assert condicion, nombre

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

    def capturar(funcion):

        try:

            return ("resultado", funcion())

        except Exception as error:

            return ("error", error)

    def verificar_completada(
        nombre,
        identificador,
        resultado,
        metodo
    ):

        comprobar(
            nombre + ": identificador correcto",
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
            actual["estado"] == "completada"
            and actual["codigo_resultado"] == 201
            and actual["resultado"]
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

    with servicios.activar():

        reserva_original = coordinador.reservar_stock

        def reserva_controlada(*args, **kwargs):

            with control:

                es_primera = not primera_llamada

                if es_primera:

                    primera_llamada.append(True)

            if es_primera:

                reserva_alcanzada.set()

                if not continuar_reserva.wait(45):

                    raise RuntimeError(
                        "Tiempo de espera de prueba agotado."
                    )

            return reserva_original(*args, **kwargs)

        with patch.object(
            coordinador,
            "reservar_stock",
            side_effect=reserva_controlada
        ):

            with ThreadPoolExecutor(
                max_workers=6
            ) as ejecutor:

                principal = ejecutor.submit(
                    servicios.ejecutar,
                    clave_principal
                )

                try:

                    print("\n--- CON-01: Operacion principal ---")

                    comprobar(
                        "Primera solicitud alcanza reserva",
                        reserva_alcanzada.wait(15)
                    )

                    comprobar(
                        "Solicitud principal en procesamiento",
                        not principal.done()
                    )

                    id_principal = buscar(
                        clave_principal
                    )

                    actual = consultar(id_principal)

                    comprobar(
                        "Intencion de reserva persistida",
                        actual["estado"] == "reservando"
                    )

                    comprobar(
                        "Sin resultado terminal anticipado",
                        actual["codigo_resultado"] is None
                        and actual["resultado"] is None
                    )

                    comprobar(
                        "Sin reserva efectiva anticipada",
                        inventario.creaciones_efectivas == 0
                    )

                    with entorno.sesiones() as db:

                        comprobar(
                            "Sin pedido comercial anticipado",
                            db.execute(
                                select(Pedido.id)
                            ).scalar_one_or_none() is None
                        )

                    print("\n--- CON-02: Solicitudes concurrentes ---")

                    antes = servicios.contadores()

                    barrera = Barrier(4, timeout=10)

                    def competir():

                        barrera.wait()

                        return capturar(
                            lambda: servicios.ejecutar(
                                clave_principal
                            )
                        )

                    competidores = [
                        ejecutor.submit(competir)
                        for _ in range(4)
                    ]

                    resultados = [
                        futuro.result(timeout=20)
                        for futuro in competidores
                    ]

                    comprobar(
                        "Cuatro solicitudes competidoras",
                        len(resultados) == 4
                    )

                    comprobar(
                        "Cuatro competidores bloqueados",
                        all(
                            tipo == "error"
                            and isinstance(
                                valor,
                                bloqueo.OperacionEnProceso
                            )
                            for tipo, valor in resultados
                        )
                    )

                    comprobar(
                        "Competidores sin efectos externos",
                        servicios.contadores() == antes
                    )

                    comprobar(
                        "Principal conserva procesamiento",
                        not principal.done()
                    )

                    comprobar(
                        "Principal conserva identificador",
                        buscar(clave_principal)
                        == id_principal
                    )

                    print("\n--- CON-03: Conflicto de datos ---")

                    tipo, valor = capturar(
                        lambda: servicios.ejecutar(
                            clave_principal,
                            metodo="transferencia"
                        )
                    )

                    comprobar(
                        "Conflicto de idempotencia detectado",
                        tipo == "error"
                        and isinstance(
                            valor,
                            entorno.idempotencia.ConflictoIdempotencia
                        )
                    )

                    comprobar(
                        "Conflicto sin efectos externos",
                        servicios.contadores() == antes
                    )

                    comprobar(
                        "Conflicto conserva operacion original",
                        consultar(id_principal)["estado"]
                        == "reservando"
                    )

                    print("\n--- CON-04: Operacion independiente ---")

                    independiente = ejecutor.submit(
                        servicios.ejecutar,
                        clave_independiente,
                        metodo="transferencia"
                    )

                    resultado_independiente = (
                        independiente.result(timeout=15)
                    )

                    id_independiente = buscar(
                        clave_independiente
                    )

                    comprobar(
                        "Identificadores independientes",
                        id_independiente != id_principal
                    )

                    verificar_completada(
                        "Independiente",
                        id_independiente,
                        resultado_independiente,
                        "transferencia"
                    )

                    comprobar(
                        "Principal sigue en procesamiento",
                        not principal.done()
                    )

                    comprobar(
                        "Una reserva efectiva independiente",
                        inventario.creaciones_efectivas == 1
                    )

                finally:

                    continuar_reserva.set()

                print("\n--- CON-05: Finalizacion principal ---")

                resultado_principal = principal.result(
                    timeout=20
                )

                verificar_completada(
                    "Principal",
                    id_principal,
                    resultado_principal,
                    "tarjeta"
                )

                comprobar(
                    "Dos reservas efectivas",
                    inventario.creaciones_efectivas == 2
                )

                comprobar(
                    "Sin liberaciones indebidas",
                    inventario.liberaciones_efectivas == 0
                )

        print("\n--- CON-06: Reintentos terminales concurrentes ---")

        antes = servicios.contadores()

        barrera_terminal = Barrier(4, timeout=10)

        def reintentar():

            barrera_terminal.wait()

            return capturar(
                lambda: servicios.ejecutar(
                    clave_principal
                )
            )

        with ThreadPoolExecutor(
            max_workers=4
        ) as ejecutor:

            futuros = [
                ejecutor.submit(reintentar)
                for _ in range(4)
            ]

            resultados_terminales = [
                futuro.result(timeout=20)
                for futuro in futuros
            ]

        comprobar(
            "Cuatro reintentos terminales recibidos",
            len(resultados_terminales) == 4
        )

        comprobar(
            "Resultados concurrentes permitidos",
            all(
                (
                    tipo == "resultado"
                    and valor == resultado_principal
                )
                or (
                    tipo == "error"
                    and isinstance(
                        valor,
                        bloqueo.OperacionEnProceso
                    )
                )
                for tipo, valor in resultados_terminales
            )
        )

        comprobar(
            "Al menos un reintento terminal exitoso",
            any(
                tipo == "resultado"
                for tipo, valor in resultados_terminales
            )
        )

        comprobar(
            "Reintentos concurrentes sin efectos",
            servicios.contadores() == antes
        )

        recuperados = []

        for tipo, valor in resultados_terminales:

            if tipo == "error":

                recuperados.append(
                    servicios.ejecutar(clave_principal)
                )

            else:

                recuperados.append(valor)

        comprobar(
            "Cuatro resultados terminales exactos",
            recuperados == [
                resultado_principal
            ] * 4
        )

        comprobar(
            "Recuperacion de contencion sin efectos",
            servicios.contadores() == antes
        )

        comprobar(
            "Reintento independiente exacto",
            servicios.ejecutar(
                clave_independiente,
                metodo="transferencia"
            ) == resultado_independiente
        )

        comprobar(
            "Reintento independiente sin efectos",
            servicios.contadores() == antes
        )

    print("\n--- CON-07: Integridad global ---")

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
            "Dos operaciones persistidas",
            len(operaciones) == 2
        )

        comprobar(
            "Dos operaciones completadas",
            Counter(
                op.estado for op in operaciones
            ) == {"completada": 2}
        )

        comprobar(
            "Sin fases de reconciliacion",
            all(
                op.fase_reconciliacion is None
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

        comprobar(
            "Pedidos asociados a operaciones correctas",
            {
                pedido.identificador_operacion
                for pedido in pedidos
            } == {
                id_principal,
                id_independiente
            }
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
            "Dos detalles por pedido",
            Counter(
                detalle.pedido_id
                for detalle in detalles
            ) == {
                pedido.id: 2
                for pedido in pedidos
            }
        )

    comprobar(
        "Dos reservas efectivas finales",
        inventario.creaciones_efectivas == 2
    )

    comprobar(
        "Reservas activas exactas",
        set(inventario.reservas) == {
            id_principal,
            id_independiente
        }
        and all(
            reserva["estado"] == "activa"
            for reserva in inventario.reservas.values()
        )
    )

    comprobar(
        "Sin liberaciones efectivas",
        inventario.liberaciones_efectivas == 0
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

    assert total == 65

    assert aprobadas == total

    print("Operaciones persistidas: 2")
    print("Operaciones completadas: 2")
    print("Pedidos comerciales: 2")
    print("Detalles comerciales: 4")
    print("Reservas efectivas: 2")
    print("Liberaciones efectivas: 0")
    print("Competidores bloqueados: 4")
    print("Reintentos terminales recuperados: 4")
    print("Regresion de concurrencia validada.")
    print("Sin solicitudes HTTP reales.")

    return True
