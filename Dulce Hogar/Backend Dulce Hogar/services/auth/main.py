import os
from datetime import datetime, timedelta, timezone
import jwt
import httpx
import logging


from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from .database import SessionLocal, engine, Base
from .models import Usuario

logger = logging.getLogger("uvicorn.error")

# Configuración de HashiCorp Vault
VAULT_ADDR = os.getenv("VAULT_ADDR", "http://127.0.0.1:8200")
VAULT_TOKEN = os.getenv("VAULT_TOKEN")

# Configuración JWT
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_MINUTES = 30


def obtener_clave_jwt():
    if not VAULT_TOKEN:
        raise HTTPException(
            status_code=503,
            detail="El token de Vault no está configurado"
        )

    try:
        respuesta = httpx.get(
            f"{VAULT_ADDR}/v1/secret/data/auth",
            headers={"X-Vault-Token": VAULT_TOKEN},
            timeout=5.0
        )

        respuesta.raise_for_status()

        datos = respuesta.json()
        clave_jwt = datos["data"]["data"]["jwt_secret_key"]

        if not isinstance(clave_jwt, str) or not clave_jwt.strip():
            raise ValueError("La clave JWT está vacía")

        return clave_jwt

    except (httpx.HTTPError, KeyError, TypeError, ValueError) as error:
        raise HTTPException(
            status_code=503,
            detail="No se pudo obtener la clave JWT desde Vault"
        ) from error

def crear_token_acceso(usuario: Usuario) -> str:
    ahora = datetime.now(timezone.utc)

    datos_token = {
    "sub": str(usuario.id),
    "correo": usuario.correo,
    "nombre": usuario.nombre,
    "rol": usuario.rol,
    "iat": ahora,
    "exp": ahora + timedelta(minutes=JWT_EXPIRATION_MINUTES)
    }

    token = jwt.encode(
        datos_token,
        obtener_clave_jwt(),
        algorithm=JWT_ALGORITHM
    )

    return token

app = FastAPI(
    title="Dulce Hogar - Auth Service",
    description="Servicio de autenticación de usuarios",
    version="1.0.0"
)
# Permitir solicitudes desde el frontend de Dulce Hogar
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:8080",
        "http://localhost:8080"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"]
)

# Crear las tablas si todavía no existen
Base.metadata.create_all(bind=engine)

# Administrador de contraseñas con Argon2
password_hash = PasswordHash.recommended()

# Hash ficticio utilizado para verificar usuarios inexistentes.
# No corresponde a ninguna cuenta operacional.
HASH_FICTICIO = password_hash.hash("dummy-password")


# Obtener una sesión de base de datos
def revertir_transaccion(db: Session):
    try:
        db.rollback()
    except SQLAlchemyError as error:
        logger.error("[PERSISTENCIA] Error de rollback")
        raise HTTPException(
            status_code=503,
            detail="Servicio de persistencia no disponible"
        ) from error


def obtener_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Datos que recibimos para registrar un usuario
class RegistroUsuario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: str = Field(min_length=2, max_length=150)
    correo: EmailStr = Field(max_length=150)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("nombre", mode="before")
    @classmethod
    def normalizar_nombre(cls, valor):
        if isinstance(valor, str):
            return valor.strip()
        return valor


# Datos que devolvemos al registrar un usuario
class UsuarioRespuesta(BaseModel):
    id: int
    nombre: str
    correo: EmailStr
    rol: str
    activo: bool


class LoginUsuario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    correo: EmailStr
    password: str = Field(min_length=1, max_length=128)


@app.get("/health")
def health():
    return {
        "status": "OK",
        "service": "auth-service"
    }


@app.post(
    "/register",
    response_model=UsuarioRespuesta,
    status_code=status.HTTP_201_CREATED
)
def registrar_usuario(
    datos: RegistroUsuario,
    db: Session = Depends(obtener_db)
):
    correo = str(datos.correo).lower()

    try:
        usuario_existente = db.scalar(
            select(Usuario).where(Usuario.correo == correo)
        )

        if usuario_existente:
            raise HTTPException(
                status_code=409,
                detail="El correo ya est\u00e1 registrado"
            )

        hash_seguro = password_hash.hash(datos.password)

        nuevo_usuario = Usuario(
            nombre=datos.nombre,
            correo=correo,
            password_hash=hash_seguro,
            rol="cliente",
            activo=True
        )

        db.add(nuevo_usuario)

        # Obtener los datos generados antes de confirmar.
        db.flush()

        respuesta = UsuarioRespuesta(
            id=nuevo_usuario.id,
            nombre=nuevo_usuario.nombre,
            correo=nuevo_usuario.correo,
            rol=nuevo_usuario.rol,
            activo=nuevo_usuario.activo
        )

        # Preparar una respuesta independiente de la sesion.
        db.commit()

        return respuesta

    except HTTPException:
        revertir_transaccion(db)
        raise

    except IntegrityError as error:
        revertir_transaccion(db)

        original = getattr(error, "orig", None)
        mensaje = str(original).lower()

        if "unique constraint failed: usuarios.correo" in mensaje:
            raise HTTPException(
                status_code=409,
                detail="El correo ya est\u00e1 registrado"
            ) from error

        logger.error("[PERSISTENCIA] Conflicto de integridad")
        raise HTTPException(
            status_code=503,
            detail="No se pudo completar el registro"
        ) from error

    except SQLAlchemyError as error:
        revertir_transaccion(db)

        logger.error("[PERSISTENCIA] Error de registro")
        raise HTTPException(
            status_code=503,
            detail="No se pudo completar el registro"
        ) from error

    except Exception as error:
        revertir_transaccion(db)

        logger.error("[REGISTRO] Error interno controlado")
        raise HTTPException(
            status_code=503,
            detail="No se pudo completar el registro"
        ) from error


@app.post("/login")
def iniciar_sesion(
    datos: LoginUsuario,
    db: Session = Depends(obtener_db)
):
    correo = str(datos.correo).lower()

    # Buscar al usuario por correo.
    try:
        usuario = db.scalar(
            select(Usuario).where(Usuario.correo == correo)
        )
    except SQLAlchemyError as error:
        revertir_transaccion(db)
        logger.error("[PERSISTENCIA] Error de autenticacion")
        raise HTTPException(
            status_code=503,
            detail="Servicio de autenticaci\u00f3n no disponible"
        ) from error

    # Ejecutar una verificacion incluso si el usuario no existe.
    hash_verificacion = (
        usuario.password_hash
        if usuario is not None
        else HASH_FICTICIO
    )

    try:
        password_valida = password_hash.verify(
            datos.password,
            hash_verificacion
        )
    except (UnknownHashError, ValueError, TypeError) as error:
        logger.error("[AUTENTICACION] Hash no verificable")
        raise HTTPException(
            status_code=503,
            detail="Servicio de autenticaci\u00f3n no disponible"
        ) from error

    if usuario is None or not password_valida:
        logger.warning("[AUTENTICACION] Credenciales incorrectas")

        raise HTTPException(
            status_code=401,
            detail="Credenciales incorrectas"
        )


    # Comprobar que la cuenta esté activa
    if not usuario.activo:
        logger.warning("[AUTENTICACION] Acceso rechazado: cuenta desactivada")
        raise HTTPException(
            status_code=403,
            detail="La cuenta está desactivada"
        )

        # Generar token JWT después de validar las credenciales
    logger.info("[AUTENTICACION] Credenciales validadas correctamente")
    logger.info("[AUTENTICACION] Cuenta activa verificada correctamente")

    # Generar token JWT después de validar las credenciales
    token_acceso = crear_token_acceso(usuario)

    logger.info("[SEGURIDAD] Token JWT emitido correctamente")

    return {
        "mensaje": "Inicio de sesión exitoso",
        "access_token": token_acceso,
        "token_type": "bearer",
        "expires_in": JWT_EXPIRATION_MINUTES * 60,
        "usuario": {
            "id": usuario.id,
            "nombre": usuario.nombre,
            "correo": usuario.correo,
            "rol": usuario.rol
        }
    }


# G06: prevent sensitive input reflection in HTTP 422 responses.
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


@app.exception_handler(RequestValidationError)
async def manejar_error_validacion_seguro(request, exc):
    campos_permitidos = {"nombre", "correo", "password"}

    mensajes_seguros = {
        "missing": "Campo obligatorio",
        "string_type": "Debe ser una cadena de texto",
        "string_too_short": "Longitud inferior al minimo permitido",
        "string_too_long": "Longitud superior al maximo permitido",
        "extra_forbidden": "Campo adicional no permitido",
        "value_error": "Valor no valido",
        "json_invalid": "Formato JSON no valido",
        "model_attributes_type": "Cuerpo de solicitud no valido",
        "model_type": "Cuerpo de solicitud no valido",
        "dict_type": "Cuerpo de solicitud no valido",
    }

    detalle = []

    for error in exc.errors():
        tipo_original = error.get("type")

        tipo = (
            tipo_original
            if isinstance(tipo_original, str)
            and tipo_original in mensajes_seguros
            else "validation_error"
        )

        ubicacion = ["body"]
        origen = error.get("loc", ())

        if (
            tipo != "extra_forbidden"
            and isinstance(origen, (list, tuple))
            and len(origen) == 2
            and origen[0] == "body"
            and isinstance(origen[1], str)
            and origen[1] in campos_permitidos
        ):
            ubicacion.append(origen[1])

        detalle.append({
            "type": tipo,
            "loc": ubicacion,
            "msg": mensajes_seguros.get(
                tipo,
                "Datos de solicitud no validos",
            ),
        })

    if not detalle:
        detalle.append({
            "type": "validation_error",
            "loc": ["body"],
            "msg": "Datos de solicitud no validos",
        })

    return JSONResponse(
        status_code=422,
        content={"detail": detalle},
    )
