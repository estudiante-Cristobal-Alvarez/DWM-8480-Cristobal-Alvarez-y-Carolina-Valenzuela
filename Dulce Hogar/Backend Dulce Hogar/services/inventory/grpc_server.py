import os
import secrets
import grpc

from concurrent import futures

from services.inventory.database import SessionLocal
from services.inventory.models import Producto, evaluar_disponibilidad_stock
from services.inventory.proto import inventory_pb2, inventory_pb2_grpc


def verificar_inventory_grpc(context):
    secreto_esperado = os.getenv("INVENTORY_INTERNAL_SECRET")

    if not secreto_esperado:
        context.abort(
            grpc.StatusCode.UNAVAILABLE,
            "Autenticacion interna de Inventory no configurada"
        )

    secretos_recibidos = [
        valor
        for clave, valor in context.invocation_metadata()
        if clave == "x-inventory-secret"
    ]

    if len(secretos_recibidos) != 1:
        context.abort(
            grpc.StatusCode.UNAUTHENTICATED,
            "Acceso interno no autorizado"
        )

    if not secrets.compare_digest(
        secretos_recibidos[0].encode("utf-8"),
        secreto_esperado.encode("utf-8")
    ):
        context.abort(
            grpc.StatusCode.UNAUTHENTICATED,
            "Acceso interno no autorizado"
        )


class InventoryServiceServicer(inventory_pb2_grpc.InventoryServiceServicer):

    def CheckStock(self, request, context):

        verificar_inventory_grpc(context)

        if request.product_id <= 0 or request.cantidad_solicitada <= 0:
            context.abort(
                grpc.StatusCode.INVALID_ARGUMENT,
                "El ID del producto y la cantidad solicitada deben ser mayores que cero"
            )

        with SessionLocal() as db:

            producto = db.get(
                Producto,
                request.product_id
            )

            resultado = evaluar_disponibilidad_stock(
                producto,
                request.cantidad_solicitada
            )

            return inventory_pb2.StockResponse(
                disponible=resultado["disponible"],
                mensaje=resultado["mensaje"],
                precio_unitario=float(
                    resultado["precio_unitario"]
                ),
                precio_unitario_exacto=resultado["precio_unitario"]
            )



def serve():

    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    inventory_pb2_grpc.add_InventoryServiceServicer_to_server(
        InventoryServiceServicer(),
        server
    )

    puerto = server.add_insecure_port("0.0.0.0:50051")

    if puerto == 0:
        raise RuntimeError(
            "No se pudo abrir el puerto gRPC 50051"
        )

    server.start()

    print(
        "Servidor gRPC de Inventory disponible en el puerto 50051"
    )

    try:
        server.wait_for_termination()

    except KeyboardInterrupt:
        server.stop(grace=3).wait()


if __name__ == "__main__":
    serve()
