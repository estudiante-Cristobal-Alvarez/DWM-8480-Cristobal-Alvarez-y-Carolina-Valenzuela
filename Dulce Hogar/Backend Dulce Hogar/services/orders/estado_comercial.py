import json


ESTADOS_COMERCIALES = frozenset({
    "iniciada",
    "ejecutando",
    "reconciliacion",
    "completada",
})

TRANSICIONES_COMERCIALES = {
    "iniciada": frozenset({"ejecutando"}),
    "ejecutando": frozenset({
        "completada",
        "reconciliacion",
    }),
    "reconciliacion": frozenset({"ejecutando"}),
    "completada": frozenset(),
}


class ErrorEstadoComercial(Exception):
    pass


class ConflictoEstadoComercial(ErrorEstadoComercial):
    pass


class ResultadoComercialInvalido(ErrorEstadoComercial):
    pass


def validar_estado_comercial(estado):
    if (
        type(estado) is not str
        or estado not in ESTADOS_COMERCIALES
    ):
        raise ConflictoEstadoComercial(
            "Estado comercial invalido."
        )

    return estado


def validar_transicion_comercial(
    estado_actual,
    estado_nuevo
):
    validar_estado_comercial(estado_actual)
    validar_estado_comercial(estado_nuevo)

    if (
        estado_nuevo
        not in TRANSICIONES_COMERCIALES[estado_actual]
    ):
        raise ConflictoEstadoComercial(
            "Transicion comercial no permitida."
        )


def serializar_resultado_comercial(
    estado,
    codigo=None,
    resultado=None
):
    validar_estado_comercial(estado)

    if estado != "completada":

        if codigo is not None or resultado is not None:
            raise ResultadoComercialInvalido(
                "Una operacion no terminal no admite resultado."
            )

        return None

    if type(codigo) is not int or codigo != 200:
        raise ResultadoComercialInvalido(
            "Codigo de resultado comercial invalido."
        )

    if type(resultado) is not dict or not resultado:
        raise ResultadoComercialInvalido(
            "Resultado comercial invalido."
        )

    try:
        return json.dumps(
            resultado,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False
        )

    except (TypeError, ValueError, OverflowError) as error:
        raise ResultadoComercialInvalido(
            "Resultado comercial no serializable."
        ) from error


def deserializar_resultado_comercial(
    estado,
    codigo,
    resultado
):
    validar_estado_comercial(estado)

    if estado != "completada":

        serializar_resultado_comercial(
            estado,
            codigo,
            resultado
        )

        return None

    if type(resultado) is not str or not resultado:
        raise ResultadoComercialInvalido(
            "Resultado persistido invalido."
        )

    try:
        datos = json.loads(resultado)

    except (TypeError, ValueError) as error:
        raise ResultadoComercialInvalido(
            "Resultado persistido no interpretable."
        ) from error

    canonico = serializar_resultado_comercial(
        estado,
        codigo,
        datos
    )

    if canonico != resultado:
        raise ResultadoComercialInvalido(
            "Resultado persistido no canonico."
        )

    return datos
