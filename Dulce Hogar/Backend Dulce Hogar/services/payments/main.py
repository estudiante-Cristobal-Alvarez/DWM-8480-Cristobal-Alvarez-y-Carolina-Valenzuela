import os
import httpx
import secrets

from typing import Literal
from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, Field, ConfigDict

from .database import SessionLocal, engine, Base
from .models import Pago


ORDERS_URL = os.getenv(
    "ORDERS_URL",
    "http://127.0.0.1:9002"
)

ORDERS_INTERNAL_SECRET = os.getenv("ORDERS_INTERNAL_SECRET")

PAYMENTS_INTERNAL_SECRET = os.getenv(
    "PAYMENTS_INTERNAL_SECRET"
)


def verificar_respuesta_http_orders(respuesta):
    """Traducir errores remotos sin exponer informacion interna."""

    estado = respuesta.status_code

    if estado == 200:
        return

    if estado == 404:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    if estado in (409, 503):
        cabeceras = {}
        retry_after = respuesta.headers.get("Retry-After")

        if retry_after is not None:
            valor = retry_after.strip()

            if (
                valor.isascii()
                and valor.isdecimal()
                and len(valor) <= 10
                and int(valor) <= 2147483647
            ):
                cabeceras["Retry-After"] = str(int(valor))

        if estado == 409:
            detalle = (
                "Operacion comercial temporalmente en proceso"
                if cabeceras
                else "Conflicto comercial con Orders Service"
            )
        else:
            detalle = "Orders Service temporalmente no disponible"

        raise HTTPException(
            status_code=estado,
            detail=detalle,
            headers=cabeceras or None
        )

    raise HTTPException(
        status_code=502,
        detail="Respuesta HTTP inesperada de Orders Service"
    )


def sincronizar_pago_con_orders(
    pedido_id: int,
    estado_pago: str,
    codigo_transaccion: str | None = None,
    monto_esperado: int | None = None
):
    if not PAYMENTS_INTERNAL_SECRET:
        raise HTTPException(
            status_code=503,
            detail="Clave interna de Payments no configurada"
        )

    if estado_pago not in {"aprobado", "rechazado"}:
        raise HTTPException(
            status_code=422,
            detail="Decision de pago invalida"
        )

    if (
        type(pedido_id) is not int
        or not 1 <= pedido_id <= 2147483647
        or type(monto_esperado) is not int
        or not 1 <= monto_esperado <= 2147483647
    ):
        raise HTTPException(
            status_code=409,
            detail="Datos locales del pago inconsistentes"
        )

    if estado_pago == "aprobado":
        if (
            not isinstance(codigo_transaccion, str)
            or not codigo_transaccion.startswith("PAGO-")
            or not codigo_transaccion[5:].isascii()
            or not codigo_transaccion[5:].isdecimal()
            or not 1 <= len(codigo_transaccion[5:]) <= 19
            or int(codigo_transaccion[5:]) <= 0
        ):
            raise HTTPException(
                status_code=409,
                detail="Codigo de transaccion invalido"
            )

    elif codigo_transaccion is not None:
        raise HTTPException(
            status_code=409,
            detail="Codigo incompatible con el rechazo"
        )

    try:
        respuesta = httpx.patch(
            f"{ORDERS_URL}/orders/{pedido_id}/pago",
            headers={
                "X-Payments-Secret": PAYMENTS_INTERNAL_SECRET
            },
            json={
                "estado_pago": estado_pago,
                "codigo_transaccion": codigo_transaccion
            },
            timeout=5.0
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="No se pudo conectar con Orders Service"
        )

    verificar_respuesta_http_orders(respuesta)

    try:
        resultado = respuesta.json()

    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="Respuesta JSON invalida de Orders Service"
        )

    if (
        not isinstance(resultado, dict)
        or not isinstance(resultado.get("mensaje"), str)
        or not resultado["mensaje"].strip()
        or not isinstance(resultado.get("pedido"), dict)
    ):
        raise HTTPException(
            status_code=502,
            detail="Estructura de sincronizacion invalida"
        )

    pedido = resultado["pedido"]

    campos = {
        "id",
        "cliente_id",
        "estado",
        "total",
        "estado_pago",
        "codigo_transaccion"
    }

    if not campos.issubset(pedido):
        raise HTTPException(
            status_code=502,
            detail="Respuesta de sincronizacion incompleta"
        )

    if (
        type(pedido["id"]) is not int
        or pedido["id"] != pedido_id
        or type(pedido["cliente_id"]) is not int
        or not 1 <= pedido["cliente_id"] <= 2147483647
    ):
        raise HTTPException(
            status_code=502,
            detail="Identificadores de sincronizacion invalidos"
        )

    if (
        type(pedido["total"]) is not int
        or pedido["total"] != monto_esperado
    ):
        raise HTTPException(
            status_code=502,
            detail="Monto de sincronizacion inconsistente"
        )

    estado_esperado = (
        "confirmado"
        if estado_pago == "aprobado"
        else "cancelado"
    )

    if (
        pedido["estado"] != estado_esperado
        or pedido["estado_pago"] != estado_pago
        or pedido["codigo_transaccion"] != codigo_transaccion
    ):
        raise HTTPException(
            status_code=502,
            detail="Decision comercial remota inconsistente"
        )

    return resultado


app = FastAPI(
    title="Dulce Hogar - Payments Service",
    description="Microservicio de gestión de pagos simulados",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)


# Conexión con SQLite
def obtener_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Datos para registrar un pago
class PagoCrear(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pedido_id: int = Field(gt=0, le=2147483647, strict=True)
    metodo_pago: Literal["transferencia", "tarjeta"]



# Datos para actualizar el estado de un pago
class PagoEstado(BaseModel):
    model_config = ConfigDict(extra="forbid")
    estado: Literal["aprobado", "rechazado"]



# Datos que devuelve la API
class PagoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pedido_id: int
    monto: int
    metodo_pago: str
    estado: str


# Verificar el servicio
@app.get("/health")
def health():
    return {
        "status": "OK",
        "service": "payments"
    }

def verificar_payments_interno(
    x_payments_secret: str | None = Header(default=None)
):
    clave_esperada = os.getenv("PAYMENTS_INTERNAL_SECRET")

    if not clave_esperada:
        raise HTTPException(
            status_code=503,
            detail="La seguridad interna de Payments no está configurada"
        )

    if (
        not x_payments_secret
        or not secrets.compare_digest(
            x_payments_secret,
            clave_esperada
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="Servicio no autorizado para modificar pagos"
        )

# Consultar todos los pagos
@app.get("/payments", response_model=list[PagoRespuesta])
def obtener_pagos(
    db: Session = Depends(obtener_db),
    _: None = Depends(verificar_payments_interno)
):
    return db.query(Pago).all()


# Consultar un pago por ID
@app.get("/payments/{payment_id}", response_model=PagoRespuesta)
def obtener_pago(
    payment_id: int,
    db: Session = Depends(obtener_db),
    _: None = Depends(verificar_payments_interno)
):
    pago = db.query(Pago).filter(
        Pago.id == payment_id
    ).first()

    if pago is None:
        raise HTTPException(
            status_code=404,
            detail="Pago no encontrado"
        )

    return pago

# Registrar un pago asociado a un pedido
@app.post(
    "/payments",
    status_code=201,
    response_model=PagoRespuesta
)
def crear_pago(
    datos: PagoCrear,
    db: Session = Depends(obtener_db),
    _: None = Depends(verificar_payments_interno)
):
    # Evitar pagos duplicados
    pago_existente = db.query(Pago).filter(
        Pago.pedido_id == datos.pedido_id
    ).first()

    if pago_existente is not None:
        raise HTTPException(
            status_code=409,
            detail="El pedido ya tiene un pago registrado"
        )

    # Consultar el pedido en Orders Service
    if not ORDERS_INTERNAL_SECRET:
        raise HTTPException(
            status_code=503,
            detail="La clave interna de Orders Service no está configurada"
        )

    # Consultar el pedido en Orders Service
    try:
        respuesta = httpx.get(
            f"{ORDERS_URL}/orders/{datos.pedido_id}/payment-eligibility",
            headers={
                "X-Orders-Secret": ORDERS_INTERNAL_SECRET
            },
            timeout=5.0
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="No se pudo conectar con Orders Service"
        )

    verificar_respuesta_http_orders(respuesta)

    # Validar la respuesta de Orders antes de persistir el pago
    try:
        pedido = respuesta.json()
    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="Respuesta JSON invalida de Orders Service"
        )

    if not isinstance(pedido, dict):
        raise HTTPException(
            status_code=502,
            detail="Estructura de pedido invalida"
        )

    campos_obligatorios = {
        "id",
        "total",
        "metodo_pago",
        "estado",
        "estado_pago",
        "codigo_transaccion"
    }

    if not campos_obligatorios.issubset(pedido):
        raise HTTPException(
            status_code=502,
            detail="Respuesta de pedido incompleta"
        )

    pedido_id_remoto = pedido["id"]

    if (
        type(pedido_id_remoto) is not int
        or pedido_id_remoto <= 0
        or pedido_id_remoto > 2147483647
        or pedido_id_remoto != datos.pedido_id
    ):
        raise HTTPException(
            status_code=502,
            detail="Identificador de pedido inconsistente"
        )

    monto = pedido["total"]

    if type(monto) is not int or not 1 <= monto <= 2147483647:
        raise HTTPException(
            status_code=502,
            detail="Monto de pedido invalido"
        )

    metodo_remoto = pedido["metodo_pago"]

    if (
        not isinstance(metodo_remoto, str)
        or metodo_remoto not in {"tarjeta", "transferencia"}
    ):
        raise HTTPException(
            status_code=502,
            detail="Metodo de pago remoto invalido"
        )

    if datos.metodo_pago != metodo_remoto:
        raise HTTPException(
            status_code=400,
            detail="El metodo de pago no coincide con el pedido"
        )

    estado_pedido = pedido["estado"]
    estado_pago = pedido["estado_pago"]
    codigo_transaccion = pedido["codigo_transaccion"]

    if (
        not isinstance(estado_pedido, str)
        or not isinstance(estado_pago, str)
        or (
            codigo_transaccion is not None
            and not isinstance(codigo_transaccion, str)
        )
    ):
        raise HTTPException(
            status_code=502,
            detail="Datos comerciales de pedido invalidos"
        )

    if (
        estado_pedido != "pendiente"
        or estado_pago != "pendiente"
        or codigo_transaccion is not None
    ):
        raise HTTPException(
            status_code=409,
            detail="El pedido no admite la creacion de un pago"
        )

    if type(pedido.get("elegible_pago")) is not bool:
        raise HTTPException(
            status_code=502,
            detail="Elegibilidad comercial no verificable"
        )

    if pedido["elegible_pago"] is not True:
        raise HTTPException(
            status_code=409,
            detail="El pedido no es elegible para pago"
        )

    # Crear un pago simulado
    nuevo_pago = Pago(
        pedido_id=datos.pedido_id,
        monto=monto,
        metodo_pago=datos.metodo_pago,
        estado="pendiente"
    )

    try:
        db.add(nuevo_pago)
        db.commit()
        db.refresh(nuevo_pago)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="El pedido ya tiene un pago registrado"
        )

    return nuevo_pago


# Actualizar el estado de un pago simulado
@app.patch(
    "/payments/{payment_id}/estado",
    response_model=PagoRespuesta
)
def actualizar_estado_pago(
    payment_id: int,
    datos: PagoEstado,
    db: Session = Depends(obtener_db),
    _: None = Depends(verificar_payments_interno)
):
    from sqlalchemy.exc import SQLAlchemyError

    try:
        pago = db.query(Pago).filter(
            Pago.id == payment_id
        ).first()

    except SQLAlchemyError:
        try:
            db.rollback()
        except Exception:
            pass

        raise HTTPException(
            status_code=503,
            detail="No se pudo consultar el pago. Reintente la operacion.",
            headers={"Retry-After": "2"}
        ) from None

    if pago is None:
        raise HTTPException(
            status_code=404,
            detail="Pago no encontrado"
        )

    if pago.estado not in {
        "pendiente",
        "aprobado",
        "rechazado"
    }:
        raise HTTPException(
            status_code=409,
            detail="Estado local del pago inconsistente"
        )

    if (
        pago.estado != "pendiente"
        and pago.estado != datos.estado
    ):
        raise HTTPException(
            status_code=409,
            detail="El pago tiene una decision terminal incompatible"
        )

    # Conservar la identidad antes de finalizar
    # la transaccion local de lectura.
    identidad = (
        pago.id,
        pago.pedido_id,
        pago.monto,
        pago.metodo_pago
    )

    estado_solicitado = datos.estado

    codigo_transaccion = (
        f"PAGO-{identidad[0]}"
        if estado_solicitado == "aprobado"
        else None
    )

    try:
        db.rollback()

    except Exception:
        raise HTTPException(
            status_code=503,
            detail=(
                "No se pudo preparar la operacion de pago. "
                "Reintente la misma decision comercial."
            ),
            headers={"Retry-After": "2"}
        ) from None

    # Orders es responsable de reconocer decisiones
    # comerciales previamente completadas.
    sincronizar_pago_con_orders(
        pedido_id=identidad[1],
        estado_pago=estado_solicitado,
        codigo_transaccion=codigo_transaccion,
        monto_esperado=identidad[2]
    )

    def respuesta_confirmada(registro):
        if registro is None:
            return None

        identidad_actual = (
            registro.id,
            registro.pedido_id,
            registro.monto,
            registro.metodo_pago
        )

        if (
            identidad_actual != identidad
            or registro.estado != estado_solicitado
        ):
            return None

        return PagoRespuesta(
            id=registro.id,
            pedido_id=registro.pedido_id,
            monto=registro.monto,
            metodo_pago=registro.metodo_pago,
            estado=registro.estado
        )

    try:
        # Actualizacion condicional: nunca sobrescribir
        # una decision terminal incompatible.
        cantidad = db.query(Pago).filter(
            Pago.id == identidad[0],
            Pago.pedido_id == identidad[1],
            Pago.monto == identidad[2],
            Pago.metodo_pago == identidad[3],
            Pago.estado == "pendiente"
        ).update(
            {Pago.estado: estado_solicitado},
            synchronize_session=False
        )

        if cantidad not in (0, 1):
            raise RuntimeError(
                "Cantidad de pagos actualizados inconsistente"
            )

        db.commit()

    except Exception:
        try:
            db.rollback()
        except Exception:
            pass

    # Una sesion independiente permite verificar el
    # resultado persistido incluso si commit fallo
    # despues de confirmar la transaccion.
    try:
        with SessionLocal() as verificacion:
            registro = verificacion.query(Pago).filter(
                Pago.id == identidad[0]
            ).first()

            resultado = respuesta_confirmada(registro)

            if resultado is not None:
                return resultado

    except Exception:
        pass

    raise HTTPException(
        status_code=503,
        detail=(
            "No se pudo confirmar la persistencia del pago. "
            "Reintente la misma decision comercial."
        ),
        headers={"Retry-After": "2"}
    )
