import argparse
import json
import os
import sys
import grpc

from services.inventory.proto import inventory_pb2
from services.inventory.proto import inventory_pb2_grpc


def main():

    parser = argparse.ArgumentParser(
        description="Cliente de pruebas gRPC de Inventory"
    )

    parser.add_argument(
        "--producto",
        type=int,
        default=1
    )

    parser.add_argument(
        "--cantidad",
        type=int,
        default=1
    )

    parser.add_argument(
        "--servidor",
        default=os.getenv(
            "GRPC_INVENTORY_URL",
            "127.0.0.1:50051"
        )
    )

    parser.add_argument(
        "--timeout",
        type=float,
        default=5.0
    )

    parser.add_argument(
        "--sin-secreto",
        action="store_true"
    )

    parser.add_argument(
        "--secreto-invalido",
        action="store_true"
    )

    args = parser.parse_args()

    if args.sin_secreto and args.secreto_invalido:
        parser.error(
            "Seleccione solamente un modo de autenticacion"
        )

    if not (
        1 <= args.producto <= 2147483647
        and 1 <= args.cantidad <= 2147483647
    ):
        parser.error(
            "Producto y cantidad deben estar dentro del rango int32 positivo"
        )

    if args.timeout <= 0:
        parser.error(
            "El tiempo de espera debe ser positivo"
        )

    metadata = ()

    if args.secreto_invalido:
        metadata = (
            ("x-inventory-secret", "secreto-invalido-de-prueba"),
        )

    elif not args.sin_secreto:

        secreto = os.getenv("INVENTORY_INTERNAL_SECRET")

        if not secreto:
            print(
                "INVENTORY_INTERNAL_SECRET no configurada",
                file=sys.stderr
            )
            return 2

        metadata = (
            ("x-inventory-secret", secreto),
        )

    request = inventory_pb2.StockRequest(
        product_id=args.producto,
        cantidad_solicitada=args.cantidad
    )

    try:

        with grpc.insecure_channel(args.servidor) as channel:

            stub = inventory_pb2_grpc.InventoryServiceStub(
                channel
            )

            response = stub.CheckStock(
                request,
                timeout=args.timeout,
                metadata=metadata
            )

            if not response.HasField("precio_unitario_exacto"):
                print("Contrato gRPC incompatible", file=sys.stderr)
                return 2

            resultado = {
                "protocolo": "gRPC",
                "codigo": "OK",
                "producto_id": args.producto,
                "cantidad_solicitada": args.cantidad,
                "disponible": response.disponible,
                "mensaje": response.mensaje,
                "precio_unitario": response.precio_unitario_exacto
            }

            print(
                json.dumps(
                    resultado,
                    ensure_ascii=True,
                    indent=2
                )
            )

            return 0

    except grpc.RpcError as error:

        resultado = {
            "protocolo": "gRPC",
            "codigo": error.code().name,
            "producto_id": args.producto,
            "cantidad_solicitada": args.cantidad
        }

        print(
            json.dumps(
                resultado,
                ensure_ascii=True,
                indent=2
            )
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())
