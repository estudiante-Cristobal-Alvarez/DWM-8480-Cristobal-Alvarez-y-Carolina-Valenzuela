import hashlib
import json
import re


MAX_ENTERO = 2147483647

ACCIONES_COMERCIALES = frozenset({
    "cancelar_pedido",
    "rechazar_pago",
    "aprobar_pago",
})


class SolicitudComercialInvalida(ValueError):
    pass


class ConflictoIdempotenciaComercial(Exception):
    pass


def validar_pedido_id(pedido_id):
    if (
        type(pedido_id) is not int
        or not 1 <= pedido_id <= MAX_ENTERO
    ):
        raise SolicitudComercialInvalida(
            "Identificador de pedido invalido."
        )

    return pedido_id


def construir_solicitud_comercial(
    pedido_id,
    accion,
    codigo_transaccion=None
):
    validar_pedido_id(pedido_id)

    if (
        type(accion) is not str
        or accion not in ACCIONES_COMERCIALES
    ):
        raise SolicitudComercialInvalida(
            "Accion comercial invalida."
        )

    if accion == "aprobar_pago":
        if (
            type(codigo_transaccion) is not str
            or not re.fullmatch(
                r"[A-Za-z0-9_-]{1,100}",
                codigo_transaccion
            )
        ):
            raise SolicitudComercialInvalida(
                "Codigo de transaccion invalido."
            )

    elif codigo_transaccion is not None:
        raise SolicitudComercialInvalida(
            "La accion no admite codigo de transaccion."
        )

    return json.dumps(
        {
            "pedido_id": pedido_id,
            "accion": accion,
            "codigo_transaccion": codigo_transaccion,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    )


def calcular_huella_comercial(solicitud_canonica):
    if (
        type(solicitud_canonica) is not str
        or not solicitud_canonica
    ):
        raise SolicitudComercialInvalida(
            "Solicitud comercial invalida."
        )

    try:
        datos = json.loads(solicitud_canonica)

        if type(datos) is not dict:
            raise ValueError()

        if set(datos) != {
            "pedido_id",
            "accion",
            "codigo_transaccion"
        }:
            raise ValueError()

        reconstruida = construir_solicitud_comercial(
            datos["pedido_id"],
            datos["accion"],
            datos["codigo_transaccion"]
        )

        if reconstruida != solicitud_canonica:
            raise ValueError()

    except (ValueError, TypeError, KeyError) as error:
        raise SolicitudComercialInvalida(
            "Solicitud comercial no canonica."
        ) from error

    return hashlib.sha256(
        solicitud_canonica.encode("utf-8")
    ).hexdigest()


def verificar_misma_solicitud_comercial(
    operacion,
    solicitud_canonica
):
    huella = calcular_huella_comercial(
        solicitud_canonica
    )

    if (
        operacion.solicitud_canonica != solicitud_canonica
        or operacion.huella_solicitud != huella
    ):
        raise ConflictoIdempotenciaComercial(
            "El pedido tiene otra decision comercial."
        )

    datos = json.loads(solicitud_canonica)

    if (
        type(operacion.pedido_id) is not int
        or operacion.pedido_id != datos["pedido_id"]
        or operacion.accion != datos["accion"]
    ):
        raise ConflictoIdempotenciaComercial(
            "La operacion comercial es inconsistente."
        )
