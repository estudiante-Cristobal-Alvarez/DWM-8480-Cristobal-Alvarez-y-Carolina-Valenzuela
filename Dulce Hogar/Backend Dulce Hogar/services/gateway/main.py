import os
import logging
from typing import List, Optional
import strawberry
import httpx
import jwt

from strawberry.types import Info
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from strawberry.fastapi import GraphQLRouter
from strawberry.extensions import QueryDepthLimiter
from strawberry.extensions import AddValidationRules
from services.gateway.graphql_limits import MaxFieldsRule


ORDERS_URL = os.getenv("ORDERS_URL", "http://127.0.0.1:9002")

ORDERS_INTERNAL_SECRET = os.getenv("ORDERS_INTERNAL_SECRET")

INVENTORY_URL = os.getenv("INVENTORY_URL", "http://127.0.0.1:9001")


def obtener_headers_inventory():
    return exigir_secreto_interno(
        os.getenv("INVENTORY_INTERNAL_SECRET"),
        "X-Inventory-Secret"
    )


CLIENTS_URL = os.getenv("CLIENTS_URL", "http://127.0.0.1:9003")

CLIENTS_INTERNAL_SECRET = os.getenv("CLIENTS_INTERNAL_SECRET")

# Configuración de HashiCorp Vault
VAULT_ADDR = os.getenv("VAULT_ADDR", "http://127.0.0.1:8200")

VAULT_TOKEN = os.getenv("VAULT_TOKEN")

# Configuración JWT
JWT_ALGORITHM = "HS256"
logger = logging.getLogger("uvicorn.error")

def obtener_clave_jwt():
    if not isinstance(VAULT_TOKEN, str) or not VAULT_TOKEN.strip():
        raise RuntimeError("Servicio de autenticacion no disponible")

    try:
        respuesta = httpx.get(
            f"{VAULT_ADDR}/v1/secret/data/auth",
            headers={"X-Vault-Token": VAULT_TOKEN},
            timeout=5.0
        )
        respuesta.raise_for_status()

        datos = respuesta.json()
        clave = datos["data"]["data"]["jwt_secret_key"]

        if not isinstance(clave, str) or not clave.strip():
            raise ValueError("Clave JWT invalida")

        return clave

    except (httpx.HTTPError, KeyError, ValueError, TypeError) as error:
        raise RuntimeError(
            "Servicio de autenticacion no disponible"
        ) from error

def validar_identidad_jwt(usuario):
    if isinstance(usuario, dict) and usuario.get("rol") != "cliente":
        raise ValueError("Identidad JWT no valida")
    if not isinstance(usuario, dict):
        raise ValueError("Identidad JWT invalida")

    identificador = usuario.get("sub")
    correo = usuario.get("correo")
    rol = usuario.get("rol")

    if (
        not isinstance(identificador, str)
        or not identificador.isascii()
        or not identificador.isdecimal()
        or not identificador.lstrip("0")
    ):
        raise ValueError("Identidad JWT invalida")

    if (
        not isinstance(correo, str)
        or not correo.strip()
        or len(correo) > 150
        or any(caracter.isspace() for caracter in correo.strip())
        or correo.strip().count("@") != 1
        or not all(correo.strip().split("@"))
    ):
        raise ValueError("Identidad JWT invalida")

    if (
        not isinstance(rol, str)
        or not rol.strip()
        or len(rol) > 30
        or rol != rol.strip()
        or any(caracter.isspace() for caracter in rol)
        or not all(
            caracter.isalnum() or caracter in "_-"
            for caracter in rol
        )
    ):
        raise ValueError("Identidad JWT invalida")

    return usuario


def validar_token_jwt(token):
    clave = obtener_clave_jwt()

    try:
        usuario = jwt.decode(
            token,
            clave,
            algorithms=[JWT_ALGORITHM],
            options={
                "require": ["sub", "exp", "iat", "correo", "rol"]
            }
        )

        if (
            type(usuario.get("iat")) is not int
            or type(usuario.get("exp")) is not int
            or usuario["exp"] <= usuario["iat"]
        ):
            raise ValueError("Identidad JWT invalida")

        return validar_identidad_jwt(usuario)

    except jwt.ExpiredSignatureError as error:
        raise ValueError("El token JWT ha expirado") from error

    except jwt.InvalidTokenError as error:
        raise ValueError("El token JWT no es valido") from error

async def obtener_contexto(request: Request):
    autorizacion = request.headers.get("Authorization", "")

    esquema, separador, token = autorizacion.partition(" ")

    if (
        esquema.lower() != "bearer"
        or not separador
        or not token.strip()
        or any(caracter.isspace() for caracter in token.strip())
    ):
        return {
            "usuario": None,
            "error_auth": "Token de autenticacion requerido"
        }

    try:
        usuario = validar_token_jwt(token.strip())

        return {
            "usuario": usuario,
            "error_auth": None
        }

    except ValueError as error:
        return {
            "usuario": None,
            "error_auth": str(error)
        }

    except RuntimeError:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=503,
            detail="Servicio de autenticacion no disponible"
        ) from None

# Tipos GraphQL

@strawberry.type
class DetallePedidoType:
    producto_id: int
    cantidad: int
    precio_unitario: float
    subtotal: float


@strawberry.type
class ProductoType:
    id: int
    nombre: str
    categoria: str
    precio: float
    disponible: bool
    stock_disponible: int


def convertir_producto_graphql(data):
    data = exigir_objeto_interno(data)

    try:
        disponible = data["disponible"]

        if type(disponible) is not bool:
            raise ValueError("Respuesta interna invalida")

        return ProductoType(
            id=exigir_entero_interno(data["id"]),
            nombre=exigir_texto_interno(data["nombre"]),
            categoria=exigir_texto_interno(data["categoria"]),
            precio=exigir_numero_interno(data["precio"]),
            disponible=disponible,
            stock_disponible=exigir_entero_interno(
                data["stock_disponible"], minimo=0
            )
        )

    except (KeyError, TypeError):
        raise ValueError("Respuesta interna invalida") from None


@strawberry.type
class PedidoType:
    id: int
    cliente_id: int
    estado: str
    total: float
    metodo_pago: str
    estado_pago: str
    codigo_transaccion: Optional[str]
    detalles: List[DetallePedidoType]

@strawberry.type
class ProductoResumenType:
    producto_id: int
    nombre: str
    cantidad: int
    precio_unitario: float
    subtotal: float


@strawberry.type
class ResumenPedidoType:
    id: int
    cliente_id: int
    estado: str
    total: float
    metodo_pago: str
    estado_pago: str
    codigo_transaccion: Optional[str]
    productos: List[ProductoResumenType]

# Consultas GraphQL

# Función auxiliar para consultar pedidos autorizados
async def obtener_pedido_autorizado(info: Info, order_id: int):
    usuario = info.context.get("usuario")

    if usuario is None:
        raise ValueError(
            info.context.get("error_auth")
            or "Autenticacion requerida"
        )

    validar_identidad_jwt(usuario)

    exigir_entero_interno(order_id)

    correo_usuario = usuario["correo"].strip().casefold()

    headers_orders = exigir_secreto_interno(
        ORDERS_INTERNAL_SECRET, "X-Orders-Secret"
    )

    headers_clients = exigir_secreto_interno(
        CLIENTS_INTERNAL_SECRET, "X-Clients-Secret"
    )

    async with httpx.AsyncClient(timeout=5.0) as cliente:

        data = await consultar_interno(
            cliente,
            f"{ORDERS_URL}/orders/{order_id}",
            headers_orders,
            permitir_ausente=True
        )

        if data is None:
            return None

        try:
            pedido_id = exigir_entero_interno(data["id"])

            if pedido_id != order_id:
                raise ValueError("Respuesta interna invalida")

            cliente_id = exigir_entero_interno(
                data["cliente_id"]
            )

        except (KeyError, TypeError):
            raise ValueError("Respuesta interna invalida") from None

        propietario = await consultar_interno(
            cliente,
            f"{CLIENTS_URL}/clients/{cliente_id}",
            headers_clients,
            permitir_ausente=True
        )

        if propietario is None:
            raise ValueError("Acceso al pedido no autorizado")

        try:
            propietario_id = exigir_entero_interno(
                propietario["id"]
            )

            if propietario_id != cliente_id:
                raise ValueError("Respuesta interna invalida")

            correo_propietario = exigir_texto_interno(
                propietario["correo"]
            ).strip().casefold()

        except (KeyError, TypeError):
            raise ValueError("Respuesta interna invalida") from None

        if correo_propietario != correo_usuario:
            raise ValueError("Acceso al pedido no autorizado")

        try:
            detalles = data["detalles"]

            if not isinstance(detalles, list):
                raise ValueError("Respuesta interna invalida")

            codigo = data["codigo_transaccion"]

            if codigo is not None and not isinstance(codigo, str):
                raise ValueError("Respuesta interna invalida")

            return PedidoType(
                id=pedido_id,
                cliente_id=cliente_id,
                estado=exigir_texto_interno(data["estado"]),
                total=exigir_numero_interno(data["total"]),
                metodo_pago=exigir_texto_interno(
                    data["metodo_pago"]
                ),
                estado_pago=exigir_texto_interno(
                    data["estado_pago"]
                ),
                codigo_transaccion=codigo,
                detalles=[
                    validar_detalle_interno(detalle)
                    for detalle in detalles
                ]
            )

        except (KeyError, TypeError):
            raise ValueError("Respuesta interna invalida") from None


# Consultas GraphQL
def exigir_objeto_interno(valor):
    if not isinstance(valor, dict):
        raise ValueError("Respuesta interna invalida")
    return valor


def exigir_entero_interno(valor, minimo=1):
    if type(valor) is not int or valor < minimo:
        raise ValueError("Respuesta interna invalida")
    return valor


def exigir_numero_interno(valor):
    import math

    if (
        type(valor) not in (int, float)
        or valor < 0
    ):
        raise ValueError("Respuesta interna invalida")

    try:
        if not math.isfinite(valor):
            raise ValueError("Respuesta interna invalida")
    except OverflowError:
        raise ValueError("Respuesta interna invalida") from None

    return valor


def exigir_texto_interno(valor):
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError("Respuesta interna invalida")
    return valor


def exigir_secreto_interno(secreto, encabezado):
    if not isinstance(secreto, str) or not secreto.strip():
        raise ValueError("Servicio interno no disponible")
    return {encabezado: secreto}


async def consultar_interno(
    cliente, url, headers, permitir_ausente=False
):
    try:
        respuesta = await cliente.get(url, headers=headers)
    except httpx.RequestError:
        raise ValueError("Servicio interno no disponible") from None

    if respuesta.status_code == 404 and permitir_ausente:
        return None

    if respuesta.status_code != 200:
        raise ValueError("Servicio interno no disponible")

    try:
        return exigir_objeto_interno(respuesta.json())
    except (ValueError, TypeError):
        raise ValueError("Respuesta interna invalida") from None


def validar_detalle_interno(detalle):
    detalle = exigir_objeto_interno(detalle)

    try:
        return DetallePedidoType(
            producto_id=exigir_entero_interno(
                detalle["producto_id"]
            ),
            cantidad=exigir_entero_interno(
                detalle["cantidad"]
            ),
            precio_unitario=exigir_numero_interno(
                detalle["precio_unitario"]
            ),
            subtotal=exigir_numero_interno(
                detalle["subtotal"]
            )
        )
    except (KeyError, TypeError):
        raise ValueError("Respuesta interna invalida") from None

@strawberry.type
class Query:

    @strawberry.field
    async def productos(self) -> List[ProductoType]:
        headers = obtener_headers_inventory()

        async with httpx.AsyncClient(timeout=5.0) as cliente:
            data = await consultar_interno(
                cliente,
                f"{INVENTORY_URL}/products",
                headers
            )

        productos = data.get("productos")

        if not isinstance(productos, list):
            raise ValueError("Respuesta interna invalida")

        return [
            convertir_producto_graphql(producto)
            for producto in productos
        ]


    @strawberry.field
    async def pedido(
        self,
        info: Info,
        order_id: int
    ) -> Optional[PedidoType]:

        return await obtener_pedido_autorizado(
            info,
            order_id
        )

    @strawberry.field
    async def producto(self, product_id: int) -> Optional[ProductoType]:
        exigir_entero_interno(product_id)

        headers = obtener_headers_inventory()

        async with httpx.AsyncClient(timeout=5.0) as cliente:
            data = await consultar_interno(
                cliente,
                f"{INVENTORY_URL}/products/{product_id}",
                headers,
                permitir_ausente=True
            )

        if data is None:
            return None

        producto = convertir_producto_graphql(data)

        if producto.id != product_id:
            raise ValueError("Respuesta interna invalida")

        return producto

    @strawberry.field
    async def resumen_pedido(
        self,
        info: Info,
        order_id: int
    ) -> Optional[ResumenPedidoType]:

        # Reutilizar la autenticación y autorización existentes
        pedido = await obtener_pedido_autorizado(info, order_id)

        if pedido is None:
            return None

        headers = obtener_headers_inventory()
        cache = {}
        productos = []

        async with httpx.AsyncClient(timeout=5.0) as cliente:

            for detalle in pedido.detalles:

                if detalle.producto_id not in cache:

                    data = await consultar_interno(
                        cliente,
                        f"{INVENTORY_URL}/products/{detalle.producto_id}",
                        headers
                    )

                    producto = convertir_producto_graphql(data)

                    if producto.id != detalle.producto_id:
                        raise ValueError("Respuesta interna invalida")

                    cache[detalle.producto_id] = producto

                producto = cache[detalle.producto_id]

                productos.append(
                    ProductoResumenType(
                        producto_id=detalle.producto_id,
                        nombre=producto.nombre,
                        cantidad=detalle.cantidad,
                        precio_unitario=detalle.precio_unitario,
                        subtotal=detalle.subtotal
                    )
                )

        return ResumenPedidoType(
            id=pedido.id,
            cliente_id=pedido.cliente_id,
            estado=pedido.estado,
            total=pedido.total,
            metodo_pago=pedido.metodo_pago,
            estado_pago=pedido.estado_pago,
            codigo_transaccion=pedido.codigo_transaccion,
            productos=productos
        )

# Aplicación GraphQL

# Operaciones de compra - Evaluacion 3

import re
import hashlib


@strawberry.input
class ProductoCompraInput:
    producto_id: int
    cantidad: int


@strawberry.type
class ResultadoPagoType:
    pedido_id: int
    pago_id: int
    estado: str
    monto: int
    metodo_pago: str


def identidad_compra(info: Info):
    usuario = info.context.get("usuario")

    if usuario is None:
        raise ValueError("Autenticacion requerida")

    validar_identidad_jwt(usuario)

    return usuario


async def solicitud_compra(
    cliente, metodo, url, headers,
    cuerpo=None, estados=(200,)
):
    try:
        respuesta = await cliente.request(
            metodo,
            url,
            headers=headers,
            json=cuerpo
        )
    except httpx.RequestError:
        raise ValueError(
            "Servicio no disponible. Reintente la misma operacion."
        ) from None

    if respuesta.status_code not in estados:
        if respuesta.status_code == 409:
            raise ValueError(
                "Conflicto comercial. Revise el pedido."
            )

        if respuesta.status_code in (400, 404, 422):
            raise ValueError(
                "Operacion comercial no admitida."
            )

        raise ValueError(
            "No fue posible confirmar la operacion. "
            "Reintente con la misma clave."
        )

    if respuesta.status_code in (404, 409):
        return respuesta.status_code, None

    try:
        datos = respuesta.json()
    except ValueError:
        raise ValueError(
            "Respuesta interna invalida."
        ) from None

    return respuesta.status_code, datos


async def identificar_cliente_compra(cliente, usuario):
    correo = usuario["correo"].strip().casefold()

    headers = exigir_secreto_interno(
        CLIENTS_INTERNAL_SECRET,
        "X-Clients-Secret"
    )

    url = f"{CLIENTS_URL}/clients"

    codigo, datos = await solicitud_compra(
        cliente, "POST",
        f"{url}/buscar-por-correo",
        headers,
        {"correo": correo},
        estados=(200, 404)
    )

    if codigo == 404:
        nombre = usuario.get("nombre")

        if (
            not isinstance(nombre, str)
            or not 2 <= len(nombre.strip()) <= 150
        ):
            raise ValueError(
                "Inicie sesion nuevamente para registrar su cliente."
            )

        codigo, datos = await solicitud_compra(
            cliente, "POST", url,
            headers,
            {
                "nombre": nombre.strip(),
                "correo": correo
            },
            estados=(201, 409)
        )

        if codigo == 409:
            _, datos = await solicitud_compra(
                cliente, "POST",
                f"{url}/buscar-por-correo",
                headers,
                {"correo": correo}
            )

    exigir_objeto_interno(datos)

    if (
        exigir_texto_interno(datos.get("correo"))
        .strip().casefold() != correo
    ):
        raise ValueError("Identidad del cliente inconsistente")

    return exigir_entero_interno(datos.get("id"))


def validar_productos_compra(productos):
    if not 1 <= len(productos) <= 20:
        raise ValueError("Cantidad de productos no admitida")

    resultado = []
    identificadores = set()

    for producto in productos:
        identificador = exigir_entero_interno(
            producto.producto_id
        )

        cantidad = exigir_entero_interno(
            producto.cantidad
        )

        if (
            identificador > 2147483647
            or cantidad > 2147483647
            or identificador in identificadores
        ):
            raise ValueError("Productos de compra invalidos")

        identificadores.add(identificador)

        resultado.append({
            "producto_id": identificador,
            "cantidad": cantidad
        })

    return resultado


def validar_pago_compra(datos, pedido):
    exigir_objeto_interno(datos)

    pago_id = exigir_entero_interno(datos.get("id"))
    pedido_id = exigir_entero_interno(datos.get("pedido_id"))
    monto = exigir_entero_interno(datos.get("monto"))

    if any(
        valor > 2147483647
        for valor in (pago_id, pedido_id, monto)
    ):
        raise ValueError("Respuesta de pago fuera de rango")

    estado = datos.get("estado")
    metodo = datos.get("metodo_pago")

    if (
        pedido_id != pedido.id
        or monto != pedido.total
        or metodo != pedido.metodo_pago
        or estado not in (
            "pendiente", "aprobado", "rechazado"
        )
    ):
        raise ValueError("Respuesta de pago inconsistente")

    return ResultadoPagoType(
        pedido_id=pedido_id,
        pago_id=pago_id,
        estado=estado,
        monto=monto,
        metodo_pago=metodo
    )


async def recuperar_pago_compra(
    cliente, url, headers, pedido
):
    _, datos = await solicitud_compra(
        cliente, "GET", url, headers
    )

    if not isinstance(datos, list):
        raise ValueError("Respuesta de pagos invalida")

    encontrados = []

    for dato in datos:
        exigir_objeto_interno(dato)

        if dato.get("pedido_id") == pedido.id:
            encontrados.append(dato)

    if len(encontrados) > 1:
        raise ValueError("Pagos duplicados detectados")

    if not encontrados:
        return None

    return validar_pago_compra(encontrados[0], pedido)


@strawberry.type
class Mutation:

    @strawberry.mutation
    async def crear_pedido(
        self,
        info: Info,
        productos: List[ProductoCompraInput],
        metodo_pago: str,
        clave_idempotencia: str
    ) -> PedidoType:

        usuario = identidad_compra(info)

        if metodo_pago not in ("tarjeta", "transferencia"):
            raise ValueError("Metodo de pago no admitido")

        if not re.fullmatch(
            r"[A-Za-z0-9_-]{1,128}",
            clave_idempotencia
        ):
            raise ValueError("Clave de idempotencia invalida")

        detalle = validar_productos_compra(productos)

        # Aislar claves de idempotencia por usuario.
        clave = hashlib.sha256(
            (
                usuario["sub"] + ":" + clave_idempotencia
            ).encode("utf-8")
        ).hexdigest()

        headers = exigir_secreto_interno(
            ORDERS_INTERNAL_SECRET,
            "X-Orders-Secret"
        )

        headers["Idempotency-Key"] = clave

        async with httpx.AsyncClient(timeout=30.0) as cliente:
            cliente_id = await identificar_cliente_compra(
                cliente, usuario
            )

            _, datos = await solicitud_compra(
                cliente,
                "POST",
                f"{ORDERS_URL}/orders",
                headers,
                {
                    "cliente_id": cliente_id,
                    "productos": detalle,
                    "metodo_pago": metodo_pago
                },
                estados=(201,)
            )

        exigir_objeto_interno(datos)

        pedido_id = exigir_entero_interno(
            datos.get("pedido_id")
        )

        pedido = await obtener_pedido_autorizado(
            info, pedido_id
        )

        if (
            pedido is None
            or pedido.cliente_id != cliente_id
            or pedido.metodo_pago != metodo_pago
            or sorted(
                (d.producto_id, d.cantidad)
                for d in pedido.detalles
            ) != sorted(
                (d["producto_id"], d["cantidad"])
                for d in detalle
            )
        ):
            raise ValueError(
                "Pedido no confirmado. Reintente con la misma clave."
            )

        return pedido

    @strawberry.mutation
    async def procesar_pago(
        self,
        info: Info,
        pedido_id: int
    ) -> ResultadoPagoType:

        identidad_compra(info)

        pedido = await obtener_pedido_autorizado(
            info, pedido_id
        )

        if pedido is None:
            raise ValueError("Pedido no disponible")

        headers = exigir_secreto_interno(
            os.getenv("PAYMENTS_INTERNAL_SECRET"),
            "X-Payments-Secret"
        )

        base = os.getenv("PAYMENTS_URL")

        if not isinstance(base, str) or not base.strip():
            raise ValueError("Servicio de pagos no disponible")

        url = base.rstrip("/") + "/payments"

        async with httpx.AsyncClient(timeout=30.0) as cliente:
            pago = await recuperar_pago_compra(
                cliente, url, headers, pedido
            )

            if pago is None:
                if (
                    pedido.estado != "pendiente"
                    or pedido.estado_pago != "pendiente"
                    or pedido.codigo_transaccion is not None
                ):
                    raise ValueError(
                        "El pedido no admite un nuevo pago"
                    )

                codigo, datos = await solicitud_compra(
                    cliente, "POST", url,
                    headers,
                    {
                        "pedido_id": pedido.id,
                        "metodo_pago": pedido.metodo_pago
                    },
                    estados=(201, 409)
                )

                if codigo == 409:
                    pago = await recuperar_pago_compra(
                        cliente, url, headers, pedido
                    )

                    if pago is None:
                        raise ValueError(
                            "Pago no confirmado. Reintente."
                        )
                else:
                    pago = validar_pago_compra(datos, pedido)

            # Simulador academico: no procesa dinero real.
            # Una decision terminal existente nunca se cambia.
            decision = (
                "aprobado"
                if pago.estado == "pendiente"
                else pago.estado
            )

            _, datos = await solicitud_compra(
                cliente,
                "PATCH",
                f"{url}/{pago.pago_id}/estado",
                headers,
                {"estado": decision}
            )

            confirmado = validar_pago_compra(datos, pedido)

            if (
                confirmado.pago_id != pago.pago_id
                or confirmado.estado != decision
            ):
                raise ValueError("Pago no confirmado")

        pedido_final = await obtener_pedido_autorizado(
            info, pedido_id
        )

        if (
            pedido_final is None
            or pedido_final.estado_pago != confirmado.estado
            or pedido_final.estado != (
                "confirmado"
                if confirmado.estado == "aprobado"
                else "cancelado"
            )
            or pedido_final.total != confirmado.monto
            or pedido_final.metodo_pago != confirmado.metodo_pago
        ):
            raise ValueError(
                "Resultado pendiente de confirmacion. Reintente."
            )

        return confirmado



schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    extensions=[
        lambda: QueryDepthLimiter(max_depth=5),
        lambda: AddValidationRules([MaxFieldsRule])
    ]
)

app = FastAPI(
    title="Dulce Hogar - GraphQL Gateway"
)




from fastapi.responses import JSONResponse
from graphql import parse, GraphQLError
from graphql.language.ast import OperationDefinitionNode


def validar_seleccion_operacion(consulta, nombre):

    if not isinstance(consulta, str) or not consulta.strip():
        return "Consulta GraphQL no valida"

    if nombre is not None and (
        not isinstance(nombre, str) or not nombre.strip()
    ):
        return "operationName no valido"

    try:
        documento = parse(consulta)
    except GraphQLError:
        return "Consulta GraphQL no valida"

    operaciones = [
        nodo for nodo in documento.definitions
        if isinstance(nodo, OperationDefinitionNode)
    ]

    if not operaciones:
        return "Consulta GraphQL sin operaciones"

    if len(operaciones) > 1 and nombre is None:
        return "Debe especificar operationName"

    if nombre is not None:

        coincidencias = [
            nodo for nodo in operaciones
            if nodo.name is not None
            and nodo.name.value == nombre
        ]

        if len(coincidencias) != 1:
            return "Operacion GraphQL no encontrada o ambigua"

    return None


@app.middleware("http")
async def validar_solicitud_graphql(request: Request, call_next):

    if (
        request.url.path.rstrip("/") != "/graphql"
        or request.method not in ("GET", "POST")
    ):
        return await call_next(request)

    def rechazar(mensaje):
        return JSONResponse(
            status_code=400,
            content={"errors": [{"message": mensaje}]}
        )

    if request.method == "GET":

        parametros = request.query_params

        if (
            len(parametros.getlist("query")) > 1
            or len(parametros.getlist("operationName")) > 1
        ):
            return rechazar("Parametros GraphQL duplicados")

        consulta = parametros.get("query")
        nombre = parametros.get("operationName")

        # Conservar GraphiQL y el comportamiento
        # normal de GET sin consulta.
        if consulta is None:
            return await call_next(request)

    else:

        content_type = (
            request.headers.get("content-type", "")
            .split(";", 1)[0]
            .strip()
            .lower()
        )

        if content_type != "application/json":
            return rechazar("Formato GraphQL no admitido")

        try:
            payload = await request.json()
        except (ValueError, UnicodeError):
            return rechazar("Solicitud GraphQL no valida")

        if not isinstance(payload, dict):
            return rechazar("Solicitud GraphQL no valida")

        consulta = payload.get("query")
        nombre = payload.get("operationName")

    error = validar_seleccion_operacion(consulta, nombre)

    if error is not None:
        return rechazar(error)

    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:8080",
        "http://localhost:8080"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"]
)


graphql_app = GraphQLRouter(schema, context_getter=obtener_contexto)

app.include_router(
    graphql_app,
    prefix="/graphql"
)
