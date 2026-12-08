from sqlalchemy import select

from .models import (
    Pedido,
    OperacionPedido,
    OperacionComercial,
)

from .idempotencia_comercial import (
    validar_pedido_id,
    construir_solicitud_comercial,
    calcular_huella_comercial,
    verificar_misma_solicitud_comercial,
)

from .estado_comercial import (
    ErrorEstadoComercial,
    ConflictoEstadoComercial,
    validar_estado_comercial,
    deserializar_resultado_comercial,
)

from .inventory_client import validar_operacion


class PedidoComercialNoEncontrado(ErrorEstadoComercial):
    pass


class PedidoSinReservaVerificable(ErrorEstadoComercial):
    pass


def exigir_transaccion_comercial(db):

    if not db.in_transaction():
        raise RuntimeError(
            "Se requiere una transaccion comercial activa."
        )

    if db.get_bind().dialect.name != "postgresql":
        raise RuntimeError(
            "La persistencia comercial requiere PostgreSQL."
        )


def obtener_pedido_bloqueado(db, pedido_id):

    validar_pedido_id(pedido_id)

    exigir_transaccion_comercial(db)

    consulta = (
        select(Pedido)
        .where(Pedido.id == pedido_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    pedido = db.execute(
        consulta
    ).scalar_one_or_none()

    if pedido is None:
        raise PedidoComercialNoEncontrado(
            "Pedido no encontrado."
        )

    return pedido


def verificar_origen_comercial(db, pedido):

    exigir_transaccion_comercial(db)

    identificador = pedido.identificador_operacion

    if identificador is None:
        raise PedidoSinReservaVerificable(
            "El pedido no tiene una reserva verificable."
        )

    try:
        validar_operacion(identificador)

    except ValueError as error:
        raise PedidoSinReservaVerificable(
            "Identificador de reserva invalido."
        ) from error

    consulta = (
        select(OperacionPedido)
        .where(
            OperacionPedido.identificador_operacion
            == identificador
        )
        .execution_options(populate_existing=True)
    )

    origen = db.execute(
        consulta
    ).scalar_one_or_none()

    if (
        origen is None
        or origen.estado != "completada"
        or origen.fase_reconciliacion is not None
        or origen.cliente_id != pedido.cliente_id
        or origen.codigo_resultado != 201
        or not origen.resultado
    ):
        raise PedidoSinReservaVerificable(
            "La creacion del pedido no es verificable."
        )

    return origen


def obtener_decision_bloqueada(db, pedido_id):

    validar_pedido_id(pedido_id)

    exigir_transaccion_comercial(db)

    consulta = (
        select(OperacionComercial)
        .where(
            OperacionComercial.pedido_id == pedido_id
        )
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.execute(
        consulta
    ).scalar_one_or_none()


def verificar_pedido_pendiente(pedido):

    if (
        pedido.estado != "pendiente"
        or pedido.estado_pago != "pendiente"
        or pedido.codigo_transaccion is not None
    ):
        raise ConflictoEstadoComercial(
            "El pedido no admite una nueva decision comercial."
        )


def representar_decision_comercial(operacion):

    validar_estado_comercial(operacion.estado)

    verificar_misma_solicitud_comercial(
        operacion,
        operacion.solicitud_canonica
    )

    resultado = deserializar_resultado_comercial(
        operacion.estado,
        operacion.codigo_resultado,
        operacion.resultado
    )

    return {
        "id": operacion.id,
        "pedido_id": operacion.pedido_id,
        "accion": operacion.accion,
        "estado": operacion.estado,
        "codigo_resultado": operacion.codigo_resultado,
        "resultado": resultado,
    }


def obtener_o_crear_decision_comercial(
    db,
    pedido_id,
    accion,
    codigo_transaccion=None
):

    solicitud = construir_solicitud_comercial(
        pedido_id,
        accion,
        codigo_transaccion
    )

    huella = calcular_huella_comercial(solicitud)

    exigir_transaccion_comercial(db)

    # El pedido actua como punto comun de serializacion
    # para todas las decisiones comerciales.
    pedido = obtener_pedido_bloqueado(
        db,
        pedido_id
    )

    verificar_origen_comercial(db, pedido)

    existente = obtener_decision_bloqueada(
        db,
        pedido_id
    )

    if existente is not None:

        verificar_misma_solicitud_comercial(
            existente,
            solicitud
        )

        representar_decision_comercial(existente)

        if existente.estado != "completada":
            verificar_pedido_pendiente(pedido)

        return existente, True

    verificar_pedido_pendiente(pedido)

    operacion = OperacionComercial(
        pedido_id=pedido_id,
        accion=accion,
        estado="iniciada",
        solicitud_canonica=solicitud,
        huella_solicitud=huella
    )

    db.add(operacion)
    db.flush()

    return operacion, False

def aplicar_transicion_comercial(
    db,
    pedido_id,
    accion,
    estado_esperado,
    estado_nuevo,
    codigo_transaccion=None
):
    from .estado_comercial import (
        validar_transicion_comercial,
        serializar_resultado_comercial
    )

    from .integridad_comercial import (
        obtener_integridad_pedido_pendiente
    )

    exigir_transaccion_comercial(db)

    if db.new or db.dirty or db.deleted:
        raise RuntimeError(
            "La transicion requiere una sesion limpia."
        )

    solicitud = construir_solicitud_comercial(
        pedido_id,
        accion,
        codigo_transaccion
    )

    validar_estado_comercial(estado_esperado)
    validar_estado_comercial(estado_nuevo)

    if estado_nuevo == "completada":
        raise ConflictoEstadoComercial(
            "La finalizacion comercial requiere "
            "una actualizacion atomica del pedido."
        )

    pedido = obtener_pedido_bloqueado(
        db,
        pedido_id
    )

    verificar_origen_comercial(
        db,
        pedido
    )

    operacion = obtener_decision_bloqueada(
        db,
        pedido_id
    )

    if operacion is None:
        raise ConflictoEstadoComercial(
            "No existe una decision comercial persistida."
        )

    verificar_misma_solicitud_comercial(
        operacion,
        solicitud
    )

    representar_decision_comercial(
        operacion
    )

    if operacion.estado != estado_esperado:
        raise ConflictoEstadoComercial(
            "El estado comercial ha cambiado."
        )

    validar_transicion_comercial(
        operacion.estado,
        estado_nuevo
    )

    verificar_pedido_pendiente(
        pedido
    )

    obtener_integridad_pedido_pendiente(
        db,
        pedido_id
    )

    resultado_serializado = (
        serializar_resultado_comercial(
            estado_nuevo
        )
    )

    operacion.estado = estado_nuevo
    operacion.codigo_resultado = None
    operacion.resultado = resultado_serializado

    db.flush()

    return representar_decision_comercial(
        operacion
    )


def registrar_transicion_comercial(
    sesiones,
    pedido_id,
    accion,
    estado_esperado,
    estado_nuevo,
    codigo_transaccion=None
):
    if estado_nuevo == "completada":
        raise ConflictoEstadoComercial(
            "La finalizacion comercial no puede "
            "registrarse de forma independiente."
        )

    with sesiones() as db:

        with db.begin():

            respuesta = aplicar_transicion_comercial(
                db,
                pedido_id,
                accion,
                estado_esperado,
                estado_nuevo,
                codigo_transaccion
            )

        return respuesta


def aplicar_finalizacion_comercial(
    db,
    pedido_id,
    accion,
    respuesta_reserva,
    codigo_transaccion=None
):
    from .estado_comercial import (
        validar_transicion_comercial,
        serializar_resultado_comercial
    )

    from .integridad_comercial import (
        obtener_integridad_pedido_pendiente
    )

    from .integridad_reserva import (
        validar_integridad_reserva
    )

    exigir_transaccion_comercial(db)

    if db.new or db.dirty or db.deleted:
        raise RuntimeError(
            "La finalizacion requiere una sesion limpia."
        )

    solicitud = construir_solicitud_comercial(
        pedido_id,
        accion,
        codigo_transaccion
    )

    pedido = obtener_pedido_bloqueado(
        db,
        pedido_id
    )

    verificar_origen_comercial(
        db,
        pedido
    )

    operacion = obtener_decision_bloqueada(
        db,
        pedido_id
    )

    if operacion is None:
        raise ConflictoEstadoComercial(
            "No existe una decision comercial persistida."
        )

    verificar_misma_solicitud_comercial(
        operacion,
        solicitud
    )

    representar_decision_comercial(
        operacion
    )

    if operacion.estado != "ejecutando":
        raise ConflictoEstadoComercial(
            "La decision no se encuentra en ejecucion."
        )

    validar_transicion_comercial(
        operacion.estado,
        "completada"
    )

    verificar_pedido_pendiente(
        pedido
    )

    contexto = obtener_integridad_pedido_pendiente(
        db,
        pedido_id
    )

    reserva = validar_integridad_reserva(
        contexto,
        respuesta_reserva
    )

    estado_reserva_esperado = (
        "consumida"
        if accion == "aprobar_pago"
        else "liberada"
    )

    if reserva["estado_reserva"] != estado_reserva_esperado:
        raise ConflictoEstadoComercial(
            "La reserva no presenta el estado terminal requerido."
        )

    if accion == "cancelar_pedido":
        estado_pedido = "cancelado"
        estado_pago = "pendiente"
        mensaje = "Estado actualizado correctamente"

    elif accion == "rechazar_pago":
        estado_pedido = "cancelado"
        estado_pago = "rechazado"
        mensaje = "Estado de pago actualizado correctamente"

    elif accion == "aprobar_pago":
        estado_pedido = "confirmado"
        estado_pago = "aprobado"
        mensaje = "Estado de pago actualizado correctamente"

    else:
        raise ConflictoEstadoComercial(
            "Accion comercial no permitida."
        )

    resultado = {
        "mensaje": mensaje,
        "pedido": {
            "id": pedido.id,
            "cliente_id": pedido.cliente_id,
            "estado": estado_pedido,
            "total": pedido.total,
            "estado_pago": estado_pago
        }
    }

    if accion != "cancelar_pedido":
        resultado["pedido"]["codigo_transaccion"] = (
            codigo_transaccion
        )

    resultado_serializado = (
        serializar_resultado_comercial(
            "completada",
            200,
            resultado
        )
    )

    pedido.estado = estado_pedido
    pedido.estado_pago = estado_pago
    pedido.codigo_transaccion = codigo_transaccion

    operacion.estado = "completada"
    operacion.codigo_resultado = 200
    operacion.resultado = resultado_serializado

    db.flush()

    return representar_decision_comercial(
        operacion
    )


def registrar_finalizacion_comercial(
    sesiones,
    pedido_id,
    accion,
    respuesta_reserva,
    codigo_transaccion=None
):
    with sesiones() as db:

        with db.begin():

            respuesta = aplicar_finalizacion_comercial(
                db,
                pedido_id,
                accion,
                respuesta_reserva,
                codigo_transaccion
            )

        return respuesta
