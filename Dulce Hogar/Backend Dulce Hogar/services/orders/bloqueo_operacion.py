import hashlib
import re

from contextlib import contextmanager

from sqlalchemy import text
from sqlalchemy.engine import Engine


PATRON_OPERACION = re.compile(
    r"[A-Za-z0-9_-]{1,128}"
)


class OperacionEnProceso(Exception):
    pass


def calcular_clave_bloqueo(
    identificador_operacion: str
) -> int:

    if (
        not isinstance(identificador_operacion, str)
        or PATRON_OPERACION.fullmatch(
            identificador_operacion
        ) is None
    ):
        raise ValueError(
            "Identificador de operacion invalido."
        )

    contenido = (
        "dulcehogar:orders:operacion:"
        + identificador_operacion
    ).encode("utf-8")

    huella = hashlib.sha256(contenido).digest()

    return int.from_bytes(
        huella[:8],
        byteorder="big",
        signed=True
    )


@contextmanager
def bloquear_operacion(
    motor: Engine,
    identificador_operacion: str
):

    if motor.dialect.name != "postgresql":
        raise RuntimeError(
            "El bloqueo de operaciones requiere PostgreSQL."
        )

    clave = calcular_clave_bloqueo(
        identificador_operacion
    )

    with motor.connect() as conexion:

        adquirida = False

        try:

            conexion = conexion.execution_options(
                isolation_level="AUTOCOMMIT"
            )

            adquirida = conexion.execute(
                text("""
                    SELECT pg_try_advisory_lock(
                        CAST(:clave AS BIGINT)
                    )
                """),
                {"clave": clave}
            ).scalar_one()

            if not adquirida:
                raise OperacionEnProceso(
                    "La operacion se encuentra en proceso."
                )

            yield

        finally:

            if adquirida:

                try:

                    liberada = conexion.execute(
                        text("""
                            SELECT pg_advisory_unlock(
                                CAST(:clave AS BIGINT)
                            )
                        """),
                        {"clave": clave}
                    ).scalar_one()

                    if not liberada:
                        conexion.invalidate()

                        raise RuntimeError(
                            "No se pudo liberar el bloqueo."
                        )

                except Exception:

                    conexion.invalidate()

                    raise

            elif not conexion.invalidated:

                # Evitar devolver al pool una conexion
                # cuyo estado de bloqueo sea incierto.
                conexion.invalidate()
