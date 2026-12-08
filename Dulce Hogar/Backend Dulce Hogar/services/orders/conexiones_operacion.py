from dataclasses import dataclass

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import sessionmaker


CAPACIDAD_BLOQUEOS = 5
CAPACIDAD_PERSISTENCIA = 5

ESPERA_POOL = 5
ESPERA_CONEXION = 5

LIMITE_BLOQUEO_MS = 5000
LIMITE_SQL_MS = 10000


@dataclass(frozen=True)
class ConexionesOperacion:

    motor_bloqueos: Engine
    motor_persistencia: Engine
    sesiones: sessionmaker

    def cerrar(self):

        try:

            self.motor_bloqueos.dispose()

        finally:

            self.motor_persistencia.dispose()


def crear_conexiones_operacion(database_url):

    url = make_url(database_url)

    if url.get_backend_name() != "postgresql":

        raise ValueError(
            "La coordinacion persistente requiere PostgreSQL."
        )

    if url.get_driver_name() != "psycopg":

        raise ValueError(
            "Se requiere el controlador psycopg."
        )

    opciones = {
        "pool_pre_ping": True,
        "pool_timeout": ESPERA_POOL,
        "max_overflow": 0,
        "echo": False,
        "hide_parameters": True,
        "connect_args": {
            "connect_timeout": ESPERA_CONEXION,
            "options": (
                f"-c lock_timeout={LIMITE_BLOQUEO_MS} "
                f"-c statement_timeout={LIMITE_SQL_MS}"
            )
        }
    }

    motor_bloqueos = create_engine(
        url,
        pool_size=CAPACIDAD_BLOQUEOS,
        **opciones
    )

    motor_persistencia = None

    try:

        motor_persistencia = create_engine(
            url,
            pool_size=CAPACIDAD_PERSISTENCIA,
            **opciones
        )

        sesiones = sessionmaker(
            bind=motor_persistencia,
            autocommit=False,
            autoflush=False,
            expire_on_commit=False
        )

        return ConexionesOperacion(
            motor_bloqueos=motor_bloqueos,
            motor_persistencia=motor_persistencia,
            sesiones=sesiones
        )

    except Exception:

        motor_bloqueos.dispose()

        if motor_persistencia is not None:

            motor_persistencia.dispose()

        raise
