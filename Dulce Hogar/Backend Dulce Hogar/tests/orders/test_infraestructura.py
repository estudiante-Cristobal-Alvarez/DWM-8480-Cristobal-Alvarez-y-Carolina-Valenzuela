"""Validacion de la infraestructura permanente de Orders."""

import sys

from sqlalchemy import select, func, text

from infraestructura import (
    MODULOS_ORDERS,
    validar_nombre_base
)

from simuladores import ServiciosSimulados


def ejecutar(entorno):

    comprobaciones = {}

    def comprobar(nombre, resultado):

        assert nombre not in comprobaciones, (
            f"Comprobacion duplicada: {nombre}"
        )

        comprobaciones[nombre] = bool(resultado)

        print(
            f"{nombre}: {bool(resultado)}"
        )

        assert resultado, nombre

    def esperar_error(funcion, excepcion):

        try:

            funcion()

        except excepcion:

            return True

        return False

    print("\n--- Proteccion de bases temporales ---")

    comprobar(
        "Nombre temporal efectivo autorizado",
        validar_nombre_base(entorno.nombre_base)
        == entorno.nombre_base
    )

    comprobar(
        "Nombre temporal de ejemplo autorizado",
        validar_nombre_base(
            "orders_test_abcdef123456"
        ) == "orders_test_abcdef123456"
    )

    invalidos = (
        None,
        "",
        "orders",
        "postgres",
        "orders_test_123",
        "orders_test_ABCDEF123456",
        "orders_test_abcdef123456_extra"
    )

    for numero, nombre in enumerate(
        invalidos,
        start=1
    ):

        comprobar(
            f"Nombre no autorizado {numero}",
            esperar_error(
                lambda: validar_nombre_base(nombre),
                ValueError
            )
        )

    print("\n--- Carga aislada de modulos ---")

    comprobar(
        "Paquete aislado disponible",
        sys.modules.get("orders_prueba")
        is entorno.paquete
    )

    for nombre in MODULOS_ORDERS:

        modulo = getattr(
            entorno.paquete,
            nombre
        )

        comprobar(
            f"Modulo aislado {nombre}",
            sys.modules.get(
                f"orders_prueba.{nombre}"
            ) is modulo
        )

    comprobar(
        "Base declarativa independiente",
        entorno.paquete.database.Base
        is not sys.modules[
            "services.orders.database"
        ].Base
    )

    print("\n--- Conexiones y tablas PostgreSQL ---")

    comprobar(
        "Motor de persistencia PostgreSQL",
        entorno.motor.dialect.name
        == "postgresql"
    )

    comprobar(
        "Motor de bloqueo PostgreSQL",
        entorno.recursos.motor_bloqueos
        .dialect.name == "postgresql"
    )

    comprobar(
        "Motores independientes",
        entorno.motor
        is not entorno.recursos.motor_bloqueos
    )

    with entorno.motor.connect() as conexion:

        base_actual = conexion.execute(
            text("SELECT current_database()")
        ).scalar_one()

        comprobar(
            "Base efectiva autorizada",
            base_actual == entorno.nombre_base
        )

        tablas = set(
            conexion.execute(
                text(
                    "SELECT table_name "
                    "FROM information_schema.tables "
                    "WHERE table_schema = 'public' "
                    "AND table_type = 'BASE TABLE'"
                )
            ).scalars()
        )

        comprobar(
            "Tablas temporales exactas",
            tablas == {
                "operaciones_pedido",
                "pedidos",
                "detalle_pedidos",
                "operaciones_comerciales"
            }
        )

    with entorno.sesiones() as db:

        for nombre, modelo in (
            (
                "Operaciones inicialmente vacias",
                entorno.modelos.OperacionPedido
            ),
            (
                "Pedidos inicialmente vacios",
                entorno.modelos.Pedido
            ),
            (
                "Detalles inicialmente vacios",
                entorno.modelos.DetallePedido
            ),
            (
                "Decisiones comerciales inicialmente vacias",
                entorno.modelos.OperacionComercial
            )
        ):

            cantidad = db.execute(
                select(func.count())
                .select_from(modelo)
            ).scalar_one()

            comprobar(
                nombre,
                cantidad == 0
            )

    print("\n--- Simulador de Clients ---")

    servicios = ServiciosSimulados(
        entorno
    )

    cliente = servicios.clients.validar_cliente(1)

    comprobar(
        "Cliente ficticio disponible",
        cliente["id"] == 1
    )

    comprobar(
        "Correo ficticio correcto",
        cliente["correo"]
        == "cliente@example.com"
    )

    comprobar(
        "Primera validacion contabilizada",
        servicios.clients.validaciones == 1
    )

    cliente["nombre"] = "Nombre modificado"

    comprobar(
        "Respuesta independiente del original",
        servicios.clients.validar_cliente(1)["nombre"]
        == "Cliente ficticio"
    )

    comprobar(
        "Cliente inexistente simulado",
        esperar_error(
            lambda: servicios.clients.validar_cliente(999),
            entorno.clients.ClienteNoEncontrado
        )
    )

    servicios.clients.error_cliente = (
        entorno.clients.ClientsNoDisponible(
            "Fallo simulado"
        )
    )

    comprobar(
        "Error tecnico simulado",
        esperar_error(
            lambda: servicios.clients.validar_cliente(1),
            entorno.clients.ClientsNoDisponible
        )
    )

    servicios.clients.error_cliente = None

    comprobar(
        "Cuatro validaciones contabilizadas",
        servicios.clients.validaciones == 4
    )

    print("\n--- Estado inicial de Inventory ---")

    comprobar(
        "Sin reservas iniciales",
        servicios.inventory.reservas == {}
    )

    comprobar(
        "Precios ficticios correctos",
        servicios.inventory.precios
        == {1: 1000, 2: 2000}
    )

    comprobar(
        "Contadores de Inventory iniciales",
        servicios.inventory.contadores()
        == (0, 0, 0, 0, 0)
    )

    comprobar(
        "Sin errores iniciales",
        servicios.inventory.error_reserva is None
        and servicios.inventory.error_consulta is None
        and servicios.inventory.error_liberacion is None
    )

    comprobar(
        "Sin fallos activados",
        not servicios.inventory.fallo_antes_reserva
        and not servicios.inventory.fallo_despues_reserva
        and not servicios.inventory.fallo_despues_liberacion
        and not servicios.inventory.desbordamiento
    )

    print("\n--- Activacion y restauracion ---")

    coordinador = entorno.coordinador

    reserva_original = coordinador.reservar_stock

    consulta_original = coordinador.consultar_reserva

    liberacion_original = coordinador.liberar_reserva

    with servicios.activar():

        comprobar(
            "Reserva sustituida temporalmente",
            coordinador.reservar_stock
            is not reserva_original
        )

        comprobar(
            "Consulta sustituida temporalmente",
            coordinador.consultar_reserva
            is not consulta_original
        )

        comprobar(
            "Liberacion sustituida temporalmente",
            coordinador.liberar_reserva
            is not liberacion_original
        )

    comprobar(
        "Reserva original restaurada",
        coordinador.reservar_stock
        is reserva_original
    )

    comprobar(
        "Consulta original restaurada",
        coordinador.consultar_reserva
        is consulta_original
    )

    comprobar(
        "Liberacion original restaurada",
        coordinador.liberar_reserva
        is liberacion_original
    )

    print("\n--- Integridad final y recursos ---")

    with entorno.sesiones() as db:

        comprobar(
            "Sin operaciones comerciales creadas",
            db.execute(
                select(func.count())
                .select_from(
                    entorno.modelos.OperacionPedido
                )
            ).scalar_one() == 0
        )

        comprobar(
            "Sin pedidos comerciales creados",
            db.execute(
                select(func.count())
                .select_from(
                    entorno.modelos.Pedido
                )
            ).scalar_one() == 0
        )

        comprobar(
            "Sin detalles comerciales creados",
            db.execute(
                select(func.count())
                .select_from(
                    entorno.modelos.DetallePedido
                )
            ).scalar_one() == 0
        )

        comprobar(
            "Sin decisiones comerciales creadas",
            db.execute(
                select(func.count())
                .select_from(
                    entorno.modelos.OperacionComercial
                )
            ).scalar_one() == 0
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

    assert total == 59

    assert aprobadas == total

    print("Infraestructura permanente validada.")
    print("Simuladores basicos validados.")
    print("Sin solicitudes HTTP reales.")
    print("Sin pedidos comerciales creados.")

    return True
