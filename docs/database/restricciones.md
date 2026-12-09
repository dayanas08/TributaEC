# Restricciones, aislamiento y normalización

## Identidad y deduplicación
PK UUID independientes. UQ(contribuyente_id,clave_acceso) cuando existe clave; PostgreSQL permite varias filas NULL por defecto. No declarar clave_acceso globalmente única: un mismo comprobante puede estar emitido para un ámbito y recibido para otro. Unicidad por ámbito no reemplaza autorización.

Identidad alternativa de documento numerado: índice único parcial sobre (contribuyente_id,tipo,emisor_tipo_id,emisor_identificacion,codigo_establecimiento,punto_emision,secuencial) WHERE los tres componentes de numeración IS NOT NULL. Aplica con o sin clave para evitar duplicados entre importación/manual. Dirección no entra en la clave: debe ser coherente con emisor/receptor, no crear duplicados por cambiar dirección. Normalizar códigos sin quitar ceros. Una diferencia de clave o contenido con la misma identidad exige revisión, nunca sobrescritura automática. Si registro sin clave ni numeración completa, permitir borrador manual con estado pendiente, UUID propio y advertencia de posible duplicado; no afirmar deduplicación exacta. La aplicación comparará candidatos por emisor, tipo, fecha y total, no usará ese conjunto como UQ (colisiones legítimas). Los borradores incompletos quedan fuera de reportes definitivos hasta revisión.

El registro de documento, detalle, referencias y auditoría de éxito será transaccional. Conflicto de unicidad concurrente: capturar SQLSTATE 23505, rollback, volver a leer por ámbito autorizado y devolver conflicto o resultado idempotente tras comparar identidad y contenido. No usar upsert destructivo.

## Aislamiento
Toda tabla de ámbito tiene contribuyente_id NN y FK directa a contribuyente. FK compuestas incluyen contribuyente_id para impedir enlazar registros de A con padres de B. Ejemplo ilustrativo, no migración:
```sql
ALTER TABLE documento ADD CONSTRAINT uq_documento_ambito_id UNIQUE (contribuyente_id,id);
ALTER TABLE item ADD CONSTRAINT fk_item_documento_ambito
  FOREIGN KEY (contribuyente_id,documento_id)
  REFERENCES documento(contribuyente_id,id) ON DELETE RESTRICT;
CREATE UNIQUE INDEX uq_documento_numero
  ON documento (contribuyente_id,tipo,emisor_tipo_id,emisor_identificacion,codigo_establecimiento,punto_emision,secuencial)
  WHERE codigo_establecimiento IS NOT NULL AND punto_emision IS NOT NULL AND secuencial IS NOT NULL;
```

TR-007 deberá configurar RLS como defensa adicional, no sustituto de autorización. Rol aplicación no propietario, NOSUPERUSER NOBYPASSRLS, sin DDL; rol migración separado. ENABLE/FORCE ROW LEVEL SECURITY en tablas documentales y de ámbito conforme matriz de políticas. Al inicio de cada transacción después de validar sesión y acceso activo, establecer contexto mediante set_config('app.contribuyente_id', :uuid, true), nunca confiar en el navegador ni persistir contexto en conexión del pool. Política USING y WITH CHECK compara contribuyente_id con NULLIF(current_setting('app.contribuyente_id',true),'')::uuid; sin contexto deniega. Un rol con SQL arbitrario puede cambiar el GUC: este diseño protege contra omisión de filtros en aplicación, no contra ejecución SQL arbitraria ni compromiso del rol. Consultas parametrizadas, autorización por operación, rollback/limpieza al devolver conexión. Pruebas con rol real, no propietario. Tablas acceso/usuario/sesion requieren políticas y privilegios de arranque específicos para resolver identidad antes de establecer contexto; evitar recursión RLS o acceso global documental. Auditoría de denegaciones mediante canal restringido separado de la transacción fallida. No se promete aislamiento efectivo hasta probarlo.

## Normalización
1FN: atributos escalares; listas de ítems, impuestos, retenciones, archivos y referencias en tablas hijas. JSONB solo configuración no relacional controlada.
2FN: atributos dependen de identidad completa; las claves alternativas de línea incluyen documento y ámbito. No repetir información del usuario en acceso.
3FN: permisos separados de identidad, sesiones separadas, categoría separada de clasificación. Instantáneas de emisor/receptor y totales autorizados se conservan deliberadamente en documento por fidelidad histórica; no derivar de perfil actual ni sobrescribir. contribuyente_id repetido en hijos es redundancia controlada para integridad de ámbito; FK compuestas impiden divergencias. No afirmar 3FN estricta de todas las redundancias físicas. Sin totales materializados de reportes ni duplicación de datos IA en documento.

## Índices y reglas de integridad
- documento(contribuyente_id,fecha_emision,id), documento(contribuyente_id,tipo,direccion,fecha_emision,id), documento(contribuyente_id,estado_revision,fecha_emision,id); evaluar planes reales antes de añadir más.
- acceso(usuario_id,estado), sesion(usuario_id,expira_en), lote(contribuyente_id,iniciado_en); indexar columnas FK hijas cuando no cubiertas por UQ/índice existente.
- Validar tipos de documento para hijos y coherencia de referencias con triggers de restricción o lógica transaccional revisada; CHECK de PostgreSQL no debe consultar otras filas. Impedir modificar tipo/dirección/identidad de documento con hijos sin proceso de corrección auditado. Definir en TR-007 triggers y pruebas negativas.
- Estados y montos no sustituyen reglas legales. Usar Decimal en Python, NUMERIC en BD, serialización decimal como cadena. No sumar cabecera y detalle de impuestos, ni sumar retenciones como si fueran facturas. No asumir tasas vigentes. fechas de emisión date; instantes timestamptz; zona de interpretación America/Guayaquil según arquitectura.
- Sin borrado en cascada de documentos. Revocación de accesos y sesiones, desactivación de usuarios. Retención y supresión legal se definirán antes de producción; backups cifrados y prueba de restauración.
