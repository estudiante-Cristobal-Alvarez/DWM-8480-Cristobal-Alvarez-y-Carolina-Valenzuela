from datetime import datetime, timezone

from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    Text,
    DateTime,
    UniqueConstraint,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base



def fecha_utc():
    return datetime.now(timezone.utc)


class OperacionPedido(Base):
    __tablename__ = "operaciones_pedido"

    __table_args__ = (
        UniqueConstraint(
            "cliente_id",
            "clave_idempotencia",
            name="uq_operacion_cliente_clave"
        ),
        CheckConstraint(
            "cliente_id > 0",
            name="ck_operacion_cliente_positivo"
        ),
        CheckConstraint(
            "estado IN ("
            "'iniciada', "
            "'reservando', "
            "'reservada', "
            "'completada', "
            "'rechazada', "
            "'compensando', "
            "'compensada', "
            "'reconciliacion'"
            ")",
            name="ck_operacion_estado"
        ),
        CheckConstraint(
            "("
            "estado = 'reconciliacion' "
            "AND fase_reconciliacion IS NOT NULL "
            "AND fase_reconciliacion IN "
            "('reservando', 'reservada', 'compensando')"
            ") OR ("
            "estado <> 'reconciliacion' "
            "AND fase_reconciliacion IS NULL"
            ")",
            name="ck_operacion_fase_reconciliacion"
        ),
    )

    identificador_operacion: Mapped[str] = mapped_column(
        String(128),
        primary_key=True
    )

    cliente_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True
    )

    clave_idempotencia: Mapped[str] = mapped_column(
        String(128),
        nullable=False
    )

    huella_solicitud: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    solicitud_canonica: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    estado: Mapped[str] = mapped_column(
        String(30),
        default="iniciada",
        server_default="iniciada",
        nullable=False,
        index=True
    )

    fase_reconciliacion: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    codigo_resultado: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    resultado: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=fecha_utc,
        nullable=False
    )

    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=fecha_utc,
        onupdate=fecha_utc,
        nullable=False
    )

    pedido: Mapped["Pedido | None"] = relationship(
        back_populates="operacion",
        uselist=False
    )

class Pedido(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    cliente_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    estado: Mapped[str] = mapped_column(
        String(30),
        default="pendiente",
        nullable=False
    )

    total: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    # nuevo
    metodo_pago: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    estado_pago: Mapped[str] = mapped_column(
        String(30),
        default="pendiente",  # "pendiente", "pagado", "rechazado"
        nullable=False
    )

    codigo_transaccion: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    identificador_operacion: Mapped[str | None] = mapped_column(
        String(128),
        ForeignKey(
            "operaciones_pedido.identificador_operacion",
            ondelete="RESTRICT"
        ),
        nullable=True,
        unique=True
    )

    operacion: Mapped["OperacionPedido | None"] = relationship(
        back_populates="pedido"
    )

    detalles: Mapped[list["DetallePedido"]] = relationship(
        back_populates="pedido",
        cascade="all, delete-orphan"
    )
    #

class DetallePedido(Base):
    __tablename__ = "detalle_pedidos"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    pedido_id: Mapped[int] = mapped_column(
        ForeignKey("pedidos.id"),
        nullable=False
    )

    producto_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    cantidad: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    precio_unitario: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    subtotal: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    pedido: Mapped["Pedido"] = relationship(
        back_populates="detalles"
    )

class OperacionComercial(Base):
    __tablename__ = "operaciones_comerciales"

    __table_args__ = (
        UniqueConstraint(
            "pedido_id",
            name="uq_operacion_comercial_pedido"
        ),
        CheckConstraint(
            "pedido_id > 0",
            name="ck_comercial_pedido_positivo"
        ),
        CheckConstraint(
            "accion IN ("
            "'cancelar_pedido', "
            "'rechazar_pago', "
            "'aprobar_pago'"
            ")",
            name="ck_comercial_accion"
        ),
        CheckConstraint(
            "estado IN ("
            "'iniciada', "
            "'ejecutando', "
            "'reconciliacion', "
            "'completada'"
            ")",
            name="ck_comercial_estado"
        ),
        CheckConstraint(
            "length(huella_solicitud) = 64",
            name="ck_comercial_longitud_huella"
        ),
        CheckConstraint(
            "length(solicitud_canonica) > 0",
            name="ck_comercial_solicitud"
        ),
        CheckConstraint(
            "("
            "estado = 'completada' "
            "AND codigo_resultado IS NOT NULL "
            "AND codigo_resultado = 200 "
            "AND resultado IS NOT NULL "
            "AND length(resultado) > 0"
            ") OR ("
            "estado <> 'completada' "
            "AND codigo_resultado IS NULL "
            "AND resultado IS NULL"
            ")",
            name="ck_comercial_resultado"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    pedido_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "pedidos.id",
            ondelete="RESTRICT"
        ),
        nullable=False
    )

    accion: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    estado: Mapped[str] = mapped_column(
        String(30),
        default="iniciada",
        server_default="iniciada",
        nullable=False,
        index=True
    )

    solicitud_canonica: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    huella_solicitud: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    codigo_resultado: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    resultado: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=fecha_utc,
        nullable=False
    )

    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=fecha_utc,
        onupdate=fecha_utc,
        nullable=False
    )

    pedido: Mapped["Pedido"] = relationship()
