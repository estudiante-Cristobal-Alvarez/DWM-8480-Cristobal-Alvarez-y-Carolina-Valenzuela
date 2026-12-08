# Dulce Hogar - Cierre tecnico del Frontend

## 1. Identificacion

- Asignatura: Desarrollo Web y Movil (DWM-8480).
- Proyecto: Dulce Hogar.
- Evaluacion: 3.
- Fecha de cierre: 8 de diciembre de 2026.
- Rama de trabajo: Cristobal.
- Commit de referencia: 33301e662654f7bb64f3dcfe41022ae8aca4e219.

El commit indicado corresponde a la referencia de trabajo y no representa por si solo todas las modificaciones locales de la Evaluacion 3.

## 2. Objetivo

Consolidar las funcionalidades, modificaciones, correcciones y evidencias del Frontend, incluyendo su integracion con los servicios del Backend.

## 3. Alcance

El cierre comprende autenticacion, sesiones, catalogo, detalle de productos, carrito, creacion de pedidos, procesamiento de pagos simulados y recuperacion de compras.

No constituye una certificacion de seguridad ni una validacion exhaustiva de todos los escenarios posibles.

## 4. Tecnologias

- HTML5.
- CSS3.
- JavaScript.
- Bootstrap.
- Fetch API.
- GraphQL.
- JSON Web Token (JWT).
- Session Storage.
- Local Storage.
- Web Locks API.
- Docker y Nginx.

## 5. Inventario final

| Tipo | Cantidad |
|---|---:|
| HTML | 6 |
| JavaScript | 8 |
| CSS | 1 |
| Imagenes | 46 |
| Dockerfile | 1 |
| Total | 62 |

El comando 177.1 registro y verifico las huellas SHA256 de los 62 archivos.

## 6. Estructura de navegacion

- index.html: pagina principal y acceso a las categorias.
- panaderia.html: catalogo de panaderia.
- pasteleria.html: catalogo de pasteleria.
- bolleria.html: catalogo de facturas.
- producto.html: detalle de productos.
- contacto.html: interfaz de contacto.

La presencia de contacto.html y contacto.js no acredita el envio real de mensajes a un servicio externo.

## 7. Situacion anterior

Los antecedentes del desarrollo identificaron oportunidades de mejora en la autenticacion, gestion de sesiones, catalogo estatico, identificadores de productos, precios, disponibilidad, stock y proceso de compra.

La etapa final incorporo la comunicacion con el Backend y la validacion de los contratos necesarios para las operaciones comerciales.

## 8. Autenticacion

El Frontend permite registrar usuarios e iniciar sesion mediante Auth Service.

El archivo js/auth.js gestiona las solicitudes de autenticacion y el tratamiento de las respuestas.

Se incorporaron validaciones de entrada, tratamiento de errores y controles frente a solicitudes simultaneas.

Las pruebas aisladas y la integracion documentada respaldan el funcionamiento dentro del alcance evaluado.

## 9. Gestion de sesiones

El archivo js/sesion.js administra la sesion mediante sessionStorage.

Se comprueba la estructura del JWT, su expiracion y la correspondencia de los datos de identidad utilizados por la interfaz.

La verificacion criptografica de la firma y la autorizacion efectiva corresponden al Backend.

Los controles del navegador no sustituyen las comprobaciones de seguridad del servidor.

## 10. Catalogo dinamico

El Frontend consulta el catalogo mediante GraphQL a traves del API Gateway.

La informacion comercial procede del Backend, incluyendo:

- Identificador del producto.
- Nombre.
- Categoria.
- Precio.
- Disponibilidad.
- Stock disponible.

Las imagenes y descripciones locales complementan la presentacion del catalogo.

La integracion documento 45 productos en el Backend, de los cuales 43 corresponden al catalogo incorporado desde el Frontend y dos a registros historicos conservados.

## 11. Detalle de productos

El detalle utiliza la correspondencia entre los identificadores del Frontend y del Backend.

La informacion comercial se obtiene desde el catalogo consultado y se combina con los recursos visuales locales.

Se registraron correcciones y pruebas aisladas del detalle de productos.

## 12. Carrito de compras

El archivo js/carrito.js concentra la logica compartida del catalogo y carrito.

Las operaciones consideran identificadores del Backend, cantidades, disponibilidad, precios y stock.

El carrito mantiene informacion local en el navegador.

El Backend conserva la autoridad sobre la disponibilidad efectiva y el importe de las operaciones comerciales.

## 13. Interfaz de compra

Las seis paginas HTML incorporan los componentes:

- dhMetodoPago.
- dhFinalizarCompra.
- dhEstadoCompra.

La interfaz permite seleccionar el metodo de pago y solicitar la finalizacion de la compra.

El comando 177.1 confirmo la presencia de estos componentes mediante 18 comprobaciones estaticas.

## 14. Creacion de pedidos

El Frontend utiliza la mutacion GraphQL crearPedido.

La solicitud incorpora los productos, cantidades, metodo de pago y clave de idempotencia.

El API Gateway valida la identidad y coordina la comunicacion con los servicios correspondientes.

El Backend realiza las comprobaciones comerciales y determina el total efectivo.

## 15. Procesamiento de pagos

La mutacion GraphQL procesarPago permite solicitar el procesamiento del pago asociado al pedido.

El resultado comercial es determinado por el Backend y no por una declaracion de aprobacion enviada desde la interfaz.

Los pagos corresponden a una simulacion academica.

No existe una integracion acreditada con una pasarela bancaria real.

## 16. Recuperacion e idempotencia

El Frontend conserva informacion de compras pendientes mediante almacenamiento local.

Se incorporaron claves de idempotencia y mecanismos de recuperacion de pedidos y pagos.

El uso de navigator.locks ayuda a evitar ejecuciones simultaneas del proceso de compra en navegadores compatibles.

La correccion de INC-CMP-02 incorporo un marcador para evitar repetir el descuento de productos del carrito durante determinados escenarios de recuperacion.

La recuperacion no constituye una transaccion atomica del almacenamiento local.

## 17. Integracion Frontend-Backend

El Frontend se comunica con Auth Service para autenticacion y con API Gateway para las operaciones GraphQL.

El Gateway coordina las solicitudes comerciales con los microservicios del Backend.

El navegador no necesita conocer los secretos internos utilizados entre servicios.

Las pruebas comerciales documentadas acreditaron dos compras mediante el entorno integrado, junto con la persistencia de pedidos y pagos y el consumo de reservas de inventario.

El detalle se encuentra en Integracion_Cierre_Tecnico.md.

## 18. Despliegue local

Direcciones utilizadas en el entorno local evaluado:

- Frontend: http://127.0.0.1:8080
- Auth Service: http://127.0.0.1:8101
- API Gateway: http://127.0.0.1:8100/graphql

El Frontend se sirve mediante Nginx dentro de Docker.

Estas direcciones corresponden al entorno local y no constituyen una configuracion de produccion.

## 19. Correcciones registradas

Los comandos 173.2 y 174.2.3 registraron correcciones para los hallazgos FRT-G01 a FRT-G15.

El comando 177.1 verifico la existencia de los 15 marcadores correspondientes.

- INC-FRT-01: resuelta.
- INC-CMP-02: cerrada operativamente.

El cierre operativo de INC-CMP-02 no implica que se haya determinado con certeza toda la causa de la interrupcion historica.

## 20. Evidencias seleccionadas

| Comando | Comprobaciones aprobadas |
|---|---:|
| 171 | 84/84 |
| 173.2 | 252/252 |
| 173.3.2 | 147/147 |
| 174.2.3 | 282/282 |
| 174.3 | 231/231 |
| 175.2.2 | 127/127 |
| 175.3.2.1 | 111/111 |
| 176.3.3.3 | 165/165 |
| 177.1 | 229/229 |
| **Total seleccionado** | **1628/1628** |

Los recuentos incluyen comprobaciones estaticas, documentales, de integridad, pruebas aisladas y consolidaciones anteriores.

No representan 1628 casos funcionales independientes ni la totalidad de las ejecuciones historicas del proyecto.

## 21. Integridad

El comando 177.1 confirmo:

- 229/229 comprobaciones aprobadas.
- 0 comprobaciones fallidas.
- 0 interrupciones.
- 62/62 archivos conservados.
- 8/8 evidencias historicas verificadas.
- 15/15 hallazgos con correcciones registradas.
- Conservacion del HEAD, rama y estado Git.

SHA256 de la evidencia 177.1:

757D55EBD9AFA901F9A61FA4AC1FC91AFF3DF1B77295725C5B7508767C690FBC

SHA256 del documento de integracion:

42078F4F86BFF6BB2042DA4886F89479A9738C5D2B4DA66382BA23AA8E8C4157

## 22. Limitaciones y mejoras futuras

- Los pagos son simulados.
- La recuperacion del carrito no es completamente atomica.
- Una interrupcion entre el registro del marcador y la actualizacion del carrito puede conservar productos ya adquiridos.
- La concurrencia integral entre pestanas no esta acreditada.
- La disponibilidad de Web Locks depende del navegador.
- La validacion local del JWT no comprueba criptograficamente su firma.
- No se acredita una prueba exhaustiva de todos los navegadores y dispositivos.
- No se acredita la repeticion autenticada de compras contra el entorno desplegado.
- El cierre documental no ejecuta nuevas pruebas funcionales.
- El entorno local no debe considerarse listo para produccion.

## 23. Conclusion

El Frontend de Dulce Hogar incorpora autenticacion, gestion de sesiones, catalogo dinamico, detalle de productos, carrito y operaciones de compra integradas con el Backend.

Las funcionalidades y correcciones se encuentran respaldadas por las evidencias seleccionadas, dentro del alcance de la Evaluacion 3.

La finalizacion del cierre documental queda condicionada a la aprobacion del procedimiento 177.2-177.3 y a la conservacion de los archivos protegidos.

El siguiente procedimiento corresponde al informe final y preparacion de la entrega.
