# Diccionario de datos

Convenciones: UUID (generado por aplicación o gen_random_uuid()), timestamptz en UTC para instantes, date para fechas de comprobantes, text para códigos externos (preservar ceros), numeric(20,6) para montos/cantidades y numeric(12,6) para porcentajes. NN = NOT NULL; ? = nullable. PK siempre NN. UQ = UNIQUE. FK no implica autorización. Cada tabla de ámbito con id tiene UQ(contribuyente_id,id), además de PK(id); las FK de ámbito se expresan como (contribuyente_id, referencia_id) al par homónimo del padre. Salvo indicación, FK ON DELETE RESTRICT, sin borrado físico de registros tributarios. Todas las columnas no marcadas ? son NN. Los estados/códigos internos se validan por CHECK, no se confunden con códigos SRI.

## Núcleo

### usuario
- id uuid PK; correo_normalizado text UQ (trim/lower de aplicación y CHECK); nombre text; password_hash text (Argon2id, nunca texto plano); activo boolean default true; creado_en timestamptz default now(); actualizado_en timestamptz default now().
- rol_sistema text CHECK IN ('usuario','administrador'); administrador global no concede acceso documental implícito.

### contribuyente
- id uuid PK; ruc varchar(13) UQ CHECK 13 dígitos; razon_social text; activo boolean default true; creado_en timestamptz default now(); actualizado_en timestamptz default now().
- La forma del RUC no demuestra existencia ni validez oficial; no se inventan reglas de checksum para todos los casos.

### acceso
- id uuid PK; contribuyente_id uuid FK contribuyente; usuario_id uuid FK usuario; rol text CHECK IN ('administrador','contador','contribuyente'); estado text CHECK IN ('activo','revocado'); creado_en timestamptz default now(); revocado_en timestamptz ?.
- UQ(contribuyente_id,usuario_id); UQ(contribuyente_id,id); revocado_en obligatorio solo cuando revocado. Reactivación auditada. Un usuario puede operar varios ámbitos con roles distintos.

### sesion
- id uuid PK; usuario_id uuid FK usuario; token_hash bytea UQ CHECK octet_length=32 (hash SHA-256 de token aleatorio de alta entropía; token original nunca persistido); creada_en timestamptz default now(); expira_en timestamptz; revocada_en timestamptz ?.
- CHECK expira_en > creada_en; revocada_en >= creada_en si existe. Revocar al desactivar usuario/cambiar credenciales; verificar sesión en cada petición.

### autorizacion
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK de ámbito acceso; alcance text CHECK IN ('consulta_sri','descarga_sri'); evidencia_ref text (identificador privado, no credencial); otorgada_en timestamptz; expira_en timestamptz ?; revocada_en timestamptz ?; creada_en timestamptz default now().
- CHECK expira_en > otorgada_en y revocada_en >= otorgada_en si existen. Puede conservar historial; evidencia externa y legitimidad requieren revisión humana; no habilita scraping en este sprint.

### lote
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK de ámbito acceso; origen text CHECK IN ('manual','excel','xml','sri','ocr'); estado text CHECK IN ('pendiente','procesando','completado','parcial','fallido'); periodo_desde date ?; periodo_hasta date ?; iniciado_en timestamptz default now(); finalizado_en timestamptz ?.
- CHECK ambos períodos presentes o ambos nulos y desde <= hasta; finalizado_en >= iniciado_en. Totales derivados de registros; detalle de intentos/rechazos de importación se reserva para fase de lotes (no confundir primer lote con historial de todos los intentos).

### documento
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK ámbito acceso; lote_id uuid ? FK ámbito lote; tipo text CHECK IN ('factura','nota_credito','retencion'); direccion text CHECK IN ('emitido','recibido'); origen text CHECK IN ('manual','excel','xml','sri','ocr'); estado_revision text CHECK IN ('pendiente','organizado','observacion'); fecha_emision date; clave_acceso varchar(49) ? CHECK 49 dígitos cuando existe; numero_autorizacion text ?; autorizado_en timestamptz ?; codigo_establecimiento varchar(3) ?; punto_emision varchar(3) ?; secuencial varchar(9) ?; emisor_tipo_id text; emisor_identificacion text; emisor_nombre text; receptor_tipo_id text; receptor_identificacion text; receptor_nombre text; moneda varchar(3) default 'USD'; subtotal numeric(20,6) ?; descuento numeric(20,6) ?; total numeric(20,6) ?; creado_en timestamptz default now(); actualizado_en timestamptz default now().
- UQ(contribuyente_id,clave_acceso) (NULL distintos). Identidad natural parcial para registros numerados, véase restricciones. Componentes de numeración todos presentes o todos ausentes; dígitos y longitudes exactas. Tipo y dirección separados; emisor/receptor son instantáneas documentales, no FK obligatorias a contribuyentes registrados. Importes no negativos cuando presentes; para retención total de factura puede ser NULL; no mezclar sumas de impuestos y retenciones. No se recalcula valor autorizado. Validar coherencia emisor/receptor con RUC del ámbito según dirección y tipo, con tratamiento explícito de excepciones aprobado antes de admitirlas.

### archivo
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK de ámbito documento; tipo text CHECK IN ('xml','pdf','imagen','excel'); storage_key text UQ (clave opaca de almacenamiento privado); sha256 bytea CHECK octet_length=32; bytes bigint CHECK >0; mime_type text; creado_en timestamptz default now().
- UQ(contribuyente_id,documento_id,sha256); no URL pública ni ruta controlada por cliente. Archivo original inmutable; acceso solo a través de autorización de documento. Política de almacenamiento/retención pendiente.

### item
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK ámbito documento; linea integer CHECK >0; codigo text ?; descripcion text; cantidad numeric(20,6) CHECK >0; precio_unitario numeric(20,6) CHECK >=0; descuento numeric(20,6) CHECK >=0; subtotal numeric(20,6) CHECK >=0.
- UQ(contribuyente_id,documento_id,linea); UQ(contribuyente_id,documento_id,id) para FK de impuesto. Solo factura/nota_credito; servicio y trigger de tipo en TR-007.

### impuesto
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK ámbito documento; item_id uuid ?; linea integer CHECK >0; codigo text; codigo_porcentaje text ?; tarifa numeric(12,6) ? CHECK >=0; base_imponible numeric(20,6) CHECK >=0; valor numeric(20,6) CHECK >=0.
- FK(contribuyente_id,documento_id,item_id) a item(contribuyente_id,documento_id,id), MATCH SIMPLE; item_id NULL = resumen de cabecera. UQ NULLS NOT DISTINCT(contribuyente_id,documento_id,item_id,linea). No sumar simultáneamente cabecera y detalle en reportes.

### retencion
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK ámbito documento; linea integer CHECK >0; codigo_impuesto text; codigo_retencion text; base_imponible numeric(20,6) CHECK >=0; porcentaje numeric(12,6) CHECK >=0; valor numeric(20,6) CHECK >=0; ejercicio_fiscal varchar(7) ? (AAAA-MM cuando disponible); relacion_id uuid ?.
- UQ(contribuyente_id,documento_id,linea); FK(contribuyente_id,documento_id,relacion_id) a documento_relacion(contribuyente_id,documento_id,id). Solo documento tipo retencion; verificar tipo por trigger/servicio. No inferir códigos ni tarifas oficiales.

### documento_relacion
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK ámbito documento (origen); destino_id uuid ? FK ámbito documento; clase text CHECK IN ('modifica','sustenta'); linea integer CHECK >0; tipo_destino text ?; clave_destino varchar(49) ? CHECK 49 dígitos; numero_destino text ?; fecha_destino date ?.
- UQ(contribuyente_id,documento_id,linea); UQ(contribuyente_id,documento_id,id); CHECK destino_id IS DISTINCT FROM documento_id; CHECK al menos destino_id, clave_destino o numero_destino presente. Referencias sin original importado permanecen sin resolver; verificar coincidencia al vincular, sin crear documentos ficticios. Nota de crédito modifica factura; retención sustenta documento(s), sujeto a validación de reglas y datos de origen.

### auditoria
- id uuid PK; contribuyente_id uuid ? FK; usuario_id uuid ? FK; accion text; resultado text CHECK IN ('exito','denegado','error'); recurso_tipo text ?; recurso_id uuid ?; request_id uuid; ocurrido_en timestamptz default now(); codigo_evento text ?.
- Índices (contribuyente_id,ocurrido_en), (request_id). Sin cuerpo HTTP, credenciales, importes ni texto de comprobantes. Eventos globales sin ámbito restringidos a administración. Recurso polimórfico solo referencia diagnóstica, no FK ni fuente de autorización. Inserción append-only por rol autorizado; política de retención pendiente.

## Reservadas (no implementar integraciones todavía)

### categoria
- id uuid PK; contribuyente_id uuid FK; nombre text; nombre_normalizado text; activa boolean default true; creado_en timestamptz default now().
- UQ(contribuyente_id,nombre_normalizado); categorías propias de cada contribuyente, no equivalen a categorías legalmente deducibles.

### clasificacion
- id uuid PK; contribuyente_id uuid FK; item_id uuid FK ámbito item; categoria_id uuid FK ámbito categoria; revisor_acceso_id uuid ? FK ámbito acceso; origen text CHECK IN ('manual','ia'); estado text CHECK IN ('sugerida','aceptada','rechazada','sustituida'); confianza numeric(5,4) ? CHECK BETWEEN 0 AND 1; creado_en timestamptz default now(); revisado_en timestamptz ?.
- Índice único parcial (contribuyente_id,item_id) WHERE estado='aceptada'; revisión requiere revisor y fecha en estados aceptada/rechazada/sustituida; historial, no sobrescribir sugerencias. Confianza no implica deducibilidad.

### consumo_ia
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid ? FK ámbito acceso; request_id uuid UQ; proveedor text; modelo text; tokens_entrada integer ? CHECK >=0; tokens_salida integer ? CHECK >=0; costo_estimado numeric(20,6) ? CHECK >=0; moneda varchar(3) ?; resultado text CHECK IN ('exito','error'); creado_en timestamptz default now().
- CHECK costo y moneda ambos presentes o ausentes. No almacenar prompts, respuestas completas ni datos tributarios enviados. Métricas desconocidas NULL, no cero inventado.

### parametro
- clave text PK; valor jsonb; descripcion text; actualizado_en timestamptz default now(); actualizado_por uuid FK usuario.
- Lista de claves permitidas y esquema de valor en aplicación; no secretos, reglas fiscales ni autorización dinámica. Solo administración.
