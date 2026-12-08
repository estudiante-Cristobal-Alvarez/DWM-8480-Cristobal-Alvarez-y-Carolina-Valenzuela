from .inventory_client import (
    MAX_ENTERO,
    entero_positivo,
    normalizar_items,
    validar_operacion
)


class DatosReservaInvalidos(ValueError):
    pass


class ReservaNoActiva(DatosReservaInvalidos):
    pass


class ImporteFueraDeRango(DatosReservaInvalidos):
    pass


def validar_importe(valor, nombre):

    if not entero_positivo(valor):

        raise DatosReservaInvalidos(
            f"{nombre} debe ser un entero positivo."
        )

    if valor > MAX_ENTERO:

        raise ImporteFueraDeRango(
            f"{nombre} supera el rango monetario permitido."
        )

    return valor


def calcular_importes_pedido(
    operacion,
    items,
    respuesta_reserva
):

    validar_operacion(operacion)

    cantidades_esperadas = normalizar_items(items)

    if not isinstance(respuesta_reserva, dict):

        raise DatosReservaInvalidos(
            "Respuesta de reserva invalida."
        )

    if (
        respuesta_reserva.get(
            "identificador_operacion"
        ) != operacion
    ):

        raise DatosReservaInvalidos(
            "La reserva pertenece a otra operacion."
        )

    if respuesta_reserva.get("estado") != "activa":

        raise ReservaNoActiva(
            "La reserva no se encuentra activa."
        )

    reservas = respuesta_reserva.get("reservas")

    if (
        not isinstance(reservas, list)
        or not 1 <= len(reservas) <= 20
    ):

        raise DatosReservaInvalidos(
            "Lista de reservas invalida."
        )

    cantidades_recibidas = {}
    identificadores = set()

    for reserva in reservas:

        if not isinstance(reserva, dict):

            raise DatosReservaInvalidos(
                "Registro de reserva invalido."
            )

        if (
            reserva.get(
                "identificador_operacion"
            ) != operacion
        ):

            raise DatosReservaInvalidos(
                "Registro asociado a otra operacion."
            )

        if reserva.get("estado") != "activa":

            raise ReservaNoActiva(
                "Se encontro una reserva no activa."
            )

        reserva_id = reserva.get("id")
        producto_id = reserva.get("producto_id")
        cantidad = reserva.get("cantidad")
        precio = reserva.get("precio_unitario")

        if (
            not entero_positivo(reserva_id)
            or not entero_positivo(producto_id)
            or producto_id > MAX_ENTERO
            or not entero_positivo(cantidad)
            or cantidad > MAX_ENTERO
            or not entero_positivo(precio)
        ):

            raise DatosReservaInvalidos(
                "Datos numericos de reserva invalidos."
            )

        if reserva_id in identificadores:

            raise DatosReservaInvalidos(
                "Identificador de reserva duplicado."
            )

        if producto_id in cantidades_recibidas:

            raise DatosReservaInvalidos(
                "Producto duplicado en la reserva."
            )

        identificadores.add(reserva_id)

        cantidades_recibidas[producto_id] = cantidad

    if cantidades_recibidas != cantidades_esperadas:

        raise DatosReservaInvalidos(
            "Los productos reservados no coinciden "
            "con los productos solicitados."
        )

    detalles = []
    total = 0

    for reserva in sorted(
        reservas,
        key=lambda registro: registro["producto_id"]
    ):

        producto_id = reserva["producto_id"]
        cantidad = reserva["cantidad"]

        precio = validar_importe(
            reserva["precio_unitario"],
            "Precio unitario"
        )

        subtotal = validar_importe(
            precio * cantidad,
            "Subtotal"
        )

        total = validar_importe(
            total + subtotal,
            "Total del pedido"
        )

        detalles.append({
            "producto_id": producto_id,
            "cantidad": cantidad,
            "precio_unitario": precio,
            "subtotal": subtotal
        })

    return {
        "identificador_operacion": operacion,
        "total": total,
        "detalles": detalles
    }
