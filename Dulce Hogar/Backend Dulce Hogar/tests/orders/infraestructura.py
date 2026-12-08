"""Infraestructura aislada de pruebas de Orders Service."""

import base64
import json
import re
import sys
import types

from contextlib import contextmanager
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.orm import declarative_base, configure_mappers


MODULOS_ORDERS = (
    "models",
    "idempotencia",
    "inventory_client",
    "clients_client",
    "calculo_pedido",
    "bloqueo_operacion",
    "conexiones_operacion",
    "estado_operacion",
    "idempotencia_comercial",
    "estado_comercial",
    "persistencia_comercial",
    "integridad_comercial",
    "integridad_reserva",
    "coordinador_pedido"
)

PATRON_BASE_TEMPORAL = re.compile(
    r"orders_test_[a-f0-9]{12}"
)


@dataclass(frozen=True)
class EntornoPruebas:

    paquete: object
    recursos: object
    nombre_base: str

    @property
    def motor(self):

        return self.recursos.motor_persistencia

    @property
    def sesiones(self):

        return self.recursos.sesiones

    @property
    def modelos(self):

        return self.paquete.models

    @property
    def coordinador(self):

        return self.paquete.coordinador_pedido

    @property
    def clients(self):

        return self.paquete.clients_client

    @property
    def inventory(self):

        return self.paquete.inventory_client

    @property
    def idempotencia(self):

        return self.paquete.idempotencia


def validar_nombre_base(nombre):

    if (
        not isinstance(nombre, str)
        or PATRON_BASE_TEMPORAL.fullmatch(nombre) is None
    ):

        raise ValueError(
            "Nombre de base temporal no autorizado."
        )

    return nombre


def decodificar_fuentes(fuentes_base64):

    fuentes = json.loads(
        base64.b64decode(
            fuentes_base64,
            validate=True
        ).decode("utf-8")
    )

    if (
        not isinstance(fuentes, dict)
        or set(fuentes) != set(MODULOS_ORDERS)
    ):

        raise ValueError(
            "Conjunto de modulos de prueba incorrecto."
        )

    return {
        nombre: base64.b64decode(
            fuentes[nombre],
            validate=True
        ).decode("utf-8-sig")
        for nombre in MODULOS_ORDERS
    }


def cargar_modulos(fuentes):

    nombre_paquete = "orders_prueba"

    if nombre_paquete in sys.modules:

        raise RuntimeError(
            "El paquete de pruebas ya fue cargado."
        )

    compilados = {
        nombre: compile(
            fuentes[nombre],
            f"{nombre}.py",
            "exec"
        )
        for nombre in MODULOS_ORDERS
    }

    paquete = types.ModuleType(nombre_paquete)

    paquete.__path__ = []

    sys.modules[nombre_paquete] = paquete

    database = types.ModuleType(
        f"{nombre_paquete}.database"
    )

    database.Base = declarative_base()

    database.__package__ = nombre_paquete

    sys.modules[database.__name__] = database

    paquete.database = database

    try:

        for nombre in MODULOS_ORDERS:

            nombre_completo = (
                f"{nombre_paquete}.{nombre}"
            )

            modulo = types.ModuleType(
                nombre_completo
            )

            modulo.__package__ = nombre_paquete

            sys.modules[nombre_completo] = modulo

            setattr(paquete, nombre, modulo)

            exec(
                compilados[nombre],
                modulo.__dict__
            )

        configure_mappers()

    except Exception:

        descargar_modulos()

        raise

    return paquete


def descargar_modulos():

    nombres = tuple(sys.modules)

    for nombre in nombres:

        if (
            nombre == "orders_prueba"
            or nombre.startswith("orders_prueba.")
        ):

            sys.modules.pop(nombre, None)


@contextmanager
def preparar_entorno(
    nombre_base,
    fuentes_base64
):

    nombre_base = validar_nombre_base(
        nombre_base
    )

    fuentes = decodificar_fuentes(
        fuentes_base64
    )

    from services.orders.database import (
        engine as motor_original
    )

    if motor_original.dialect.name != "postgresql":

        raise RuntimeError(
            "Las pruebas requieren PostgreSQL."
        )

    if motor_original.url.database == nombre_base:

        raise RuntimeError(
            "La base temporal coincide con la original."
        )

    url_temporal = motor_original.url.set(
        database=nombre_base
    )

    paquete = None

    recursos = None

    try:

        paquete = cargar_modulos(fuentes)

        recursos = (
            paquete.conexiones_operacion
            .crear_conexiones_operacion(
                url_temporal
            )
        )

        with recursos.motor_persistencia.connect() as conexion:

            base_actual = conexion.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if base_actual != nombre_base:

                raise RuntimeError(
                    "Conexion a base no autorizada."
                )

            tablas_existentes = conexion.execute(
                text(
                    "SELECT count(*) "
                    "FROM information_schema.tables "
                    "WHERE table_schema = 'public' "
                    "AND table_type = 'BASE TABLE'"
                )
            ).scalar_one()

            if tablas_existentes != 0:

                raise RuntimeError(
                    "La base temporal no esta vacia."
                )

        paquete.database.Base.metadata.create_all(
            bind=recursos.motor_persistencia
        )

        yield EntornoPruebas(
            paquete=paquete,
            recursos=recursos,
            nombre_base=nombre_base
        )

    finally:

        try:

            if recursos is not None:

                recursos.cerrar()

        finally:

            if paquete is not None:

                descargar_modulos()
