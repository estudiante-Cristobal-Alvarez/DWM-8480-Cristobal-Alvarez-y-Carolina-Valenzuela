"""Simuladores controlados de Clients e Inventory."""

from copy import deepcopy
from contextlib import contextmanager
from unittest.mock import patch


class InterrupcionSimulada(Exception):

    pass


class ClientsSimulado:

    def __init__(self, entorno):

        self.entorno = entorno

        self.validaciones = 0

        self.error_cliente = None

        self.clientes = {
            1: {
                "id": 1,
                "nombre": "Cliente ficticio",
                "correo": "cliente@example.com",
                "telefono": None,
                "direccion": None
            }
        }

    def validar_cliente(self, cliente_id):

        self.validaciones += 1

        if self.error_cliente is not None:

            raise self.error_cliente

        if cliente_id not in self.clientes:

            raise self.entorno.clients.ClienteNoEncontrado(
                cliente_id
            )

        return deepcopy(
            self.clientes[cliente_id]
        )


class InventorySimulado:

    def __init__(self, entorno):

        self.entorno = entorno

        self.reservas = {}

        self.precios = {
            1: 1000,
            2: 2000
        }

        self.solicitudes_reserva = 0

        self.consultas = 0

        self.liberaciones = 0

        self.creaciones_efectivas = 0

        self.liberaciones_efectivas = 0

        self.error_reserva = None

        self.error_consulta = None

        self.error_liberacion = None

        self.fallo_antes_reserva = False

        self.fallo_despues_reserva = False

        self.fallo_despues_liberacion = False

        self.desbordamiento = False

    def consultar_estado(self, identificador):

        return (
            self.entorno.paquete.estado_operacion
            .consultar_operacion(
                self.entorno.sesiones,
                identificador
            )
        )

    def comprobar_sin_pedido(self, identificador):

        from sqlalchemy import select

        Pedido = self.entorno.modelos.Pedido

        with self.entorno.sesiones() as db:

            pedido = db.execute(
                select(Pedido.id).where(
                    Pedido.identificador_operacion
                    == identificador
                )
            ).scalar_one_or_none()

        if pedido is not None:

            raise AssertionError(
                "Existe un pedido comercial inesperado."
            )

    def reservar(self, identificador, items):

        self.solicitudes_reserva += 1

        actual = self.consultar_estado(
            identificador
        )

        assert actual["estado"] == "reservando"

        self.comprobar_sin_pedido(
            identificador
        )

        cantidades = (
            self.entorno.inventory.normalizar_items(
                items
            )
        )

        assert [
            item["producto_id"]
            for item in items
        ] == sorted(cantidades)

        if self.error_reserva is not None:

            raise self.error_reserva

        if self.fallo_antes_reserva:

            raise self.entorno.inventory.InventoryNoDisponible(
                "Fallo simulado antes de reservar."
            )

        if identificador in self.reservas:

            existente = self.reservas[identificador]

            cantidades_existentes = {
                item["producto_id"]: item["cantidad"]
                for item in existente["reservas"]
            }

            if cantidades != cantidades_existentes:

                raise self.entorno.inventory.RechazoInventory(
                    409,
                    "Identificador de operacion utilizado con otros datos"
                )

            respuesta = deepcopy(existente)

            respuesta["reutilizada"] = True

            return respuesta

        registros = []

        for numero, producto_id in enumerate(
            sorted(cantidades),
            start=1
        ):

            if producto_id not in self.precios:

                raise self.entorno.inventory.RechazoInventory(
                    404,
                    f"Producto {producto_id} no encontrado"
                )

            precio = self.precios[producto_id]

            if self.desbordamiento and numero == 1:

                precio = 2147483647

            registros.append({
                "id": numero,
                "identificador_operacion": identificador,
                "producto_id": producto_id,
                "cantidad": cantidades[producto_id],
                "precio_unitario": precio,
                "estado": "activa"
            })

        respuesta = {
            "identificador_operacion": identificador,
            "estado": "activa",
            "reutilizada": False,
            "reservas": registros
        }

        self.reservas[identificador] = deepcopy(
            respuesta
        )

        self.creaciones_efectivas += 1

        if self.fallo_despues_reserva:

            raise self.entorno.inventory.InventoryNoDisponible(
                "Respuesta de reserva perdida."
            )

        return deepcopy(respuesta)

    def consultar(self, identificador, items):

        self.consultas += 1

        cantidades = (
            self.entorno.inventory.normalizar_items(
                items
            )
        )

        if self.error_consulta is not None:

            raise self.error_consulta

        if identificador not in self.reservas:

            raise self.entorno.inventory.RechazoInventory(
                404,
                "Operacion de reserva no encontrada"
            )

        respuesta = deepcopy(
            self.reservas[identificador]
        )

        cantidades_existentes = {
            item["producto_id"]: item["cantidad"]
            for item in respuesta["reservas"]
        }

        assert cantidades_existentes == cantidades

        return respuesta

    def liberar(self, identificador, items):

        self.liberaciones += 1

        actual = self.consultar_estado(
            identificador
        )

        assert actual["estado"] == "compensando"

        self.comprobar_sin_pedido(
            identificador
        )

        cantidades = (
            self.entorno.inventory.normalizar_items(
                items
            )
        )

        if self.error_liberacion is not None:

            raise self.error_liberacion

        if identificador not in self.reservas:

            raise self.entorno.inventory.RechazoInventory(
                404,
                "Operacion de reserva no encontrada"
            )

        reserva = self.reservas[identificador]

        cantidades_existentes = {
            item["producto_id"]: item["cantidad"]
            for item in reserva["reservas"]
        }

        assert cantidades_existentes == cantidades

        if reserva["estado"] == "liberada":

            respuesta = deepcopy(reserva)

            respuesta["reutilizada"] = True

            return respuesta

        if reserva["estado"] != "activa":

            raise self.entorno.inventory.RechazoInventory(
                409,
                "Transicion de reserva no permitida"
            )

        reserva["estado"] = "liberada"

        reserva["reutilizada"] = False

        for item in reserva["reservas"]:

            item["estado"] = "liberada"

        self.liberaciones_efectivas += 1

        if self.fallo_despues_liberacion:

            raise self.entorno.inventory.InventoryNoDisponible(
                "Respuesta de liberacion perdida."
            )

        return deepcopy(reserva)

    def contadores(self):

        return (
            self.solicitudes_reserva,
            self.consultas,
            self.liberaciones,
            self.creaciones_efectivas,
            self.liberaciones_efectivas
        )


class ServiciosSimulados:

    def __init__(self, entorno):

        self.entorno = entorno

        self.clients = ClientsSimulado(
            entorno
        )

        self.inventory = InventorySimulado(
            entorno
        )

    def contadores(self):

        return (
            self.clients.validaciones,
            *self.inventory.contadores()
        )

    @contextmanager
    def activar(self):

        coordinador = self.entorno.coordinador

        with patch.object(
            coordinador,
            "reservar_stock",
            side_effect=self.inventory.reservar
        ), patch.object(
            coordinador,
            "consultar_reserva",
            side_effect=self.inventory.consultar
        ), patch.object(
            coordinador,
            "liberar_reserva",
            side_effect=self.inventory.liberar
        ):

            yield self

    def ejecutar(
        self,
        clave,
        metodo="tarjeta",
        cliente_id=1,
        items=None
    ):

        if items is None:

            items = [
                {
                    "producto_id": 2,
                    "cantidad": 3
                },
                {
                    "producto_id": 1,
                    "cantidad": 2
                }
            ]

        return (
            self.entorno.coordinador
            .ejecutar_creacion_pedido(
                self.entorno.recursos,
                cliente_id,
                clave,
                metodo,
                deepcopy(items),
                self.clients.validar_cliente
            )
        )
