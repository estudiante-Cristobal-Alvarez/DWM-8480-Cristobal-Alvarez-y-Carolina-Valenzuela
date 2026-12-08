# Acta de cierre de la etapa 1 - Línea base y alcance

## 1. Identificación del documento

| Campo | Valor |
|---|---|
| Identificador | LB04 |
| Proyecto | Dulce Hogar |
| Caso de estudio | Caso 19 - Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Código | DWM-8480 |
| Evaluación | Evaluación 3 |
| Versión | 1.0 |
| Fecha | 02-12-2026 |
| Rama | Cristobal |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Etapa | 1 - Línea base y alcance |
| Estado | Cierre técnico interno |

## 2. Objetivo del cierre

Establecer formalmente las condiciones iniciales del
proyecto Dulce Hogar antes de implementar las mejoras
correspondientes a la Evaluación 3.

La línea base permitirá comparar los resultados iniciales
y finales, identificar las modificaciones realizadas y
evaluar el cumplimiento de los requisitos establecidos.

El cierre de esta etapa no implica que las brechas
identificadas hayan sido resueltas.

## 3. Alcance establecido

La Evaluación 3 considera la integración funcional
del frontend con el backend, el fortalecimiento de
los servicios existentes y la validación de los
recorridos comerciales.

Se consideran los siguientes componentes:

- Frontend web responsivo.
- API Gateway.
- Auth Service.
- Inventory Service.
- Orders Service.
- Clients Service.
- Payments Service.
- GraphQL.
- gRPC.
- HashiCorp Vault.
- SQLite.
- PostgreSQL.
- Docker Compose.
- NGINX.

Se conservará la arquitectura existente como punto
de partida, evitando incorporar componentes que no
respondan a necesidades justificadas.

## 4. Restricciones del desarrollo

- Mantener los microservicios existentes.
- Modificar los archivos existentes del proyecto.
- Crear archivos nuevos exclusivamente para documentación
  y evidencias, salvo autorización expresa.
- Preservar las actividades históricas del repositorio.
- No eliminar datos históricos sin justificación.
- Utilizar datos ficticios para las pruebas controladas.
- Mantener los pagos como operaciones simuladas.
- No incorporar secretos al repositorio.
- No realizar fusiones de ramas sin autorización.
- Priorizar la integridad comercial y la seguridad.

## 5. Recorridos funcionales seleccionados

### Recorridos críticos

| ID | Recorrido | Prioridad |
|---|---|---|
| F01 | Consulta del catálogo de productos | Crítica |
| F02 | Inicio de sesión | Crítica |
| F03 | Creación de pedido | Crítica |
| F04 | Procesamiento de pago simulado | Crítica |
| F09 | Consulta del resumen de pedido mediante GraphQL | Crítica |

Estos recorridos permiten planificar la cobertura de
consultas reales, cambios persistentes, acceso protegido,
integración comercial y agregación de información.

### Recorridos complementarios y dependencias

| ID | Recorrido | Clasificación |
|---|---|---|
| F05 | Consulta del detalle de producto | Complementario |
| F06 | Registro de usuario | Dependencia |
| F07 | Gestión del carrito | Dependencia |
| F08 | Consulta de pedidos propios | Complementario |
| F10 | Cierre de sesión | Dependencia de seguridad |
| F11 | Formulario de contacto | Condicional |
| F12 | Administración de productos | Interfaz condicional |

Los controles de autorización administrativa asociados
a F12 deberán considerarse aunque su interfaz visual
no forme parte de los recorridos críticos.

La selección representa cobertura planificada,
no funcionalidad demostrada.

## 6. Requisitos preliminares

| ID | Requisito |
|---|---|
| R01 | Frontend responsivo conectado al backend |
| R02 | Acceso mediante API Gateway |
| R03 | Autenticación de usuarios |
| R04 | Gestión autorizada de secretos |
| R05 | Integración de Inventory Service |
| R06 | Integración de Orders Service |
| R07 | Integración de Clients Service |
| R08 | Integración de Payments Service |
| R09 | Agregación GraphQL de al menos dos subsistemas en una pantalla real |
| R10 | Persistencia verificable |
| R11 | Identidad, sesiones y permisos |
| R12 | Prevención de operaciones duplicadas |
| R13 | Gestión de errores y recuperación |
| R14 | Validación en escritorio y móvil |
| R15 | Aplicación y justificación de gRPC |
| R16 | Trazabilidad de interfaz, solicitudes, servicios y datos |
| R17 | Reproducibilidad y restauración |
| R18 | Protocolos y ejecuciones independientes |
| R19 | Registro de incidencias, correcciones y regresión |
| R20 | Informe, matriz, evidencias y defensa |

Los requisitos deberán vincularse con criterios de
aceptación observables durante la etapa 2.

## 7. Brechas generales identificadas

| ID | Área |
|---|---|
| B01 | Cantidades y reservas de Inventory |
| B02 | Integridad comercial de Orders |
| B03 | Consistencia de Payments |
| B04 | Seguridad y autorización |
| B05 | Infraestructura y aislamiento |
| B06 | Justificación experimental de gRPC |
| B07 | Integración del frontend |
| B08 | Agregación GraphQL |
| B09 | Identidad entre Auth y Clients |
| B10 | Pruebas funcionales y de rendimiento |
| B11 | Observabilidad y trazabilidad |
| B12 | Reproducibilidad |
| B13 | Interfaz y experiencia de usuario |
| B14 | Documentación técnica |

Las catorce áreas constituyen agrupaciones de trabajo.

No representan catorce errores independientes ni
brechas resueltas.

## 8. Retroalimentación de la Evaluación 2

Se identificaron quince aspectos derivados de la
retroalimentación del docente.

| ID | Aspecto | Área relacionada |
|---|---|---|
| RD01 | Cantidades reales de stock | B01 |
| RD02 | Reservas atómicas | B01 |
| RD03 | Idempotencia | B02, B03 |
| RD04 | Compensación | B01, B02, B03 |
| RD05 | Controles granulares de rol | B04 |
| RD06 | Revocación de sesiones | B04 |
| RD07 | Aislamiento de red | B05 |
| RD08 | Cifrado TLS | B05 |
| RD09 | ADR y caracterización de demanda | B06, B14 |
| RD10 | Análisis de latencia p95 | B06, B10 |
| RD11 | Comparación directa REST y gRPC | B06, B10 |
| RD12 | Integración del frontend | B07, B08 |
| RD13 | Fortalecimiento de secretos | B04, B05, B12 |
| RD14 | Repetición de ensayos | B10 |
| RD15 | Integración de compra y pago | B02, B03, B07, B08 |

La prioridad será asegurar la integridad comercial
y justificar experimentalmente las decisiones técnicas
antes de extender funcionalidades.

## 9. Resultados técnicos de la línea base

| Comprobación | Resultado |
|---|---|
| Contenedores en ejecución | 8/8 |
| PostgreSQL | Healthy |
| Vault | Inicializado y desbloqueado |
| Frontend | HTTP 200 |
| Dependencias directas examinadas | 90/90 |
| Contenedores con pip check correcto | 6/6 |
| Copias de requirements.txt coincidentes | 6/6 |
| Archivos de configuración coincidentes | 8/8 |
| Variables locales requeridas | 6/6 |
| Variables examinadas en contenedores | 22/22 |
| Correspondencias de credenciales | 11/11 |
| Accesos autorizados al secreto JWT | 2/2 |
| Resolución DNS | 9/9 |
| Conectividad TCP | 9/9 |
| Montajes persistentes | 6 |
| Bases SQLite íntegras | 5/5 |
| Respaldos generados | 6/6 |
| Restauraciones aisladas | 6/6 |

Estos resultados acreditan las comprobaciones
específicas realizadas.

No constituyen una validación integral de seguridad,
integración funcional o rendimiento comercial.

## 10. Condiciones iniciales de persistencia

| Entidad | Registros |
|---|---:|
| Usuarios | 9 |
| Productos | 2 |
| Clientes | 3 |
| Pedidos PostgreSQL | 7 |
| Detalles PostgreSQL | 8 |
| Pagos | 4 |
| Total activo previsto | 33 |

Orders conserva adicionalmente una base SQLite
alternativa con quince registros.

Los seis archivos respaldados permitieron recuperar
48 registros, incluyendo dicha base alternativa.

Identificador del respaldo:

    BK-20261202-214632

Los respaldos permanecen fuera del repositorio.

La restauración fue aislada y no sobrescribió las
bases activas.

## 11. Hallazgos pendientes

| Área | Condición inicial |
|---|---|
| Inventory | Disponibilidad sin cantidades ni reservas |
| Orders | Pedidos pendientes y estados de pago heterogéneos |
| Payments | Consistencia comercial integral no acreditada |
| Auth | Ausencia de administradores registrados y revocación pendiente |
| Clients | Seis usuarios sin correspondencia por correo |
| Catálogo | Dos productos backend frente a 43 estáticos |
| GraphQL | Integración funcional con frontend pendiente |
| gRPC | Comparación directa con REST pendiente |
| Redes | Segmentación insuficiente |
| TLS | Cifrado no acreditado en conexiones examinadas |
| Vault | Almacenamiento temporal y token compartido |
| Docker | Incidencia INC-LB-01 |
| Reproducibilidad | Reconstrucción completa pendiente |
| Datos | Preparación definitiva de registros ficticios |

Las inconsistencias preliminares entre bases de datos
deberán revisarse mediante comprobaciones corregidas.

No se deberán presentar resultados preliminares como
hallazgos definitivamente validados.

## 12. Inventario documental

| ID | Documento | Versión |
|---|---|---|
| ARQ-01 | Arquitectura actual | 1.0 |
| ARQ-02 | Arquitectura objetivo | 1.0 |
| ARQ-03 | Dependencias y contratos | 1.0 |
| LB01 | Entorno y configuración | 1.0 |
| LB02 | Datos y persistencia | 1.0 |
| LB03 | Procedimiento reproducible | 1.0 |
| LB04 | Acta de cierre de la etapa 1 | 1.0 |

Antes de crear LB04 se verificaron:

- Documentos existentes: 6/6.
- Hashes SHA-256 coincidentes: 6/6.
- Versiones identificadas: 6/6.
- Commits de referencia identificados: 6/6.
- Identificadores correctos: 6/6.
- Encabezados UTF-8 correctos: 6/6.
- Enlaces relativos existentes: 25/25.
- Tamaño documental acumulado: 199826 bytes.

Total de comprobaciones documentales: 61/61.

Estas comprobaciones son estructurales y textuales.

No constituyen una revisión semántica exhaustiva
ni una aprobación académica externa.

## 13. Registro de incidencias del diagnóstico

| Incidencia | Tratamiento | Estado |
|---|---|---|
| INC-LB-01 | Imagen activa del frontend diferente de la imagen etiquetada | Pendiente |
| Alias Python | Uso del lanzador py -3.12 | Alternativa operativa |
| Lectura de variables Docker | Corrección del procedimiento PowerShell | Verificado |
| Enumeración JSON | Corrección del procesamiento de arreglos | Parcialmente verificado |
| Enlaces con espacios | Decodificación de rutas relativas | Verificado |
| Identificadores ARQ | Corrección del criterio de búsqueda | Verificado |
| Lectura UTF-8 | Especificación explícita de codificación | Verificado |

Las incidencias del procedimiento de diagnóstico
se distinguen de los defectos funcionales del sistema.

No se contabilizarán como correcciones comerciales.

## 14. Limitaciones de la línea base

- No se realizó una reconstrucción completa desde cero.
- No se realizó una instalación en un segundo equipo.
- No se acredita integración comercial completa.
- No se acredita aislamiento granular de red.
- No se acredita TLS en las conexiones examinadas.
- No se acredita igualdad individual de todos los registros.
- No se acredita recuperación completa de infraestructura.
- No se acredita consistencia comercial entre todos los servicios.
- Los datos ficticios definitivos están pendientes.
- Los documentos nuevos todavía no están versionados en Git.

Estas limitaciones deberán mantenerse visibles durante
las siguientes etapas.

## 15. Condiciones de entrada a la etapa 2

Se dispone de:

- Versión inicial identificada.
- Arquitectura actual documentada.
- Arquitectura objetivo propuesta.
- Dependencias y contratos preliminares.
- Recorridos críticos seleccionados.
- Requisitos preliminares identificados.
- Retroalimentación del docente clasificada.
- Entorno operativo.
- Datos iniciales examinados.
- Respaldos restaurados de forma aislada.
- Riesgos y limitaciones identificados.

La etapa 2 deberá transformar estos elementos en
criterios de aceptación y protocolos verificables.

Los criterios deberán definirse antes de ejecutar
las pruebas de aceptación correspondientes.

## 16. Plan de etapas restantes

| Etapa | Actividad | Estado |
|---|---|---|
| 2 | Criterios de aceptación y protocolos | Pendiente |
| 3 | Integración incremental | Pendiente |
| 4 | Ejecución y evidencias | Pendiente |
| 5 | Correcciones y regresión | Pendiente |
| 6 | Análisis de resultados | Pendiente |
| 7 | Entrega final y defensa | Pendiente |

La implementación deberá priorizar las dependencias
técnicas y los recorridos críticos.

Las etapas podrán retroalimentarse mediante
correcciones y nuevas ejecuciones documentadas.

## 17. Comparación del antes y después del backend

El informe final deberá incluir tres referencias:

1. Estado histórico correspondiente a la Evaluación 2.
2. Línea base inicial de la Evaluación 3.
3. Estado final después de la implementación.

La comparación deberá explicar:

- Arquitectura y responsabilidades.
- Cambios realizados en los servicios.
- Contratos y comunicaciones.
- Seguridad y autorización.
- Persistencia y migraciones.
- Integridad del proceso comercial.
- Reservas, idempotencia y compensación.
- Integración del frontend.
- Resultados de pruebas y rendimiento.
- Limitaciones finales.

Las mejoras deberán sustentarse mediante evidencias
y no únicamente mediante propuestas de arquitectura.

## 18. Documentos relacionados

- [Entorno y configuración](01_Entorno_y_Configuracion.md)
- [Datos y persistencia](02_Datos_y_Persistencia.md)
- [Procedimiento reproducible](03_Procedimiento_Reproducible.md)
- [Arquitectura actual](../02_Arquitectura/01_Arquitectura_Actual.md)
- [Arquitectura objetivo](../02_Arquitectura/02_Arquitectura_Objetivo.md)
- [Dependencias y contratos](../02_Arquitectura/03_Dependencias_y_Contratos.md)

## 19. Declaración de cierre

Se considera completado el diagnóstico técnico interno
de la etapa 1, correspondiente a línea base y alcance.

El proyecto dispone de una referencia inicial
documentada, un entorno operativo, recorridos
priorizados y mecanismos de recuperación examinados.

Las brechas pendientes se trasladan a las etapas
posteriores para su implementación, validación
o justificación.

Este cierre no implica la aprobación de la Evaluación 3
ni el cumplimiento de todos sus requisitos funcionales.

La revisión académica y la validación final permanecen
pendientes.

El siguiente paso corresponde a la definición de
criterios de aceptación y protocolos de prueba.
