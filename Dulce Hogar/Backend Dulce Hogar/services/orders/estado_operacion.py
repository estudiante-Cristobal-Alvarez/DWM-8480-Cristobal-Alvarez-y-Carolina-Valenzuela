import json

from sqlalchemy import select

from .models import OperacionPedido, Pedido, DetallePedido
from .inventory_client import (
    MAX_ENTERO,
    validar_operacion,
    normalizar_items
)


ESTADOS_TERMINALES = frozenset({
    "completada",
    "rechazada",
    "compensada"
})


FASES_RECONCILIACION = frozenset({
    "reservando",
    "reservada",
    "compensando"
})


TRANSICIONES_PERMITIDAS = {
    "iniciada": frozenset({
        "reservando",
        "rechazada"
    }),

    "reservando": frozenset({
        "reservada",
        "rechazada",
        "reconciliacion"
    }),

    "reservada": frozenset({
        "completada",
        "compensando",
        "reconciliacion"
    }),

    "compensando": frozenset({
        "compensada",
        "reconciliacion"
    }),

    "reconciliacion": frozenset({
        "reservando",
        "reservada",
        "compensando"
    }),

    "completada": frozenset(),

    "rechazada": frozenset(),

    "compensada": frozenset()
}


class ErrorEstadoOperacion(Exception):
    pass


class OperacionNoEncontrada(ErrorEstadoOperacion):
    pass


class ConflictoEstadoOperacion(ErrorEstadoOperacion):
    pass


class ResultadoOperacionInvalido(ErrorEstadoOperacion):
    pass


def validar_transicion(
    estado_actual,
    estado_nuevo
):

    if (
        not isinstance(estado_actual, str)
        or estado_actual not in TRANSICIONES_PERMITIDAS
    ):

        raise ConflictoEstadoOperacion(
            "Estado actual desconocido."
        )

    if (
        not isinstance(estado_nuevo, str)
        or estado_nuevo not in
        TRANSICIONES_PERMITIDAS[estado_actual]
    ):

        raise ConflictoEstadoOperacion(
            "Transicion de operacion no permitida."
        )


def validar_fase_reconciliacion(
    estado,
    fase
):

    if (
        not isinstance(estado, str)
        or estado not in TRANSICIONES_PERMITIDAS
    ):

        raise ConflictoEstadoOperacion(
            "Estado de operacion desconocido."
        )

    if estado == "reconciliacion":

        if (
            not isinstance(fase, str)
            or fase not in FASES_RECONCILIACION
        ):

            raise ConflictoEstadoOperacion(
                "Fase de reconciliacion invalida."
            )

    elif fase is not None:

        raise ConflictoEstadoOperacion(
            "El estado no admite fase de reconciliacion."
        )


def serializar_resultado(
    estado,
    codigo,
    resultado
):

    if estado not in ESTADOS_TERMINALES:

        if codigo is not None or resultado is not None:

            raise ResultadoOperacionInvalido(
                "Un estado no terminal no admite "
                "un resultado definitivo."
            )

        return None

    if type(codigo) is not int:

        raise ResultadoOperacionInvalido(
            "Codigo de resultado invalido."
        )

    if estado == "completada":

        if codigo != 201:

            raise ResultadoOperacionInvalido(
                "Una operacion completada requiere HTTP 201."
            )

    elif not 400 <= codigo <= 599:

        raise ResultadoOperacionInvalido(
            "El resultado de error requiere HTTP 4xx o 5xx."
        )

    if not isinstance(resultado, dict):

        raise ResultadoOperacionInvalido(
            "El resultado debe ser un objeto."
        )

    try:

        return json.dumps(
            resultado,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False
        )

    except (TypeError, ValueError):

        raise ResultadoOperacionInvalido(
            "El resultado no puede serializarse."
        ) from None


def obtener_operacion_bloqueada(
    db,
    identificador
):

    validar_operacion(identificador)

    if not db.in_transaction():

        raise RuntimeError(
            "Se requiere una transaccion activa."
        )

    if db.get_bind().dialect.name != "postgresql":

        raise RuntimeError(
            "El bloqueo de fila requiere PostgreSQL."
        )

    consulta = (
        select(OperacionPedido)
        .where(
            OperacionPedido.identificador_operacion
            == identificador
        )
        .with_for_update()
        .execution_options(
            populate_existing=True
        )
    )

    operacion = db.execute(
        consulta
    ).scalar_one_or_none()

    if operacion is None:

        raise OperacionNoEncontrada(
            "Operacion no encontrada."
        )

    return operacion


def representar_operacion(operacion):

    validar_fase_reconciliacion(
        operacion.estado,
        operacion.fase_reconciliacion
    )

    resultado = None

    if operacion.resultado is not None:

        try:

            resultado = json.loads(
                operacion.resultado
            )

        except (TypeError, ValueError):

            raise ResultadoOperacionInvalido(
                "Resultado persistido invalido."
            ) from None

        if not isinstance(resultado, dict):

            raise ResultadoOperacionInvalido(
                "Resultado persistido incompatible."
            )

    serializar_resultado(
        operacion.estado,
        operacion.codigo_resultado,
        resultado
    )

    return {
        "identificador_operacion":
            operacion.identificador_operacion,

        "cliente_id":
            operacion.cliente_id,

        "estado":
            operacion.estado,

        "fase_reconciliacion":
            operacion.fase_reconciliacion,

        "codigo_resultado":
            operacion.codigo_resultado,

        "resultado":
            resultado
    }


def consultar_operacion(
    sesiones,
    identificador
):

    validar_operacion(identificador)

    with sesiones() as db:

        operacion = db.get(
            OperacionPedido,
            identificador
        )

        if operacion is None:

            raise OperacionNoEncontrada(
                "Operacion no encontrada."
            )

        return representar_operacion(
            operacion
        )


def validar_finalizacion_pedido(
    db,
    operacion,
    resultado
):

    def exigir(condicion, mensaje):

        if not condicion:

            raise ResultadoOperacionInvalido(
                mensaje
            )

    def entero_valido(valor):

        return (
            type(valor) is int
            and 0 < valor <= MAX_ENTERO
        )

    exigir(
        isinstance(resultado, dict),
        "Resultado de finalizacion invalido."
    )

    exigir(
        entero_valido(resultado.get("pedido_id")),
        "Identificador de pedido invalido."
    )

    exigir(
        entero_valido(resultado.get("total")),
        "Total de resultado invalido."
    )

    try:

        solicitud = json.loads(
            operacion.solicitud_canonica
        )

        if not isinstance(solicitud, dict):

            raise ValueError()

        cantidades_esperadas = normalizar_items(
            solicitud.get("productos")
        )

    except (TypeError, ValueError):

        raise ResultadoOperacionInvalido(
            "Solicitud canonica invalida."
        ) from None

    exigir(
        type(solicitud.get("cliente_id")) is int
        and solicitud["cliente_id"] == operacion.cliente_id,
        "Cliente de solicitud incompatible."
    )

    exigir(
        solicitud.get("metodo_pago")
        in ("tarjeta", "transferencia"),
        "Metodo de pago de solicitud invalido."
    )

    db.flush()

    pedido = db.execute(
        select(Pedido)
        .where(
            Pedido.identificador_operacion
            == operacion.identificador_operacion
        )
        .with_for_update()
        .execution_options(
            populate_existing=True
        )
    ).scalar_one_or_none()

    exigir(
        pedido is not None,
        "No existe un pedido asociado a la operacion."
    )

    exigir(
        pedido.id == resultado["pedido_id"],
        "Identificador de pedido incompatible."
    )

    exigir(
        pedido.cliente_id == operacion.cliente_id,
        "Cliente del pedido incompatible."
    )

    exigir(
        pedido.metodo_pago == solicitud["metodo_pago"],
        "Metodo de pago del pedido incompatible."
    )

    exigir(
        pedido.estado == "pendiente"
        and pedido.estado_pago == "pendiente"
        and pedido.codigo_transaccion is None,
        "Estado inicial del pedido incompatible."
    )

    exigir(
        entero_valido(pedido.total),
        "Total del pedido invalido."
    )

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

    exigir(
        len(detalles) == len(cantidades_esperadas),
        "Cantidad de detalles incompatible."
    )

    cantidades_observadas = {}

    total_calculado = 0

    for detalle in detalles:

        exigir(
            entero_valido(detalle.producto_id)
            and entero_valido(detalle.cantidad)
            and entero_valido(detalle.precio_unitario)
            and entero_valido(detalle.subtotal),
            "Detalle de pedido invalido."
        )

        exigir(
            detalle.producto_id not in cantidades_observadas,
            "Producto duplicado en el pedido."
        )

        subtotal_calculado = (
            detalle.cantidad
            * detalle.precio_unitario
        )

        exigir(
            subtotal_calculado == detalle.subtotal,
            "Subtotal de pedido incompatible."
        )

        cantidades_observadas[
            detalle.producto_id
        ] = detalle.cantidad

        total_calculado += subtotal_calculado

        exigir(
            entero_valido(total_calculado),
            "Total calculado fuera de rango."
        )

    exigir(
        cantidades_observadas == cantidades_esperadas,
        "Productos o cantidades incompatibles."
    )

    exigir(
        total_calculado == pedido.total,
        "Total del pedido inconsistente."
    )

    exigir(
        resultado["total"] == pedido.total,
        "Total del resultado incompatible."
    )


def aplicar_transicion(
    db,
    identificador,
    estado_esperado,
    estado_nuevo,
    codigo=None,
    resultado=None
):

    operacion = obtener_operacion_bloqueada(
        db,
        identificador
    )

    if operacion.estado != estado_esperado:

        raise ConflictoEstadoOperacion(
            "El estado de la operacion ha cambiado."
        )

    validar_fase_reconciliacion(
        operacion.estado,
        operacion.fase_reconciliacion
    )

    validar_transicion(
        operacion.estado,
        estado_nuevo
    )

    if operacion.estado == "reconciliacion":

        if estado_nuevo != operacion.fase_reconciliacion:

            raise ConflictoEstadoOperacion(
                "La recuperacion debe conservar "
                "la fase original de la operacion."
            )

    fase_nueva = None

    if estado_nuevo == "reconciliacion":

        fase_nueva = operacion.estado

    validar_fase_reconciliacion(
        estado_nuevo,
        fase_nueva
    )

    resultado_serializado = serializar_resultado(
        estado_nuevo,
        codigo,
        resultado
    )

    if estado_nuevo == "completada":

        validar_finalizacion_pedido(
            db,
            operacion,
            resultado
        )

    operacion.estado = estado_nuevo

    operacion.fase_reconciliacion = fase_nueva

    operacion.codigo_resultado = codigo

    operacion.resultado = resultado_serializado

    db.flush()

    return representar_operacion(
        operacion
    )


def registrar_transicion(
    sesiones,
    identificador,
    estado_esperado,
    estado_nuevo,
    codigo=None,
    resultado=None
):

    if estado_nuevo == "completada":

        raise ConflictoEstadoOperacion(
            "La finalizacion debe realizarse en la "
            "misma transaccion que crea el pedido."
        )

    with sesiones() as db:

        with db.begin():

            respuesta = aplicar_transicion(
                db,
                identificador,
                estado_esperado,
                estado_nuevo,
                codigo,
                resultado
            )

        return respuesta
