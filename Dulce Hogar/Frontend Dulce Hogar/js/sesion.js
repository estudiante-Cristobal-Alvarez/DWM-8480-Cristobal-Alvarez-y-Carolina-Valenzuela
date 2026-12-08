// Obtener los datos de la sesión actual
let temporizadorSesion = null;

function limpiarSesion() {
    clearTimeout(temporizadorSesion);
    temporizadorSesion = null;

    sessionStorage.removeItem("dulceHogarToken");
    sessionStorage.removeItem("dulceHogarUsuario");
}

function decodificarJWT(token) {
    if (typeof token !== "string") {
        throw new Error("Token inválido");
    }

    const partes = token.split(".");

    if (partes.length !== 3 ||
        partes.some(p => !/^[A-Za-z0-9_-]+$/.test(p))) {
        throw new Error("Formato JWT inválido");
    }

    let base64 = partes[1]
        .replace(/-/g, "+")
        .replace(/_/g, "/");

    base64 += "=".repeat((4 - base64.length % 4) % 4);

    const bytes = Uint8Array.from(
        atob(base64),
        caracter => caracter.charCodeAt(0)
    );

    return JSON.parse(
        new TextDecoder("utf-8", { fatal: true }).decode(bytes)
    );
}

function validarSesion(token, usuario) {
    const payload = decodificarJWT(token);
    const ahora = Math.floor(Date.now() / 1000);

    if (!Number.isFinite(payload.exp) ||
        payload.exp <= ahora ||
        !usuario ||
        !Number.isInteger(usuario.id) ||
        usuario.id <= 0 ||
        typeof usuario.nombre !== "string" ||
        !usuario.nombre.trim() ||
        String(payload.sub) !== String(usuario.id) ||
        payload.correo !== usuario.correo ||
        payload.rol !== usuario.rol) {
        throw new Error("Sesión inválida");
    }

    return payload;
}

function programarExpiracion(exp) {
    clearTimeout(temporizadorSesion);

    const demora = Math.max(
        0,
        Math.min(exp * 1000 - Date.now(), 2147483647)
    );

    temporizadorSesion = setTimeout(
        actualizarMenuUsuario,
        demora
    );
}

function guardarSesion(token, usuario) {
    try {
        const payload = validarSesion(token, usuario);

        sessionStorage.setItem("dulceHogarToken", token);

        sessionStorage.setItem(
            "dulceHogarUsuario",
            JSON.stringify(usuario)
        );

        programarExpiracion(payload.exp);

        return true;
    } catch (_) {
        try {
            limpiarSesion();
        } catch (_) {
            // El almacenamiento puede estar bloqueado.
        }

        return false;
    }
}

function obtenerSesion() {
    try {
        const token = sessionStorage.getItem("dulceHogarToken");

        const usuarioGuardado = sessionStorage.getItem(
            "dulceHogarUsuario"
        );

        if (!token || !usuarioGuardado) {
            limpiarSesion();
            return null;
        }

        const usuario = JSON.parse(usuarioGuardado);

        const payload = validarSesion(token, usuario);

        programarExpiracion(payload.exp);

        return { token, usuario };
    } catch (_) {
        try {
            limpiarSesion();
        } catch (_) {
            // El almacenamiento puede estar bloqueado.
        }

        return null;
    }
}

function cerrarSesion(mostrarMensaje = true) {
    try {
        limpiarSesion();
    } catch (_) {
        alert("No se pudo limpiar el almacenamiento de sesión.");
        return;
    }

    actualizarMenuUsuario();

    if (mostrarMensaje) {
        alert("Has cerrado sesión correctamente.");
    }
}

// ACTUALIZAR MENÚ DE NAVEGACIÓN

function actualizarMenuUsuario() {

    const botonLogin = document.getElementById("openLoginBtn");

    if (!botonLogin) {
        return;
    }

    const sesion = obtenerSesion();

    // Buscar el menú de usuario, si ya fue creado
    let menuUsuario = document.getElementById("menuUsuario");

    // Si no hay sesión, mostrar el botón de login
    if (!sesion) {

        botonLogin.style.display = "";

        if (menuUsuario) {
            menuUsuario.remove();
        }

        return;
    }

    // Si hay sesión, ocultar el botón de login
    botonLogin.style.display = "none";

    // Evitar crear el menú dos veces
    if (menuUsuario) {
        menuUsuario.remove();
    }

    // Crear el contenedor del menú
    menuUsuario = document.createElement("div");

    menuUsuario.id = "menuUsuario";
    menuUsuario.className = "dropdown";

    // Crear el botón del usuario
    const botonUsuario = document.createElement("button");

    botonUsuario.type = "button";

    botonUsuario.className = "nav-login-btn dropdown-toggle";

    botonUsuario.setAttribute("data-bs-toggle", "dropdown");

    botonUsuario.setAttribute("aria-expanded", "false");

    botonUsuario.textContent = `Hola, ${sesion.usuario.nombre}`;

    // Crear las opciones del menú
    const listaOpciones = document.createElement("ul");

    listaOpciones.className = "dropdown-menu dropdown-menu-end";

    // Crear la opción de cerrar sesión
    const opcionCerrar = document.createElement("li");

    const botonCerrar = document.createElement("button");

    botonCerrar.type = "button";

    botonCerrar.className = "dropdown-item";

    botonCerrar.textContent = "Cerrar sesión";

    // Asociar el evento de cierre de sesión
    botonCerrar.addEventListener("click", () => {

        cerrarSesion();

    });

    // Incorporar los elementos
    opcionCerrar.appendChild(botonCerrar);

    listaOpciones.appendChild(opcionCerrar);

    menuUsuario.appendChild(botonUsuario);

    menuUsuario.appendChild(listaOpciones);

    // Insertar el menú junto al botón original
    botonLogin.insertAdjacentElement("afterend", menuUsuario);

}


// Iniciar sesión

document.addEventListener("DOMContentLoaded", () => {

    actualizarMenuUsuario();

});

// Permitir que auth.js actualice el menú después del login
window.dulceHogarActualizarSesion = actualizarMenuUsuario;

// Revalidar al recuperar el foco de la página.
window.addEventListener("focus", actualizarMenuUsuario);

document.addEventListener("visibilitychange", () => {
    if (!document.hidden) {
        actualizarMenuUsuario();
    }
});