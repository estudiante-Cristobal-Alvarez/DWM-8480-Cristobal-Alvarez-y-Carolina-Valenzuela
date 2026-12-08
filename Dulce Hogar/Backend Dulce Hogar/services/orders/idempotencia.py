import hashlib
import json
import re
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import OperacionPedido


MAX_ENTERO = 2147483647
MAX_PRODUCTOS = 20

PATRON_CLAVE = re.compile(
    r"[A-Za-z0-9_-]{1,128}"
)


class SolicitudInvalida(ValueError):
    pass


class ConflictoIdempotencia(Exception):
    pass


def validar_entero_positivo(valor, nombre):
    if (
        type(valor) is not int
        or valor <= 0
        or valor > MAX_ENTERO
    ):
        raise SolicitudInvalida(
            f"{nombre} debe ser un entero positivo valido."
        )

    return valor


def validar_clave_idempotencia(clave):
    if (
        not isinstance(clave, str)
        or PATRON_CLAVE.fullmatch(clave) is None
    ):
        raise SolicitudInvalida(
            "Clave de idempotencia invalida."
        )

    return clave


def construir_solicitud_canonica(
    cliente_id,
    metodo_pago,
    productos
):
    cliente_id = validar_entero_positivo(
        cliente_id,
        "cliente_id"
    )

    if metodo_pago not in ("tarjeta", "transferencia"):
        raise SolicitudInvalida(
            "Metodo de pago invalido."
        )

    if (
        not isinstance(productos, list)
        or not 1 <= len(productos) <= MAX_PRODUCTOS
    ):
        raise SolicitudInvalida(
            "El pedido debe contener entre 1 y 20 productos."
        )

    productos_normalizados = []
    identificadores = set()

    for producto in productos:

        if not isinstance(producto, dict):
            raise SolicitudInvalida(
                "Producto invalido."
            )

        producto_id = validar_entero_positivo(
            producto.get("producto_id"),
            "producto_id"
        )

        cantidad = validar_entero_positivo(
            producto.get("cantidad"),
            "cantidad"
        )

        if producto_id in identificadores:
            raise SolicitudInvalida(
                "No se permiten productos repetidos."
            )

        identificadores.add(producto_id)

        productos_normalizados.append({
            "producto_id": producto_id,
            "cantidad": cantidad
        })

    productos_normalizados.sort(
        key=lambda producto: producto["producto_id"]
    )

    solicitud = {
        "cliente_id": cliente_id,
        "metodo_pago": metodo_pago,
        "productos": productos_normalizados
    }

    return json.dumps(
        solicitud,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    )


def calcular_huella(solicitud_canonica):
    return hashlib.sha256(
        solicitud_canonica.encode("utf-8")
    ).hexdigest()


def buscar_operacion(
    db: Session,
    cliente_id: int,
    clave_idempotencia: str
):
    consulta = select(OperacionPedido).where(
        OperacionPedido.cliente_id == cliente_id,
        OperacionPedido.clave_idempotencia ==
            clave_idempotencia
    )

    return db.execute(
        consulta
    ).scalar_one_or_none()


def verificar_misma_solicitud(
    operacion,
    solicitud_canonica,
    huella
):
    if (
        operacion.huella_solicitud != huella
        or operacion.solicitud_canonica !=
            solicitud_canonica
    ):
        raise ConflictoIdempotencia(
            "La clave ya fue utilizada con otra solicitud."
        )


def obtener_o_crear_operacion(
    db: Session,
    cliente_id: int,
    clave_idempotencia: str,
    metodo_pago: str,
    productos: list
):
    # Esta funcion administra su propia transaccion.
    # Debe recibir una sesion sin trabajo pendiente.
    if db.in_transaction():
        raise RuntimeError(
            "Se requiere una sesion sin transaccion activa."
        )

    clave = validar_clave_idempotencia(
        clave_idempotencia
    )

    solicitud = construir_solicitud_canonica(
        cliente_id,
        metodo_pago,
        productos
    )

    huella = calcular_huella(solicitud)

    try:

        existente = buscar_operacion(
            db,
            cliente_id,
            clave
        )

        if existente is not None:

            verificar_misma_solicitud(
                existente,
                solicitud,
                huella
            )

            db.commit()

            return existente, True

        operacion = OperacionPedido(
            identificador_operacion=uuid4().hex,
            cliente_id=cliente_id,
            clave_idempotencia=clave,
            huella_solicitud=huella,
            solicitud_canonica=solicitud,
            estado="iniciada"
        )

        db.add(operacion)
        db.commit()

        return operacion, False

    except IntegrityError:

        db.rollback()

        try:

            existente = buscar_operacion(
                db,
                cliente_id,
                clave
            )

            if existente is None:
                raise

            verificar_misma_solicitud(
                existente,
                solicitud,
                huella
            )

            db.commit()

            return existente, True

        except Exception:
            db.rollback()
            raise

    except Exception:

        db.rollback()
        raise
