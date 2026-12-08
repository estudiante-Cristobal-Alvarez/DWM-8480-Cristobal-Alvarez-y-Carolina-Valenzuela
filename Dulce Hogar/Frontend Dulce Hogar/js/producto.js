document.addEventListener("DOMContentLoaded", () => {
    const slug = new URLSearchParams(
        window.location.search
    ).get("id");

    const meta = DH_POR_SLUG.get(slug);

    const contenedor =
        document.getElementById("detalle-producto");

    const resultado =
        document.getElementById("resultado-inventario");

    const consultar =
        document.getElementById("consultarInventarioBtn");

    if (!contenedor) return;

    let consultando = false;

    async function mostrarDetalle() {
        if (consultando) return;

        consultando = true;

        if (consultar) consultar.disabled = true;

        dhMensaje(contenedor, "Consultando producto...");

        try {
            const producto = await dhConsultarProducto(slug);

            const fila = dhElemento(
                "div", "row justify-content-center"
            );

            const columna = dhElemento(
                "div", "col-md-8"
            );

            const tarjeta = dhElemento(
                "div", "card detalle"
            );

            const imagen = dhElemento(
                "img", "producto-imagen-detalle"
            );

            imagen.src = meta.imagen;
            imagen.alt = producto.nombre;

            const cuerpo = dhElemento(
                "div", "card-body text-center"
            );

            const volver = dhElemento(
                "a", "btn boton-principal",
                "Volver al catálogo"
            );

            volver.href = DH_RUTAS[meta.categoria];

            cuerpo.append(
                dhElemento("h2", "", producto.nombre),
                dhElemento(
                    "p", "",
                    "Categoría: " +
                    DH_CATEGORIAS[meta.categoria]
                ),
                dhElemento("p", "", meta.descripcion),
                dhElemento(
                    "p", "precio", dhPrecio(producto.precio)
                ),
                dhElemento(
                    "p", "small", dhStock(producto)
                ),
                dhBotonAgregar(
                    producto, "btn boton-principal"
                ),
                volver
            );

            tarjeta.append(imagen, cuerpo);
            columna.appendChild(tarjeta);
            fila.appendChild(columna);
            contenedor.replaceChildren(fila);

            if (resultado) {
                resultado.className = "alert alert-success";
                resultado.style.whiteSpace = "pre-line";

                resultado.textContent = [
                    "ID: " + producto.id_backend,
                    "Producto: " + producto.nombre,
                    "Precio: " + dhPrecio(producto.precio),
                    dhStock(producto),
                    "Origen: API Gateway - Inventory Service"
                ].join("\n");
            }

        } catch (error) {
            dhMensaje(contenedor, error.message);

            const volver = dhElemento(
                "a", "btn boton-principal",
                "Volver al catálogo"
            );

            volver.href = meta
                ? DH_RUTAS[meta.categoria]
                : "index.html";

            contenedor.appendChild(volver);

            if (resultado) {
                resultado.className = "alert alert-warning";
                resultado.textContent = error.message;
            }
        } finally {
            consultando = false;

            if (consultar) consultar.disabled = !meta;
        }
    }

    if (consultar) {
        consultar.addEventListener("click", mostrarDetalle);
    }

    mostrarDetalle();
});