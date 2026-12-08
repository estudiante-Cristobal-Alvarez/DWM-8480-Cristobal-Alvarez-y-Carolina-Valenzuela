from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Boolean,
    Integer,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def fecha_utc():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Producto(Base):
    __tablename__ = "productos"

    __table_args__ = (
        CheckConstraint(
            "stock_total >= 0",
            name="ck_producto_stock_total"
        ),
        CheckConstraint(
            "stock_reservado >= 0 AND stock_reservado <= stock_total",
            name="ck_producto_stock_reservado"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    nombre: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    categoria: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    precio: Mapped[int] = mapped_column(
        nullable=False
    )

    disponible: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    stock_total: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default=text("0"),
        nullable=False
    )

    stock_reservado: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default=text("0"),
        nullable=False
    )

    @property
    def stock_disponible(self) -> int:
        return self.stock_total - self.stock_reservado


class ReservaStock(Base):
    __tablename__ = "reservas_stock"

    __table_args__ = (
        UniqueConstraint(
            "identificador_operacion",
            "producto_id",
            name="uq_reserva_operacion_producto"
        ),
        CheckConstraint(
            "cantidad > 0",
            name="ck_reserva_cantidad"
        ),
        CheckConstraint(
            "precio_unitario > 0",
            name="ck_reserva_precio"
        ),
        CheckConstraint(
            "estado IN ('activa', 'liberada', 'consumida')",
            name="ck_reserva_estado"
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    identificador_operacion: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        index=True
    )

    producto_id: Mapped[int] = mapped_column(
        ForeignKey("productos.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    cantidad: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    precio_unitario: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    estado: Mapped[str] = mapped_column(
        String(20),
        default="activa",
        server_default=text("'activa'"),
        nullable=False
    )

    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime,
        default=fecha_utc,
        nullable=False
    )

    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime,
        default=fecha_utc,
        onupdate=fecha_utc,
        nullable=False
    )


def evaluar_disponibilidad_stock(
    producto: Producto | None,
    cantidad: int
):
    if cantidad <= 0 or cantidad > 2147483647:
        raise ValueError("Cantidad fuera del rango permitido")

    if producto is None:
        return {
            "disponible": False,
            "mensaje": "Producto no encontrado",
            "precio_unitario": 0
        }

    if not producto.disponible:
        return {
            "disponible": False,
            "mensaje": "Producto no habilitado",
            "precio_unitario": producto.precio
        }

    if producto.precio <= 0:
        return {
            "disponible": False,
            "mensaje": "Producto con precio invalido",
            "precio_unitario": 0
        }

    if producto.stock_disponible < cantidad:
        return {
            "disponible": False,
            "mensaje": "Stock insuficiente",
            "precio_unitario": producto.precio
        }

    return {
        "disponible": True,
        "mensaje": "Stock suficiente",
        "precio_unitario": producto.precio
    }
