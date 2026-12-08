# Dulce Hogar



## 1. Descripción general del proyecto



Dulce Hogar es un proyecto académico de comercio electrónico orientado a una panadería y pastelería, desarrollado para la asignatura Desarrollo Web y Móvil.



El sistema permite navegar por diferentes categorías de productos, consultar sus características y realizar operaciones comerciales mediante un Frontend integrado con un Backend basado en microservicios.



## 2. Integrantes y contexto académico



- Cristóbal Álvarez.

- Carolina Valenzuela.

- Asignatura: Desarrollo Web y Móvil.

- Código: DWM-8480.

- Proyecto: Dulce Hogar.

- Entrega: Evaluación 3.



## 3. Evolución del proyecto



### Evaluación 1



Desarrollo del Frontend, diseño responsivo, catálogo de productos, navegación entre categorías, detalle individual e identidad visual.



### Evaluación 2



Desarrollo de componentes Backend independientes, microservicios y fundamentos de arquitectura, comunicación y seguridad.



### Evaluación 3



Revisión y corrección del Backend existente, consolidación de los microservicios, seguridad, persistencia, integración Frontend-Backend y validación de los flujos comerciales.



La comparación entre el estado inicial y final utiliza como referencia el commit:



`33301e662654f7bb64f3dcfe41022ae8aca4e219`



## 4. Tecnologías utilizadas



| Área | Tecnologías |
|---|---|
| Frontend | HTML, CSS, Bootstrap y JavaScript |
| Backend | Python y FastAPI |
| Comunicación | HTTP, GraphQL y gRPC |
| Autenticación | JWT |
| Gestión de secretos | HashiCorp Vault |
| Persistencia | SQLite y PostgreSQL |
| Contenedores | Docker y Docker Compose |
| Control de versiones | Git y GitHub |



## 5. Arquitectura final del sistema



El Frontend utiliza el API Gateway como punto de acceso a las funcionalidades Backend integradas.



La arquitectura separa las responsabilidades de autenticación, clientes, inventario, pedidos y pagos mediante microservicios.



El sistema incorpora comunicación HTTP, operaciones GraphQL y comunicación gRPC entre los componentes correspondientes.



Docker Compose administra los contenedores y sus dependencias. Vault proporciona la gestión de secretos utilizada por los componentes autorizados.



## 6. Microservicios



| Componente | Responsabilidad |
|---|---|
| API Gateway | Acceso y coordinación de solicitudes |
| Auth Service | Autenticación y gestión de identidad |
| Clients Service | Gestión de clientes |
| Inventory Service | Inventario, disponibilidad y reservas |
| Orders Service | Gestión de pedidos |
| Payments Service | Procesamiento de pagos simulados |



PostgreSQL forma parte de los componentes de persistencia del entorno.



## 7. Seguridad y gestión de secretos



La Evaluación 3 incorpora:



- Autenticación mediante JWT.

- Gestión de secretos mediante Vault.

- Controles de acceso en comunicaciones internas.

- Validación de solicitudes y contratos.

- Restricción local de los puertos publicados.

- Controles de integridad y trazabilidad durante las modificaciones.



Las credenciales, tokens, claves JWT y secretos internos reales no deben publicarse en el repositorio.



Vault funciona en modo desarrollo dentro del alcance académico del proyecto.



## 8. Persistencia de datos



El Backend incorpora mecanismos de persistencia mediante SQLite y PostgreSQL, según la configuración y responsabilidades de los servicios.



La configuración efectiva se encuentra definida en los archivos database.py, models.py y docker-compose.yml correspondientes.



No se deben eliminar bases de datos ni volúmenes durante una demostración sin autorización.



## 9. Integración Frontend-Backend



La Evaluación 3 incorpora la comunicación del Frontend con el Backend mediante el API Gateway.



El flujo comercial contempla:



1. Autenticación del usuario.

2. Consulta de productos.

3. Gestión de pedidos.

4. Reserva de inventario.

5. Procesamiento de pagos simulados.

6. Confirmación del pedido.

7. Actualización del inventario.



Los resultados y condiciones de estos procedimientos se encuentran registrados en las evidencias de integración.



## 10. Estructura del repositorio



- README.md: descripción general del proyecto.

- docs/: publicación histórica mediante GitHub Pages.

- Dulce Hogar/Backend Dulce Hogar/: implementación Backend.

&#x20; - docker-compose.yml.

&#x20; - Dockerfile.

&#x20; - requirements.txt.

&#x20; - services/auth/.

&#x20; - services/clients/.

&#x20; - services/gateway/.

&#x20; - services/inventory/.

&#x20; - services/orders/.

&#x20; - services/payments/.

- Dulce Hogar/Frontend Dulce Hogar/: implementación Frontend.

- Dulce Hogar/docs/Evaluacion_3/: documentación técnica.

- Carpetas semanales: actividades académicas desarrolladas durante la asignatura.



## 11. Frontend y mapa del sitio



El Frontend conserva las características visuales implementadas durante las primeras etapas:



- Diseño responsivo mediante Bootstrap.

- Catálogos separados por categorías.

- Visualización de imágenes, nombres y precios.

- Detalle individual de productos.

- Navegación mediante parámetros en la URL.

- Retorno al catálogo correspondiente.

- Página de contacto.

- Barra de navegación y footer.

- Paleta de colores de elaboración propia.



### Navegación histórica



- Inicio.

&#x20; - Panadería.

&#x20;   - Catálogo y detalle de productos.

&#x20; - Pastelería.

&#x20;   - Catálogo y detalle de productos.

&#x20; - Facturas.

&#x20;   - Catálogo y detalle de productos.

&#x20; - Contacto.



Ejemplo de navegación mediante parámetros:



`producto.html?id=hamburguesa-brioche`



La versión integrada incorpora adicionalmente las funcionalidades comerciales desarrolladas durante la Evaluación 3.



La publicación histórica mediante GitHub Pages no equivale a la aplicación integrada ejecutada mediante Docker Compose.



## 12. Puertos y acceso a los servicios



Configuración observada en el entorno final validado:



| Servicio | Puerto local | Puerto interno |
|---|---:|---:|
| Frontend | 8080 | 80 |
| API Gateway | 8100 | 8000 |
| Auth | 8101 | 8001 |
| Inventory | 9101 | 9001 |
| Orders | 9102 | 9002 |
| Clients | 9103 | 9003 |
| Payments | 9104 | 9004 |
| PostgreSQL | No publicado | 5432 |
| Vault independiente | 8200 | No aplica |



Accesos principales:



- Frontend: http://127.0.0.1:8080

- API Gateway: http://127.0.0.1:8100

- GraphQL: http://127.0.0.1:8100/graphql

- Vault: http://127.0.0.1:8200



Los puertos publicados mediante Docker se encuentran vinculados a 127.0.0.1 en el entorno validado.



## 13. Requisitos previos



- Git.

- Docker con Docker Compose.

- HashiCorp Vault.

- PowerShell para los procedimientos documentados en Windows.

- Configuración local de secretos y variables de entorno requeridas.



El entorno principal de validación corresponde a Windows 11.



Las pruebas realizadas en Windows 11 no certifican automáticamente la ejecución en Windows 10.



## 14. Configuración de Vault



Vault debe estar disponible y configurado antes de iniciar los servicios que dependen de sus secretos.



Debido al uso del modo desarrollo, los secretos, políticas y tokens deben configurarse nuevamente después de reiniciar Vault.



Consultar la documentación correspondiente:



[Vault - Cierre técnico](Dulce%20Hogar/docs/Evaluacion_3/Vault_Cierre_Tecnico.md)



## 15. Ejecución mediante Docker Compose



Desde la raíz del repositorio, utilizando PowerShell:



`Set-Location -LiteralPath '.\\Dulce Hogar\\Backend Dulce Hogar'`



Una vez completada la configuración de Vault y las variables de entorno requeridas, ejecutar:



`docker compose up -d --build`



Para verificar el estado de los servicios:



`docker compose ps`



Para consultar los registros:



`docker compose logs --tail 100`



Acceder al Frontend mediante http://127.0.0.1:8080.



Consultar:



[Docker - Cierre técnico](Dulce%20Hogar/docs/Evaluacion_3/Docker_Cierre_Tecnico.md)



## 16. Pruebas y validaciones



Durante la Evaluación 3 se realizaron inspecciones, pruebas aisladas, validaciones de contratos, comprobaciones de seguridad, verificaciones de persistencia y pruebas de integración.



Las modificaciones fueron acompañadas de respaldos, controles de integridad y procedimientos de verificación.



La matriz de trazabilidad relaciona 20 requisitos, 50 criterios de aceptación y 20 protocolos de prueba.



La cobertura de planificación, la ejecución de pruebas y el cumplimiento funcional deben interpretarse por separado.



## 17. Resultados de integración comercial



Se documentaron dos compras consecutivas desde el Frontend, incluyendo pedidos confirmados, pagos simulados aprobados, consumo de reservas y disminución de cuatro unidades de inventario.



Estos resultados corresponden a los escenarios efectivamente ejecutados y no constituyen una certificación general de producción.



## 18. Documentación y evidencias



La documentación técnica se encuentra en:



[Documentación Evaluación 3](Dulce%20Hogar/docs/Evaluacion_3/)



### Línea base



- [Entorno y configuración](Dulce%20Hogar/docs/Evaluacion_3/01_Linea_Base/01_Entorno_y_Configuracion.md)

- [Datos y persistencia](Dulce%20Hogar/docs/Evaluacion_3/01_Linea_Base/02_Datos_y_Persistencia.md)

- [Procedimiento reproducible](Dulce%20Hogar/docs/Evaluacion_3/01_Linea_Base/03_Procedimiento_Reproducible.md)

- [Acta de cierre](Dulce%20Hogar/docs/Evaluacion_3/01_Linea_Base/04_Acta_Cierre_Etapa_1.md)



### Arquitectura



- [Arquitectura inicial](Dulce%20Hogar/docs/Evaluacion_3/02_Arquitectura/01_Arquitectura_Actual.md)

- [Arquitectura objetivo](Dulce%20Hogar/docs/Evaluacion_3/02_Arquitectura/02_Arquitectura_Objetivo.md)

- [Dependencias y contratos](Dulce%20Hogar/docs/Evaluacion_3/02_Arquitectura/03_Dependencias_y_Contratos.md)



### Requisitos y protocolos



- [Requisitos y criterios de aceptación](Dulce%20Hogar/docs/Evaluacion_3/03_Requisitos_y_Protocolos/01_Requisitos_y_Criterios_de_Aceptacion.md)

- [Protocolos de prueba](Dulce%20Hogar/docs/Evaluacion_3/03_Requisitos_y_Protocolos/02_Protocolos_de_Prueba.md)

- [Matriz de trazabilidad](Dulce%20Hogar/docs/Evaluacion_3/03_Requisitos_y_Protocolos/03_Matriz_de_Trazabilidad.md)



### Cierres técnicos y evidencias



- [Auth Service](Dulce%20Hogar/docs/Evaluacion_3/Auth_Service_Cierre_Tecnico.md)

- [Clients Service](Dulce%20Hogar/docs/Evaluacion_3/Clients_Service_Cierre_Tecnico.md)

- [Orders Service](Dulce%20Hogar/docs/Evaluacion_3/Orders_Service_Cierre_Tecnico.md)

- [Inventory Service](Dulce%20Hogar/docs/Evaluacion_3/04_Evidencias/01_Evidencias_Inventory_Service.md)

- [Payments Service](Dulce%20Hogar/docs/Evaluacion_3/Payments_Service_Cierre_Tecnico.md)

- [API Gateway](Dulce%20Hogar/docs/Evaluacion_3/API_Gateway_Cierre_Tecnico.md)

- [Vault](Dulce%20Hogar/docs/Evaluacion_3/Vault_Cierre_Tecnico.md)

- [Docker](Dulce%20Hogar/docs/Evaluacion_3/Docker_Cierre_Tecnico.md)

- [Frontend](Dulce%20Hogar/docs/Evaluacion_3/Frontend_Cierre_Tecnico.md)

- [Integración](Dulce%20Hogar/docs/Evaluacion_3/Integracion_Cierre_Tecnico.md)



### Documentos finales de entrega

- [Informe tecnico final - Evaluacion 3 (Word)](Dulce%20Hogar/docs/Evaluacion_3/Informe_EV3_Dulce_Hogar_v4.docx)
- [Matriz de trazabilidad - Evaluacion 3 (Excel)](Dulce%20Hogar/docs/Evaluacion_3/Matriz_Trazabilidad_EV3_Dulce_Hogar.xlsx)

## 19. Limitaciones conocidas



- Los pagos son simulados.

- Vault funciona en modo desarrollo.

- El sistema corresponde a un proyecto académico.

- GitHub Pages contiene una versión histórica del Frontend.

- Las pruebas representan los escenarios efectivamente ejecutados.

- Las evidencias parciales deben distinguirse de las validaciones completas.



## 20. Colaboración y Pull Requests



El proyecto se desarrolla mediante Git y GitHub, utilizando ramas de trabajo y Pull Requests para organizar la colaboración entre sus integrantes.



La revisión de cambios, resolución de conflictos y conservación de la trazabilidad forman parte del procedimiento de entrega.



El historial del repositorio permite identificar la evolución del proyecto y las contribuciones realizadas.

---

## Anexo A. README historico

Contenido correspondiente a la primera etapa del proyecto.

Cristóbal Álvarez
Carolina Valenzuela
Descripción del proyecto
Este repositorio contiene el desarrollo del proyecto Dulce Hogar, realizado para la asignatura Desarrollo Movil y Web.

Dulce Hogar corresponde a una propuesta de sitio web orientado a una panadería y pastelería, en el cual los usuarios pueden navegar por diferentes categorías de productos, consultar los productos disponibles y acceder al detalle de cada uno.

En la etapa actual se encuentra implementado el Frontend del proyecto, desarrollado mediante HTML, CSS, Bootstrap, JavaScript y con implementación de imágenes.

Frontend
El frontend de Dulce Hogar fue desarrollado considerando una estructura responsiva y una navegación sencilla entre las distintas secciones del sitio.

Actualmente se encuentran implementadas las siguientes páginas:

Página principal.
Catálogo de Panadería.
Catálogo de Pastelería.
Catálogo de Facturas.
Detalle de Productos.
Página de Contacto.
El frontend se encuentra disponible dentro de la carpeta:

Frontend Dulce Hogar/

Además, se incluye una copia preparada para su publicación mediante GitHub Pages dentro de:

docs/

Características implementadas
El frontend cuenta actualmente con las siguientes características:

Diseño responsiva mediante Bootstrap.
Uso de HTML para la estructura de las páginas.
Uso de CSS para la personalización visual del sitio.
Uso de JavaScript para la interacción y carga de productos.
Separación de productos por categorías.
Visualización de imágenes, nombres y precios de los productos.
Página individual para visualizar los detalles de cada producto.
Navegación entre las diferentes secciones del sitio.
Navegación mediante parámetros en la URL utilizando JavaScript.
Retorno desde el detalle de un producto hacia su catálogo correspondiente.
Página de contacto.
Barra de navegación disponible en las diferentes secciones.
Footer con información general de Dulce Hogar.
Uso de una paleta de colores definidas para mantener una identidad visual consistente. Elaboración propia de la paleta de colores.
Interacción mediante URL
Para la visualización de los productos se utiliza JavaScript junto con parámetros enviados mediante la URL.

Por ejemplo:

producto.html?id=hamburguesa-brioche

JavaScript obtiene el identificador enviado en la URL y utiliza este valor para mostrar la información correspondiente al producto seleccionado.

Esto permite reutilizar la página producto.html para mostrar diferentes productos sin necesidad de crear una página HTML independiente para cada uno.

Mapa del sitio
La navegación principal del frontend se encuentra organizada de la siguiente manera:

Inicio
│
├── Panadería
│   ├─ Catálogo de productos
│   └─ Detalle del producto -> Volver al catálogo de Panadería
│
│
├── Pastelería
│   ├─ Catálogo de productos
│   └─ Detalle del producto -> Volver al catálogo de Pastelería
│
│
├── Facturas
│   ├── Catálogo de productos
│   └── Detalle del producto -> Volver al catálogo de Facturas
|
└── Contacto


Frontend Dulce Hogar/
│
├── css/ -> Archivos de estilos
│
│
├── img/ -> Imágenes utilizadas por el sitio
│
│
├── js/ -> Archivos JavaScript
│
│
├── index.html
├── panaderia.html
├── pasteleria.html
├── bolleria.html
├── producto.html
└── contacto.html


Para la publicación mediante GitHub Pages se utiliza la carpeta:

docs/
│
├── css/
├── img/
├── js/
├── index.html
├── panaderia.html
├── pasteleria.html
├── bolleria.html
├── producto.html
└── contacto.html

