import os

from urllib.parse import urlsplit

import httpx


MAX_ENTERO = 2147483647


class ErrorClients(Exception):

    pass


class ClientsNoConfigurado(ErrorClients):

    pass


class ClientsNoDisponible(ErrorClients):

    pass


class RespuestaClientsInvalida(ErrorClients):

    pass


class ClienteNoEncontrado(ErrorClients):

    def __init__(self, cliente_id):

        self.cliente_id = cliente_id

        super().__init__(
            f"Cliente con ID {cliente_id} no encontrado"
        )


def validar_identificador_cliente(cliente_id):

    if (
        type(cliente_id) is not int
        or cliente_id <= 0
        or cliente_id > MAX_ENTERO
    ):

        raise ValueError(
            "El identificador del cliente no es valido."
        )

    return cliente_id


def obtener_configuracion():

    url = os.getenv(
        "CLIENTS_URL",
        ""
    ).strip()

    secreto = os.getenv(
        "CLIENTS_INTERNAL_SECRET",
        ""
    )

    if not url or not secreto.strip():

        raise ClientsNoConfigurado(
            "Clients Service no esta configurado."
        )

    if any(
        caracter.isspace()
        for caracter in url
    ):

        raise ClientsNoConfigurado(
            "La URL de Clients Service no es valida."
        )

    if any(
        ord(caracter) < 32
        or ord(caracter) > 126
        for caracter in secreto
    ):

        raise ClientsNoConfigurado(
            "La credencial interna de Clients no es valida."
        )

    if secreto != secreto.strip():

        raise ClientsNoConfigurado(
            "La credencial interna de Clients no es valida."
        )

    try:

        componentes = urlsplit(url)

        puerto = componentes.port

        valida = (
            componentes.scheme in {"http", "https"}
            and bool(componentes.hostname)
            and componentes.username is None
            and componentes.password is None
            and componentes.path in {"", "/"}
            and not componentes.query
            and not componentes.fragment
            and "?" not in url
            and "#" not in url
            and (
                puerto is None
                or 1 <= puerto <= 65535
            )
        )

    except ValueError:

        valida = False

    if not valida:

        raise ClientsNoConfigurado(
            "La URL de Clients Service no es valida."
        )

    return (
        url.rstrip("/"),
        {
            "X-Clients-Secret": secreto
        }
    )


def validar_respuesta_cliente(cliente_id, respuesta):

    validar_identificador_cliente(cliente_id)

    if not isinstance(respuesta, dict):

        raise RespuestaClientsInvalida(
            "La respuesta de Clients no es un objeto."
        )

    identificador = respuesta.get("id")

    if (
        type(identificador) is not int
        or identificador != cliente_id
    ):

        raise RespuestaClientsInvalida(
            "El cliente recibido no corresponde "
            "al cliente solicitado."
        )

    nombre = respuesta.get("nombre")

    correo = respuesta.get("correo")

    if (
        not isinstance(nombre, str)
        or not nombre.strip()
        or len(nombre) > 150
    ):

        raise RespuestaClientsInvalida(
            "El nombre del cliente no es valido."
        )

    if (
        not isinstance(correo, str)
        or not correo.strip()
        or len(correo) > 150
    ):

        raise RespuestaClientsInvalida(
            "El correo del cliente no es valido."
        )

    for campo, longitud in (
        ("telefono", 20),
        ("direccion", 250)
    ):

        valor = respuesta.get(campo)

        if valor is not None:

            if (
                not isinstance(valor, str)
                or len(valor) > longitud
            ):

                raise RespuestaClientsInvalida(
                    "Los datos opcionales del cliente "
                    "no son validos."
                )

    return {
        "id": identificador,
        "nombre": nombre,
        "correo": correo,
        "telefono": respuesta.get("telefono"),
        "direccion": respuesta.get("direccion")
    }


def validar_cliente(cliente_id):

    validar_identificador_cliente(cliente_id)

    url, cabeceras = obtener_configuracion()

    try:

        with httpx.Client(
            timeout=httpx.Timeout(
                5.0,
                connect=3.0
            ),
            follow_redirects=False,
            trust_env=False
        ) as cliente:

            respuesta = cliente.get(
                f"{url}/clients/{cliente_id}",
                headers=cabeceras
            )

    except httpx.InvalidURL:

        raise ClientsNoConfigurado(
            "La URL de Clients Service no es valida."
        ) from None

    except httpx.RequestError:

        raise ClientsNoDisponible(
            "Clients Service no esta disponible "
            "temporalmente."
        ) from None

    codigo = respuesta.status_code

    if codigo in {401, 403}:

        raise ClientsNoConfigurado(
            "Clients Service rechazo la credencial interna."
        )

    if codigo >= 500:

        raise ClientsNoDisponible(
            "Clients Service no esta disponible "
            "temporalmente."
        )

    if codigo == 404:

        try:

            contenido = respuesta.json()

        except ValueError:

            raise RespuestaClientsInvalida(
                "Respuesta de rechazo de Clients no valida."
            ) from None

        if (
            isinstance(contenido, dict)
            and contenido.get("detail")
            == "Cliente no encontrado"
        ):

            raise ClienteNoEncontrado(cliente_id)

        raise RespuestaClientsInvalida(
            "El rechazo de Clients no coincide "
            "con el contrato conocido."
        )

    if codigo != 200:

        raise RespuestaClientsInvalida(
            "Clients Service devolvio "
            "un codigo HTTP inesperado."
        )

    try:

        contenido = respuesta.json()

    except ValueError:

        raise RespuestaClientsInvalida(
            "Clients Service devolvio JSON no valido."
        ) from None

    return validar_respuesta_cliente(
        cliente_id,
        contenido
    )
