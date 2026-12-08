"use strict";

// Dulce Hogar EV3: correspondencia de catalogo.
const DH_CATALOGO = [{"id":"hamburguesa-brioche","id_backend":3,"categoria":"panaderia","imagen":"img/panes/Pan Hamburguesa Brioche Granel 3690 x kg.png","descripcion":"Hamburguesa Brioche, producto de panadería de Dulce Hogar."},{"id":"hogaza-multi-wholegrain","id_backend":4,"categoria":"panaderia","imagen":"img/panes/Pan Hogaza Multi Wholegrain 700 g 4700 x kg.png","descripcion":"Hogaza Multi Wholegrain 700 g, producto de panadería de Dulce Hogar."},{"id":"hoja","id_backend":5,"categoria":"panaderia","imagen":"img/panes/Pan Hoja Granel 5490 x kg.png","descripcion":"Hoja Granel, producto de panadería de Dulce Hogar."},{"id":"hot-dog","id_backend":6,"categoria":"panaderia","imagen":"img/panes/Pan Hot Dog Granel 3290 x kg.png","descripcion":"Hot Dog Granel, producto de panadería de Dulce Hogar."},{"id":"landbrot","id_backend":7,"categoria":"panaderia","imagen":"img/panes/Pan Landbrot 800 g 4363 x kg.png","descripcion":"Pan Landbrot 800 g, producto de panadería de Dulce Hogar."},{"id":"marraqueta-grande","id_backend":8,"categoria":"panaderia","imagen":"img/panes/Pan Marraqueta Grande 2290 x kg.jpg","descripcion":"Marraqueta Grande, producto de panadería de Dulce Hogar."},{"id":"amasado","id_backend":9,"categoria":"panaderia","imagen":"img/panes/Pan Amasado Granel 3290 x kg.png","descripcion":"Amasado Granel, producto de panadería de Dulce Hogar."},{"id":"baguetin-rustico","id_backend":10,"categoria":"panaderia","imagen":"img/panes/Pan Baguetin Rustico Granel 3690 x kg.png","descripcion":"Baguetín Rústico Granel, producto de panadería de Dulce Hogar."},{"id":"baguette-rustico","id_backend":11,"categoria":"panaderia","imagen":"img/panes/Pan Baguette Rustico Tradicional 1 un. 4967 x kg.png","descripcion":"Baguette Rústico Tradicional, producto de panadería de Dulce Hogar."},{"id":"bocado-dama","id_backend":12,"categoria":"panaderia","imagen":"img/panes/Pan Bocado de Dama Granel 4490 x kg.png","descripcion":"Bocado de Dama Granel, producto de panadería de Dulce Hogar."},{"id":"campo-cinco-granos","id_backend":13,"categoria":"panaderia","imagen":"img/panes/Pan Campo 5 Granos Granel 5978 x kg.png","descripcion":"Campo 5 Granos Granel, producto de panadería de Dulce Hogar."},{"id":"ciabatta-famiglia","id_backend":14,"categoria":"panaderia","imagen":"img/panes/Pan Ciabatta Famiglia Artesanal 3490 x kg.png","descripcion":"Ciabatta Famiglia Artesanal, producto de panadería de Dulce Hogar."},{"id":"ciabatta","id_backend":15,"categoria":"panaderia","imagen":"img/panes/Pan Ciabatta Granel 3490 x kg.jpg","descripcion":"Ciabatta Granel, producto de panadería de Dulce Hogar."},{"id":"ciabatta-integral","id_backend":16,"categoria":"panaderia","imagen":"img/panes/Pan Ciabatta Integral Granel 3490 x kg.png","descripcion":"Ciabatta Integral Granel, producto de panadería de Dulce Hogar."},{"id":"coliza","id_backend":17,"categoria":"panaderia","imagen":"img/panes/Pan Coliza Granel 3490 x kg.png","descripcion":"Coliza Granel, producto de panadería de Dulce Hogar."},{"id":"coliza-peruana","id_backend":18,"categoria":"panaderia","imagen":"img/panes/Pan Coliza Peruana Granel 3690 x kg.png","descripcion":"Coliza Peruana Granel, producto de panadería de Dulce Hogar."},{"id":"pan-hamburguesa","id_backend":19,"categoria":"panaderia","imagen":"img/panes/Pan de Hamburguesa Granel 3290 x kg.png","descripcion":"Hamburguesa Granel, producto de panadería de Dulce Hogar."},{"id":"hallulla-delgada","id_backend":20,"categoria":"panaderia","imagen":"img/panes/Pan Hallulla Delgada Granel 2290 x kg.png","descripcion":"Hallulla Delgada Granel, producto de panadería de Dulce Hogar."},{"id":"hallulla","id_backend":21,"categoria":"panaderia","imagen":"img/panes/Pan Hallulla Granel 2190 x kg.png","descripcion":"Hallulla Granel, producto de panadería de Dulce Hogar."},{"id":"hallulla-integral","id_backend":22,"categoria":"panaderia","imagen":"img/panes/Pan Hallulla Integral Linaza Granel 2990 x kg.png","descripcion":"Hallulla Integral Linaza Granel, producto de panadería de Dulce Hogar."},{"id":"rositas","id_backend":23,"categoria":"panaderia","imagen":"img/panes/Pan Rositas Granel 2990 x kg.png","descripcion":"Rositas Granel, producto de panadería de Dulce Hogar."},{"id":"rustikal-brot","id_backend":24,"categoria":"panaderia","imagen":"img/panes/Pan Rustikal Brot 850 g 4341 x kg.png","descripcion":"Rustikal Brot 850 g, producto de panadería de Dulce Hogar."},{"id":"toscano","id_backend":25,"categoria":"panaderia","imagen":"img/panes/Pan Toscano Granel 3490 x kg.png","descripcion":"Toscano Granel, producto de panadería de Dulce Hogar."},{"id":"marraqueta-wholegrain","id_backend":26,"categoria":"panaderia","imagen":"img/panes/Pan Marraqueta Wholegrain Granel 3290 x kg.png","descripcion":"Marraqueta Wholegrain Granel, producto de panadería de Dulce Hogar."},{"id":"pita-blanco","id_backend":27,"categoria":"panaderia","imagen":"img/panes/Pan Pita Blanco Granel 3490 x kg.png","descripcion":"Pita Blanco Granel, producto de panadería de Dulce Hogar."},{"id":"pita-integral","id_backend":28,"categoria":"panaderia","imagen":"img/panes/Pan Pita Integral Chia Linaza Granel 3490 x kg.png","descripcion":"Pita Integral Chía Linaza Granel, producto de panadería de Dulce Hogar."},{"id":"torta-selva-negra","id_backend":29,"categoria":"pasteleria","imagen":"img/pasteleria/selvanegra.png","descripcion":"Torta Selva Negra, producto de pastelería de Dulce Hogar."},{"id":"pie-de-limon","id_backend":30,"categoria":"pasteleria","imagen":"img/pasteleria/piedelimon.png","descripcion":"Pie de Limón, producto de pastelería de Dulce Hogar."},{"id":"torta-tres-leches","id_backend":31,"categoria":"pasteleria","imagen":"img/pasteleria/tresleches.png","descripcion":"Torta Tres Leches, producto de pastelería de Dulce Hogar."},{"id":"tartaleta-frutas","id_backend":32,"categoria":"pasteleria","imagen":"img/pasteleria/tartaleta.png","descripcion":"Tartaleta de Frutas, producto de pastelería de Dulce Hogar."},{"id":"brownie","id_backend":33,"categoria":"pasteleria","imagen":"img/pasteleria/brownie.png","descripcion":"Brownie, producto de pastelería de Dulce Hogar."},{"id":"tiramisu","id_backend":34,"categoria":"pasteleria","imagen":"img/pasteleria/tiramisu.png","descripcion":"Tiramisú, producto de pastelería de Dulce Hogar."},{"id":"cheescake-frambuesa","id_backend":35,"categoria":"pasteleria","imagen":"img/pasteleria/cheesecakedeframbuesa.png","descripcion":"Cheesecake de frambuesa, producto de pastelería de Dulce Hogar."},{"id":"rollos-canela","id_backend":36,"categoria":"pasteleria","imagen":"img/pasteleria/rollosdecanela.png","descripcion":"Rollos de canela, producto de pastelería de Dulce Hogar."},{"id":"kuchen-manzana","id_backend":37,"categoria":"pasteleria","imagen":"img/pasteleria/kuchendemanzana.png","descripcion":"Kuchen de manzana, producto de pastelería de Dulce Hogar."},{"id":"queque-vainilla","id_backend":38,"categoria":"pasteleria","imagen":"img/pasteleria/quequedevainilla.png","descripcion":"Queque de vainilla, producto de pastelería de Dulce Hogar."},{"id":"empolvados","id_backend":39,"categoria":"pasteleria","imagen":"img/pasteleria/empolvados.png","descripcion":"Empolvados, producto de pastelería de Dulce Hogar."},{"id":"chilenitos","id_backend":40,"categoria":"pasteleria","imagen":"img/pasteleria/chilenitos.png","descripcion":"Chilenitos, producto de pastelería de Dulce Hogar."},{"id":"medialunas","id_backend":41,"categoria":"facturas","imagen":"img/bolleria/medialuna.png","descripcion":"Medialunas, factura dulce de Dulce Hogar."},{"id":"canoncitos-dulce-de-leche","id_backend":42,"categoria":"facturas","imagen":"img/bolleria/canoncito.png","descripcion":"Cañoncitos con Manjar, factura dulce de Dulce Hogar."},{"id":"libritos","id_backend":43,"categoria":"facturas","imagen":"img/bolleria/libritos.png","descripcion":"Libritos con Membrillo, factura dulce de Dulce Hogar."},{"id":"pelotas-de-fraile","id_backend":44,"categoria":"facturas","imagen":"img/bolleria/pelotasdefraile.png","descripcion":"Bolas de Fraile (Suspiros de monja), factura dulce de Dulce Hogar."},{"id":"sacramentos","id_backend":45,"categoria":"facturas","imagen":"img/bolleria/sacramentos.png","descripcion":"Sacramentos, factura dulce de Dulce Hogar."}];
const DH_GATEWAY = "http://127.0.0.1:8100/graphql";

const DH_POR_SLUG = new Map(
    DH_CATALOGO.map(p => [p.id, p])
);

const DH_RUTAS = {
    panaderia: "panaderia.html",
    pasteleria: "pasteleria.html",
    facturas: "bolleria.html"
};

const DH_CATEGORIAS = {
    panaderia: "Panadería",
    pasteleria: "Pastelería",
    facturas: "Facturas"
};

async function dhConsultarCatalogo() {
    const controlador = new AbortController();

    const temporizador = setTimeout(
        () => controlador.abort(),
        15000
    );

    try {
        const respuesta = await fetch(DH_GATEWAY, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            cache: "no-store",
            signal: controlador.signal,
            body: JSON.stringify({
                query: "query CamposCatalogo { productos { id nombre categoria precio disponible stockDisponible } }"
            })
        });

        if (!respuesta.ok) {
            throw new Error("Inventario no disponible.");
        }

        const datos = await respuesta.json();

        if (
            datos.errors ||
            !datos.data ||
            !Array.isArray(datos.data.productos)
        ) {
            throw new Error("Respuesta de inventario inválida.");
        }

        const mapa = new Map();

        for (const p of datos.data.productos) {
            if (
                !p ||
                !Number.isSafeInteger(p.id) ||
                p.id < 1 ||
                typeof p.nombre !== "string" ||
                typeof p.categoria !== "string" ||
                !Number.isSafeInteger(p.precio) ||
                p.precio <= 0 ||
                typeof p.disponible !== "boolean" ||
                !Number.isSafeInteger(p.stockDisponible) ||
                p.stockDisponible < 0 ||
                mapa.has(p.id)
            ) {
                throw new Error("Datos de inventario inválidos.");
            }

            mapa.set(p.id, p);
        }

        return mapa;

    } catch (error) {
        throw new Error(
            "No fue posible consultar el inventario. Intenta nuevamente."
        );
    } finally {
        clearTimeout(temporizador);
    }
}

function dhCombinarProducto(meta, mapa) {
    if (!meta) {
        throw new Error("Producto no encontrado.");
    }

    const real = mapa.get(meta.id_backend);

    if (!real || real.categoria !== meta.categoria) {
        throw new Error("Producto no disponible en el inventario.");
    }

    return {
        ...meta,
        nombre: real.nombre,
        precio: real.precio,
        disponible: real.disponible,
        stockDisponible: real.stockDisponible
    };
}

async function dhConsultarProducto(slug) {
    const meta = DH_POR_SLUG.get(slug);

    if (!meta) {
        throw new Error("Producto no encontrado.");
    }

    return dhCombinarProducto(
        meta,
        await dhConsultarCatalogo()
    );
}

function dhElemento(etiqueta, clase, texto) {
    const elemento = document.createElement(etiqueta);

    if (clase) elemento.className = clase;

    if (texto !== undefined) {
        elemento.textContent = texto;
    }

    return elemento;
}

function dhPrecio(precio) {
    return "$" + precio.toLocaleString("es-CL");
}

function dhStock(producto) {
    return producto.disponible &&
        producto.stockDisponible > 0
        ? "Stock disponible: " + producto.stockDisponible
        : "Producto agotado o no disponible";
}

function dhMensaje(contenedor, mensaje) {
    contenedor.replaceChildren(
        dhElemento("p", "alert alert-warning", mensaje)
    );
}

function dhBotonAgregar(producto, clase) {
    const boton = dhElemento(
        "button", clase, "Agregar al carrito"
    );

    boton.type = "button";

    boton.disabled =
        !producto.disponible ||
        producto.stockDisponible < 1;

    boton.addEventListener("click", async () => {
        boton.disabled = true;

        try {
            await agregarAlCarrito(producto, 1);
            alert(producto.nombre + " agregado al carrito.");
        } catch (error) {
            alert(error.message);
        } finally {
            boton.disabled = false;
        }
    });

    return boton;
}

async function dhMostrarCategoria(categoria) {
    const contenedor =
        document.getElementById("lista-productos");

    const titulo =
        document.getElementById("titulo-categoria");

    if (!contenedor) return;

    if (titulo) {
        titulo.textContent = DH_CATEGORIAS[categoria];
    }

    dhMensaje(contenedor, "Consultando inventario...");

    try {
        const mapa = await dhConsultarCatalogo();
        const fragmento = document.createDocumentFragment();

        for (const meta of DH_CATALOGO) {
            if (meta.categoria !== categoria) continue;

            const producto = dhCombinarProducto(meta, mapa);

            const tarjeta = dhElemento(
                "div", "producto-card"
            );

            const imagen = dhElemento(
                "img", "producto-imagen"
            );

            imagen.src = meta.imagen;
            imagen.alt = producto.nombre;

            const info = dhElemento(
                "div", "producto-info"
            );

            const enlace = dhElemento(
                "a", "boton-producto", "Ver producto"
            );

            enlace.href = "producto.html?id=" +
                encodeURIComponent(meta.id);

            info.append(
                dhElemento(
                    "h3", "producto-nombre", producto.nombre
                ),
                dhElemento(
                    "p", "producto-precio",
                    dhPrecio(producto.precio)
                ),
                dhElemento(
                    "p", "small", dhStock(producto)
                ),
                enlace,
                dhBotonAgregar(producto, "boton-producto")
            );

            tarjeta.append(imagen, info);
            fragmento.appendChild(tarjeta);
        }

        contenedor.replaceChildren(fragmento);

    } catch (error) {
        dhMensaje(contenedor, error.message);
    }
}

const CLAVE_CARRITO = "dulceHogarCarritoV2";

let dhColaCarrito = Promise.resolve();

function dhOperacionCarrito(operacion) {
    const resultado = dhColaCarrito.then(operacion);

    dhColaCarrito = resultado.catch(() => {});

    return resultado;
}

function obtenerCarrito() {
    try {
        const datos = JSON.parse(
            localStorage.getItem(CLAVE_CARRITO) || "[]"
        );

        if (!Array.isArray(datos)) return [];

        const resultado = [];
        const usados = new Set();

        for (const item of datos) {
            if (!item || typeof item !== "object") continue;

            const meta = DH_POR_SLUG.get(item.id);

            if (
                !meta ||
                usados.has(meta.id) ||
                item.categoria !== meta.categoria ||
                !Number.isSafeInteger(item.cantidad) ||
                item.cantidad < 1 ||
                item.cantidad > 99 ||
                !Number.isSafeInteger(item.precio) ||
                item.precio <= 0 ||
                typeof item.nombre !== "string"
            ) continue;

            usados.add(meta.id);

            resultado.push({
                ...meta,
                nombre: item.nombre,
                precio: item.precio,
                cantidad: item.cantidad
            });
        }

        return resultado;
    } catch (error) {
        return [];
    }
}

function guardarCarrito(carrito) {
    localStorage.setItem(
        CLAVE_CARRITO,
        JSON.stringify(carrito)
    );

    window.dispatchEvent(new Event("carritoActualizado"));
}

function dhValidarCantidad(producto, cantidad) {
    if (
        !Number.isSafeInteger(cantidad) ||
        cantidad < 1 ||
        cantidad > 99
    ) {
        throw new Error("Cantidad inválida.");
    }

    if (!producto.disponible) {
        throw new Error("Producto no disponible.");
    }

    if (cantidad > producto.stockDisponible) {
        throw new Error(
            "Stock insuficiente. Disponible: " +
            producto.stockDisponible
        );
    }
}

function agregarAlCarrito(producto, cantidad = 1) {
    return dhOperacionCarrito(async () => {
        if (
            !producto ||
            !Number.isSafeInteger(cantidad) ||
            cantidad < 1
        ) {
            throw new Error("Producto o cantidad inválida.");
        }

        const real = await dhConsultarProducto(producto.id);
        const carrito = obtenerCarrito();

        const indice = carrito.findIndex(
            p => p.id === real.id
        );

        const anterior = indice >= 0
            ? carrito[indice].cantidad
            : 0;

        const nuevaCantidad = anterior + cantidad;

        dhValidarCantidad(real, nuevaCantidad);

        const registro = {
            ...real,
            cantidad: nuevaCantidad
        };

        if (indice >= 0) {
            carrito[indice] = registro;
        } else {
            carrito.push(registro);
        }

        guardarCarrito(carrito);
    });
}

function actualizarCantidad(id, categoria, cantidad) {
    return dhOperacionCarrito(async () => {
        if (
            !Number.isSafeInteger(cantidad) ||
            cantidad < 0 ||
            cantidad > 99
        ) {
            throw new Error("Cantidad inválida.");
        }

        const carrito = obtenerCarrito();

        const indice = carrito.findIndex(
            p => p.id === id && p.categoria === categoria
        );

        if (indice < 0) return;

        if (cantidad === 0) {
            carrito.splice(indice, 1);
            guardarCarrito(carrito);
            return;
        }

        // Permitir reducir cantidades sin conexion.
        if (cantidad < carrito[indice].cantidad) {
            carrito[indice].cantidad = cantidad;
            guardarCarrito(carrito);
            return;
        }

        const real = await dhConsultarProducto(id);

        dhValidarCantidad(real, cantidad);

        carrito[indice] = {
            ...real,
            cantidad
        };

        guardarCarrito(carrito);
    });
}

function eliminarDelCarrito(id, categoria) {
    return dhOperacionCarrito(() => {
        guardarCarrito(
            obtenerCarrito().filter(p =>
                !(p.id === id && p.categoria === categoria)
            )
        );
    });
}

function vaciarCarrito() {
    return dhOperacionCarrito(() => guardarCarrito([]));
}

function contarProductosCarrito() {
    return obtenerCarrito().reduce(
        (total, p) => total + p.cantidad, 0
    );
}

function calcularTotalCarrito() {
    return obtenerCarrito().reduce(
        (total, p) => total + p.precio * p.cantidad, 0
    );
}

function formatearPrecioCarrito(precio) {
    return dhPrecio(precio);
}

async function dhActualizarPreciosCarrito() {
    return dhOperacionCarrito(async () => {
        const carrito = obtenerCarrito();

        if (!carrito.length) return;

        const mapa = await dhConsultarCatalogo();

        const actualizado = carrito.map(item => {
            const real = dhCombinarProducto(
                DH_POR_SLUG.get(item.id),
                mapa
            );

            return {
                ...real,
                cantidad: item.cantidad
            };
        });

        guardarCarrito(actualizado);
    });
}

function actualizarInterfazCarrito() {

    const contador = document.getElementById("contadorCarrito");
    const lista = document.getElementById("listaCarrito");
    const total = document.getElementById("totalCarrito");
    const botonVaciar = document.getElementById("vaciarCarritoBtn");

    if (!lista) return;

    const carrito = obtenerCarrito();

    if (contador) {
        contador.textContent = contarProductosCarrito();
    }

    lista.replaceChildren();

    if (carrito.length === 0) {

        const mensaje = document.createElement("p");
        mensaje.className = "text-center text-muted py-5";
        mensaje.textContent = "Tu carrito está vacío.";

        lista.appendChild(mensaje);

    } else {

        carrito.forEach((producto, indice) => {

            const fila = document.createElement("div");
            fila.className = "carrito-producto";

            // La estructura HTML es fija.
            // Los datos del producto se insertan como texto.
            fila.innerHTML = `
                <img class="carrito-imagen" alt="">
                <div class="carrito-informacion">
                    <h6 class="carrito-nombre"></h6>
                    <p class="carrito-precio"></p>
                    <div class="carrito-controles">
                        <button type="button"
                            data-accion="restar"
                            aria-label="Disminuir cantidad">−</button>
                        <span class="carrito-cantidad"></span>
                        <button type="button"
                            data-accion="sumar"
                            aria-label="Aumentar cantidad">+</button>
                    </div>
                    <button type="button"
                        class="carrito-eliminar"
                        data-accion="eliminar">
                        Eliminar
                    </button>
                </div>
                <strong class="carrito-subtotal"></strong>
            `;

            const imagen = fila.querySelector(".carrito-imagen");

            // Solo aceptar imágenes locales del catálogo.
            if (
                producto.imagen.startsWith("img/") &&
                !producto.imagen.includes("..") &&
                !producto.imagen.includes("\\")
            ) {
                imagen.src = producto.imagen;
            }

            imagen.alt = producto.nombre;

            fila.querySelector(".carrito-nombre").textContent =
                producto.nombre;

            fila.querySelector(".carrito-precio").textContent =
                formatearPrecioCarrito(producto.precio) + " c/u";

            fila.querySelector(".carrito-cantidad").textContent =
                producto.cantidad;

            fila.querySelector(".carrito-subtotal").textContent =
                formatearPrecioCarrito(
                    producto.precio * producto.cantidad
                );

            fila.querySelectorAll("button[data-accion]")
                .forEach(boton => {
                    boton.dataset.indice = indice;
                });

            fila.querySelector('[data-accion="sumar"]').disabled =
                producto.cantidad >= 99;

            lista.appendChild(fila);
        });
    }

    if (total) {
        total.textContent =
            formatearPrecioCarrito(calcularTotalCarrito());
    }

    if (botonVaciar) {
        botonVaciar.disabled = carrito.length === 0;
    }
}


document.addEventListener("DOMContentLoaded", () => {

    const lista = document.getElementById("listaCarrito");
    const botonVaciar = document.getElementById("vaciarCarritoBtn");

    actualizarInterfazCarrito();


    window.addEventListener(
        "carritoActualizado",
        actualizarInterfazCarrito
    );


    if (lista) {

        lista.addEventListener("click", async (event) => {

            const boton = event.target.closest(
                "button[data-accion]"
            );

            if (!boton || !lista.contains(boton)) return;

            const indice = Number(boton.dataset.indice);
            const carrito = obtenerCarrito();

            if (!Number.isInteger(indice) || !carrito[indice]) {
                return;
            }

            const producto = carrito[indice];
            const accion = boton.dataset.accion;

            try {

                if (accion === "sumar") {
                    await actualizarCantidad(
                        producto.id,
                        producto.categoria,
                        producto.cantidad + 1
                    );
                }

                if (accion === "restar") {
                    await actualizarCantidad(
                        producto.id,
                        producto.categoria,
                        producto.cantidad - 1
                    );
                }

                if (accion === "eliminar") {
                    await eliminarDelCarrito(
                        producto.id,
                        producto.categoria
                    );
                }

            } catch (error) {
                alert(error.message);
            }

        });
    }


    if (botonVaciar) {

        botonVaciar.addEventListener("click", async () => {

            if (confirm("¿Quieres vaciar todo el carrito?")) {
                await vaciarCarrito();
            }

        });
    }

});


document.addEventListener("DOMContentLoaded", () => {
    const total = document.getElementById("totalCarrito");

    if (!total) return;

    const aviso = dhElemento(
        "small",
        "d-block text-muted",
        "Precios del carrito sujetos a validación."
    );

    total.insertAdjacentElement("afterend", aviso);

    const refrescar = async () => {
        try {
            await dhActualizarPreciosCarrito();

            aviso.textContent =
                "Precios consultados. Stock sujeto a confirmación.";

        } catch (error) {
            aviso.textContent =
                "Sin conexión: precios guardados no confirmados.";
        }
    };

    refrescar();

    const modal = document.getElementById("listaCarrito")
        ?.closest(".modal, .offcanvas");

    if (modal) {
        modal.addEventListener("shown.bs.modal", refrescar);
        modal.addEventListener("shown.bs.offcanvas", refrescar);
    }
});

// Dulce Hogar EV3: compra y pago academico.

let dhCompraEnCurso = false;

function dhClaveCompra(usuario) {
    return "dulceHogarCompraV1:" + String(usuario.id);
}

function dhLeerCompra(clave) {
    const texto = localStorage.getItem(clave);

    if (!texto) return null;

    const compra = JSON.parse(texto);

    if (
        !compra ||
        typeof compra !== "object" ||
        (
            compra.carritoAplicacionIniciada !== undefined &&
            typeof compra.carritoAplicacionIniciada !== "boolean"
        ) ||
        (
            compra.carritoAplicacionIniciada === true &&
            compra.pedidoId === null
        ) ||
        !/^[A-Za-z0-9_-]{1,128}$/.test(compra.clave) ||
        !["tarjeta", "transferencia"].includes(compra.metodo) ||
        !Array.isArray(compra.productos) ||
        compra.productos.length < 1 ||
        compra.productos.length > 20 ||
        !compra.productos.every(p =>
            Number.isInteger(p.productoId) &&
            p.productoId > 0 &&
            Number.isInteger(p.cantidad) &&
            p.cantidad >= 1 &&
            p.cantidad <= 99
        ) ||
        new Set(
            compra.productos.map(p => p.productoId)
        ).size !== compra.productos.length ||
        (
            compra.pedidoId !== null &&
            (
                !Number.isInteger(compra.pedidoId) ||
                compra.pedidoId <= 0
            )
        )
    ) {
        throw new Error(
            "Existe una compra pendiente que requiere revisión."
        );
    }

    return compra;
}

function dhGuardarCompra(clave, compra) {
    localStorage.setItem(
        clave, JSON.stringify(compra)
    );
}

function dhNuevaClaveCompra() {
    const bytes = new Uint8Array(16);

    crypto.getRandomValues(bytes);

    return Array.from(
        bytes,
        n => n.toString(16).padStart(2, "0")
    ).join("");
}

function dhProductosCompra(carrito) {
    return carrito.map(p => ({
        productoId: p.id_backend,
        cantidad: p.cantidad
    })).sort(
        (a, b) => a.productoId - b.productoId
    );
}

function dhMismosProductos(a, b) {
    const normalizar = lista => lista.map(p => ({
        productoId: p.productoId,
        cantidad: p.cantidad
    })).sort(
        (x, y) => x.productoId - y.productoId
    );

    return JSON.stringify(normalizar(a)) ===
        JSON.stringify(normalizar(b));
}

function dhSesionCompraVigente(sesion) {
    const actual = obtenerSesion();

    if (
        !actual ||
        actual.token !== sesion.token ||
        actual.usuario.id !== sesion.usuario.id
    ) {
        throw new Error(
            "La sesión cambió. Inicia sesión nuevamente."
        );
    }
}

async function dhGraphQLCompra(
    sesion, query, variables, campo
) {
    dhSesionCompraVigente(sesion);

    const controlador = new AbortController();

    const temporizador = setTimeout(
        () => controlador.abort(),
        120000
    );

    try {
        const respuesta = await fetch(DH_GATEWAY, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": "Bearer " + sesion.token
            },
            cache: "no-store",
            signal: controlador.signal,
            body: JSON.stringify({query, variables})
        });

        if (!respuesta.ok) {
            throw new Error(
                "No se pudo confirmar la operación. Reintenta."
            );
        }

        const resultado = await respuesta.json();

        if (
            resultado.errors ||
            !resultado.data ||
            !resultado.data[campo]
        ) {
            throw new Error(
                "Operación no confirmada. Revisa tu sesión " +
                "y reintenta la compra pendiente."
            );
        }

        dhSesionCompraVigente(sesion);

        return resultado.data[campo];

    } finally {
        clearTimeout(temporizador);
    }
}

function dhValidarPedidoCompra(pedido, compra) {
    if (
        !pedido ||
        !Number.isInteger(pedido.id) ||
        pedido.id <= 0 ||
        (
            compra.pedidoId !== null &&
            compra.pedidoId !== pedido.id
        ) ||
        !Number.isSafeInteger(pedido.total) ||
        pedido.total <= 0 ||
        pedido.metodoPago !== compra.metodo ||
        !Array.isArray(pedido.detalles) ||
        !dhMismosProductos(
            pedido.detalles, compra.productos
        ) ||
        !["pendiente", "confirmado", "cancelado"]
            .includes(pedido.estado) ||
        !["pendiente", "aprobado", "rechazado"]
            .includes(pedido.estadoPago)
    ) {
        throw new Error(
            "La respuesta del pedido es inconsistente."
        );
    }

    return pedido;
}

function dhValidarPagoCompra(pago, pedido) {
    if (
        !pago ||
        pago.pedidoId !== pedido.id ||
        !Number.isInteger(pago.pagoId) ||
        pago.pagoId <= 0 ||
        pago.monto !== pedido.total ||
        pago.metodoPago !== pedido.metodoPago ||
        !["aprobado", "rechazado"].includes(pago.estado)
    ) {
        throw new Error(
            "El resultado del pago no está confirmado."
        );
    }

    return pago;
}

async function dhEjecutarCompra(
    sesion, metodo, informar
) {
    const clave = dhClaveCompra(sesion.usuario);

    let compra = dhLeerCompra(clave);

    if (!compra) {
        if (!["tarjeta", "transferencia"].includes(metodo)) {
            throw new Error("Método de pago inválido.");
        }

        const carrito = obtenerCarrito();

        if (!carrito.length || carrito.length > 20) {
            throw new Error(
                "Selecciona entre 1 y 20 productos diferentes."
            );
        }

        informar("Consultando disponibilidad y precios...");

        const mapa = await dhConsultarCatalogo();

        const actualizados = carrito.map(p => {
            const real = dhCombinarProducto(
                DH_POR_SLUG.get(p.id), mapa
            );

            if (
                !real.disponible ||
                real.stockDisponible < p.cantidad
            ) {
                throw new Error(
                    "Stock insuficiente para completar la compra."
                );
            }

            return {
                ...real,
                cantidad: p.cantidad
            };
        });

        const productos = dhProductosCompra(actualizados);

        if (!dhMismosProductos(
            productos,
            dhProductosCompra(obtenerCarrito())
        )) {
            throw new Error(
                "El carrito cambió. Revisa los productos."
            );
        }

        const total = actualizados.reduce(
            (suma, p) => suma + p.precio * p.cantidad,
            0
        );

        if (!confirm(
            "¿Crear pedido por " + dhPrecio(total) +
            " con pago simulado?"
        )) {
            informar("Compra no iniciada.");
            return;
        }

        dhSesionCompraVigente(sesion);

        compra = {
            clave: dhNuevaClaveCompra(),
            metodo,
            productos,
            pedidoId: null
        };

        // Persistir antes de cualquier solicitud de escritura.
        dhGuardarCompra(clave, compra);
    }

    const camposPedido = `
        id estado total metodoPago estadoPago
        detalles { productoId cantidad }
    `;

    let pedido;

    if (compra.pedidoId === null) {
        informar("Creando o recuperando pedido...");

        pedido = await dhGraphQLCompra(
            sesion,
            `mutation CrearCompra(
                $productos: [ProductoCompraInput!]!,
                $metodo: String!,
                $clave: String!
            ) {
                crearPedido(
                    productos: $productos,
                    metodoPago: $metodo,
                    claveIdempotencia: $clave
                ) {
                    ${camposPedido}
                }
            }`,
            {
                productos: compra.productos,
                metodo: compra.metodo,
                clave: compra.clave
            },
            "crearPedido"
        );

        dhValidarPedidoCompra(pedido, compra);

        compra.pedidoId = pedido.id;

        dhGuardarCompra(clave, compra);

    } else {
        informar("Recuperando pedido pendiente...");

        pedido = await dhGraphQLCompra(
            sesion,
            `query RecuperarCompra($id: Int!) {
                pedido(orderId: $id) {
                    ${camposPedido}
                }
            }`,
            {id: compra.pedidoId},
            "pedido"
        );

        dhValidarPedidoCompra(pedido, compra);
    }

    if (
        pedido.estado === "cancelado" &&
        pedido.estadoPago !== "rechazado"
    ) {
        throw new Error(
            "El pedido fue cancelado. Requiere revisión."
        );
    }

    if (
        pedido.estadoPago === "pendiente" &&
        !confirm(
            "Pedido #" + pedido.id +
            "\nTotal definitivo: " + dhPrecio(pedido.total) +
            "\n¿Procesar pago simulado?"
        )
    ) {
        informar(
            "Pedido #" + pedido.id +
            " pendiente. Pulsa Finalizar compra para continuar."
        );

        return;
    }

    informar("Confirmando pago simulado...");

    const pago = await dhGraphQLCompra(
        sesion,
        `mutation PagarCompra($id: Int!) {
            procesarPago(pedidoId: $id) {
                pedidoId pagoId estado monto metodoPago
            }
        }`,
        {id: pedido.id},
        "procesarPago"
    );

    dhValidarPagoCompra(pago, pedido);

    dhSesionCompraVigente(sesion);

    if (pago.estado === "aprobado") {
        // Registrar el inicio antes de descontar cantidades.
        // Una recuperacion nunca repite este descuento.
        if (compra.carritoAplicacionIniciada !== true) {
            compra.carritoAplicacionIniciada = true;
            dhGuardarCompra(clave, compra);

            // No eliminar productos añadidos posteriormente.
            await dhOperacionCarrito(() => {
            const cantidades = new Map(
                compra.productos.map(
                    p => [p.productoId, p.cantidad]
                )
            );

            const restante = obtenerCarrito().map(p => ({
                ...p,
                cantidad: Math.max(
                    0,
                    p.cantidad -
                    (cantidades.get(p.id_backend) || 0)
                )
            })).filter(p => p.cantidad > 0);

                guardarCarrito(restante);
            });
        }

        localStorage.removeItem(clave);

        informar(
            "Compra confirmada. Pedido #" + pedido.id +
            " | Pago #" + pago.pagoId +
            " | Total: " + dhPrecio(pago.monto) +
            " | Pago simulado aprobado."
        );

    } else {
        localStorage.removeItem(clave);

        informar(
            "Pago rechazado. Pedido #" + pedido.id +
            ". Los productos permanecen en el carrito."
        );
    }
}

document.addEventListener("DOMContentLoaded", () => {
    const boton = document.getElementById(
        "dhFinalizarCompra"
    );

    const metodo = document.getElementById(
        "dhMetodoPago"
    );

    const estado = document.getElementById(
        "dhEstadoCompra"
    );

    if (!boton || !metodo || !estado) return;

    const informar = mensaje => {
        estado.textContent = mensaje;
    };

    boton.addEventListener("click", async () => {
        if (dhCompraEnCurso) return;

        const sesion = obtenerSesion();

        if (!sesion) {
            informar(
                "Debes iniciar sesión antes de comprar."
            );
            return;
        }

        if (sesion.usuario.rol !== "cliente") {
            informar(
                "Esta operación requiere una cuenta de cliente."
            );
            return;
        }

        dhCompraEnCurso = true;
        boton.disabled = true;
        metodo.disabled = true;

        try {
            // Exclusión entre pestañas del mismo origen.
            if (!navigator.locks) {
                throw new Error(
                    "El navegador no admite compra segura " +
                    "entre pestañas."
                );
            }

            await navigator.locks.request(
                "dulceHogarCompra",
                {ifAvailable: true},
                async bloqueo => {
                    if (!bloqueo) {
                        informar(
                            "Existe otra compra en ejecución."
                        );
                        return;
                    }

                    await dhEjecutarCompra(
                        sesion, metodo.value, informar
                    );
                }
            );

        } catch (error) {
            informar(
                "Compra no confirmada. Si existe un pedido " +
                "pendiente, vuelve a pulsar Finalizar compra. " +
                "No se ha solicitado un pago bancario real."
            );

        } finally {
            dhCompraEnCurso = false;
            boton.disabled = false;
            metodo.disabled = false;
        }
    });
});
