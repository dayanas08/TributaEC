# Plan de verificación TR-006 / TR-007

TR-006 es diseño. No se ha aplicado DDL, creado bases, ejecutado pruebas PostgreSQL ni renderizado Mermaid en GitHub. Los siguientes casos son criterios a ejecutar en TR-007 con una base dedicada _test y rol no propietario, datos sintéticos.

| Caso | Resultado esperado |
|---|---|
| Misma clave, mismo contribuyente, dos transacciones concurrentes | Solo una fila; conflicto controlado |
| Misma clave, dos contribuyentes autorizados diferentes | Dos filas permitidas |
| Manual numerado y XML posterior con misma identidad | Conflicto/reconciliación sin duplicar |
| Dos documentos sin clave ni numeración | Borradores distintos, advertencia; no reportes definitivos |
| Item de A apunta a documento B | FK compuesta rechaza |
| Impuesto apunta a item de otro documento del mismo ámbito | FK de tres columnas rechaza |
| Retención apunta a relación de otro documento | FK de tres columnas rechaza |
| Item en documento retencion | Regla de tipo rechaza |
| Nota crédito referencia original ausente | Referencia externa conservada, destino NULL |
| Reconciliar referencia con clave diferente | Rechazo, no vinculación automática |
| Acceso revocado o sesión expirada | API deniega |
| Rol app sin contexto | SELECT sin filas; INSERT/UPDATE rechazados |
| Contexto A y consulta/exportación B | Denegado, sin fuga |
| Reusar conexión de pool después de rollback | No conserva contexto anterior |
| Dos clasificaciones aceptadas del mismo item | Índice parcial rechaza |
| Valores monetarios con decimales | Persistencia y serialización exactas |
| Fallo al guardar impuesto | Rollback de documento y detalle; auditoría de error separada |
| Borrar contribuyente con documentos | RESTRICT rechaza |
| Migración upgrade/downgrade/upgrade en base desechable | Esquema reproducible; sin pérdida en bases reales |
| Secretos en auditoría y logs | Ausentes |
 
Las pruebas de clasificación se ejecutarán al implementar tablas reservadas, no se consideran aprobadas por diseño. Las reglas fiscales y validación de documentos de SRI se contrastarán con especificaciones oficiales en la fase de integración; esta tarea no certifica conformidad.
