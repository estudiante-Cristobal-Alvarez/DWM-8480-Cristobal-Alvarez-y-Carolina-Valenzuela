import os
import re

import httpx


MAX_ENTERO = 2147483647

PATRON_OPERACION = re.compile(
    r"[A-Za-z0-9_-]{1,128}"
)

ESTADOS_RESERVA = {
    "activa",
    "liberada",
    "consumida"
}


class ErrorInventory(Exception):
    pass


class InventoryNoConfigurado(ErrorInventory):
    pass


class InventoryNoDisponible(ErrorInventory):
    pass


class RespuestaInventoryInvalida(ErrorInventory):
    pass


class RechazoInventory(ErrorInventory):

    def __init__(self, codigo, detalle):

        self.codigo = codigo
        self.detalle = detalle

        super().__init__(
            f"Inventory rechazo la solicitud: HTTP {codigo}"
        )


def validar_operacion(operacion):

    if (
        not isinstance(operacion, str)
        or PATRON_OPERACION.fullmatch(operacion) is None
    ):
        raise ValueError(
            "Identificador de operacion invalido."
        )

    return operacion


def entero_positivo(valor):

    return type(valor) is int and valor > 0


def normalizar_items(items):

    if (
        not isinstance(items, list)
        or not 1 <= len(items) <= 20
    ):
        raise ValueError(
            "Cantidad de productos invalida."
        )

    cantidades = {}

    for item in items:

        if not isinstance(item, dict):
            raise ValueError("Producto invalido.")

        producto_id = item.get("producto_id")
        cantidad = item.get("cantidad")

        if (
            not entero_positivo(producto_id)
            or producto_id > MAX_ENTERO
            or not entero_positivo(cantidad)
            or cantidad > MAX_ENTERO
        ):
            raise ValueError(
                "Producto o cantidad fuera de rango."
            )

        if producto_id in cantidades:
            raise ValueError(
                "No se permiten productos duplicados."
            )

        cantidades[producto_id] = cantidad

    return cantidades


def obtener_configuracion():

    url = os.getenv("INVENTORY_URL", "").strip()
    secreto = os.getenv("INVENTORY_INTERNAL_SECRET")

    if not url or not secreto:
        raise InventoryNoConfigurado(
            "Comunicacion con Inventory no configurada."
        )

    try:

        direccion = httpx.URL(url)

        if (
            direccion.scheme not in ("http", "https")
            or not direccion.host
            or direccion.username
            or direccion.password
            or direccion.query
            or direccion.fragment
            or direccion.path not in ("", "/")
        ):
            raise ValueError("URL invalida.")

    except (ValueError, httpx.InvalidURL):

        raise InventoryNoConfigurado(
            "Direccion de Inventory invalida."
        ) from None

    return (
        url.rstrip("/"),
        {"X-Inventory-Secret": secreto}
    )


def solicitar_inventory(
    metodo,
    ruta,
    codigo_esperado,
    datos=None
):

    url, headers = obtener_configuracion()

    try:

        with httpx.Client(
            timeout=httpx.Timeout(5.0, connect=3.0),
            follow_redirects=False,
            trust_env=False
        ) as cliente:

            argumentos = {"headers": headers}

            if datos is not None:
                argumentos["json"] = datos

            respuesta = cliente.request(
                metodo,
                url + ruta,
                **argumentos
            )

    except httpx.RequestError:

        raise InventoryNoDisponible(
            "No fue posible confirmar la respuesta de Inventory."
        ) from None

    if respuesta.status_code in (404, 409, 422):

        try:

            cuerpo = respuesta.json()

            detalle = (
                cuerpo.get("detail")
                if isinstance(cuerpo, dict)
                else None
            )

        except ValueError:

            detalle = None

        if not isinstance(detalle, (str, list)):
            raise RespuestaInventoryInvalida(
                "Respuesta de rechazo invalida."
            )

        raise RechazoInventory(
            respuesta.status_code,
            detalle
        )

    if respuesta.status_code in (401, 403):

        raise InventoryNoConfigurado(
            "Autenticacion interna de Inventory rechazada."
        )

    if respuesta.status_code >= 500:

        raise InventoryNoDisponible(
            "Inventory no pudo confirmar la operacion."
        )

    if respuesta.status_code != codigo_esperado:

        raise RespuestaInventoryInvalida(
            "Codigo HTTP inesperado de Inventory."
        )

    try:

        cuerpo = respuesta.json()

    except ValueError:

        raise RespuestaInventoryInvalida(
            "Inventory devolvio una respuesta no JSON."
        ) from None

    if not isinstance(cuerpo, dict):

        raise RespuestaInventoryInvalida(
            "Estructura de respuesta invalida."
        )

    return cuerpo


def validar_respuesta_reservas(
    respuesta,
    operacion,
    cantidades_esperadas=None,
    estado_esperado=None,
    requiere_reutilizada=False
):

    def invalida():

        raise RespuestaInventoryInvalida(
            "Contrato de reservas de Inventory invalido."
        )

    if respuesta.get(
        "identificador_operacion"
    ) != operacion:

        invalida()

    if requiere_reutilizada or "reutilizada" in respuesta:

        if type(respuesta.get("reutilizada")) is not bool:
            invalida()

    reservas = respuesta.get("reservas")

    if (
        not isinstance(reservas, list)
        or not 1 <= len(reservas) <= 20
    ):
        invalida()

    cantidades = {}
    estados = set()
    identificadores = set()

    for reserva in reservas:

        if not isinstance(reserva, dict):
            invalida()

        if reserva.get(
            "identificador_operacion"
        ) != operacion:

            invalida()

        reserva_id = reserva.get("id")
        producto_id = reserva.get("producto_id")
        cantidad = reserva.get("cantidad")
        precio = reserva.get("precio_unitario")
        estado = reserva.get("estado")

        if (
            not entero_positivo(reserva_id)
            or not entero_positivo(producto_id)
            or producto_id > MAX_ENTERO
            or not entero_positivo(cantidad)
            or cantidad > MAX_ENTERO
            or not entero_positivo(precio)
        ):
            invalida()

        if (
            reserva_id in identificadores
            or producto_id in cantidades
        ):
            invalida()

        if (
            not isinstance(estado, str)
            or estado not in ESTADOS_RESERVA
        ):
            invalida()

        identificadores.add(reserva_id)
        cantidades[producto_id] = cantidad
        estados.add(estado)

    if len(estados) != 1:
        invalida()

    if (
        cantidades_esperadas is not None
        and cantidades != cantidades_esperadas
    ):
        invalida()

    estado_actual = next(iter(estados))

    if estado_esperado is not None:

        if (
            estado_actual != estado_esperado
            or respuesta.get("estado") != estado_esperado
        ):
            invalida()

    if (
        "estado" in respuesta
        and respuesta["estado"] != estado_actual
    ):
        invalida()

    return {
        "identificador_operacion": operacion,
        "estado": estado_actual,
        "reutilizada": respuesta.get("reutilizada"),
        "reservas": sorted(
            reservas,
            key=lambda reserva: reserva["producto_id"]
        )
    }


def reservar_stock(operacion, items):

    validar_operacion(operacion)

    cantidades = normalizar_items(items)

    datos = {
        "identificador_operacion": operacion,
        "items": [
            {
                "producto_id": producto_id,
                "cantidad": cantidad
            }
            for producto_id, cantidad
            in sorted(cantidades.items())
        ]
    }

    respuesta = solicitar_inventory(
        "POST",
        "/reservations",
        201,
        datos
    )

    return validar_respuesta_reservas(
        respuesta,
        operacion,
        cantidades_esperadas=cantidades,
        requiere_reutilizada=True
    )


def consultar_reserva(operacion, items=None):

    validar_operacion(operacion)

    cantidades = (
        normalizar_items(items)
        if items is not None
        else None
    )

    respuesta = solicitar_inventory(
        "GET",
        f"/reservations/{operacion}",
        200
    )

    return validar_respuesta_reservas(
        respuesta,
        operacion,
        cantidades_esperadas=cantidades
    )


def liberar_reserva(operacion, items):

    validar_operacion(operacion)

    cantidades = normalizar_items(items)

    respuesta = solicitar_inventory(
        "POST",
        f"/reservations/{operacion}/release",
        200
    )

    return validar_respuesta_reservas(
        respuesta,
        operacion,
        cantidades_esperadas=cantidades,
        estado_esperado="liberada",
        requiere_reutilizada=True
    )


def consumir_reserva(operacion, items):

    validar_operacion(operacion)

    cantidades = normalizar_items(items)

    respuesta = solicitar_inventory(
        "POST",
        f"/reservations/{operacion}/consume",
        200
    )

    return validar_respuesta_reservas(
        respuesta,
        operacion,
        cantidades_esperadas=cantidades,
        estado_esperado="consumida",
        requiere_reutilizada=True
    )
