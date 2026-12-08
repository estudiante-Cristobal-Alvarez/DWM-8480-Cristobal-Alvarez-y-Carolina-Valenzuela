import json

from contextlib import contextmanager
from dataclasses import dataclass

from sqlalchemy import select

from .models import Pedido, DetallePedido

from .calculo_pedido import (
    calcular_importes_pedido,
    ImporteFueraDeRango
)

from .inventory_client import liberar_reserva

from .conexiones_operacion import ConexionesOperacion

from .idempotencia import (
    obtener_o_crear_operacion,
    construir_solicitud_canonica,
    calcular_huella
)

from .bloqueo_operacion import (
    bloquear_operacion
)

from .estado_operacion import (
    ESTADOS_TERMINALES,
    ConflictoEstadoOperacion,
    consultar_operacion,
    obtener_operacion_bloqueada,
    aplicar_transicion,
    registrar_transicion
)

from .inventory_client import (
    ErrorInventory,
    RechazoInventory,
    consultar_reserva,
    reservar_stock,
    normalizar_items
)

from .clients_client import (
    ClienteNoEncontrado,
    RespuestaClientsInvalida
)


@dataclass(frozen=True)
class ContextoOperacion:

    identificador_operacion: str

    reutilizada: bool

    estado: dict


def preparar_operacion(
    recursos: ConexionesOperacion,
    cliente_id,
    clave_idempotencia,
    metodo_pago,
    productos
):

    with recursos.sesiones() as db:

        operacion, reutilizada = (
            obtener_o_crear_operacion(
                db,
                cliente_id,
                clave_idempotencia,
                metodo_pago,
                productos
            )
        )

        identificador = (
            operacion.identificador_operacion
        )

    return identificador, reutilizada


@contextmanager
def abrir_operacion(
    recursos: ConexionesOperacion,
    cliente_id,
    clave_idempotencia,
    metodo_pago,
    productos
):

    identificador, reutilizada = preparar_operacion(
        recursos,
        cliente_id,
        clave_idempotencia,
        metodo_pago,
        productos
    )

    with bloquear_operacion(
        recursos.motor_bloqueos,
        identificador
    ):

        estado_actual = consultar_operacion(
            recursos.sesiones,
            identificador
        )

        yield ContextoOperacion(
            identificador_operacion=identificador,
            reutilizada=reutilizada,
            estado=estado_actual
        )


def obtener_resultado_terminal(
    contexto: ContextoOperacion
):

    estado_actual = contexto.estado

    if estado_actual["estado"] not in ESTADOS_TERMINALES:

        return None

    return {
        "identificador_operacion":
            contexto.identificador_operacion,

        "estado":
            estado_actual["estado"],

        "codigo_resultado":
            estado_actual["codigo_resultado"],

        "resultado":
            estado_actual["resultado"]
    }


class ReservaPendienteReconciliacion(Exception):

    def __init__(self, identificador_operacion):

        self.identificador_operacion = (
            identificador_operacion
        )

        super().__init__(
            "La reserva requiere reconciliacion."
        )


def registrar_estado_reserva(
    recursos: ConexionesOperacion,
    identificador,
    estado_anterior,
    estado_nuevo
):

    return registrar_transicion(
        recursos.sesiones,
        identificador,
        estado_anterior,
        estado_nuevo
    )


class RechazoComercialDefinitivo(Exception):

    def __init__(self, identificador_operacion):

        self.identificador_operacion = identificador_operacion

        super().__init__(
            "La operacion fue rechazada definitivamente."
        )


def procesar_reserva(
    recursos: ConexionesOperacion,
    contexto: ContextoOperacion,
    productos,
    *,
    permitir_rechazo_definitivo=False
):

    identificador = contexto.identificador_operacion

    cantidades = normalizar_items(productos)

    persistidos = obtener_productos_persistidos(
        recursos,
        identificador
    )

    if cantidades != normalizar_items(persistidos):

        raise ConflictoEstadoOperacion(
            "Los productos no corresponden a la "
            "solicitud persistida."
        )

    items = [
        {
            "producto_id": producto_id,
            "cantidad": cantidad
        }
        for producto_id, cantidad
        in sorted(cantidades.items())
    ]

    actual = consultar_operacion(
        recursos.sesiones,
        identificador
    )

    situacion = actual["estado"]

    if situacion not in {
        "iniciada",
        "reservando"
    }:

        raise ConflictoEstadoOperacion(
            "La operacion no admite una nueva "
            "solicitud de reserva en su estado actual."
        )

    if situacion == "iniciada":

        registrar_estado_reserva(
            recursos,
            identificador,
            "iniciada",
            "reservando"
        )

    try:

        respuesta = reservar_stock(
            identificador,
            items
        )

    except ErrorInventory as error:

        rechazo = clasificar_rechazo_definitivo(
            error,
            items,
            (
                permitir_rechazo_definitivo is True
                and situacion == "iniciada"
            )
        )

        if rechazo is not None:

            resultado = {
                "mensaje": rechazo["mensaje"],
                "identificador_operacion": identificador,
                "motivo": rechazo["motivo"],
                "producto_id": rechazo["producto_id"]
            }

            with recursos.sesiones() as db:

                with db.begin():

                    operacion = obtener_operacion_bloqueada(
                        db,
                        identificador
                    )

                    if operacion.estado != "reservando":

                        raise ConflictoEstadoOperacion(
                            "La operacion no conserva "
                            "la intencion de reserva."
                        )

                    pedido_existente = db.execute(
                        select(Pedido.id).where(
                            Pedido.identificador_operacion
                            == identificador
                        )
                    ).scalar_one_or_none()

                    if pedido_existente is not None:

                        raise ConflictoEstadoOperacion(
                            "No se puede rechazar una "
                            "operacion con pedido asociado."
                        )

                    aplicar_transicion(
                        db,
                        identificador,
                        "reservando",
                        "rechazada",
                        rechazo["codigo_resultado"],
                        resultado
                    )

            # Comunicar el rechazo solamente despues
            # de confirmar la transaccion local.

            raise RechazoComercialDefinitivo(
                identificador
            ) from error

        registrar_estado_reserva(
            recursos,
            identificador,
            "reservando",
            "reconciliacion"
        )

        raise ReservaPendienteReconciliacion(
            identificador
        ) from error

    if respuesta["estado"] != "activa":

        registrar_estado_reserva(
            recursos,
            identificador,
            "reservando",
            "reconciliacion"
        )

        raise ReservaPendienteReconciliacion(
            identificador
        )

    registrar_estado_reserva(
        recursos,
        identificador,
        "reservando",
        "reservada"
    )

    return respuesta


def obtener_productos_persistidos(
    recursos: ConexionesOperacion,
    identificador
):

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            try:

                solicitud = json.loads(
                    operacion.solicitud_canonica
                )

                if not isinstance(solicitud, dict):

                    raise ValueError(
                        "Solicitud persistida invalida."
                    )

                canonica = construir_solicitud_canonica(
                    solicitud["cliente_id"],
                    solicitud["metodo_pago"],
                    solicitud["productos"]
                )

                huella = calcular_huella(canonica)

                if (
                    canonica != operacion.solicitud_canonica
                    or huella != operacion.huella_solicitud
                    or solicitud["cliente_id"]
                    != operacion.cliente_id
                ):

                    raise ValueError(
                        "Solicitud persistida inconsistente."
                    )

                cantidades = normalizar_items(
                    solicitud["productos"]
                )

            except (ValueError, TypeError, KeyError):

                raise ConflictoEstadoOperacion(
                    "No fue posible validar la "
                    "solicitud persistida."
                ) from None

    return [
        {
            "producto_id": producto_id,
            "cantidad": cantidad
        }
        for producto_id, cantidad
        in sorted(cantidades.items())
    ]


def recuperar_reserva(
    recursos: ConexionesOperacion,
    contexto: ContextoOperacion
):

    identificador = contexto.identificador_operacion

    actual = consultar_operacion(
        recursos.sesiones,
        identificador
    )

    situacion = actual["estado"]

    if situacion == "reconciliacion":

        if actual["fase_reconciliacion"] != "reservando":

            raise ConflictoEstadoOperacion(
                "La reconciliacion no corresponde "
                "a una intencion de reserva."
            )

    elif situacion != "reservando":

        raise ConflictoEstadoOperacion(
            "La operacion no admite recuperacion "
            "de una reserva incierta."
        )

    items = obtener_productos_persistidos(
        recursos,
        identificador
    )

    try:

        respuesta = consultar_reserva(
            identificador,
            items
        )

    except RechazoInventory as error:

        inexistente = (
            error.codigo == 404
            and error.detalle
            == "Operacion de reserva no encontrada"
        )

        if not inexistente:

            if situacion == "reservando":

                registrar_estado_reserva(
                    recursos,
                    identificador,
                    "reservando",
                    "reconciliacion"
                )

            raise ReservaPendienteReconciliacion(
                identificador
            ) from error

        if situacion == "reconciliacion":

            registrar_estado_reserva(
                recursos,
                identificador,
                "reconciliacion",
                "reservando"
            )

        return procesar_reserva(
            recursos,
            contexto,
            items
        )

    except ErrorInventory as error:

        if situacion == "reservando":

            registrar_estado_reserva(
                recursos,
                identificador,
                "reservando",
                "reconciliacion"
            )

        raise ReservaPendienteReconciliacion(
            identificador
        ) from error

    if respuesta["estado"] != "activa":

        if situacion == "reservando":

            registrar_estado_reserva(
                recursos,
                identificador,
                "reservando",
                "reconciliacion"
            )

        raise ReservaPendienteReconciliacion(
            identificador
        )

    if situacion == "reconciliacion":

        registrar_estado_reserva(
            recursos,
            identificador,
            "reconciliacion",
            "reservando"
        )

    registrar_estado_reserva(
        recursos,
        identificador,
        "reservando",
        "reservada"
    )

    return respuesta


def finalizar_pedido(
    recursos: ConexionesOperacion,
    contexto: ContextoOperacion,
    respuesta_reserva
):

    identificador = contexto.identificador_operacion

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            if operacion.estado != "reservada":

                raise ConflictoEstadoOperacion(
                    "La operacion no se encuentra "
                    "en estado reservado."
                )

            if operacion.fase_reconciliacion is not None:

                raise ConflictoEstadoOperacion(
                    "La operacion conserva una "
                    "fase de reconciliacion."
                )

            try:

                solicitud = json.loads(
                    operacion.solicitud_canonica
                )

                if not isinstance(solicitud, dict):

                    raise ValueError(
                        "Solicitud persistida invalida."
                    )

                canonica = construir_solicitud_canonica(
                    solicitud["cliente_id"],
                    solicitud["metodo_pago"],
                    solicitud["productos"]
                )

                if (
                    canonica != operacion.solicitud_canonica
                    or calcular_huella(canonica)
                    != operacion.huella_solicitud
                    or solicitud["cliente_id"]
                    != operacion.cliente_id
                ):

                    raise ValueError(
                        "Solicitud persistida inconsistente."
                    )

            except (ValueError, TypeError, KeyError):

                raise ConflictoEstadoOperacion(
                    "No fue posible validar la "
                    "solicitud persistida."
                ) from None

            importes = calcular_importes_pedido(
                identificador,
                solicitud["productos"],
                respuesta_reserva
            )

            existente = db.execute(
                select(Pedido.id)
                .where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none()

            if existente is not None:

                raise ConflictoEstadoOperacion(
                    "La operacion ya posee un "
                    "pedido asociado."
                )

            pedido = Pedido(
                identificador_operacion=identificador,
                cliente_id=operacion.cliente_id,
                estado="pendiente",
                total=importes["total"],
                metodo_pago=solicitud["metodo_pago"],
                estado_pago="pendiente",
                codigo_transaccion=None
            )

            for detalle in importes["detalles"]:

                pedido.detalles.append(
                    DetallePedido(
                        producto_id=detalle["producto_id"],
                        cantidad=detalle["cantidad"],
                        precio_unitario=detalle["precio_unitario"],
                        subtotal=detalle["subtotal"]
                    )
                )

            db.add(pedido)

            db.flush()

            resultado = {
                "mensaje": "Pedido creado correctamente",
                "pedido_id": pedido.id,
                "identificador_operacion": identificador,
                "total": pedido.total,
                "estado": pedido.estado,
                "metodo_pago": pedido.metodo_pago,
                "estado_pago": pedido.estado_pago
            }

            resultado_persistido = aplicar_transicion(
                db,
                identificador,
                "reservada",
                "completada",
                201,
                resultado
            )

    return resultado_persistido


class CompensacionPendienteReconciliacion(Exception):

    def __init__(self, identificador_operacion):

        self.identificador_operacion = identificador_operacion

        super().__init__(
            "La compensacion requiere reconciliacion."
        )


def compensar_reserva(
    recursos: ConexionesOperacion,
    contexto: ContextoOperacion,
    respuesta_reserva
):

    identificador = contexto.identificador_operacion

    productos = obtener_productos_persistidos(
        recursos,
        identificador
    )

    actual = consultar_operacion(
        recursos.sesiones,
        identificador
    )

    if actual["estado"] != "reservada":

        raise ConflictoEstadoOperacion(
            "La operacion no admite compensacion inicial."
        )

    # Solo se admite el motivo monetario previsto.
    # Otros errores deben conservar la reserva.

    try:

        calcular_importes_pedido(
            identificador,
            productos,
            respuesta_reserva
        )

    except ImporteFueraDeRango:

        pass

    else:

        raise ConflictoEstadoOperacion(
            "No existe un motivo monetario "
            "definitivo para compensar."
        )

    # La intencion debe quedar persistida antes
    # de solicitar la liberacion remota.

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            if operacion.estado != "reservada":

                raise ConflictoEstadoOperacion(
                    "El estado de la operacion ha cambiado."
                )

            pedido_existente = db.execute(
                select(Pedido.id).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none()

            if pedido_existente is not None:

                raise ConflictoEstadoOperacion(
                    "No se puede compensar una operacion "
                    "con un pedido asociado."
                )

            aplicar_transicion(
                db,
                identificador,
                "reservada",
                "compensando"
            )

    try:

        respuesta = liberar_reserva(
            identificador,
            productos
        )

    except ErrorInventory as error:

        registrar_transicion(
            recursos.sesiones,
            identificador,
            "compensando",
            "reconciliacion"
        )

        raise CompensacionPendienteReconciliacion(
            identificador
        ) from error

    if respuesta["estado"] != "liberada":

        registrar_transicion(
            recursos.sesiones,
            identificador,
            "compensando",
            "reconciliacion"
        )

        raise CompensacionPendienteReconciliacion(
            identificador
        )

    resultado = {
        "mensaje": (
            "No fue posible crear el pedido: "
            "importe comercial fuera de rango."
        ),
        "identificador_operacion": identificador,
        "motivo": "importe_fuera_de_rango",
        "reserva_liberada": True
    }

    return registrar_transicion(
        recursos.sesiones,
        identificador,
        "compensando",
        "compensada",
        422,
        resultado
    )


def recuperar_compensacion(
    recursos: ConexionesOperacion,
    contexto: ContextoOperacion
):

    identificador = contexto.identificador_operacion

    productos = obtener_productos_persistidos(
        recursos,
        identificador
    )

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            situacion = operacion.estado

            if situacion == "reconciliacion":

                if (
                    operacion.fase_reconciliacion
                    != "compensando"
                ):

                    raise ConflictoEstadoOperacion(
                        "La reconciliacion no corresponde "
                        "a una compensacion."
                    )

            elif situacion != "compensando":

                raise ConflictoEstadoOperacion(
                    "La operacion no admite recuperacion "
                    "de compensacion."
                )

            pedido_existente = db.execute(
                select(Pedido.id).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none()

            if pedido_existente is not None:

                raise ConflictoEstadoOperacion(
                    "No se puede recuperar una compensacion "
                    "con un pedido asociado."
                )

    def conservar_reconciliacion():

        actual = consultar_operacion(
            recursos.sesiones,
            identificador
        )

        if actual["estado"] == "compensando":

            registrar_transicion(
                recursos.sesiones,
                identificador,
                "compensando",
                "reconciliacion"
            )

        elif (
            actual["estado"] != "reconciliacion"
            or actual["fase_reconciliacion"]
            != "compensando"
        ):

            raise ConflictoEstadoOperacion(
                "La intencion de compensacion ha cambiado."
            )

    try:

        respuesta = consultar_reserva(
            identificador,
            productos
        )

    except ErrorInventory as error:

        conservar_reconciliacion()

        raise CompensacionPendienteReconciliacion(
            identificador
        ) from error

    estado_remoto = respuesta["estado"]

    if estado_remoto not in {"activa", "liberada"}:

        conservar_reconciliacion()

        raise CompensacionPendienteReconciliacion(
            identificador
        )

    if estado_remoto == "activa":

        # Verificar nuevamente que el motivo monetario
        # sigue siendo definitivo antes de liberar.

        try:

            calcular_importes_pedido(
                identificador,
                productos,
                respuesta
            )

        except ImporteFueraDeRango:

            pass

        except ValueError as error:

            conservar_reconciliacion()

            raise CompensacionPendienteReconciliacion(
                identificador
            ) from error

        else:

            conservar_reconciliacion()

            raise CompensacionPendienteReconciliacion(
                identificador
            )

    # Restaurar exclusivamente la fase original.

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            if operacion.estado != situacion:

                raise ConflictoEstadoOperacion(
                    "El estado de compensacion ha cambiado."
                )

            pedido_existente = db.execute(
                select(Pedido.id).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none()

            if pedido_existente is not None:

                raise ConflictoEstadoOperacion(
                    "La operacion posee un pedido asociado."
                )

            if situacion == "reconciliacion":

                aplicar_transicion(
                    db,
                    identificador,
                    "reconciliacion",
                    "compensando"
                )

    if estado_remoto == "activa":

        try:

            respuesta = liberar_reserva(
                identificador,
                productos
            )

        except ErrorInventory as error:

            conservar_reconciliacion()

            raise CompensacionPendienteReconciliacion(
                identificador
            ) from error

        if respuesta["estado"] != "liberada":

            conservar_reconciliacion()

            raise CompensacionPendienteReconciliacion(
                identificador
            )

    resultado = {
        "mensaje": (
            "No fue posible crear el pedido: "
            "importe comercial fuera de rango."
        ),
        "identificador_operacion": identificador,
        "motivo": "importe_fuera_de_rango",
        "reserva_liberada": True
    }

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            if operacion.estado != "compensando":

                raise ConflictoEstadoOperacion(
                    "La operacion no conserva "
                    "la intencion de compensacion."
                )

            pedido_existente = db.execute(
                select(Pedido.id).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none()

            if pedido_existente is not None:

                raise ConflictoEstadoOperacion(
                    "La operacion posee un pedido asociado."
                )

            resultado_persistido = aplicar_transicion(
                db,
                identificador,
                "compensando",
                "compensada",
                422,
                resultado
            )

    return resultado_persistido


def recuperar_operacion_reservada(
    recursos: ConexionesOperacion,
    contexto: ContextoOperacion
):

    identificador = contexto.identificador_operacion

    productos = obtener_productos_persistidos(
        recursos,
        identificador
    )

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            situacion = operacion.estado

            if situacion == "reconciliacion":

                if operacion.fase_reconciliacion != "reservada":

                    raise ConflictoEstadoOperacion(
                        "La reconciliacion no corresponde "
                        "a una operacion reservada."
                    )

            elif situacion != "reservada":

                raise ConflictoEstadoOperacion(
                    "La operacion no admite recuperacion "
                    "de una reserva confirmada."
                )

            pedido_existente = db.execute(
                select(Pedido.id).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none()

            if pedido_existente is not None:

                raise ConflictoEstadoOperacion(
                    "La operacion reservada posee "
                    "un pedido asociado."
                )

    def conservar_reconciliacion():

        actual = consultar_operacion(
            recursos.sesiones,
            identificador
        )

        if actual["estado"] == "reservada":

            registrar_transicion(
                recursos.sesiones,
                identificador,
                "reservada",
                "reconciliacion"
            )

        elif (
            actual["estado"] != "reconciliacion"
            or actual["fase_reconciliacion"] != "reservada"
        ):

            raise ConflictoEstadoOperacion(
                "La fase de recuperacion ha cambiado."
            )

    try:

        respuesta = consultar_reserva(
            identificador,
            productos
        )

    except ErrorInventory as error:

        conservar_reconciliacion()

        raise ReservaPendienteReconciliacion(
            identificador
        ) from error

    if respuesta["estado"] != "activa":

        conservar_reconciliacion()

        raise ReservaPendienteReconciliacion(
            identificador
        )

    # Validar la estructura y correspondencia de la reserva.
    # Un desbordamiento monetario se tratara posteriormente
    # mediante el componente de compensacion.

    try:

        calcular_importes_pedido(
            identificador,
            productos,
            respuesta
        )

    except ImporteFueraDeRango:

        pass

    except ValueError as error:

        conservar_reconciliacion()

        raise ReservaPendienteReconciliacion(
            identificador
        ) from error

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            if operacion.estado != situacion:

                raise ConflictoEstadoOperacion(
                    "El estado de la operacion ha cambiado."
                )

            if (
                situacion == "reconciliacion"
                and operacion.fase_reconciliacion != "reservada"
            ):

                raise ConflictoEstadoOperacion(
                    "La fase original ha cambiado."
                )

            pedido_existente = db.execute(
                select(Pedido.id).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none()

            if pedido_existente is not None:

                raise ConflictoEstadoOperacion(
                    "La operacion posee un pedido asociado."
                )

            if situacion == "reconciliacion":

                aplicar_transicion(
                    db,
                    identificador,
                    "reconciliacion",
                    "reservada"
                )

    return respuesta


def ejecutar_creacion_pedido(
    recursos: ConexionesOperacion,
    cliente_id,
    clave_idempotencia,
    metodo_pago,
    productos,
    validar_cliente
):

    with abrir_operacion(
        recursos,
        cliente_id,
        clave_idempotencia,
        metodo_pago,
        productos
    ) as contexto:

        identificador = contexto.identificador_operacion

        # Los resultados terminales no requieren repetir
        # validaciones externas ni operaciones de inventario.

        terminal = obtener_resultado_terminal(
            contexto
        )

        if terminal is not None:

            return terminal

        actual = contexto.estado

        situacion = actual["estado"]

        fase = actual["fase_reconciliacion"]

        # Validar la integridad de la solicitud persistida
        # antes de realizar operaciones externas.

        productos_persistidos = obtener_productos_persistidos(
            recursos,
            identificador
        )

        if situacion == "iniciada":

            # La validacion del cliente se ejecuta antes
            # de persistir la intencion de reservar stock.

            try:

                validar_cliente(cliente_id)

            except ClienteNoEncontrado as error:

                if (
                    type(error.cliente_id) is not int
                    or error.cliente_id != cliente_id
                ):

                    raise RespuestaClientsInvalida(
                        "El rechazo no corresponde "
                        "al cliente solicitado."
                    ) from error

                resultado = registrar_rechazo_cliente(
                    recursos,
                    contexto,
                    cliente_id
                )

                return {
                    "identificador_operacion": identificador,
                    "estado": resultado["estado"],
                    "codigo_resultado": resultado["codigo_resultado"],
                    "resultado": resultado["resultado"]
                }

            try:

                respuesta_reserva = procesar_reserva(
                    recursos,
                    contexto,
                    productos_persistidos,
                    permitir_rechazo_definitivo=True
                )

            except RechazoComercialDefinitivo as error:

                if error.identificador_operacion != identificador:

                    raise ConflictoEstadoOperacion(
                        "El rechazo no corresponde "
                        "a la operacion actual."
                    ) from error

                actual_rechazado = consultar_operacion(
                    recursos.sesiones,
                    identificador
                )

                if actual_rechazado["estado"] != "rechazada":

                    raise ConflictoEstadoOperacion(
                        "No se encontro el rechazo persistido."
                    ) from error

                return {
                    "identificador_operacion": identificador,
                    "estado": actual_rechazado["estado"],
                    "codigo_resultado":
                        actual_rechazado["codigo_resultado"],
                    "resultado": actual_rechazado["resultado"]
                }

        elif situacion == "reservando":

            respuesta_reserva = recuperar_reserva(
                recursos,
                contexto
            )

        elif situacion == "reservada":

            respuesta_reserva = recuperar_operacion_reservada(
                recursos,
                contexto
            )

        elif situacion == "compensando":

            resultado = recuperar_compensacion(
                recursos,
                contexto
            )

            return {
                "identificador_operacion": identificador,
                "estado": resultado["estado"],
                "codigo_resultado": resultado["codigo_resultado"],
                "resultado": resultado["resultado"]
            }

        elif situacion == "reconciliacion":

            if fase == "reservando":

                respuesta_reserva = recuperar_reserva(
                    recursos,
                    contexto
                )

            elif fase == "reservada":

                respuesta_reserva = recuperar_operacion_reservada(
                    recursos,
                    contexto
                )

            elif fase == "compensando":

                resultado = recuperar_compensacion(
                    recursos,
                    contexto
                )

                return {
                    "identificador_operacion": identificador,
                    "estado": resultado["estado"],
                    "codigo_resultado": resultado["codigo_resultado"],
                    "resultado": resultado["resultado"]
                }

            else:

                raise ConflictoEstadoOperacion(
                    "La fase de reconciliacion no es valida."
                )

        else:

            raise ConflictoEstadoOperacion(
                "El estado de la operacion no admite "
                "la creacion del pedido."
            )

        # Separar la validacion monetaria de la transaccion
        # comercial para no compensar errores de persistencia
        # cuyo resultado pueda ser incierto.

        try:

            calcular_importes_pedido(
                identificador,
                productos_persistidos,
                respuesta_reserva
            )

        except ImporteFueraDeRango:

            resultado = compensar_reserva(
                recursos,
                contexto,
                respuesta_reserva
            )

        except ValueError as error:

            registrar_transicion(
                recursos.sesiones,
                identificador,
                "reservada",
                "reconciliacion"
            )

            raise ReservaPendienteReconciliacion(
                identificador
            ) from error

        else:

            resultado = finalizar_pedido(
                recursos,
                contexto,
                respuesta_reserva
            )

        return {
            "identificador_operacion": identificador,
            "estado": resultado["estado"],
            "codigo_resultado": resultado["codigo_resultado"],
            "resultado": resultado["resultado"]
        }


def clasificar_rechazo_definitivo(
    error,
    productos,
    primera_solicitud
):

    # Una recuperacion puede corresponder a una
    # operacion remota ejecutada anteriormente.

    if primera_solicitud is not True:

        return None

    if not isinstance(error, RechazoInventory):

        return None

    if type(error.codigo) is not int:

        return None

    if not isinstance(error.detalle, str):

        return None

    cantidades = normalizar_items(productos)

    for producto_id in sorted(cantidades):

        contratos = (
            (
                404,
                f"Producto {producto_id} no encontrado",
                "producto_no_encontrado"
            ),
            (
                409,
                f"Producto {producto_id} no habilitado",
                "producto_no_habilitado"
            ),
            (
                409,
                f"Producto {producto_id} con precio invalido",
                "precio_invalido"
            ),
            (
                409,
                f"Stock insuficiente para producto {producto_id}",
                "stock_insuficiente"
            )
        )

        for codigo, detalle, motivo in contratos:

            if (
                error.codigo == codigo
                and error.detalle == detalle
            ):

                return {
                    "codigo_resultado": codigo,
                    "motivo": motivo,
                    "producto_id": producto_id,
                    "mensaje": detalle
                }

    # No convertir errores desconocidos o ambiguos
    # en resultados comerciales terminales.

    return None


def registrar_rechazo_cliente(
    recursos: ConexionesOperacion,
    contexto: ContextoOperacion,
    cliente_id
):

    identificador = contexto.identificador_operacion

    if (
        type(cliente_id) is not int
        or cliente_id <= 0
    ):

        raise ValueError(
            "El identificador del cliente no es valido."
        )

    resultado = {
        "identificador_operacion": identificador,
        "motivo": "cliente_no_encontrado",
        "cliente_id": cliente_id,
        "mensaje": "Cliente no encontrado"
    }

    with recursos.sesiones() as db:

        with db.begin():

            operacion = obtener_operacion_bloqueada(
                db,
                identificador
            )

            if (
                operacion.estado != "iniciada"
                or operacion.fase_reconciliacion is not None
                or operacion.cliente_id != cliente_id
            ):

                raise ConflictoEstadoOperacion(
                    "La operacion no admite "
                    "el rechazo del cliente."
                )

            pedido = db.execute(
                select(Pedido).where(
                    Pedido.identificador_operacion
                    == identificador
                ).with_for_update()
            ).scalar_one_or_none()

            if pedido is not None:

                raise ConflictoEstadoOperacion(
                    "La operacion ya tiene "
                    "un pedido comercial asociado."
                )

            persistido = aplicar_transicion(
                db,
                identificador,
                "iniciada",
                "rechazada",
                404,
                resultado
            )

    return persistido



def adaptar_consulta_comercial(respuesta):
    """
    Adapta exclusivamente una consulta normalizada de Inventory.
    No modifica la respuesta recibida ni los contratos de escritura.
    """
    from copy import deepcopy
    from .integridad_reserva import IntegridadReservaInvalida

    if not isinstance(respuesta, dict):
        raise IntegridadReservaInvalida(
            "Respuesta de consulta comercial invalida."
        )

    copia = deepcopy(respuesta)

    if "reutilizada" in copia:
        if copia["reutilizada"] is None:
            del copia["reutilizada"]
        elif type(copia["reutilizada"]) is not bool:
            raise IntegridadReservaInvalida(
                "Indicador de reutilizacion invalido."
            )

    return copia



class DecisionComercialPendienteReconciliacion(Exception):

    def __init__(self, pedido_id, identificador_operacion):
        self.pedido_id = pedido_id
        self.identificador_operacion = identificador_operacion

        super().__init__(
            "La decision comercial requiere reconciliacion."
        )


def identificar_operacion_comercial(recursos, pedido_id):
    from .idempotencia_comercial import validar_pedido_id

    from .persistencia_comercial import (
        obtener_pedido_bloqueado,
        verificar_origen_comercial
    )

    validar_pedido_id(pedido_id)

    with recursos.sesiones() as db:
        with db.begin():
            pedido = obtener_pedido_bloqueado(
                db, pedido_id
            )

            verificar_origen_comercial(
                db, pedido
            )

            identificador = pedido.identificador_operacion

    return identificador


def preparar_decision_comercial(
    recursos,
    pedido_id,
    accion,
    identificador,
    codigo_transaccion=None
):
    from .persistencia_comercial import (
        obtener_pedido_bloqueado,
        obtener_o_crear_decision_comercial,
        representar_decision_comercial
    )

    from .estado_comercial import ConflictoEstadoComercial

    from .integridad_comercial import (
        obtener_integridad_pedido_pendiente,
        validar_solicitud_original,
        validar_resultado_original
    )

    from .persistencia_comercial import verificar_origen_comercial

    with recursos.sesiones() as db:
        with db.begin():

            pedido = obtener_pedido_bloqueado(
                db, pedido_id
            )

            if pedido.identificador_operacion != identificador:
                raise ConflictoEstadoComercial(
                    "La operacion original ha cambiado."
                )

            origen = verificar_origen_comercial(
                db, pedido
            )

            validar_solicitud_original(pedido, origen)
            validar_resultado_original(pedido, origen)

            operacion, reutilizada = (
                obtener_o_crear_decision_comercial(
                    db,
                    pedido_id,
                    accion,
                    codigo_transaccion
                )
            )

            decision = representar_decision_comercial(
                operacion
            )

            if decision["estado"] == "completada":
                return decision, None

            contexto = obtener_integridad_pedido_pendiente(
                db, pedido_id
            )

    return decision, contexto


def ejecutar_decision_comercial(
    recursos,
    pedido_id,
    accion,
    codigo_transaccion=None
):
    from .idempotencia_comercial import (
        construir_solicitud_comercial
    )

    from .estado_comercial import (
        ConflictoEstadoComercial
    )

    from .persistencia_comercial import (
        registrar_transicion_comercial,
        registrar_finalizacion_comercial
    )

    from .integridad_reserva import (
        validar_integridad_reserva,
        IntegridadReservaInvalida
    )

    from .inventory_client import consumir_reserva

    construir_solicitud_comercial(
        pedido_id,
        accion,
        codigo_transaccion
    )

    identificador = identificar_operacion_comercial(
        recursos,
        pedido_id
    )

    with bloquear_operacion(
        recursos.motor_bloqueos,
        identificador
    ):

        decision, contexto = preparar_decision_comercial(
            recursos,
            pedido_id,
            accion,
            identificador,
            codigo_transaccion
        )

        estado = decision["estado"]

        if estado == "completada":
            return decision

        if estado not in (
            "iniciada",
            "ejecutando",
            "reconciliacion"
        ):
            raise ConflictoEstadoComercial(
                "Estado comercial incompatible."
            )

        items = contexto["productos"]

        destino = (
            "consumida"
            if accion == "aprobar_pago"
            else "liberada"
        )

        def transicionar(nuevo):
            nonlocal estado

            registrar_transicion_comercial(
                recursos.sesiones,
                pedido_id,
                accion,
                estado,
                nuevo,
                codigo_transaccion
            )

            estado = nuevo

        def pendiente(error, recuperar_terminal=False):
            nonlocal estado

            if recuperar_terminal:
                try:
                    decision_actual, _ = preparar_decision_comercial(
                        recursos,
                        pedido_id,
                        accion,
                        identificador,
                        codigo_transaccion
                    )

                    estado = decision_actual["estado"]

                    if estado == "completada":
                        return decision_actual

                except Exception as error_consulta:
                    raise DecisionComercialPendienteReconciliacion(
                        pedido_id,
                        identificador
                    ) from error_consulta

            if estado == "ejecutando":
                try:
                    transicionar("reconciliacion")

                except Exception as error_transicion:
                    raise DecisionComercialPendienteReconciliacion(
                        pedido_id,
                        identificador
                    ) from error_transicion

            raise DecisionComercialPendienteReconciliacion(
                pedido_id,
                identificador
            ) from error

        try:
            consulta = consultar_reserva(
                identificador,
                items
            )

            respuesta = adaptar_consulta_comercial(
                consulta
            )

            reserva = validar_integridad_reserva(
                contexto,
                respuesta
            )

        except (
            ErrorInventory,
            IntegridadReservaInvalida
        ) as error:

            pendiente(error)

        estado_remoto = reserva["estado_reserva"]

        if estado == "iniciada":

            if estado_remoto != "activa":
                raise ConflictoEstadoComercial(
                    "La decision nueva requiere una reserva activa."
                )

            transicionar("ejecutando")

        elif estado_remoto not in (
            "activa",
            destino
        ):

            pendiente(
                ConflictoEstadoComercial(
                    "Estado remoto incompatible con la decision."
                )
            )

        elif estado == "reconciliacion":

            transicionar("ejecutando")

        if estado_remoto == "activa":

            try:

                if accion == "aprobar_pago":
                    respuesta = consumir_reserva(
                        identificador,
                        items
                    )

                else:
                    respuesta = liberar_reserva(
                        identificador,
                        items
                    )

                reserva = validar_integridad_reserva(
                    contexto,
                    respuesta
                )

                if reserva["estado_reserva"] != destino:
                    raise IntegridadReservaInvalida(
                        "La reserva no alcanzo el estado requerido."
                    )

            except (
                ErrorInventory,
                IntegridadReservaInvalida
            ) as error:

                pendiente(error)

        try:

            return registrar_finalizacion_comercial(
                recursos.sesiones,
                pedido_id,
                accion,
                respuesta,
                codigo_transaccion
            )

        except Exception as error:

            # El efecto remoto puede haberse confirmado.
            # Consultar la decision persistida antes de reconciliar.
            return pendiente(error, recuperar_terminal=True)
