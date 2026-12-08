# Dulce Hogar - Matriz de trazabilidad

## 1. Identificación del documento

| Campo | Valor |
|---|---|
| Identificador | MAT01 |
| Proyecto | Dulce Hogar |
| Asignatura | Desarrollo Web y Móvil |
| Código | DWM-8480 |
| Evaluación | Evaluación 3 |
| Versión | 1.1 |
| Fecha | 02-12-2026 |
| Rama | Cristobal |
| Commit de referencia | 33301e662654f7bb64f3dcfe41022ae8aca4e219 |
| Etapa | 2 - Criterios y protocolos de prueba |
| Estado | Planificación inicial |

## 2. Objetivo

Relacionar los requisitos, recorridos funcionales,
criterios de aceptación, protocolos, ejecuciones
y evidencias de la Evaluación 3.

La matriz constituye un instrumento editable de
seguimiento y no una certificación de cumplimiento.

Las relaciones requisito-criterio fueron definidas
como propuesta técnica.

Las relaciones criterio-protocolo fueron extraídas
automáticamente del documento PRU01.

## 3. Convenciones

| Identificador | Significado |
|---|---|
| R | Requisito |
| F | Recorrido funcional |
| CA | Criterio de aceptación |
| P | Protocolo de prueba |
| RUN | Ejecución |
| E | Evidencia |
| INC | Incidencia |
| COR | Corrección |
| ADR | Registro de decisión arquitectónica |

El símbolo "-" indica que todavía no existe
un registro asociado.

No equivale a una exclusión ni a una aprobación.

## 4. Matriz principal de criterios

| Criterio | Escenario | Requisitos | Recorrido principal | Protocolos | Estado | RUN | Evidencias |
|---|---|---|---|---|---|---|---|
| CA01 | Consulta exitosa | R01, R02, R05 | F01 | P01 | Pendiente | - | - |
| CA02 | Consulta inválida | R13 | F01 | P01 | Pendiente | - | - |
| CA03 | Catálogo vacío | R05, R13 | F01 | P01 | Pendiente | - | - |
| CA04 | Inventory no disponible | R01, R05, R13 | F01 | P01 | Pendiente | - | - |
| CA05 | Credenciales válidas | R01, R02, R03, R07, R11 | F02 | P02 | Pendiente | - | - |
| CA06 | Credenciales incorrectas | R03, R13 | F02 | P02 | Pendiente | - | - |
| CA07 | Usuario inactivo | R03, R11 | F02 | P02 | Pendiente | - | - |
| CA08 | Sesión expirada | R03, R11, R13 | F02 | P02 | Pendiente | - | - |
| CA09 | Pedido válido | R01, R02, R06, R07, R10 | F03 | P03 | Pendiente | - | - |
| CA10 | Stock insuficiente | R05, R06, R13 | F03 | P03 | Pendiente | - | - |
| CA11 | Cantidades inválidas | R06, R13 | F03 | P03 | Pendiente | - | - |
| CA12 | Precio manipulado | R05, R06 | F03 | P03 | Pendiente | - | - |
| CA13 | Solicitud duplicada | R06, R12 | F03 | P04 | Pendiente | - | - |
| CA14 | Solicitudes concurrentes | R05, R06, R12 | F03 | P04 | Pendiente | - | - |
| CA15 | Fallo parcial | R06, R13 | F03 | P05 | Pendiente | - | - |
| CA16 | Pago aprobado | R01, R02, R05, R06, R08, R10 | F04 | P06 | Pendiente | - | - |
| CA17 | Pago rechazado | R05, R08, R13 | F04 | P07 | Pendiente | - | - |
| CA18 | Monto o método inválido | R08, R13 | F04 | P07 | Pendiente | - | - |
| CA19 | Pago duplicado | R08, R12 | F04 | P08 | Pendiente | - | - |
| CA20 | Fallo de comunicación | R08, R13 | F04 | P08 | Pendiente | - | - |
| CA21 | Consistencia final | R06, R08, R10 | F04 | P06 | Pendiente | - | - |
| CA22 | Agregación exitosa | R01, R02, R07, R08, R09 | F09 | P09 | Pendiente | - | - |
| CA23 | Pedido de otro cliente | R09, R11 | F09 | P10 | Pendiente | - | - |
| CA24 | Fallo de un subsistema | R09, R13 | F09 | P09 | Pendiente | - | - |
| CA25 | Consulta excesiva | R09 | F09 | P10 | Pendiente | - | - |
| CA26 | F05 - Detalle de producto | R01, R02, R05 | F05 | P01 | Pendiente | - | - |
| CA27 | F06 - Registro | R01, R02, R03, R07, R10, R11, R12 | F06 | P11 | Pendiente | - | - |
| CA28 | F07 - Carrito | R01 | F07 | P11 | Pendiente | - | - |
| CA29 | F08 - Pedidos propios | R01, R02, R06, R07, R11 | F08 | P12 | Pendiente | - | - |
| CA30 | F10 - Cierre de sesión | R01, R02, R03, R11 | F10 | P12 | Pendiente | - | - |
| CA31 | F12 - Administración | R02, R05, R10, R11 | F12 | P13 | Pendiente | - | - |
| CA32 | Ausencia de autenticación | R02, R03, R11 | Transversal | P14 | Pendiente | - | - |
| CA33 | Token inválido | R03, R11 | Transversal | P14 | Pendiente | - | - |
| CA34 | Autorización por rol | R11 | Transversal | P13 | Pendiente | - | - |
| CA35 | Propiedad de recursos | R07, R08, R11 | Transversal | P14 | Pendiente | - | - |
| CA36 | Secretos internos | R02, R04 | Transversal | P15 | Pendiente | - | - |
| CA37 | Vault | R04 | Transversal | P15 | Pendiente | - | - |
| CA38 | Aislamiento de red | R02, R04 | Transversal | P16 | Pendiente | - | - |
| CA39 | TLS | R02, R04 | Transversal | P16 | Pendiente | - | - |
| CA40 | Persistencia de operaciones | R10 | Transversal | P17 | Pendiente | - | - |
| CA41 | Integridad de datos | R05, R06, R07, R10 | Transversal | P17 | Pendiente | - | - |
| CA42 | Idempotencia y compensación | R06, R08, R12 | Transversal | P05, P08 | Pendiente | - | - |
| CA43 | Respaldo y recuperación | R10, R17 | Transversal | P17 | Pendiente | - | - |
| CA44 | Escritorio y móvil | R01, R14 | Transversal | P18 | Pendiente | - | - |
| CA45 | Estados de interfaz | R01, R13, R14 | Transversal | P18 | Pendiente | - | - |
| CA46 | Equivalencia funcional | R15 | F03 | P19 | Pendiente | - | - |
| CA47 | Comparación experimental | R15 | F03 | P19 | Pendiente | - | - |
| CA48 | Trazabilidad | R16, R20 | Transversal | P20 | Pendiente | - | - |
| CA49 | Reproducibilidad | R17, R20 | Transversal | P20 | Pendiente | - | - |
| CA50 | Validación y entrega | R18, R19, R20 | Transversal | P20 | Pendiente | - | - |

## 5. Matriz consolidada de requisitos

| Requisito | Criterios asociados | Protocolos asociados | Cantidad de criterios | Estado inicial |
|---|---|---|---:|---|
| R01 | CA01, CA04, CA05, CA09, CA16, CA22, CA26, CA27, CA28, CA29, CA30, CA44, CA45 | P01, P02, P03, P06, P09, P11, P12, P18 | 13 | No demostrado |
| R02 | CA01, CA05, CA09, CA16, CA22, CA26, CA27, CA29, CA30, CA31, CA32, CA36, CA38, CA39 | P01, P02, P03, P06, P09, P11, P12, P13, P14, P15, P16 | 14 | No demostrado |
| R03 | CA05, CA06, CA07, CA08, CA27, CA30, CA32, CA33 | P02, P11, P12, P14 | 8 | No demostrado |
| R04 | CA36, CA37, CA38, CA39 | P15, P16 | 4 | No demostrado |
| R05 | CA01, CA03, CA04, CA10, CA12, CA14, CA16, CA17, CA26, CA31, CA41 | P01, P03, P04, P06, P07, P13, P17 | 11 | No demostrado |
| R06 | CA09, CA10, CA11, CA12, CA13, CA14, CA15, CA16, CA21, CA29, CA41, CA42 | P03, P04, P05, P06, P08, P12, P17 | 12 | No demostrado |
| R07 | CA05, CA09, CA22, CA27, CA29, CA35, CA41 | P02, P03, P09, P11, P12, P14, P17 | 7 | No demostrado |
| R08 | CA16, CA17, CA18, CA19, CA20, CA21, CA22, CA35, CA42 | P05, P06, P07, P08, P09, P14 | 9 | No demostrado |
| R09 | CA22, CA23, CA24, CA25 | P09, P10 | 4 | No demostrado |
| R10 | CA09, CA16, CA21, CA27, CA31, CA40, CA41, CA43 | P03, P06, P11, P13, P17 | 8 | No demostrado |
| R11 | CA05, CA07, CA08, CA23, CA27, CA29, CA30, CA31, CA32, CA33, CA34, CA35 | P02, P10, P11, P12, P13, P14 | 12 | No demostrado |
| R12 | CA13, CA14, CA19, CA27, CA42 | P04, P05, P08, P11 | 5 | No demostrado |
| R13 | CA02, CA03, CA04, CA06, CA08, CA10, CA11, CA15, CA17, CA18, CA20, CA24, CA45 | P01, P02, P03, P05, P07, P08, P09, P18 | 13 | No demostrado |
| R14 | CA44, CA45 | P18 | 2 | No demostrado |
| R15 | CA46, CA47 | P19 | 2 | No demostrado |
| R16 | CA48 | P20 | 1 | No demostrado |
| R17 | CA43, CA49 | P17, P20 | 2 | No demostrado |
| R18 | CA50 | P20 | 1 | No demostrado |
| R19 | CA50 | P20 | 1 | No demostrado |
| R20 | CA48, CA49, CA50 | P20 | 3 | No demostrado |

## 6. Recorridos críticos

| Recorrido | Protocolos principales | Protocolos transversales | Ejecuciones mínimas |
|---|---|---|---:|
| F01 - Catálogo | P01 | P15, P16, P18, P20 | 2 |
| F02 - Autenticación | P02 | P14, P15, P16, P18, P20 | 2 |
| F03 - Pedido | P03, P04, P05 | P14-P20 | 2 |
| F04 - Pago | P06, P07, P08 | P14-P18, P20 | 2 |
| F09 - GraphQL | P09, P10 | P14-P18, P20 | 2 |

Las ejecuciones mínimas corresponden a recorridos
independientes bajo condiciones iniciales controladas.

Los escenarios negativos, de recuperación y rendimiento
requieren registros adicionales.

## 7. Registro de ejecuciones

| RUN | Protocolo | Criterios | Versión | Fecha y hora | Responsable | Estado | Evidencias |
|---|---|---|---|---|---|---|---|
| - | - | - | - | - | - | No ejecutado | - |

Cada ejecución deberá disponer de un registro
detallado conforme al documento PRU01.

## 8. Índice de evidencias

| Evidencia | RUN | Criterio | Tipo | Ruta relativa | Resultado |
|---|---|---|---|---|---|
| - | - | - | - | - | Pendiente |

Las rutas deberán apuntar a evidencias existentes.

No se crearán identificadores ficticios para
simular pruebas realizadas.

## 9. Incidencias y correcciones

| INC | RUN | Criterio | Impacto | COR | Versión corregida | Regresión | Estado |
|---|---|---|---|---|---|---|---|
| - | - | - | - | - | - | - | Pendiente |

Los resultados fallidos originales deberán conservarse.

Las incidencias de la línea base permanecen
documentadas en LB01, LB02, LB03 y LB04.

## 10. Indicadores de seguimiento

### Cobertura de diseño

Requisitos con criterios asociados:

    Requisitos con criterios / requisitos totales * 100

Criterios con protocolos asociados:

    Criterios con protocolos / criterios totales * 100

### Cobertura de ejecución

    Escenarios distintos ejecutados / escenarios planificados * 100

Se consideran ejecutados los escenarios con un
resultado aprobado o fallido.

Las repeticiones se registran por separado.

### Tasa de aprobación observada

    Escenarios aprobados / escenarios ejecutados * 100

### Cumplimiento demostrado

    Requisitos demostrados / requisitos totales * 100

Un requisito se considera demostrado cuando
todos sus criterios aplicables cuentan con
evidencia suficiente.

Si el denominador es cero, el indicador
se registrará como no calculable.

Los escenarios bloqueados y no ejecutados
permanecerán en el inventario planificado.

No se eliminarán resultados desfavorables.

## 11. Estado inicial

| Indicador | Resultado |
|---|---|
| Requisitos identificados | 20 |
| Criterios definidos | 50 |
| Protocolos definidos | 20 |
| Recorridos críticos | 5 |
| Requisitos con criterios asociados | 20/20 |
| Criterios con protocolos asociados | 50/50 |
| Cobertura documental por diseño | 100 por ciento |
| Ejecuciones de aceptación registradas | 0 |
| Criterios aprobados | 0 |
| Criterios pendientes | 50 |
| Requisitos demostrados | 0 |
| Cumplimiento demostrado | 0 por ciento |
| Tasa de aprobación observada | No calculable |

El estado inicial corresponde a la planificación
de la Evaluación 3.

No invalida las pruebas históricas realizadas
durante evaluaciones anteriores.

## 12. Control de cambios

Las modificaciones de la matriz deberán mantener:

- Identificadores originales.
- Motivo de la modificación.
- Versión anterior y nueva.
- Relaciones afectadas.
- Evidencias previas.
- Resultados originales.
- Nuevas ejecuciones y regresiones.

Las asociaciones automáticas deberán revisarse
semánticamente antes de su aprobación definitiva.

## 13. Revisión pendiente

- Revisión por otro integrante del equipo.
- Confirmación de contratos definitivos.
- Confirmación de objetivos de rendimiento.
- Preparación de datos ficticios.
- Confirmación de mecanismos de fallo controlado.
- Desglose definitivo de escenarios ejecutables.
- Versionamiento de los documentos en Git.

Las condiciones pendientes deberán resolverse
antes de las pruebas correspondientes.

## 14. Documentos relacionados

- [Requisitos y criterios](01_Requisitos_y_Criterios_de_Aceptacion.md)
- [Protocolos de prueba](02_Protocolos_de_Prueba.md)
- [Acta de cierre de etapa 1](../01_Linea_Base/04_Acta_Cierre_Etapa_1.md)
- [Arquitectura objetivo](../02_Arquitectura/02_Arquitectura_Objetivo.md)
- [Dependencias y contratos](../02_Arquitectura/03_Dependencias_y_Contratos.md)

## 15. Conclusión

La matriz establece una referencia inicial para
seguir los requisitos y sus respectivas pruebas.

La cobertura documental no representa
funcionalidad implementada ni aprobada.

Los resultados se actualizarán durante las etapas
de integración, ejecución, corrección y análisis.

## 16. Historial de versiones

| Versión | Cambio |
|---|---|
| 1.0 | Creación inicial de la matriz. |
| 1.1 | Corrección de asociaciones faltantes para CA38 y CA39, vinculados con R02 y R04. |

La corrección corresponde a una inconsistencia documental
detectada antes de ejecutar las pruebas de aceptación.

No modifica los criterios ni los protocolos definidos.
No representa una corrección funcional del sistema.
