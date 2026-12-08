# Línea base del entorno y configuración

## 1. Identificación del documento

| Campo | Valor |
|---|---|
| Identificador | LB01 |
| Proyecto | Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Evaluación | Evaluación 3 |
| Versión | 1.0 |
| Fecha | 02-12-2026 |
| Rama | Cristobal |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Estado | Línea base previa a la implementación |

## 2. Objetivo

Registrar las características del entorno tecnológico, las
dependencias, la configuración, los servicios y las condiciones
de infraestructura existentes antes de implementar las mejoras
de la Evaluación 3.

Esta línea base permitirá comparar las condiciones iniciales
con los resultados finales del proyecto.

## 3. Entorno físico y sistema operativo

| Componente | Característica |
|---|---|
| Sistema operativo | Windows 11 Home Single Language |
| Versión | 10.0.26300 |
| Arquitectura | 64 bits |
| Procesador | Intel Core i7-1255U de 12.ª generación |
| Núcleos físicos | 10 |
| Procesadores lógicos | 12 |
| Memoria RAM reconocida | 11,68 GiB |
| Entorno Docker | Linux x86_64 |
| CPU disponibles para Docker | 12 |
| Memoria disponible para Docker | 5,63 GiB |
| Virtualización | WSL 2 |

Estas características corresponden al equipo Windows 11 utilizado
para establecer la línea base. No representan necesariamente
las características del equipo alternativo con Windows 10.

## 4. Versiones tecnológicas

| Tecnología | Versión |
|---|---|
| PowerShell | 5.1.26100.9818 |
| Git | 2.56.1.windows.1 |
| Python local | 3.12.0 |
| Python en contenedores | 3.12.16 |
| Docker Engine | 29.9.3 |
| Docker Compose | 5.7.1 |
| Visual Studio Code | 1.148.0 |
| HashiCorp Vault | 2.2.2 |
| PostgreSQL | 16.16 |
| SQLite en servicios examinados | 3.46.1 |
| NGINX | 1.31.10 |

Python local se encuentra disponible mediante el comando:

    py -3.12

El comando python presenta una incidencia relacionada con el
alias de ejecución de Windows. Esta condición no impide
utilizar Python mediante su lanzador.

## 5. Dependencias del backend

| Dependencia | Versión declarada |
|---|---|
| fastapi | 0.141.1 |
| uvicorn[standard] | 0.53.0 |
| sqlalchemy | 2.1.8 |
| strawberry-graphql | 0.341.2 |
| graphql-core | 3.3.2 |
| httpx | 0.28.1 |
| PyJWT | 2.15.1 |
| pwdlib | 0.3.1 |
| argon2-cffi | 25.1.0 |
| grpcio | 1.85.1 |
| protobuf | 7.36.2 |
| pydantic | 2.13.5 |
| email-validator | 2.3.0 |
| psutil | 7.2.2 |
| psycopg[binary] | >=3.2,<4 |

Se verificaron las 15 dependencias directas en los seis
contenedores Python.

Resultados:

- Dependencias directas verificadas: 90/90.
- Contenedores con pip check exitoso: 6/6.
- Copias de requirements.txt coincidentes: 6/6.
- Versión instalada de psycopg: 3.3.9.
- Versión instalada de psycopg-binary: 3.3.9.

Estas verificaciones no constituyen un inventario completo de
dependencias transitivas ni garantizan una reconstrucción
idéntica de las imágenes.

## 6. Servicios y contenedores

| Servicio | Tecnología | Puerto interno | Puerto publicado |
|---|---|---:|---:|
| Frontend | NGINX | 80 | 8080 |
| API Gateway | FastAPI / GraphQL | 8000 | 8100 |
| Auth | FastAPI | 8001 | 8101 |
| Inventory | FastAPI | 9001 | 9101 |
| Orders | FastAPI | 9002 | 9102 |
| Clients | FastAPI | 9003 | 9103 |
| Payments | FastAPI | 9004 | 9104 |
| PostgreSQL | PostgreSQL | 5432 | No publicado |
| Inventory gRPC | gRPC | 50051 | No publicado |
| Vault | HashiCorp Vault | 8200 | Anfitrión |

Inventory REST y gRPC pertenecen al mismo contenedor.
Vault se ejecuta fuera de Docker Compose.

Docker Compose administra ocho contenedores.

## 7. Imágenes Docker

| Servicio | Identificador abreviado |
|---|---|
| Auth | df1513405306 |
| Clients | dcf4b76bc331 |
| Gateway | 2e6ef08250de |
| Inventory | d8c598820ef8 |
| Orders | c5b1fde762b5 |
| Payments | 915cf3ca25fb |
| PostgreSQL | f2f98726820d |
| Frontend en ejecución | 9f83d50b74a5 |
| Frontend etiquetado localmente | 42b3280136a6 |

### INC-LB-01: Imagen del frontend

La imagen utilizada por el contenedor frontend en ejecución
no coincide con la imagen etiquetada localmente.

La inspección de la imagen activa no pudo completarse mediante
docker image inspect.

No obstante:

- NGINX superó la comprobación de configuración.
- El frontend respondió con HTTP 200.
- El contenedor permaneció operativo.

Impacto: reproducibilidad de la imagen.
Prioridad propuesta: media.
Estado: pendiente de corrección controlada.

La causa exacta no ha sido determinada.

## 8. Archivos de configuración

| Archivo | SHA-256 |
|---|---|
| docker-compose.yml | 5D23B7F6106E519A57A17E16D368216B328A5F7D300EA9DD4F78CE1633404F18 |
| Dockerfile backend | 542AE54B913C67C33AE171D4B45557936AD113184FA4B8EBE399E404AB12BB78 |
| .dockerignore | F328DA542AB182E87DC523CA0E4380312E118D68807F110F301FB2C23E0F5E6D |
| requirements.txt | 8CDD0FE6A22FEFC71485AE5399CF269DD1365B2A4BF0678F4C949C0310987B78 |
| auth-policy.hcl | 9332A22D68D770FE057F58BC84A9AF6ED3259C16509FC19F55F95A9565B3EB3B |
| gateway-policy.hcl | 9332A22D68D770FE057F58BC84A9AF6ED3259C16509FC19F55F95A9565B3EB3B |
| services/inventory/start.sh | 5E5339F6D91E7D0AE5786D8BFDC3DBC4F30681C239D0427EB9F7C9D2F8AC2EA5 |
| Dockerfile frontend | DB9A887F53CA53BC5B1DD1D713C07CB78CC0AFF50A300E0CA5EA3805B444FC27 |

Resultados:

- Archivos existentes: 8/8.
- Hashes coincidentes entre verificaciones: 8/8.
- Validación Docker Compose: código de salida 0.
- Cambios inesperados detectados: 0.

## 9. Dependencias entre contenedores

| Servicio | Dependencias declaradas |
|---|---|
| Auth | Ninguna |
| Inventory | Ninguna |
| Clients | Ninguna |
| Gateway | Auth, Inventory, Orders y Clients |
| Orders | PostgreSQL |
| Payments | Orders |
| Frontend | Gateway |
| PostgreSQL | Ninguna |

Se identificaron siete relaciones de dependencia declaradas.

PostgreSQL dispone de una comprobación de salud explícita.

Las dependencias declaradas no garantizan por sí mismas
la disponibilidad funcional de todos los servicios.

## 10. Variables de entorno

### Variables requeridas en el anfitrión

- VAULT_ADDR
- VAULT_TOKEN
- ORDERS_INTERNAL_SECRET
- CLIENTS_INTERNAL_SECRET
- PAYMENTS_INTERNAL_SECRET
- POSTGRES_PASSWORD

### Distribución por servicio

| Servicio | Variables examinadas |
|---|---|
| Auth | VAULT_ADDR, VAULT_TOKEN |
| Gateway | VAULT_ADDR, VAULT_TOKEN, ORDERS_URL, INVENTORY_URL, CLIENTS_URL, ORDERS_INTERNAL_SECRET, CLIENTS_INTERNAL_SECRET |
| Orders | CLIENTS_URL, CLIENTS_INTERNAL_SECRET, ORDERS_INTERNAL_SECRET, PAYMENTS_INTERNAL_SECRET, GRPC_INVENTORY_URL, DATABASE_URL |
| Clients | CLIENTS_INTERNAL_SECRET |
| Payments | ORDERS_URL, ORDERS_INTERNAL_SECRET, PAYMENTS_INTERNAL_SECRET |
| PostgreSQL | POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD |

Resultados:

- Variables locales definidas y no vacías: 6/6.
- Variables examinadas en contenedores: 22/22.
- Correspondencias verificadas de credenciales: 11/11.
- Acceso autorizado al secreto JWT desde Auth y Gateway: 2/2.
- Conexión efectiva Orders a PostgreSQL: correcta.

No se almacenan valores de secretos, contraseñas ni tokens
en este documento.

## 11. Configuración de Vault

| Propiedad | Condición inicial |
|---|---|
| Modo | Desarrollo |
| Almacenamiento | inmem |
| Inicializado | Sí |
| Sellado | No |
| Alta disponibilidad | No |
| Ruta KV | secret/auth |
| Clave JWT | jwt_secret_key |
| Políticas | auth-policy y gateway-policy |

Auth y Gateway pueden acceder al secreto requerido.

Las políticas actuales comparten permisos de lectura sobre
la misma ruta y utilizan un token compartido.

La disponibilidad del secreto fue comprobada, pero no se
acredita una separación granular de privilegios.

Vault en modo desarrollo no conserva su configuración al
detenerse. Es necesario recrear secretos, políticas y tokens.

## 12. Configuración de red

| Propiedad | Valor observado |
|---|---|
| Red | backenddulcehogar_default |
| Controlador | bridge |
| Alcance | local |
| Subred | 172.18.0.0/16 |
| Gateway de red | 172.18.0.1 |
| Internal | False |
| IPv6 | Deshabilitado |
| Contenedores conectados | 8 |

### Direcciones observadas

| Servicio | Dirección IPv4 |
|---|---|
| Auth | 172.18.0.2 |
| PostgreSQL | 172.18.0.3 |
| Inventory | 172.18.0.4 |
| Clients | 172.18.0.5 |
| Orders | 172.18.0.6 |
| Payments | 172.18.0.7 |
| Gateway | 172.18.0.8 |
| Frontend | 172.18.0.9 |

Estas direcciones son dinámicas y no deben utilizarse como
configuración permanente.

La comunicación debe emplear los nombres de servicio
proporcionados por Docker DNS.

## 13. Conectividad entre componentes

| Origen | Destino | Puerto | DNS | TCP |
|---|---|---:|---|---|
| Gateway | Inventory | 9001 | Correcto | Correcto |
| Gateway | Orders | 9002 | Correcto | Correcto |
| Gateway | Clients | 9003 | Correcto | Correcto |
| Gateway | Vault | 8200 | Correcto | Correcto |
| Orders | Inventory gRPC | 50051 | Correcto | Correcto |
| Orders | Clients | 9003 | Correcto | Correcto |
| Orders | PostgreSQL | 5432 | Correcto | Correcto |
| Payments | Orders | 9002 | Correcto | Correcto |
| Auth | Vault | 8200 | Correcto | Correcto |

Resultados:

- Resolución DNS: 9/9.
- Conectividad TCP: 9/9.

Estas comprobaciones acreditan conectividad de transporte,
pero no el funcionamiento comercial de las operaciones.

## 14. Seguridad y aislamiento de red

| ID | Hallazgo | Clasificación |
|---|---|---|
| RED-H01 | Todos los contenedores comparten una red | Limitación |
| RED-H02 | Cinco microservicios publican puertos directamente | Brecha |
| RED-H03 | PostgreSQL no publica su puerto | Favorable |
| RED-H04 | No existe segmentación mediante redes diferenciadas | Brecha |
| RED-H05 | Comunicaciones HTTP internas sin TLS | Brecha |
| RED-H06 | Red Docker configurada con Internal=False | Limitación |
| RED-H07 | Puerto gRPC no publicado en el anfitrión | Favorable |
| RED-H08 | Puertos publicados en todas las interfaces del anfitrión | Brecha |
| RED-H09 | Configuración gRPC mediante canales inseguros | Brecha |
| RED-H10 | Conexión Orders a PostgreSQL sin TLS | Brecha |

Resumen:

- Hallazgos favorables: 2.
- Limitaciones: 2.
- Brechas identificadas: 6.

La publicación de puertos no demuestra por sí misma que
los servicios sean accesibles desde Internet.

La configuración objetivo deberá reducir la exposición
innecesaria y evaluar mecanismos de aislamiento y cifrado.

## 15. Verificación de comunicaciones cifradas

Se identificaron siete conexiones configuradas mediante HTTP.

La inspección del código gRPC mostró el uso de:

- add_insecure_port
- insecure_channel

PostgreSQL presentó:

- ssl = off.
- Conexión observada desde Orders sin TLS.

No se acredita cifrado en las nueve conexiones examinadas.

La evaluación no constituye una auditoría exhaustiva de
seguridad de toda la infraestructura.

## 16. Verificación final del entorno

Fecha: 02-12-2026 21:50:03 UTC-3.

| Comprobación | Resultado |
|---|---|
| Rama Git | Cristobal |
| Commit | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Configuración Docker Compose | Correcta |
| Contenedores en ejecución | 8/8 |
| PostgreSQL | Healthy |
| Vault | Inicializado y desbloqueado |
| Frontend | HTTP 200 |
| Cambios de código rastreado | Ninguno |
| Documentos de arquitectura existentes | 3 |

La versión local de la referencia origin/Cristobal coincidía
con HEAD. No se realizó una nueva consulta remota.

## 17. Limitaciones y pendientes

- No se realizó una reconstrucción completa desde cero.
- No existe un inventario bloqueado de todas las dependencias.
- La imagen activa del frontend requiere revisión.
- Vault utiliza almacenamiento temporal.
- El aislamiento de red es insuficiente.
- No se acredita TLS en las comunicaciones examinadas.
- La disponibilidad técnica no demuestra integración funcional.
- Los resultados corresponden al equipo Windows 11 examinado.

## 18. Relación con otros documentos

- [Arquitectura actual](../02_Arquitectura/01_Arquitectura_Actual.md)
- [Arquitectura objetivo](../02_Arquitectura/02_Arquitectura_Objetivo.md)
- [Dependencias y contratos](../02_Arquitectura/03_Dependencias_y_Contratos.md)
- [Datos y persistencia](02_Datos_y_Persistencia.md)
- [Procedimiento reproducible](03_Procedimiento_Reproducible.md)

Los dos últimos documentos forman parte de la consolidación
de la línea base.

## 19. Conclusión

El entorno presenta una base tecnológica operativa y
dependencias directas verificadas.

Se dispone de ocho contenedores en ejecución, acceso a Vault,
conectividad entre componentes y persistencia disponible.

Sin embargo, permanecen brechas relacionadas con la seguridad,
la segmentación, el cifrado y la reproducibilidad de imágenes.

Estas condiciones constituyen el punto de partida para
implementar y evaluar las mejoras de la Evaluación 3.

La disponibilidad de la infraestructura no equivale a una
validación integral de los recorridos funcionales.
