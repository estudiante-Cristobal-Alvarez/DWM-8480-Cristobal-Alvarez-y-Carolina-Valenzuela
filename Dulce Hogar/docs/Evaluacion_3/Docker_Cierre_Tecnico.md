# Docker - Cierre tecnico

**Proyecto:** Dulce Hogar
**Asignatura:** Desarrollo Web y Movil (DWM-8480)
**Evaluacion:** 3
**Fecha:** 7 de diciembre de 2026
**Rama:** Cristobal
**Linea base:** 33301e662654f7bb64f3dcfe41022ae8aca4e219

## 1. Objetivo

Documentar el diagnostico, las correcciones, el despliegue
y la validacion de la infraestructura Docker de Dulce Hogar.

El cierre se limita al alcance tecnico de la Evaluacion 3.
No constituye una certificacion de seguridad para produccion.

## 2. Entorno de trabajo

- Windows 11 Home Single Language de 64 bits.
- Windows PowerShell 5.1.
- Docker Desktop, contexto desktop-linux.
- Docker Engine 29.9.3.
- Docker Compose 5.7.1.
- Vault externo en modo desarrollo.

Las versiones corresponden al entorno registrado durante
las pruebas. Deben verificarse al reproducir el proyecto
en otro equipo, incluido Windows 10.

## 3. Arquitectura de contenedores

La infraestructura comprende ocho contenedores administrados
mediante Docker Compose y un proceso externo de Vault.

| Componente | Responsabilidad |
|---|---|
| Frontend | Interfaz web publicada mediante Nginx |
| API Gateway | Entrada HTTP y GraphQL |
| Auth | Autenticacion y emision de JWT |
| Inventory | Inventario mediante HTTP y gRPC |
| Orders | Gestion y coordinacion de pedidos |
| Clients | Gestion de clientes |
| Payments | Gestion de pagos |
| PostgreSQL | Persistencia relacional |
| Vault | Gestion externa de secretos |

El Gateway centraliza el acceso a las funcionalidades
del backend segun los contratos implementados.

## 4. Situacion anterior

El diagnostico inicial identifico:

- Puertos publicados en interfaces externas.
- Ausencia de healthchecks en siete servicios.
- Dockerfile publicado dentro del contenido de Nginx.
- Cuatro bases SQLite redundantes dentro de Inventory.
- Procesos ejecutados como root.
- Una base SQLite historica de Orders que debia conservarse.
- Imagen historica exacta de Frontend no disponible.

La imagen historica de Frontend requirio preparar una
alternativa de recuperacion.

## 5. Situacion posterior

| Aspecto | Antes | Despues |
|---|---|---|
| Puertos | Interfaces externas | Loopback |
| Healthchecks | Ausentes | Siete saludables |
| Dockerfile Frontend | Publicado | No publicado |
| SQLite redundantes | Cuatro | Cero en Inventory operativo |
| SQLite persistentes | Cinco | Cinco conservadas |
| Procesos root | Presentes | Mejora diferida |

Se construyeron imagenes candidatas de Frontend e Inventory.

El despliegue definitivo recreo siete servicios sin
reconstruir nuevamente sus imagenes.

PostgreSQL y Vault conservaron sus identidades operativas.

## 6. Puertos y comunicaciones

| Servicio | Puerto local | Puerto interno HTTP |
|---|---:|---:|
| Auth | 8101 | 8001 |
| Gateway | 8100 | 8000 |
| Inventory | 9101 | 9001 |
| Orders | 9102 | 9002 |
| Clients | 9103 | 9003 |
| Payments | 9104 | 9004 |
| Frontend | 8080 | 80 |
| PostgreSQL | No publicado | 5432 |

Los puertos publicados fueron restringidos a 127.0.0.1.

Inventory dispone tambien de gRPC mediante el puerto
interno 50051.

Vault utiliza el puerto 8200 del anfitrion.

## 7. Archivos de configuracion

Archivos existentes involucrados en las correcciones:

- Backend Dulce Hogar/docker-compose.yml
- Frontend Dulce Hogar/Dockerfile

El archivo .dockerignore del backend contiene exclusiones
para bases SQLite y archivos auxiliares.

La ubicacion correcta de API Gateway dentro del backend
es services/gateway.

No se crean archivos funcionales durante este cierre.

## 8. Seguridad

La restriccion de puertos a loopback reduce la exposicion
directa a otros equipos de la red.

No sustituye los mecanismos de autenticacion, autorizacion
y proteccion interna de los microservicios.

Auth y Gateway utilizan Vault para acceder a secretos
segun las politicas configuradas.

Los valores de tokens, claves JWT y contrasenas no se
reproducen en este documento.

La ejecucion de procesos como root permanece como mejora
diferida y no debe interpretarse como resuelta.

## 9. Persistencia

Se verifico la conservacion de cinco bases SQLite:

- Auth.
- Inventory.
- Orders historica.
- Clients.
- Payments.

Las cinco conservaron sus huellas logicas durante el
despliegue definitivo.

Las cuatro copias redundantes de Inventory fueron
identificadas y excluidas de la imagen candidata.

PostgreSQL conservo su contenedor y montaje.

La base SQLite historica de Orders no fue eliminada.

No se realizo una comparacion logica completa de PostgreSQL
ni una restauracion real de sus respaldos en este cierre.

## 10. Respaldos y recuperacion

Se registraron trece archivos de respaldo:

- Nueve respaldos SQLite.
- Un respaldo SQL de PostgreSQL.
- Dos copias de configuracion.
- Un manifiesto de integridad.

El manifiesto registra las referencias y huellas necesarias
para comprobar los respaldos.

La imagen anterior de Inventory permanece disponible como
respaldo local, pero contiene copias redundantes de datos.

No debe publicarse ni distribuirse dicha imagen.

Frontend dispone de una imagen alternativa de recuperacion.
Esta alternativa no equivale a recuperar la imagen historica
exacta que dejo de estar disponible.

## 11. Imagenes candidatas

### Frontend

sha256:49ec8300ac06b1d546702ec9e4ab1b5f0b6641b6faf8f590d075e87e76c7d79a

### Inventory

sha256:c4df1df09adf513f99c0269dc4d4c5611dc199f0363a61bfb22257c140fd8935

Las imagenes fueron preparadas antes del despliegue.

La imagen candidata de Inventory excluye las cuatro bases
SQLite redundantes identificadas.

Las comprobaciones de fuentes locales no constituyen una
demostracion de equivalencia semantica completa respecto
de todas las versiones historicas de las imagenes.

## 12. Despliegue definitivo

El despliegue recreo los siete contenedores de aplicacion,
sin recrear PostgreSQL ni reiniciar Vault.

| Indicador | Resultado |
|---|---:|
| Contenedores recreados | 7/7 |
| Healthchecks saludables | 7/7 |
| SQLite persistentes conservadas | 5/5 |
| SQLite redundantes ausentes | 4/4 |
| Servicios HTTP validados | 7/7 |
| Archivos protegidos conservados | 119/119 |
| Respaldos conservados | 13/13 |

Resultado historico: 421/422 comprobaciones aprobadas.

Comprobaciones fallidas: 1.
Interrupciones: 0.

La comprobacion fallida correspondio al inventario de
archivos publicados por Frontend.

## 13. Validacion complementaria Frontend

Resultado historico: 101/102 comprobaciones aprobadas.

Comprobaciones fallidas: 1.
Interrupciones: 0.

| Indicador | Resultado |
|---|---:|
| Archivos propios esperados | 61 |
| Archivos identicos mediante SHA256 | 61 |
| Archivos ausentes | 0 |
| Archivos esperados modificados | 0 |
| Archivos adicionales | 1 |
| Total de archivos publicados | 62 |

El Dockerfile no se encuentra publicado.

El unico archivo adicional identificado fue 50x.html.

## 14. Aceptacion tecnica INC-DCK-08

El archivo 50x.html presenta contenido compatible con una
pagina de error de Nginx.

SHA256 registrado:

876766B4E80133FD490603E073D3567425B88794828A9292104244C9E40875ED

Se acepta como excepcion justificada al inventario de
archivos propios de Dulce Hogar.

No se solicita eliminarlo ni reconstruir la imagen.

No se verifico independientemente su procedencia exacta
respecto de la imagen base de Nginx ni la configuracion
de la directiva error_page.

Los resultados historicos 421/422 y 101/102 permanecen
sin modificaciones.

La aceptacion documental no convierte las comprobaciones
fallidas en comprobaciones ejecutadas satisfactoriamente.

## 15. Clasificacion de hallazgos

| Identificador | Hallazgo | Estado |
|---|---|---|
| DCK-G01 | Procesos root | Diferido |
| DCK-G02 | Exposicion de puertos | Validado en operacion |
| DCK-G03 | Ausencia de healthchecks | Validado en operacion |
| DCK-G04 | Archivos innecesarios | Validado con excepcion |
| DCK-G05 | SQLite redundantes | Validado en operacion |

Observaciones conservadas:

- OBS-DCK-01: montaje SQLite historico de Orders.
- OBS-DCK-02: exclusiones del backend.
- OBS-DCK-03: politicas de reinicio como mejora diferida.

## 16. Registro de incidencias

| Incidencia | Resolucion |
|---|---|
| INC-DCK-01 | Recuperacion alternativa de Frontend |
| INC-DCK-02 | Falsos negativos subsanados |
| INC-DCK-03 | Criterio de imagen original corregido |
| INC-DCK-04 | Imagen candidata identificada |
| INC-DCK-05 | Inspeccion Docker recuperada |
| INC-DCK-06 | Ruta Gateway corregida |
| INC-DCK-07 | Referencias de evidencias corregidas |
| INC-DCK-08 | Excepcion de inventario documentada |

Se conservan los resultados fallidos y las interrupciones
historicas para mantener la trazabilidad del procedimiento.

## 17. Reproduccion del entorno

1. Verificar Docker Desktop y Docker Compose.
2. Abrir el directorio Backend Dulce Hogar.
3. Iniciar Vault cuando corresponda.
4. Reconfigurar secretos, politicas y tokens de Vault.
5. Configurar las variables requeridas por Compose.
6. Verificar las imagenes y montajes disponibles.
7. Iniciar los servicios segun el procedimiento autorizado.
8. Consultar el estado de los contenedores.
9. Verificar healthchecks y endpoints HTTP.
10. Comprobar el catalogo GraphQL.

Comandos de consulta:

    docker version
    docker compose version
    docker compose config --services
    docker compose ps

Vault en modo desarrollo no conserva su almacenamiento
tras reiniciarse.

No utilizar docker compose down -v como parte de la
reproduccion ordinaria.

Los comandos anteriores son de consulta y no constituyen
por si solos un procedimiento completo de instalacion.

## 18. Limitaciones tecnicas

- El entorno no esta certificado para produccion.
- Vault permanece en modo desarrollo.
- Los procesos root requieren mejoras posteriores.
- No se comprobo una restauracion real de PostgreSQL.
- No se recupero la imagen historica exacta de Frontend.
- La imagen historica de Inventory contiene datos redundantes.
- No se inspecciono completamente STDERR del despliegue.
- Los healthchecks no sustituyen las pruebas comerciales.
- La integracion completa frontend-backend sigue pendiente.
- Las evidencias y respaldos locales deben conservarse
  de manera segura.

## 19. Evidencias verificadas

Las evidencias siguientes fueron recuperadas y verificadas
mediante SHA256 durante los comandos 170.1 y 170.2.

| Actividad | Archivo | SHA256 |
|---|---|---|
| Diagnostico_168 | DulceHogar_Comando_168_20261207_221439_119.txt | 1251BB03CBD9ABA4E13E3C951B0D9FA41B0217B3FD8F99B427D5BB9C23F48725 |
| Diagnostico_168_1 | DulceHogar_Comando_168_1_20261207_221753_773.txt | 9E840E05A719F03CDDC7678CD2DFB44086C268470E78BC1CCB320DDB8ED885F3 |
| Correcciones_Locales | DulceHogar_Comando_169_2_1_1_20261207_222726_125.txt | 02A8FFDB893F3314E02A880381A59273FF1B89E39F25B468DFFDDAFC4775BBA2 |
| Respaldos_Previos | DulceHogar_Comando_169_2_2_1_1_20261207_223429_670.txt | 4B1B7A7494D30AC7C77B46AF59D5E06545ECF10FB332C856B5DF2332BB57D105 |
| Persistencia | DulceHogar_Comando_169_2_2_1_2_20261207_223901_456.txt | 52BD39BD2A6AF1192802C59666CEDAD2FFC855583F0D8254C1440B4D3980C758 |
| Imagen_Inventory | DulceHogar_Comando_169_2_2_2_1_20261207_225932_190.txt | BAA3BE802BB765D95AA4E5943A8A21593F67E9A86457392E35AADC6A8BCE8F60 |
| Motor_Docker | DulceHogar_Comando_169_2_2_2_3_20261207_231038_780.txt | 727090D2795055A792D84EA0BBA5E671235B3B984228202ADAD232CF851DAD6B |
| Validacion_Previa | DulceHogar_Comando_169_2_2_2_4_1_1_20261207_231712_795.txt | 94BA46DBAFDCE8E38E313444BA94C5A4D2E62ADF8892F7AA2CDC9D5C3F1FE17A |
| Despliegue | DulceHogar_Comando_169_2_2_4_2_1_20261207_232428_358.txt | AEBC821108079726C746A9C6D09429B9052ED8E8FC865533B15D44538A7630D9 |
| Frontend_Final | DulceHogar_Comando_169_2_2_4_2_2_20261207_232740_027.txt | 193B7A412A01F9F2C0E3521D45803D9C3209011DD6C19DEC9D65D70AFB80215F |
| Validacion_170_1 | DulceHogar_Comando_170_1_20261207_233222_890.txt | 840AE96A81906D198743A549960EEF2804E191BA04EE4AA68F3AF89D2E8A57EC |

## 20. Validacion previa al cierre

El comando 170.1 registro:

- Comprobaciones aprobadas: 180/180.
- Comprobaciones fallidas: 0.
- Interrupciones: 0.
- Evidencias historicas verificadas: 10/10.
- Archivos protegidos conservados: 119/119.
- Rama Cristobal conservada.
- HEAD original conservado.
- Sin modificaciones funcionales.
- Sin recreaciones ni reconstrucciones.
- Sin escrituras en bases de datos.
- Sin cambios de secretos.
- Sin commits.

La comprobacion operativa final corresponde al comando 170.3.

## 21. Conclusion

La infraestructura Docker fue corregida y desplegada dentro
del alcance definido para la Evaluacion 3.

Las evidencias historicas registran ocho contenedores activos,
siete healthchecks saludables, cinco bases SQLite persistentes
conservadas y cuatro copias redundantes ausentes de Inventory.

Los 61 archivos propios de Frontend coinciden con el
inventario esperado.

La diferencia correspondiente a 50x.html queda explicada
mediante una excepcion tecnica documentada.

El cierre definitivo queda sujeto a la validacion del
documento y del entorno mediante el comando 170.3.

La siguiente etapa comprende la revision de Frontend,
la integracion frontend-backend y el informe final.