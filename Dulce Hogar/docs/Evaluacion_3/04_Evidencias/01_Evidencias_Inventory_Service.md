# Evidencias técnicas de Inventory Service

## 1. Identificación

- Proyecto: Dulce Hogar.
- Evaluación: Evaluación 3.
- Identificador: EV-INV-01.
- Versión documental: 1.0.
- Etapa: 3 - Implementación incremental.
- Paso: 3.1 - Inventory Service.
- Fecha de registro: 2026-12-03 01:06:51 -03:00.
- Rama: Cristobal.
- Commit de referencia: 33301e662654f7bb64f3dcfe41022ae8aca4e219.
- Estado del código: modificaciones locales todavía sin commit.
- Estado técnico: implementación y revalidación completadas.

## 2. Objetivo

Implementar un mecanismo persistente de control de stock,
reservas atómicas, liberación y consumo de cantidades,
autenticación interna y equivalencia funcional REST/gRPC.

Resolver las brechas identificadas en la retroalimentación
de la Evaluación 2 relacionadas con la disponibilidad
y reserva efectiva de productos.

## 3. Alcance

Componentes modificados:

- Inventory Service.
- Cliente gRPC de Orders Service.
- API Gateway GraphQL.
- Configuración Docker Compose.
- Contratos Protocol Buffers.

No se implementó todavía el flujo completo de compra,
pago, compensación distribuida ni integración del frontend.

## 4. Situación anterior

Inventory mantenía una tabla productos con cinco campos:

- id.
- nombre.
- categoria.
- precio.
- disponible.

La disponibilidad no representaba cantidades físicas de stock.
No existían reservas persistentes ni mecanismos de consumo
o liberación de unidades reservadas.

El servidor gRPC consultaba disponibilidad sin realizar
reservas efectivas y utilizaba float para el precio.

Las operaciones de Inventory no exigían un secreto interno.

## 5. Situación posterior

Se incorporaron:

- stock_total.
- stock_reservado.
- stock_disponible calculado.
- Tabla reservas_stock.
- Restricciones de integridad.
- Reservas atómicas de uno o varios productos.
- Identificadores de operación.
- Reutilización idempotente de reservas.
- Liberación y consumo de reservas.
- Conservación del precio unitario reservado.
- Protección de productos con historial de reservas.
- Autenticación interna REST y gRPC.
- Precio exacto int64 en Protocol Buffers.
- Migración controlada de SQLite.
- Transformación explícita de respuestas REST a GraphQL.

## 6. Modelo de persistencia

Tabla productos:

- id.
- nombre.
- categoria.
- precio.
- disponible.
- stock_total.
- stock_reservado.

Tabla reservas_stock:

- id.
- identificador_operacion.
- producto_id.
- cantidad.
- precio_unitario.
- estado.
- fecha_creacion.
- fecha_actualizacion.

Estados de reserva:

- activa.
- liberada.
- consumida.

El stock disponible se calcula como:

stock_disponible = stock_total - stock_reservado

Se incorporaron restricciones para impedir cantidades
negativas y reservas superiores al stock total.

## 7. Operaciones de Inventory

| Método | Ruta | Propósito |
|---|---|---|
| GET | /health | Disponibilidad del servicio |
| GET | /products | Consultar catálogo |
| GET | /products/{product_id} | Consultar producto |
| POST | /products | Crear producto |
| PUT | /products/{product_id} | Actualizar producto |
| DELETE | /products/{product_id} | Eliminar producto permitido |
| GET | /products/{product_id}/stock | Consultar stock |
| PATCH | /products/{product_id}/stock | Actualizar stock |
| GET | /products/{product_id}/check-stock | Verificar disponibilidad |
| POST | /reservations | Reservar cantidades |
| GET | /reservations/{operacion} | Consultar reservas |
| POST | /reservations/{operacion}/release | Liberar reservas |
| POST | /reservations/{operacion}/consume | Consumir reservas |

La ruta health permanece pública.
Las doce operaciones de negocio requieren autenticación interna.

## 8. Seguridad y comunicación

REST utiliza el encabezado X-Inventory-Secret.

gRPC utiliza el metadato x-inventory-secret.

El secreto se configura mediante INVENTORY_INTERNAL_SECRET.

No se registran valores de secretos en este documento.

Gateway, Orders e Inventory utilizan el mismo secreto
para las comunicaciones internas correspondientes.

Se comprobó el rechazo de credenciales ausentes e inválidas.
También se comprobó el rechazo de metadatos gRPC duplicados.

El transporte todavía utiliza HTTP y gRPC sin TLS.
La gestión definitiva de secretos y el aislamiento de red
se revisarán en el bloque de seguridad de la etapa 3.

## 9. Contrato gRPC

Se conserva el campo float precio_unitario como obsoleto.

Se incorpora:

optional int64 precio_unitario_exacto = 4;

El servidor completa ambos campos.

Los consumidores actualizados utilizan el campo exacto
y rechazan respuestas incompatibles que no lo contienen.

CheckStock permanece como una operación de consulta.
No crea reservas ni modifica cantidades.

## 10. Migración y respaldo

Respaldo previo:

- Identificador: Inventory_20261203_005905.
- Archivo: inventory_pre_migracion.db.
- Tamaño: 12288 bytes.
- Ubicación: almacenamiento local externo al repositorio.
- SHA256:

A0C20707652F531FA76FEEAD69816358495B04161432FB69B4EE34DB1E71CB61

La comparación lógica del respaldo y la base original
acreditó igualdad de esquema, columnas y registros.

La comparación binaria directa desde Windows no pudo
completarse debido al bloqueo del archivo en uso.

La copia obtenida mediante SQLite presentó un hash
diferente al archivo activo, pero se acreditó su
equivalencia lógica mediante ocho comprobaciones.

La migración real conservó ambos productos originales
e incorporó las columnas y la tabla de reservas.

Los productos conservaron los identificadores 1 y 2,
su nombre, categoría, precio y estado de habilitación.

Se inicializó el stock en cero porque no existían
cantidades históricas verificadas.

No se inventaron cantidades ni reservas históricas.

## 11. Despliegue

Se reconstruyeron inicialmente:

- Inventory.
- Orders.
- Gateway.

Se verificó el inicio de Inventory REST y gRPC.

Posteriormente se reconstruyó únicamente Gateway
para corregir la incompatibilidad GraphQL.

Los demás servicios permanecieron activos.

El volumen persistente de PostgreSQL se conservó.

## 12. Resultados técnicos

| Grupo | Comprobaciones aprobadas |
|---|---:|
| Migración aislada | 12 |
| Operaciones de stock | 20 |
| Reservas atómicas | 32 |
| Liberación y consumo | 27 |
| Seguridad y equivalencia | 48 |
| Regresión funcional aislada | 29 |
| Contratos Protocol Buffers | 23 |
| Precisión numérica y consumidores | 24 |
| Comparación lógica del respaldo | 8 |
| Migración real | 9 |
| Disponibilidad HTTP | 6 |
| REST/gRPC desplegados | 21 |
| Revalidación GraphQL | 12 |
| Persistencia final | 5 |
| Total de comprobaciones aprobadas | 276 |

Estas cifras corresponden a comprobaciones técnicas
acumuladas, no a casos independientes de aceptación formal.

Incluyen comprobaciones repetidas en distintos entornos
y niveles de validación.

Las ejecuciones fallidas o interrumpidas se registran
separadamente y no se cuentan como aprobadas.

## 13. Incidencia INC-INV-01

### Síntoma

Pérdida de precisión en precios transmitidos mediante gRPC.

### Evidencia

16777217 se representaba como 16777216 mediante float32.

2147483647 se representaba como 2147483648.

### Causa

Representación numérica float de Protocol Buffers.

### Corrección

Incorporación del campo opcional int64 exacto y
actualización de los consumidores.

### Revalidación

24 comprobaciones funcionales aisladas aprobadas,
incluyendo precios grandes y contratos incompatibles.

El contrato exacto también se verificó en los
servicios desplegados.

### Estado

Resuelta dentro del alcance REST/gRPC de Inventory.

## 14. Incidencia INC-INV-02

### Síntoma

Gateway devolvía:

ProductoType.__init__() got an unexpected keyword argument 'stock_total'

### Impacto

El catálogo GraphQL no podía procesar las respuestas
actualizadas de Inventory.

El detalle individual presentaba el mismo riesgo.

### Causa

Construcción directa de ProductoType mediante
desempaquetado de todos los campos de la respuesta REST.

### Corrección

Se implementó convertir_producto_graphql para realizar
una transformación explícita de los campos.

Se incorporó stockDisponible al contrato público.

Los campos stockTotal y stockReservado permanecieron
fuera del esquema público.

### Revalidación

12 comprobaciones GraphQL aprobadas:

- Compatibilidad del catálogo anterior.
- Catálogo con stock disponible.
- Conservación de identificadores.
- Conservación de precios.
- Stock disponible correcto.
- Detalle del producto 1.
- Detalle del producto 2.
- Producto inexistente controlado.
- Campo stockTotal no expuesto.
- Campo stockReservado no expuesto.
- Pedido sin token rechazado.
- Resumen de pedido sin token rechazado.

### Estado

Resuelta.

## 15. Incidencias del procedimiento de validación

Durante la modificación del contrato gRPC se detectó
un error de sintaxis en un script de transformación.

Se comprobó que los archivos originales no habían
sido modificados y se corrigió el procedimiento.

Durante el comando 33 se produjo:

TypeError: string indices must be integers, not 'str'

El script interpretaba el catálogo como una lista,
aunque el contrato REST devuelve un diccionario
con las claves total y productos.

Se inspeccionó el contrato y se corrigió el script.

La revalidación REST/gRPC posterior aprobó
21 de 21 comprobaciones.

Estos errores corresponden a herramientas de
implementación y validación, no a fallos adicionales
demostrados del servicio Inventory.

## 16. Persistencia final

Se verificó:

- Conservación exacta de los productos originales.
- Stock sin modificaciones durante las pruebas de lectura.
- Ausencia de reservas generadas por dichas pruebas.
- Integridad SQLite.
- Integridad referencial.

Resultado: 5 de 5 comprobaciones aprobadas.

Las operaciones de escritura y concurrencia se probaron
sobre bases aisladas para proteger los datos históricos.

## 17. Trazabilidad preliminar

Requisitos relacionados:

- R02: API Gateway.
- R04: comunicación interna autorizada.
- R05: Inventory Service.
- R10: persistencia verificable.
- R12: prevención de duplicados.
- R13: errores y recuperación.
- R15: comunicación gRPC.
- R16: trazabilidad técnica.
- R17: reproducibilidad y restauración.
- R19: corrección y regresión.

Protocolos relacionados:

- P01.
- P03.
- P04.
- P05.
- P15.
- P17.
- P19.
- P20.

Estas relaciones son preliminares y no implican
la aprobación completa de los requisitos o protocolos.

## 18. Limitaciones y actividades pendientes

- Integrar reservas efectivas con Orders.
- Implementar idempotencia persistente de pedidos.
- Implementar compensación entre servicios.
- Coordinar consumo y liberación con Payments.
- Diferenciar errores técnicos de rechazo comercial.
- Definir límites numéricos comerciales.
- Revisar precisión monetaria en GraphQL y Orders.
- Consolidar autorización por roles y revocación.
- Implementar aislamiento de red y TLS.
- Consolidar secretos mediante Vault.
- Evaluar supervisión del proceso gRPC.
- Revisar duplicación de descriptores Protocol Buffers
  cuando ambos módulos se importan en un mismo proceso.
- Ejecutar comparación experimental REST/gRPC.
- Integrar el frontend con los servicios reales.
- Ejecutar protocolos formales de aceptación.
- Consolidar evidencias reproducibles y scripts de pruebas.
- Versionar las modificaciones mediante Git.

La advertencia de compatibilidad Starlette/TestClient
se conserva como observación técnica.
No se modificaron dependencias por dicha advertencia.

Los datos históricos no se consideran automáticamente
datos ficticios autorizados para las pruebas formales.

## 19. Estado de cierre

| Subpaso | Estado |
|---|---|
| 3.1.1 Revisión del código | Completado |
| 3.1.2 Modelo y persistencia | Completado |
| 3.1.3 Control de stock | Completado |
| 3.1.4 Reservas atómicas | Completado |
| 3.1.5 Liberación y consumo | Completado |
| 3.1.6 Seguridad y contratos | Completado |
| 3.1.7 Migración controlada | Completado |
| 3.1.8 Pruebas y evidencias | Completado |

El cierre corresponde al alcance técnico incremental
del paso 3.1, no a la aceptación final de la Evaluación 3.

## 20. Conclusión

Inventory evoluciona desde un catálogo con disponibilidad
booleana hacia un servicio con cantidades persistentes,
reservas atómicas y operaciones controladas de liberación
y consumo.

La migración conserva los datos históricos y las pruebas
acreditan el comportamiento técnico dentro del alcance
evaluado.

El siguiente bloque será Orders Service, encargado de
utilizar las reservas en el flujo comercial y coordinar
la consistencia de los pedidos.

No se considera iniciada dicha implementación mediante
el presente documento.