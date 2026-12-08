// Dirección del servicio de autenticación
const AUTH_API_URL = "http://127.0.0.1:8101";

document.addEventListener("DOMContentLoaded", () => {

    // Elementos del formulario de login
    const loginForm = document.getElementById("loginForm");
    const loginModal = document.getElementById("loginModal");
    const loginEmail = document.getElementById("loginEmail");
    const loginPassword = document.getElementById("loginPassword");
    const openLoginBtn = document.getElementById("openLoginBtn");

    // Elementos del formulario de registro
    const loginSection = document.getElementById("loginSection");
    const registerSection = document.getElementById("registerSection");

    const showRegisterBtn = document.getElementById("showRegisterBtn");
    const showLoginBtn = document.getElementById("showLoginBtn");

    const registerForm = document.getElementById("registerForm");

    // Comprobar que existe el formulario de login
    if (!loginForm) {
        return;
    }



    let autenticacionEnCurso = false;

    async function solicitarAuth(ruta, cuerpo) {
        const controlador = new AbortController();

        const temporizador = setTimeout(
            () => controlador.abort(),
            15000
        );

        try {
            const respuesta = await fetch(
                `${AUTH_API_URL}/${ruta}`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(cuerpo),
                    signal: controlador.signal,
                    cache: "no-store"
                }
            );

            let datos = null;

            try {
                datos = await respuesta.json();
            } catch (_) {
                // Una respuesta HTTP puede no contener JSON.
            }

            return { respuesta, datos };
        } finally {
            clearTimeout(temporizador);
        }
    }

    function mensajeAuth(estado, registro = false) {
        switch (estado) {
            case 401:
                return "Correo o contraseña incorrectos.";
            case 403:
                return "Tu cuenta está desactivada.";
            case 409:
                return "Este correo electrónico ya está registrado.";
            case 422:
                return "Revisa los datos ingresados.";
            case 429:
                return "Demasiados intentos. Inténtalo más tarde.";
            case 503:
                return "El servicio de autenticación no está disponible.";
            default:
                return registro
                    ? "No se pudo completar el registro."
                    : "No se pudo iniciar sesión.";
        }
    }

    function correoValido(correo) {
        return correo.length <= 254 &&
            /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(correo);
    }

    // CAMBIAR ENTRE LOGIN Y REGISTRO

    // Mostrar el formulario de registro
    if (showRegisterBtn && loginSection && registerSection) {

        showRegisterBtn.addEventListener("click", (event) => {

            event.preventDefault();

            // Ocultar login
            loginSection.style.display = "none";

            // Mostrar registro
            registerSection.style.display = "block";

        });

    }


    // Volver al formulario de login
    if (showLoginBtn && loginSection && registerSection) {

        showLoginBtn.addEventListener("click", (event) => {

            event.preventDefault();

            // Ocultar registro
            registerSection.style.display = "none";

            // Mostrar login
            loginSection.style.display = "block";

        });

    }


    // INICIO DE SESIÓN

    loginPassword.maxLength = 128;
    loginPassword.autocomplete = "current-password";
    loginEmail.autocomplete = "username";

    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        if (autenticacionEnCurso) return;

        const correo = loginEmail.value.trim().toLowerCase();
        const password = loginPassword.value;

        if (!correoValido(correo) ||
            password.length < 1 ||
            password.length > 128) {
            alert("Revisa el correo y la contraseña.");
            return;
        }

        const boton = loginForm.querySelector(
            'button[type="submit"]'
        );

        autenticacionEnCurso = true;
        if (boton) boton.disabled = true;

        try {
            const { respuesta, datos } = await solicitarAuth(
                "login",
                { correo, password }
            );

            if (respuesta.status !== 200) {
                alert(mensajeAuth(respuesta.status));
                return;
            }

            if (!datos ||
                typeof datos.access_token !== "string" ||
                typeof datos.token_type !== "string" ||
                datos.token_type.toLowerCase() !== "bearer" ||
                !datos.usuario ||
                typeof datos.usuario.nombre !== "string" ||
                !datos.usuario.nombre.trim() ||
                !Number.isInteger(datos.usuario.id) ||
                datos.usuario.id <= 0) {
                alert("Respuesta de autenticación inválida.");
                return;
            }

            if (!guardarSesion(
                datos.access_token,
                datos.usuario
            )) {
                alert("No se pudo establecer una sesión válida.");
                return;
            }

            alert(`¡Bienvenida/o, ${datos.usuario.nombre}!`);

            if (loginModal) {
                loginModal.classList.remove("active");
                loginModal.setAttribute("aria-hidden", "true");
            }

            if (window.dulceHogarActualizarSesion) {
                window.dulceHogarActualizarSesion();
            }
        } catch (_) {
            alert("No se pudo conectar con el servidor de autenticación.");
        } finally {
            loginPassword.value = "";
            autenticacionEnCurso = false;
            if (boton) boton.disabled = false;
        }
    });

    // REGISTRO DE USUARIOS

    if (registerForm) {
        const campoNombre = document.getElementById("registerName");
        const campoCorreo = document.getElementById("registerEmail");
        const campoPassword = document.getElementById("registerPassword");
        const campoConfirmacion = document.getElementById(
            "registerConfirmPassword"
        );

        campoNombre.minLength = 2;
        campoNombre.maxLength = 150;
        campoPassword.minLength = 8;
        campoPassword.maxLength = 128;
        campoConfirmacion.maxLength = 128;
        campoPassword.autocomplete = "new-password";
        campoConfirmacion.autocomplete = "new-password";

        registerForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            if (autenticacionEnCurso) return;

            const nombre = campoNombre.value.trim();
            const correo = campoCorreo.value.trim().toLowerCase();
            const password = campoPassword.value;

            if (nombre.length < 2 ||
                nombre.length > 150 ||
                !correoValido(correo) ||
                password.length < 8 ||
                password.length > 128) {
                alert("Revisa los datos ingresados.");
                return;
            }

            if (password !== campoConfirmacion.value) {
                alert("Las contraseñas no coinciden.");
                return;
            }

            const boton = registerForm.querySelector(
                'button[type="submit"]'
            );

            autenticacionEnCurso = true;
            if (boton) boton.disabled = true;

            try {
                const { respuesta, datos } = await solicitarAuth(
                    "register",
                    { nombre, correo, password }
                );

                if (respuesta.status !== 201) {
                    alert(mensajeAuth(respuesta.status, true));
                    return;
                }

                if (!datos || !Number.isInteger(datos.id)) {
                    alert("No se pudo confirmar la respuesta del registro.");
                    return;
                }

                alert(
                    "¡Cuenta creada correctamente! " +
                    "Ahora puedes iniciar sesión."
                );

                registerForm.reset();

                registerSection.style.display = "none";
                loginSection.style.display = "block";

                loginEmail.value = correo;
            } catch (_) {
                alert("No se pudo conectar con el servidor de autenticación.");
            } finally {
                campoPassword.value = "";
                campoConfirmacion.value = "";
                autenticacionEnCurso = false;
                if (boton) boton.disabled = false;
            }
        });
    }

    // Abrir el registro desde las otras páginas.
    if (registerSection &&
        loginSection &&
        new URLSearchParams(window.location.search)
            .get("registro") === "1") {

        loginSection.style.display = "none";
        registerSection.style.display = "block";

        if (loginModal) {
            loginModal.classList.add("active");
            loginModal.setAttribute("aria-hidden", "false");
        }
    }

});