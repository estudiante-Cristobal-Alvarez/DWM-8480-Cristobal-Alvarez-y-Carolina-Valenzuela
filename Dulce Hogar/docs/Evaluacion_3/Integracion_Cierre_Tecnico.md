# Dulce Hogar - Cierre tecnico de integracion

## 1. Identificacion

- Asignatura: Desarrollo Web y Movil (DWM-8480).
- Evaluacion: 3.
- Proyecto: Dulce Hogar.
- Rama de trabajo: Cristobal.
- Linea base: 33301e662654f7bb64f3dcfe41022ae8aca4e219.
- Procedimiento de cierre: 176.3.3.3.

## 2. Objetivo

Documentar la integracion del Frontend con el Backend,
el despliegue de los componentes y la comprobacion
del flujo comercial con persistencia efectiva.

## 3. Arquitectura integrada

El Frontend utiliza HTML, CSS, Bootstrap y JavaScript.
El API Gateway expone operaciones GraphQL y coordina
las solicitudes hacia los microservicios.

Auth Service administra el registro y autenticacion.
Clients Service administra los clientes comerciales.
Inventory Service administra productos, stock y reservas.
Orders Service administra pedidos y operaciones persistentes.
Payments Service administra pagos simulados.

Vault proporciona secretos utilizados por Auth y Gateway.
Docker Compose coordina los servicios desplegados.

## 4. Comunicaciones

| Componente | Puerto local |
|---|---:|
| Frontend | 8080 |
| API Gateway | 8100 |
| Auth Service | 8101 |
| Inventory Service | 9101 |
| Orders Service | 9102 |
| Clients Service | 9103 |
| Payments Service | 9104 |
| Vault | 8200 |

PostgreSQL opera dentro de la red Docker.
El navegador no necesita conocer los secretos internos.

## 5. Autenticacion

El Frontend realiza el registro y el inicio de sesion
mediante Auth Service.

El JWT identifica al usuario y contiene las declaraciones
necesarias para las operaciones comerciales.

El Gateway valida las credenciales antes de permitir
el acceso a operaciones protegidas.

La sesion del navegador utiliza sessionStorage.
La validacion criptografica corresponde al Backend.

## 6. Catalogo

El Frontend consulta el catalogo mediante GraphQL.

El Backend proporciona precios, disponibilidad y stock.
Los metadatos visuales se conservan en el Frontend.

Existen 45 productos registrados en Inventory:
43 correspondientes al catalogo integrado y dos
registros historicos conservados.

La correspondencia GraphQL-Inventory fue comprobada
para los 45 productos.

## 7. Flujo comercial

1. El cliente inicia sesion.
2. Consulta productos y disponibilidad.
3. Agrega productos al carrito.
4. Selecciona el metodo de pago.
5. El Frontend solicita la creacion del pedido.
6. El Gateway identifica al cliente comercial.
7. Orders coordina la reserva de inventario.
8. Payments procesa el pago simulado.
9. Orders confirma el estado comercial.
10. Inventory consume la reserva correspondiente.
11. El Frontend presenta el resultado de la compra.

Las operaciones GraphQL incorporadas incluyen
crearPedido y procesarPago.

## 8. Persistencia efectiva

| Servicio | Motor efectivo |
|---|---|
| Auth | SQLite |
| Clients | SQLite |
| Orders | PostgreSQL |
| Payments | SQLite |
| Inventory | SQLite |

La base SQLite historica de Orders no representa
la persistencia efectiva del servicio desplegado.

## 9. Despliegue final

El comando 176.1 preparo y verifico 76 respaldos.

El comando 176.2 desplego selectivamente Auth,
Gateway y Frontend.

Tres contenedores fueron reemplazados y cinco
permanecieron sin intervencion.

Los ocho contenedores finalizaron en estado healthy.

Se conservaron las bases SQLite y PostgreSQL evaluadas.

## 10. Compras desde el navegador

Se realizaron dos compras de prueba.

| Campo | Compra 1 | Compra 2 |
|---|---|---|
| Pedido | 8 | 9 |
| Pago | 5 | 6 |
| Producto | Hamburguesa Brioche | Hamburguesa Brioche |
| Cantidad | 2 | 2 |
| Precio unitario CLP | 3690 | 3690 |
| Total CLP | 7380 | 7380 |
| Metodo | transferencia | transferencia |
| Pedido | confirmado | confirmado |
| Pago | aprobado | aprobado |
| Reserva | consumida | consumida |

Monto total simulado: 14760 CLP.

No se realizaron transferencias bancarias reales.

## 11. Inventario posterior

| Indicador | Antes | Despues |
|---|---:|---:|
| Stock producto 3 | 20 | 16 |
| Stock global disponible | 860 | 856 |
| Productos registrados | 45 | 45 |
| Reservas activas | 0 | 0 |

Las cuatro unidades compradas fueron descontadas.
Las dos reservas asociadas quedaron consumidas.

## 12. Seguridad del entorno desplegado

El comando 176.3.3.2 verifico:

- Acceso publico al catalogo.
- Rechazo de consultas anonimas de pedidos.
- Rechazo de mutaciones de prueba sin credenciales validas.
- Rechazo de solicitudes con tokens invalidos.
- Ocho rechazos HTTP 403 en cuatro endpoints internos.
- Conservacion de los datos persistentes evaluados.

Las 13 solicitudes GraphQL protegidas probadas
devolvieron errores sin resultado valido de la operacion.

Las mutaciones utilizaron argumentos invalidos.
Por tanto, su rechazo no demuestra independientemente
que la autenticacion fuera la causa exclusiva.

## 13. Idempotencia y recuperacion

El comando 175.3.2.2 ejecuto 29 escenarios aislados,
con 129 solicitudes HTTP simuladas.

Las pruebas incluyeron idempotencia de Orders,
recuperacion de Payments y compra completa simulada.

Las dos compras realizadas desde el navegador
presentaron claves de idempotencia distintas,
operaciones independientes y pagos asociados unicos.

La repeticion autenticada de un pedido o pago contra
el entorno desplegado no fue ejecutada en el
comando 176.3.3.2.

Tampoco se ejecuto una prueba de acceso entre dos
clientes autenticados en dicho procedimiento.

Las pruebas simuladas no sustituyen completamente
las pruebas integradas contra servicios reales.

## 14. Incidencias de integracion

### INC-INT-01

La inspeccion inicial utilizaba una base SQLite
historica de Orders.

El comando 176.3.3.1.1 confirmo que PostgreSQL
es el motor efectivo del servicio desplegado.

La validacion posterior utilizo el motor correcto.

Estado: resuelta en el alcance de integracion.

### INC-INT-02

El criterio inicial esperaba 45 productos en un
manifiesto que registraba 43 productos integrados.

Se corrigio el criterio y se comprobaron por separado
los dos registros historicos.

El comando 176.3.3.1.2.2 aprobo 353/353 comprobaciones.

Estado: cerrada.

## 15. Integridad operativa

La ultima validacion de seguridad registro:

- Cinco conjuntos de datos persistentes conservados.
- 69 archivos protegidos conservados.
- Ocho contenedores conservados.
- Git, HEAD y rama sin modificaciones.
- Vault operativo.
- Frontend disponible mediante HTTP 200.

Estos resultados corresponden al procedimiento
176.3.3.2 y no constituyen una auditoria continua.

## 16. Evidencias seleccionadas

| Comando | Comprobaciones aprobadas |
|---|---:|
| 175.3.2.2 | 44/44 |
| 176.1 | 382/382 |
| 176.2 | 473/473 |
| 176.3.1 | 145/145 |
| 176.3.3.1.1 | 53/53 |
| 176.3.3.1.2.2 | 353/353 |
| 176.3.3.2 | 159/159 |
| Total seleccionado | 1609/1609 |

El total incluye comprobaciones PowerShell y Python
del comando 175.3.2.2.

No representa el historial completo de pruebas,
fallos, interrupciones o incidencias de la Evaluacion 3.

## 17. Limitaciones

- Vault funciona en modo desarrollo no persistente.
- Los pagos corresponden a una simulacion academica.
- La restauracion efectiva de respaldos no fue probada.
- No se acredita una auditoria integral de seguridad.
- La repeticion autenticada en despliegue queda sin probar.
- El aislamiento entre clientes autenticados en despliegue
  queda sin probar en esta ultima validacion.
- La recuperacion del carrito utiliza una estrategia
  conservadora que no garantiza atomicidad completa.
- No se acredita resistencia integral a concurrencia
  entre multiples pestanas del navegador.

## 18. Conclusion

La integracion Frontend-Backend fue demostrada mediante
dos compras ejecutadas desde el navegador y verificadas
posteriormente en las bases de datos correspondientes.

Se comprobo la persistencia de pedidos y pagos,
el consumo de reservas, la actualizacion del stock
y la correspondencia del catalogo mediante GraphQL.

La integracion se considera validada dentro del
alcance academico y de las pruebas documentadas,
manteniendo explicitas las limitaciones identificadas.

## 19. Registro de evidencias y huellas SHA256

### Comando 175.3.2.2

- Archivo: DulceHogar_Comando_175_3_2_2_20261208_012151_852.txt
- SHA256: D84F75F99A5E033C9F9C05C09F56DAA58B2B496D6180D887DF2E33FEA474BE33

### Comando 176.1

- Archivo: DulceHogar_Comando_176_1_20261208_012459_141.txt
- SHA256: 620F128E1AE2F802506CAC6FA2390A36088C69A9045B906CF61E940631ACE042

### Comando 176.2

- Archivo: DulceHogar_Comando_176_2_20261208_012840_439.txt
- SHA256: 68992B53202A0303679E4CAE2253B5B9308B9B976D95C0DE22420CFB7908DB79

### Comando 176.3.1

- Archivo: DulceHogar_Comando_176_3_1_20261208_013148_758.txt
- SHA256: E55D61CB6E23AB17F7E9B966EC2B273AB1836D648D876BFDE257C111A34FA1E0

### Comando 176.3.3.1.1

- Archivo: DulceHogar_Comando_176_3_3_1_1_20261208_015206_780.txt
- SHA256: B47F34FFF21E23A38B48DC6626A3A37E9ECC1ED5EA26D1C83A2EFA7FFD718D98

### Comando 176.3.3.1.2.2

- Archivo: DulceHogar_Comando_176_3_3_1_2_2_20261208_015913_684.txt
- SHA256: A3C29132C307BEC22B80D0915B228D22B82C6932403BDB44E58D4931B07850AD

### Comando 176.3.3.2

- Archivo: DulceHogar_Comando_176_3_3_2_20261208_020151_768.txt
- SHA256: 8BD9BEB520DECF68CA9A5BEC6F4066A0FC1E20010DDE98D46303AE0949C3FB8B

## 20. Fecha de consolidacion

2026-12-08 02:04:51
