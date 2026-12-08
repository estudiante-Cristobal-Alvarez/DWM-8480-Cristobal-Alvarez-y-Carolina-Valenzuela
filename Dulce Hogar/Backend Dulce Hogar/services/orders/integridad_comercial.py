import json

from sqlalchemy import select

from .models import DetallePedido

from .idempotencia import (
    construir_solicitud_canonica,
    calcular_huella,
    validar_entero_positivo,
    validar_clave_idempotencia
)

from .inventory_client import validar_operacion

from .estado_operacion import (
    validar_finalizacion_pedido,
    serializar_resultado,
    ResultadoOperacionInvalido
)

from .estado_comercial import ErrorEstadoComercial

from .persistencia_comercial import (
    exigir_transaccion_comercial,
    obtener_pedido_bloqueado,
    verificar_origen_comercial,
    verificar_pedido_pendiente
)


class IntegridadComercialInvalida(ErrorEstadoComercial):
    pass


def validar_solicitud_original(pedido, origen):

    try:
        validar_operacion(
            pedido.identificador_operacion
        )

        validar_entero_positivo(
            pedido.id,
            "pedido_id"
        )

        validar_entero_positivo(
            pedido.cliente_id,
            "cliente_id"
        )

        validar_entero_positivo(
            origen.cliente_id,
            "cliente_id"
        )

        validar_clave_idempotencia(
            origen.clave_idempotencia
        )

        solicitud = json.loads(
            origen.solicitud_canonica
        )

        if not isinstance(solicitud, dict):
            raise ValueError()

        canonica = construir_solicitud_canonica(
            solicitud["cliente_id"],
            solicitud["metodo_pago"],
            solicitud["productos"]
        )

        if (
            origen.identificador_operacion
            != pedido.identificador_operacion
            or origen.estado != "completada"
            or origen.fase_reconciliacion is not None
            or canonica != origen.solicitud_canonica
            or calcular_huella(canonica)
            != origen.huella_solicitud
            or solicitud["cliente_id"]
            != origen.cliente_id
            or origen.cliente_id != pedido.cliente_id
            or solicitud["metodo_pago"]
            != pedido.metodo_pago
        ):
            raise ValueError()

    except (ValueError, TypeError, KeyError):
        raise IntegridadComercialInvalida(
            "Solicitud original del pedido inconsistente."
        ) from None

    return solicitud


def validar_resultado_original(pedido, origen):

    try:
        validar_entero_positivo(
            pedido.id,
            "pedido_id"
        )

        validar_entero_positivo(
            pedido.total,
            "total"
        )

        validar_operacion(
            pedido.identificador_operacion
        )

        if pedido.metodo_pago not in (
            "tarjeta",
            "transferencia"
        ):
            raise ValueError()

        if (
            origen.estado != "completada"
            or origen.fase_reconciliacion is not None
            or origen.identificador_operacion
            != pedido.identificador_operacion
            or type(origen.codigo_resultado) is not int
            or origen.codigo_resultado != 201
        ):
            raise ValueError()

        resultado = json.loads(origen.resultado)

        esperado = {
            "mensaje": "Pedido creado correctamente",
            "pedido_id": pedido.id,
            "identificador_operacion":
                pedido.identificador_operacion,
            "total": pedido.total,
            "estado": "pendiente",
            "metodo_pago": pedido.metodo_pago,
            "estado_pago": "pendiente"
        }

        if not isinstance(resultado, dict):
            raise ValueError()

        if (
            type(resultado.get("pedido_id")) is not int
            or type(resultado.get("total")) is not int
            or resultado != esperado
        ):
            raise ValueError()

        serializado = serializar_resultado(
            "completada",
            201,
            resultado
        )

        if serializado != origen.resultado:
            raise ValueError()

    except (
        ValueError,
        TypeError,
        KeyError,
        ResultadoOperacionInvalido
    ):
        raise IntegridadComercialInvalida(
            "Resultado original del pedido inconsistente."
        ) from None

    return resultado


def obtener_integridad_pedido_pendiente(db, pedido_id):

    exigir_transaccion_comercial(db)

    if db.new or db.dirty or db.deleted:
        raise RuntimeError(
            "La validacion requiere una sesion "
            "sin modificaciones pendientes."
        )

    pedido = obtener_pedido_bloqueado(
        db,
        pedido_id
    )

    verificar_pedido_pendiente(pedido)

    origen = verificar_origen_comercial(
        db,
        pedido
    )

    solicitud = validar_solicitud_original(
        pedido,
        origen
    )

    resultado = validar_resultado_original(
        pedido,
        origen
    )

    try:
        validar_finalizacion_pedido(
            db,
            origen,
            resultado
        )

    except ResultadoOperacionInvalido as error:
        raise IntegridadComercialInvalida(
            "Los detalles o importes del pedido "
            "no conservan su integridad."
        ) from error

    detalles = db.execute(
        select(DetallePedido)
        .where(
            DetallePedido.pedido_id == pedido.id
        )
        .order_by(DetallePedido.producto_id)
        .with_for_update()
        .execution_options(
            populate_existing=True
        )
    ).scalars().all()

    return {
        "pedido_id": pedido.id,
        "identificador_operacion":
            pedido.identificador_operacion,
        "cliente_id": pedido.cliente_id,
        "metodo_pago": pedido.metodo_pago,
        "total": pedido.total,
        "productos": solicitud["productos"],
        "detalles": [
            {
                "producto_id": detalle.producto_id,
                "cantidad": detalle.cantidad,
                "precio_unitario": detalle.precio_unitario,
                "subtotal": detalle.subtotal
            }
            for detalle in detalles
        ]
    }
