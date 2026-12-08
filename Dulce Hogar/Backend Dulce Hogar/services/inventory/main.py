from .models import evaluar_disponibilidad_stock
import os
import secrets

from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy import update, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, Field

from .database import SessionLocal, inicializar_base_datos
from .models import Producto, ReservaStock


app = FastAPI(
    title="Dulce Hogar - Inventory Service",
    description="Microservicio de inventario y productos",
    version="1.1.0"
)

inicializar_base_datos()


def verificar_inventory_interno(
    x_inventory_secret: str | None = Header(
        default=None,
        alias="X-Inventory-Secret"
    )
):
    secreto_esperado = os.getenv("INVENTORY_INTERNAL_SECRET")

    if not secreto_esperado:
        raise HTTPException(
            status_code=503,
            detail="Autenticacion interna de Inventory no configurada"
        )

    if not x_inventory_secret or not secrets.compare_digest(
        x_inventory_secret.encode("utf-8"),
        secreto_esperado.encode("utf-8")
    ):
        raise HTTPException(
            status_code=403,
            detail="Acceso interno no autorizado"
        )


def obtener_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ProductoCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    categoria: str = Field(min_length=1, max_length=50)
    precio: int = Field(gt=0)
    disponible: bool = True
    stock_total: int = Field(default=0, ge=0, strict=True)


class ProductoActualizar(BaseModel):
    nombre: str = Field(min_length=1, max_length=150)
    categoria: str = Field(min_length=1, max_length=50)
    precio: int = Field(gt=0)
    disponible: bool = True


class StockActualizar(BaseModel):
    stock_total: int = Field(ge=0, strict=True)


def serializar_producto(producto: Producto):
    return {
        "id": producto.id,
        "nombre": producto.nombre,
        "categoria": producto.categoria,
        "precio": producto.precio,
        "disponible": producto.disponible,
        "stock_total": producto.stock_total,
        "stock_reservado": producto.stock_reservado,
        "stock_disponible": producto.stock_disponible
    }


def buscar_producto(db: Session, product_id: int):
    producto = db.get(Producto, product_id)

    if producto is None:
        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    return producto


@app.get("/health")
def health():
    return {
        "status": "OK",
        "service": "inventory"
    }


@app.get("/products", dependencies=[Depends(verificar_inventory_interno)])
def obtener_productos(db: Session = Depends(obtener_db)):
    productos = db.query(Producto).all()

    return {
        "total": len(productos),
        "productos": [
            serializar_producto(producto)
            for producto in productos
        ]
    }


@app.get("/products/{product_id}", dependencies=[Depends(verificar_inventory_interno)])
def obtener_producto(
    product_id: int,
    db: Session = Depends(obtener_db)
):
    producto = buscar_producto(db, product_id)
    return serializar_producto(producto)


@app.post("/products", status_code=201, dependencies=[Depends(verificar_inventory_interno)])
def crear_producto(
    producto: ProductoCrear,
    db: Session = Depends(obtener_db)
):
    nuevo_producto = Producto(
        nombre=producto.nombre,
        categoria=producto.categoria,
        precio=producto.precio,
        disponible=producto.disponible,
        stock_total=producto.stock_total,
        stock_reservado=0
    )

    db.add(nuevo_producto)
    db.commit()
    db.refresh(nuevo_producto)

    return {
        "mensaje": "Producto creado correctamente",
        "producto": serializar_producto(nuevo_producto)
    }


@app.put("/products/{product_id}", dependencies=[Depends(verificar_inventory_interno)])
def actualizar_producto(
    product_id: int,
    producto: ProductoActualizar,
    db: Session = Depends(obtener_db)
):
    producto_existente = buscar_producto(db, product_id)

    producto_existente.nombre = producto.nombre
    producto_existente.categoria = producto.categoria
    producto_existente.precio = producto.precio
    producto_existente.disponible = producto.disponible

    db.commit()
    db.refresh(producto_existente)

    return {
        "mensaje": "Producto actualizado correctamente",
        "producto": serializar_producto(producto_existente)
    }


@app.get("/products/{product_id}/stock", dependencies=[Depends(verificar_inventory_interno)])
def consultar_stock(
    product_id: int,
    db: Session = Depends(obtener_db)
):
    producto = buscar_producto(db, product_id)

    return {
        "producto_id": producto.id,
        "disponible": producto.disponible,
        "stock_total": producto.stock_total,
        "stock_reservado": producto.stock_reservado,
        "stock_disponible": producto.stock_disponible
    }


@app.patch("/products/{product_id}/stock", dependencies=[Depends(verificar_inventory_interno)])
def actualizar_stock(
    product_id: int,
    stock: StockActualizar,
    db: Session = Depends(obtener_db)
):
    resultado = db.execute(
        update(Producto)
        .where(
            Producto.id == product_id,
            Producto.stock_reservado <= stock.stock_total
        )
        .values(stock_total=stock.stock_total)
    )

    if resultado.rowcount != 1:
        producto = db.get(Producto, product_id)
        db.rollback()

        if producto is None:
            raise HTTPException(
                status_code=404,
                detail="Producto no encontrado"
            )

        raise HTTPException(
            status_code=409,
            detail="El stock total no puede ser inferior al stock reservado"
        )

    db.commit()

    producto = buscar_producto(db, product_id)

    return {
        "mensaje": "Stock actualizado correctamente",
        "producto": serializar_producto(producto)
    }


@app.delete("/products/{product_id}", dependencies=[Depends(verificar_inventory_interno)])
def eliminar_producto(
    product_id: int,
    db: Session = Depends(obtener_db)
):
    producto = buscar_producto(db, product_id)

    reserva = db.execute(
        select(ReservaStock.id)
        .where(ReservaStock.producto_id == product_id)
        .limit(1)
    ).scalar_one_or_none()

    if reserva is not None or producto.stock_reservado > 0:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar un producto con historial de reservas"
        )

    producto_eliminado = serializar_producto(producto)

    try:
        db.delete(producto)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="El producto tiene referencias de inventario"
        )

    return {
        "mensaje": "Producto eliminado correctamente",
        "producto": producto_eliminado
    }


class ItemReserva(BaseModel):
    producto_id: int = Field(gt=0, strict=True)
    cantidad: int = Field(gt=0, le=2147483647, strict=True)


class ReservaCrear(BaseModel):
    identificador_operacion: str = Field(
        min_length=1,
        max_length=128,
        pattern=r"^[A-Za-z0-9_-]+$"
    )
    items: list[ItemReserva] = Field(
        min_length=1,
        max_length=20
    )


def serializar_reserva(reserva: ReservaStock):
    return {
        "id": reserva.id,
        "identificador_operacion": reserva.identificador_operacion,
        "producto_id": reserva.producto_id,
        "cantidad": reserva.cantidad,
        "precio_unitario": reserva.precio_unitario,
        "estado": reserva.estado,
        "fecha_creacion": reserva.fecha_creacion.isoformat() + "Z",
        "fecha_actualizacion": reserva.fecha_actualizacion.isoformat() + "Z"
    }


@app.post("/reservations", status_code=201, dependencies=[Depends(verificar_inventory_interno)])
def crear_reserva(
    solicitud: ReservaCrear,
    db: Session = Depends(obtener_db)
):
    cantidades = {}

    for item in solicitud.items:
        if item.producto_id in cantidades:
            raise HTTPException(
                status_code=422,
                detail="No se permiten productos duplicados en una reserva"
            )

        cantidades[item.producto_id] = item.cantidad

    try:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")

        reservas_existentes = db.execute(
            select(ReservaStock)
            .where(
                ReservaStock.identificador_operacion
                == solicitud.identificador_operacion
            )
            .order_by(ReservaStock.producto_id)
        ).scalars().all()

        if reservas_existentes:
            cantidades_existentes = {
                reserva.producto_id: reserva.cantidad
                for reserva in reservas_existentes
            }

            if cantidades_existentes != cantidades:
                raise HTTPException(
                    status_code=409,
                    detail="Identificador de operacion utilizado con otros datos"
                )

            respuesta = {
                "mensaje": "Operacion previamente registrada",
                "identificador_operacion": solicitud.identificador_operacion,
                "reutilizada": True,
                "reservas": [
                    serializar_reserva(reserva)
                    for reserva in reservas_existentes
                ]
            }

            db.commit()
            return respuesta

        nuevas_reservas = []

        for producto_id, cantidad in sorted(cantidades.items()):
            producto = db.get(Producto, producto_id)

            if producto is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Producto {producto_id} no encontrado"
                )

            if not producto.disponible:
                raise HTTPException(
                    status_code=409,
                    detail=f"Producto {producto_id} no habilitado"
                )

            if producto.precio <= 0:
                raise HTTPException(
                    status_code=409,
                    detail=f"Producto {producto_id} con precio invalido"
                )

            resultado = db.execute(
                update(Producto)
                .where(
                    Producto.id == producto_id,
                    Producto.disponible.is_(True),
                    Producto.stock_total
                    - Producto.stock_reservado >= cantidad
                )
                .values(
                    stock_reservado=(
                        Producto.stock_reservado + cantidad
                    )
                )
            )

            if resultado.rowcount != 1:
                raise HTTPException(
                    status_code=409,
                    detail=f"Stock insuficiente para producto {producto_id}"
                )

            reserva = ReservaStock(
                identificador_operacion=solicitud.identificador_operacion,
                producto_id=producto_id,
                cantidad=cantidad,
                precio_unitario=producto.precio,
                estado="activa"
            )

            db.add(reserva)
            nuevas_reservas.append(reserva)

        db.flush()

        respuesta = {
            "mensaje": "Reserva creada correctamente",
            "identificador_operacion": solicitud.identificador_operacion,
            "reutilizada": False,
            "reservas": [
                serializar_reserva(reserva)
                for reserva in nuevas_reservas
            ]
        }

        db.commit()
        return respuesta

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Conflicto de integridad al registrar la reserva"
        )

    except Exception:
        db.rollback()
        raise


def obtener_reservas_operacion(db: Session, operacion: str):
    reservas = db.execute(
        select(ReservaStock)
        .where(
            ReservaStock.identificador_operacion == operacion
        )
        .order_by(ReservaStock.producto_id)
    ).scalars().all()

    if not reservas:
        raise HTTPException(
            status_code=404,
            detail="Operacion de reserva no encontrada"
        )

    return reservas


@app.get("/reservations/{operacion}", dependencies=[Depends(verificar_inventory_interno)])
def consultar_reserva(
    operacion: str,
    db: Session = Depends(obtener_db)
):
    reservas = obtener_reservas_operacion(db, operacion)

    return {
        "identificador_operacion": operacion,
        "reservas": [
            serializar_reserva(reserva)
            for reserva in reservas
        ]
    }


def cambiar_estado_reserva(
    db: Session,
    operacion: str,
    estado_destino: str
):
    if estado_destino not in ("liberada", "consumida"):
        raise ValueError("Estado de destino invalido")

    try:
        db.connection().exec_driver_sql("BEGIN IMMEDIATE")

        reservas = obtener_reservas_operacion(
            db,
            operacion
        )

        estados_actuales = {
            reserva.estado
            for reserva in reservas
        }

        # Reintento de una operacion ya completada.
        if estados_actuales == {estado_destino}:
            respuesta = {
                "mensaje": "Operacion previamente completada",
                "identificador_operacion": operacion,
                "estado": estado_destino,
                "reutilizada": True,
                "reservas": [
                    serializar_reserva(reserva)
                    for reserva in reservas
                ]
            }

            db.commit()
            return respuesta

        # Solo las reservas activas pueden cambiar de estado.
        if estados_actuales != {"activa"}:
            raise HTTPException(
                status_code=409,
                detail="Transicion de reserva no permitida"
            )

        for reserva in reservas:

            valores = {
                "stock_reservado": (
                    Producto.stock_reservado
                    - reserva.cantidad
                )
            }

            if estado_destino == "consumida":
                valores["stock_total"] = (
                    Producto.stock_total
                    - reserva.cantidad
                )

            resultado = db.execute(
                update(Producto)
                .where(
                    Producto.id == reserva.producto_id,
                    Producto.stock_reservado >= reserva.cantidad,
                    Producto.stock_total >= reserva.cantidad
                )
                .values(**valores)
            )

            if resultado.rowcount != 1:
                raise HTTPException(
                    status_code=409,
                    detail="Inconsistencia en cantidades reservadas"
                )

            reserva.estado = estado_destino

        db.flush()

        respuesta = {
            "mensaje": "Estado de reserva actualizado",
            "identificador_operacion": operacion,
            "estado": estado_destino,
            "reutilizada": False,
            "reservas": [
                serializar_reserva(reserva)
                for reserva in reservas
            ]
        }

        db.commit()
        return respuesta

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Conflicto de integridad de inventario"
        )

    except Exception:
        db.rollback()
        raise


@app.post("/reservations/{operacion}/release", dependencies=[Depends(verificar_inventory_interno)])
def liberar_reserva(
    operacion: str,
    db: Session = Depends(obtener_db)
):
    return cambiar_estado_reserva(
        db,
        operacion,
        "liberada"
    )


@app.post("/reservations/{operacion}/consume", dependencies=[Depends(verificar_inventory_interno)])
def consumir_reserva(
    operacion: str,
    db: Session = Depends(obtener_db)
):
    return cambiar_estado_reserva(
        db,
        operacion,
        "consumida"
    )


@app.get(
    "/products/{product_id}/check-stock",
    dependencies=[Depends(verificar_inventory_interno)]
)
def consultar_disponibilidad_stock(
    product_id: int,
    cantidad: int,
    db: Session = Depends(obtener_db)
):
    if (
        product_id <= 0
        or product_id > 2147483647
        or cantidad <= 0
        or cantidad > 2147483647
    ):
        raise HTTPException(
            status_code=422,
            detail="Identificador o cantidad fuera del rango permitido"
        )

    producto = db.get(Producto, product_id)

    return evaluar_disponibilidad_stock(
        producto,
        cantidad
    )
