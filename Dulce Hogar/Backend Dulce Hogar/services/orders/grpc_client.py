import os
import grpc

from services.orders.proto import inventory_pb2
from services.orders.proto import inventory_pb2_grpc


GRPC_INVENTORY_URL = os.getenv(
    "GRPC_INVENTORY_URL",
    "127.0.0.1:50051"
)


def consultar_stock_con_grpc(product_id: int, cantidad: int):
    """
    Consulta la disponibilidad de un producto mediante gRPC
    con autenticacion interna.
    """

    if (
        product_id <= 0
        or cantidad <= 0
        or product_id > 2147483647
        or cantidad > 2147483647
    ):
        return {
            "disponible": False,
            "mensaje": "Identificador o cantidad fuera del rango permitido",
            "precio_unitario": 0
        }

    secreto = os.getenv("INVENTORY_INTERNAL_SECRET")

    if not secreto:
        return {
            "disponible": False,
            "mensaje": "Autenticacion interna de Inventory no configurada",
            "precio_unitario": 0
        }

    request = inventory_pb2.StockRequest(
        product_id=product_id,
        cantidad_solicitada=cantidad
    )

    try:
        with grpc.insecure_channel(
            GRPC_INVENTORY_URL
        ) as channel:

            stub = inventory_pb2_grpc.InventoryServiceStub(
                channel
            )

            response = stub.CheckStock(
                request,
                timeout=3.0,
                metadata=(
                    ("x-inventory-secret", secreto),
                )
            )

            if not response.HasField("precio_unitario_exacto"):
                return {
                    "disponible": False,
                    "mensaje": "Contrato gRPC incompatible",
                    "precio_unitario": 0
                }

            return {
                "disponible": response.disponible,
                "mensaje": response.mensaje,
                "precio_unitario": response.precio_unitario_exacto
            }

    except grpc.RpcError as error:

        print(
            f"Error de comunicacion gRPC: "
            f"{error.code().name}"
        )

        return {
            "disponible": False,
            "mensaje": "Servicio de inventario no disponible temporalmente",
            "precio_unitario": 0
        }
