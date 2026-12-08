from copy import deepcopy

from .idempotencia import (
    validar_entero_positivo,
    construir_solicitud_canonica
)

from .inventory_client import (
    validar_operacion,
    normalizar_items,
    validar_respuesta_reservas,
    ErrorInventory
)

from .calculo_pedido import calcular_importes_pedido

from .estado_comercial import ErrorEstadoComercial


class IntegridadReservaInvalida(ErrorEstadoComercial):
    pass


def validar_contexto_reserva(contexto):

    try:

        if not isinstance(contexto, dict):
            raise ValueError()

        validar_entero_positivo(
            contexto["pedido_id"],
            "pedido_id"
        )

        validar_operacion(
            contexto["identificador_operacion"]
        )

        validar_entero_positivo(
            contexto["total"],
            "total"
        )

        construir_solicitud_canonica(
            contexto["cliente_id"],
            contexto["metodo_pago"],
            contexto["productos"]
        )

        productos = contexto["productos"]
        detalles = contexto["detalles"]

        if (
            not isinstance(detalles, list)
            or len(detalles) != len(productos)
        ):
            raise ValueError()

        cantidades = normalizar_items(productos)

        encontrados = set()
        total = 0

        for detalle in detalles:

            if not isinstance(detalle, dict):
                raise ValueError()

            producto_id = detalle["producto_id"]
            cantidad = detalle["cantidad"]
            precio = detalle["precio_unitario"]
            subtotal = detalle["subtotal"]

            for campo, valor in (
                ("producto_id", producto_id),
                ("cantidad", cantidad),
                ("precio_unitario", precio),
                ("subtotal", subtotal)
            ):

                validar_entero_positivo(
                    valor,
                    campo
                )

            if (
                producto_id in encontrados
                or cantidades.get(producto_id) != cantidad
                or precio * cantidad != subtotal
            ):
                raise ValueError()

            encontrados.add(producto_id)

            total += subtotal

        if (
            encontrados != set(cantidades)
            or total != contexto["total"]
        ):
            raise ValueError()

    except (
        ValueError,
        TypeError,
        KeyError,
        ErrorInventory
    ):
        raise IntegridadReservaInvalida(
            "Contexto local de reserva inconsistente."
        ) from None

    return deepcopy(contexto)


def validar_integridad_reserva(contexto, respuesta):

    contexto = validar_contexto_reserva(
        contexto
    )

    identificador = contexto[
        "identificador_operacion"
    ]

    try:

        if not isinstance(respuesta, dict):
            raise ValueError()

        cantidades = normalizar_items(
            contexto["productos"]
        )

        reserva = validar_respuesta_reservas(
            respuesta,
            identificador,
            cantidades
        )

        estado_original = reserva["estado"]

        if estado_original not in (
            "activa",
            "liberada",
            "consumida"
        ):
            raise ValueError()

        if (
            "estado" in respuesta
            and respuesta["estado"] != estado_original
        ):
            raise ValueError()

        if (
            "reutilizada" in respuesta
            and type(respuesta["reutilizada"]) is not bool
        ):
            raise ValueError()

        # Se reutiliza el calculo monetario mediante
        # una copia independiente de la reserva.
        # El estado real nunca se modifica.

        copia_calculo = deepcopy(reserva)

        copia_calculo["estado"] = "activa"

        for item in copia_calculo["reservas"]:
            item["estado"] = "activa"

        importes = calcular_importes_pedido(
            identificador,
            contexto["productos"],
            copia_calculo
        )

        detalles_locales = sorted(
            contexto["detalles"],
            key=lambda item: item["producto_id"]
        )

        detalles_remotos = sorted(
            importes["detalles"],
            key=lambda item: item["producto_id"]
        )

        if (
            importes["total"] != contexto["total"]
            or detalles_remotos != detalles_locales
        ):
            raise ValueError()

    except (
        ValueError,
        TypeError,
        KeyError,
        ErrorInventory
    ):
        raise IntegridadReservaInvalida(
            "La reserva no coincide con el pedido original."
        ) from None

    return {
        "pedido_id": contexto["pedido_id"],
        "identificador_operacion": identificador,
        "estado_reserva": estado_original,
        "total": importes["total"],
        "detalles": detalles_remotos
    }
