import uuid
import os
import httpx
import secrets

from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Literal

from .database import SessionLocal, engine, Base
from .models import Pedido, DetallePedido
from services.orders.grpc_client import consultar_stock_con_grpc


from contextlib import asynccontextmanager

from .conexiones_operacion import crear_conexiones_operacion
import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from .clients_client import (
    validar_cliente as validar_cliente_coordinado,
)
from .coordinador_pedido import ejecutar_creacion_pedido
from .idempotencia import (
    SolicitudInvalida,
    ConflictoIdempotencia,
)
from .bloqueo_operacion import OperacionEnProceso
from .clients_client import (
    ErrorClients,
    ClientsNoConfigurado,
    ClientsNoDisponible,
    RespuestaClientsInvalida,
)
from .inventory_client import (
    ErrorInventory,
    InventoryNoConfigurado,
    InventoryNoDisponible,
    RespuestaInventoryInvalida,
)
from .coordinador_pedido import (
    ReservaPendienteReconciliacion,
    CompensacionPendienteReconciliacion,
)
from .estado_operacion import ErrorEstadoOperacion
from sqlalchemy.exc import SQLAlchemyError


@asynccontextmanager
async def lifespan(aplicacion: FastAPI):
    aplicacion.state.recursos_operacion = None

    if engine.url.get_backend_name() == "postgresql":
        recursos = crear_conexiones_operacion(engine.url)
        aplicacion.state.recursos_operacion = recursos
    else:
        recursos = None

    try:
        yield
    finally:
        try:
            if recursos is not None:
                recursos.cerrar()
        finally:
            aplicacion.state.recursos_operacion = None


app = FastAPI(title='Dulce Hogar - Orders Service', description='Microservicio de gestión de pedidos y pagos mediante gRPC y FastAPI', version='1.0.0', lifespan=lifespan)

Base.metadata.create_all(bind=engine)


# Obtener una sesión de base de datos
def obtener_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


CLIENTS_URL = os.getenv("CLIENTS_URL", "http://127.0.0.1:9003")

CLIENTS_INTERNAL_SECRET = os.getenv("CLIENTS_INTERNAL_SECRET")


def validar_cliente(cliente_id: int):
    """Verifica que el cliente exista en Clients Service."""

    if not CLIENTS_INTERNAL_SECRET:
        raise HTTPException(
            status_code=503,
            detail="La credencial interna de Clients no está configurada"
        )

    try:
        respuesta = httpx.get(
            f"{CLIENTS_URL}/clients/{cliente_id}",
            headers={
                "X-Clients-Secret": CLIENTS_INTERNAL_SECRET
            },
            timeout=5.0
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Clients Service no está disponible temporalmente"
        )

    if respuesta.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail=f"Cliente con ID {cliente_id} no encontrado"
        )

    if respuesta.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Error al consultar Clients Service"
        )

    return respuesta.json()



# Datos necesarios para registrar un pedido y su pago 
class ProductoPedido(BaseModel):
    model_config = ConfigDict(extra="forbid")

    producto_id: int = Field(
        strict=True, gt=0, le=2147483647
    )
    cantidad: int = Field(
        strict=True, gt=0, le=2147483647
    )


class PedidoCrear(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cliente_id: int = Field(
        strict=True, gt=0, le=2147483647
    )
    productos: list[ProductoPedido] = Field(
        min_length=1, max_length=20
    )
    metodo_pago: Literal["tarjeta", "transferencia"]


class PedidoEstado(BaseModel):
    model_config = ConfigDict(extra="forbid")

    estado: Literal["cancelado"]


class PedidoPagoEstado(BaseModel):
    model_config = ConfigDict(extra="forbid")

    estado_pago: Literal["aprobado", "rechazado"]

    codigo_transaccion: str | None = Field(
        default=None,
        strict=True,
        min_length=1,
        max_length=100,
        pattern=r"^[A-Za-z0-9_-]+$"
    )

    @model_validator(mode="after")
    def validar_codigo_transaccion(self):
        if (
            self.estado_pago == "aprobado"
            and self.codigo_transaccion is None
        ):
            raise ValueError(
                "Se requiere codigo_transaccion para aprobar el pago."
            )

        if (
            self.estado_pago == "rechazado"
            and self.codigo_transaccion is not None
        ):
            raise ValueError(
                "El rechazo no admite codigo_transaccion."
            )

        return self


def verificar_payments(
    x_payments_secret: str | None = Header(default=None)
):
    clave_esperada = os.getenv("PAYMENTS_INTERNAL_SECRET")

    if not clave_esperada:
        raise HTTPException(
            status_code=503,
            detail="Seguridad interna de Payments no configurada"
        )

    if not x_payments_secret or not secrets.compare_digest(
        x_payments_secret, clave_esperada
    ):
        raise HTTPException(
            status_code=403,
            detail="Payments Service no autorizado"
        )

def verificar_orders_interno(
    x_orders_secret: str | None = Header(default=None)
):
    clave_esperada = os.getenv("ORDERS_INTERNAL_SECRET")

    if not clave_esperada:
        raise HTTPException(
            status_code=503,
            detail="Seguridad interna de Orders no configurada"
        )

    if not x_orders_secret or not secrets.compare_digest(
        x_orders_secret,
        clave_esperada
    ):
        raise HTTPException(
            status_code=403,
            detail="Servicio no autorizado para consultar pedidos"
        )

@app.get("/health")
def health():
    return {
        "status": "OK",
        "service": "orders"
    }


@app.get("/orders")
def obtener_pedidos(
    db: Session = Depends(obtener_db),
    _: None = Depends(verificar_orders_interno)
):
    pedidos = db.query(Pedido).all()

    return {
        "total": len(pedidos),
        "pedidos": pedidos
    }


@app.get("/orders/{order_id}")
def obtener_pedido(
    order_id: int,
    db: Session = Depends(obtener_db),
    _: None = Depends(verificar_orders_interno)
):
    pedido = db.query(Pedido).filter(
        Pedido.id == order_id
    ).first()

    if pedido is None:
        raise HTTPException(
            status_code=404,
            detail="Pedido no encontrado"
        )

    detalles = db.query(DetallePedido).filter(
        DetallePedido.pedido_id == order_id
    ).all()

    return {
        "id": pedido.id,
        "cliente_id": pedido.cliente_id,
        "estado": pedido.estado,
        "total": pedido.total,
        "metodo_pago": pedido.metodo_pago,
        "estado_pago": pedido.estado_pago,
        "codigo_transaccion": pedido.codigo_transaccion,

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


@app.post("/orders", status_code=201)
def crear_pedido(
    pedido: PedidoCrear,
    request: Request,
    clave_idempotencia: str = Header(
        ...,
        alias="Idempotency-Key",
        min_length=1,
        max_length=128,
        pattern=r"^[A-Za-z0-9_-]+$",
    ),
    _: None = Depends(verificar_orders_interno),
):
    recursos = getattr(
        request.app.state,
        "recursos_operacion",
        None,
    )

    if recursos is None:
        raise HTTPException(
            status_code=503,
            detail="Coordinador de pedidos no disponible."
        )

    productos = [
        producto.model_dump()
        for producto in pedido.productos
    ]

    try:
        resultado = ejecutar_creacion_pedido(
            recursos=recursos,
            cliente_id=pedido.cliente_id,
            clave_idempotencia=clave_idempotencia,
            metodo_pago=pedido.metodo_pago,
            productos=productos,
            validar_cliente=validar_cliente_coordinado,
        )

        codigo = resultado["codigo_resultado"]
        contenido = resultado["resultado"]

        if type(codigo) is not int:
            raise RuntimeError("Codigo de resultado invalido.")

        if not isinstance(contenido, dict):
            raise RuntimeError("Resultado persistido invalido.")

        estado = resultado["estado"]

        if estado == "completada":
            if codigo != 201:
                raise RuntimeError("Codigo de creacion invalido.")

        elif estado in {"rechazada", "compensada"}:
            if not 400 <= codigo <= 599:
                raise RuntimeError("Codigo de rechazo invalido.")

        else:
            raise RuntimeError("Resultado no terminal.")

        return JSONResponse(
            status_code=codigo,
            content=contenido,
        )

    except Exception as error:
        respuesta = traducir_error_creacion_pedido(error)

        if respuesta.status_code >= 500:
            logging.getLogger(__name__).warning(
                "Error tecnico al crear pedido: %s",
                type(error).__name__,
            )

        raise respuesta from None


@app.patch("/orders/{order_id}/estado")
def actualizar_estado_pedido(
    order_id: int,
    datos: PedidoEstado,
    request: Request,
    _: None = Depends(verificar_orders_interno)
):
    from .coordinador_pedido import ejecutar_decision_comercial

    recursos = getattr(
        request.app.state,
        "recursos_operacion",
        None,
    )

    if recursos is None:
        raise HTTPException(
            status_code=503,
            detail="Coordinador comercial no disponible."
        )

    accion = "cancelar_pedido"

    try:
        resultado = ejecutar_decision_comercial(
            recursos=recursos,
            pedido_id=order_id,
            accion=accion,
            codigo_transaccion=None,
        )

        if not isinstance(resultado, dict):
            raise RuntimeError("Decision comercial invalida.")

        if resultado.get("estado") != "completada":
            raise RuntimeError("Decision comercial no terminal.")

        codigo = resultado.get("codigo_resultado")
        contenido = resultado.get("resultado")

        if type(codigo) is not int or codigo != 200:
            raise RuntimeError("Codigo comercial invalido.")

        if not isinstance(contenido, dict) or not contenido:
            raise RuntimeError("Resultado comercial invalido.")

        return JSONResponse(
            status_code=codigo,
            content=contenido,
        )

    except Exception as error:
        respuesta = traducir_error_decision_comercial(error)

        if respuesta.status_code >= 500:
            logging.getLogger(__name__).warning(
                "Error tecnico en decision comercial: %s",
                type(error).__name__,
            )

        raise respuesta from None

@app.patch("/orders/{order_id}/pago")
def actualizar_pago_pedido(
    order_id: int,
    datos: PedidoPagoEstado,
    request: Request,
    _: None = Depends(verificar_payments)
):
    from .coordinador_pedido import ejecutar_decision_comercial

    recursos = getattr(
        request.app.state,
        "recursos_operacion",
        None,
    )

    if recursos is None:
        raise HTTPException(
            status_code=503,
            detail="Coordinador comercial no disponible."
        )

    accion = (
        "aprobar_pago"
        if datos.estado_pago == "aprobado"
        else "rechazar_pago"
    )

    try:
        resultado = ejecutar_decision_comercial(
            recursos=recursos,
            pedido_id=order_id,
            accion=accion,
            codigo_transaccion=datos.codigo_transaccion,
        )

        if not isinstance(resultado, dict):
            raise RuntimeError("Decision comercial invalida.")

        if resultado.get("estado") != "completada":
            raise RuntimeError("Decision comercial no terminal.")

        codigo = resultado.get("codigo_resultado")
        contenido = resultado.get("resultado")

        if type(codigo) is not int or codigo != 200:
            raise RuntimeError("Codigo comercial invalido.")

        if not isinstance(contenido, dict) or not contenido:
            raise RuntimeError("Resultado comercial invalido.")

        return JSONResponse(
            status_code=codigo,
            content=contenido,
        )

    except Exception as error:
        respuesta = traducir_error_decision_comercial(error)

        if respuesta.status_code >= 500:
            logging.getLogger(__name__).warning(
                "Error tecnico en decision comercial: %s",
                type(error).__name__,
            )

        raise respuesta from None

def traducir_error_creacion_pedido(error):
    if isinstance(error, SolicitudInvalida):
        return HTTPException(
            status_code=422,
            detail="Solicitud de pedido invalida."
        )

    if isinstance(error, ConflictoIdempotencia):
        return HTTPException(
            status_code=409,
            detail="Clave de idempotencia utilizada con otros datos."
        )

    if isinstance(error, OperacionEnProceso):
        return HTTPException(
            status_code=409,
            detail="La operacion se encuentra en procesamiento.",
            headers={"Retry-After": "1"}
        )

    if isinstance(
        error,
        (ClientsNoConfigurado, ClientsNoDisponible)
    ):
        return HTTPException(
            status_code=503,
            detail="Servicio de clientes no disponible."
        )

    if isinstance(error, ErrorClients):
        return HTTPException(
            status_code=502,
            detail="Respuesta invalida del servicio de clientes."
        )

    if isinstance(
        error,
        (InventoryNoConfigurado, InventoryNoDisponible)
    ):
        return HTTPException(
            status_code=503,
            detail="Servicio de inventario no disponible."
        )

    if isinstance(error, ErrorInventory):
        return HTTPException(
            status_code=502,
            detail="Respuesta invalida del servicio de inventario."
        )

    if isinstance(
        error,
        (
            ReservaPendienteReconciliacion,
            CompensacionPendienteReconciliacion,
        )
    ):
        return HTTPException(
            status_code=503,
            detail={
                "mensaje": "Operacion pendiente de reconciliacion.",
                "identificador_operacion": error.identificador_operacion,
            },
            headers={"Retry-After": "2"}
        )

    if isinstance(
        error,
        (ErrorEstadoOperacion, SQLAlchemyError)
    ):
        return HTTPException(
            status_code=500,
            detail="Error interno al procesar el pedido."
        )

    return HTTPException(
        status_code=500,
        detail="Error interno al procesar el pedido."
    )


def traducir_error_decision_comercial(error):
    from .idempotencia_comercial import (
        SolicitudComercialInvalida,
        ConflictoIdempotenciaComercial,
    )

    from .estado_comercial import (
        ErrorEstadoComercial,
        ConflictoEstadoComercial,
        ResultadoComercialInvalido,
    )

    from .persistencia_comercial import (
        PedidoComercialNoEncontrado,
        PedidoSinReservaVerificable,
    )

    from .integridad_comercial import (
        IntegridadComercialInvalida,
    )

    from .integridad_reserva import (
        IntegridadReservaInvalida,
    )

    from .coordinador_pedido import (
        DecisionComercialPendienteReconciliacion,
    )

    if isinstance(
        error,
        SolicitudComercialInvalida
    ):
        return HTTPException(
            status_code=422,
            detail="Solicitud comercial invalida."
        )

    if isinstance(
        error,
        PedidoComercialNoEncontrado
    ):
        return HTTPException(
            status_code=404,
            detail="Pedido no encontrado."
        )

    if isinstance(
        error,
        PedidoSinReservaVerificable
    ):
        return HTTPException(
            status_code=409,
            detail="El pedido no tiene una reserva verificable."
        )

    if isinstance(
        error,
        ConflictoIdempotenciaComercial
    ):
        return HTTPException(
            status_code=409,
            detail="El pedido tiene otra decision comercial."
        )

    if isinstance(
        error,
        OperacionEnProceso
    ):
        return HTTPException(
            status_code=409,
            detail="La operacion se encuentra en procesamiento.",
            headers={"Retry-After": "1"}
        )

    if isinstance(
        error,
        DecisionComercialPendienteReconciliacion
    ):
        return HTTPException(
            status_code=503,
            detail={
                "mensaje": (
                    "Decision comercial pendiente "
                    "de reconciliacion."
                ),
                "pedido_id": error.pedido_id,
                "identificador_operacion": (
                    error.identificador_operacion
                ),
            },
            headers={"Retry-After": "2"}
        )

    if isinstance(
        error,
        ConflictoEstadoComercial
    ):
        return HTTPException(
            status_code=409,
            detail="Estado comercial incompatible."
        )

    if isinstance(
        error,
        (InventoryNoConfigurado, InventoryNoDisponible)
    ):
        return HTTPException(
            status_code=503,
            detail="Servicio de inventario no disponible."
        )

    if isinstance(
        error,
        (ErrorInventory, IntegridadReservaInvalida)
    ):
        return HTTPException(
            status_code=502,
            detail="Respuesta invalida del servicio de inventario."
        )

    if isinstance(
        error,
        (
            IntegridadComercialInvalida,
            ResultadoComercialInvalido,
            ErrorEstadoComercial,
            ErrorEstadoOperacion,
            SQLAlchemyError,
        )
    ):
        return HTTPException(
            status_code=500,
            detail="Error interno al procesar la decision comercial."
        )

    return HTTPException(
        status_code=500,
        detail="Error interno al procesar la decision comercial."
    )

@app.get("/orders/{order_id}/payment-eligibility")
def verificar_elegibilidad_pago(
    order_id: int,
    db: Session = Depends(obtener_db),
    _: None = Depends(verificar_orders_interno)
):
    from .integridad_comercial import (
        obtener_integridad_pedido_pendiente
    )
    from .persistencia_comercial import (
        obtener_decision_bloqueada
    )
    from .inventory_client import (
        consultar_reserva,
        RechazoInventory
    )
    from .integridad_reserva import (
        validar_integridad_reserva
    )
    from .coordinador_pedido import (
        adaptar_consulta_comercial
    )

    if type(order_id) is not int or not 1 <= order_id <= 2147483647:
        raise HTTPException(
            status_code=422,
            detail="Identificador de pedido invalido"
        )

    try:
        with db.begin():
            contexto = obtener_integridad_pedido_pendiente(
                db,
                order_id
            )

            decision = obtener_decision_bloqueada(
                db,
                order_id
            )

            if decision is not None:
                raise HTTPException(
                    status_code=409,
                    detail="El pedido tiene una decision comercial existente"
                )

            respuesta = consultar_reserva(
                contexto["identificador_operacion"],
                contexto["productos"]
            )

            respuesta_adaptada = adaptar_consulta_comercial(
                respuesta
            )

            reserva = validar_integridad_reserva(
                contexto,
                respuesta_adaptada
            )

            if reserva["estado_reserva"] != "activa":
                raise HTTPException(
                    status_code=409,
                    detail="El pedido no tiene una reserva activa"
                )

            resultado = {
                "id": contexto["pedido_id"],
                "cliente_id": contexto["cliente_id"],
                "total": contexto["total"],
                "metodo_pago": contexto["metodo_pago"],
                "estado": "pendiente",
                "estado_pago": "pendiente",
                "codigo_transaccion": None,
                "elegible_pago": True
            }

        return resultado

    except HTTPException:
        raise

    except RechazoInventory as error:
        if error.codigo == 404:
            raise HTTPException(
                status_code=409,
                detail="Reserva no encontrada"
            ) from None

        raise traducir_error_decision_comercial(error) from None

    except Exception as error:
        raise traducir_error_decision_comercial(error) from None
