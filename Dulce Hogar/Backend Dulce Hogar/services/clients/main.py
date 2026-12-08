import os
import secrets

from fastapi import Header, Path
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from pydantic import BaseModel, Field, EmailStr, ConfigDict, field_validator, model_validator

from .database import SessionLocal, engine, Base
from .models import Cliente


app = FastAPI(
    title="Dulce Hogar - Clients Service",
    description="Microservicio de gestión de clientes",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)


def verificar_credencial_interna(
    x_clients_secret: str | None = Header(default=None)
):
    clave_configurada = os.getenv("CLIENTS_INTERNAL_SECRET")

    if not clave_configurada:
        raise HTTPException(
            status_code=503,
            detail="La seguridad interna de Clients no está configurada"
        )

    if (
        x_clients_secret is None
        or not secrets.compare_digest(
            x_clients_secret,
            clave_configurada
        )
    ):
        raise HTTPException(
            status_code=403,
            detail="Acceso denegado: credencial interna inválida"
        )

    return True


# Conexión con la base de datos
def obtener_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Datos para registrar un cliente
def normalizar_correo(correo: str) -> str:
    valor = correo.strip().casefold()

    if not valor or len(valor) > 150:
        raise ValueError("El correo debe tener entre 1 y 150 caracteres")

    return valor


class ClienteCrear(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: str = Field(min_length=2, max_length=150)
    correo: EmailStr
    telefono: str | None = Field(default=None, max_length=20)
    direccion: str | None = Field(default=None, max_length=250)

    @field_validator("nombre", mode="before")
    @classmethod
    def limpiar_nombre(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor):
        return normalizar_correo(valor)


class ClienteActualizar(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: str | None = Field(default=None, min_length=2, max_length=150)
    correo: EmailStr | None = None
    telefono: str | None = Field(default=None, max_length=20)
    direccion: str | None = Field(default=None, max_length=250)

    @field_validator("nombre", mode="before")
    @classmethod
    def limpiar_nombre(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor):
        return normalizar_correo(valor) if valor is not None else None

    @model_validator(mode="after")
    def validar_campos_obligatorios(self):
        for campo in ("nombre", "correo"):
            if campo in self.model_fields_set and getattr(self, campo) is None:
                raise ValueError(f"El campo {campo} no admite valores nulos")

        return self


class ClienteRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    correo: EmailStr
    telefono: str | None
    direccion: str | None


class ClienteBuscarPorCorreo(BaseModel):
    model_config = ConfigDict(extra="forbid")

    correo: EmailStr

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor):
        return normalizar_correo(valor)


def buscar_por_correo_normalizado(db, correo, excluir_id=None):
    buscado = normalizar_correo(correo)

    consulta = db.query(Cliente)

    if excluir_id is not None:
        consulta = consulta.filter(Cliente.id != excluir_id)

    coincidencias = [
        cliente
        for cliente in consulta.all()
        if normalizar_correo(cliente.correo) == buscado
    ]

    if len(coincidencias) > 1:
        raise HTTPException(
            status_code=409,
            detail="Existen clientes con correo ambiguo"
        )

    return coincidencias[0] if coincidencias else None


def error_persistencia(db, error):
    try:
        db.rollback()
    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="No fue posible recuperar la operacion de clientes"
        ) from None

    if isinstance(error, IntegrityError):
        mensaje = str(error.orig)

        if "UNIQUE constraint failed: clientes.correo" in mensaje:
            raise HTTPException(
                status_code=409,
                detail="El correo electrónico ya está registrado"
            ) from None

    raise HTTPException(
        status_code=503,
        detail="No fue posible completar la operacion de clientes"
    ) from None


# Verificar el servicio
@app.get("/health")
def health():
    return {
        "status": "OK",
        "service": "clients"
    }


# Consultar todos los clientes
@app.get("/clients", response_model=list[ClienteRespuesta])
def obtener_clientes(
    db: Session = Depends(obtener_db),
    autorizado: bool = Depends(verificar_credencial_interna)
):
    try:
        return db.query(Cliente).all()
    except SQLAlchemyError as error:
        error_persistencia(db, error)


@app.post(
    "/clients/buscar-por-correo",
    response_model=ClienteRespuesta
)
def buscar_cliente_por_correo(
    datos: ClienteBuscarPorCorreo,
    db: Session = Depends(obtener_db),
    autorizado: bool = Depends(verificar_credencial_interna)
):
    try:
        cliente = buscar_por_correo_normalizado(db, datos.correo)
    except SQLAlchemyError as error:
        error_persistencia(db, error)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    return cliente


# Consultar un cliente por ID
@app.get("/clients/{client_id}", response_model=ClienteRespuesta)
def obtener_cliente(
    client_id: int = Path(ge=1, le=2147483647),
    db: Session = Depends(obtener_db),
    autorizado: bool = Depends(verificar_credencial_interna)
):
    try:
        cliente = db.query(Cliente).filter(
            Cliente.id == client_id
        ).first()
    except SQLAlchemyError as error:
        error_persistencia(db, error)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    return cliente


# Registrar un cliente
@app.post("/clients", status_code=201, response_model=ClienteRespuesta)
def crear_cliente(
    datos: ClienteCrear,
    db: Session = Depends(obtener_db),
    autorizado: bool = Depends(verificar_credencial_interna)
):

    try:
        existente = buscar_por_correo_normalizado(db, datos.correo)

        if existente is not None:
            raise HTTPException(
                status_code=409,
                detail="El correo electrónico ya está registrado"
            )

        nuevo_cliente = Cliente(**datos.model_dump())

        db.add(nuevo_cliente)
        db.flush()

        respuesta = ClienteRespuesta.model_validate(nuevo_cliente)

        db.commit()

    except SQLAlchemyError as error:
        error_persistencia(db, error)

    return respuesta


# Actualizar un cliente
@app.put("/clients/{client_id}", response_model=ClienteRespuesta)
def actualizar_cliente(
    datos: ClienteActualizar,
    client_id: int = Path(ge=1, le=2147483647),
    db: Session = Depends(obtener_db),
    autorizado: bool = Depends(verificar_credencial_interna)
):
    try:
        cliente = db.query(Cliente).filter(
            Cliente.id == client_id
        ).first()
    except SQLAlchemyError as error:
        error_persistencia(db, error)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente no encontrado"
        )

    cambios = datos.model_dump(exclude_unset=True)

    try:
        if "correo" in cambios:
            existente = buscar_por_correo_normalizado(
                db,
                cambios["correo"],
                excluir_id=client_id
            )

            if existente is not None:
                raise HTTPException(
                    status_code=409,
                    detail="El correo electrónico ya está registrado"
                )

        for campo, valor in cambios.items():
            setattr(cliente, campo, valor)

        db.flush()

        respuesta = ClienteRespuesta.model_validate(cliente)

        db.commit()

    except SQLAlchemyError as error:
        error_persistencia(db, error)

    return respuesta
