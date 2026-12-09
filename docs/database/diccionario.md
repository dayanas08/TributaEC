# Diccionario de datos

Convenciones: UUID (generado por aplicación o gen_random_uuid()), timestamptz en UTC para instantes, date para fechas de comprobantes, text para códigos externos (preservar ceros), numeric(20,6) para montos/cantidades y numeric(12,6) para porcentajes. NN = NOT NULL; ? = nullable. PK siempre NN. UQ = UNIQUE. FK no implica autorización. Cada tabla de ámbito con id tiene UQ(contribuyente_id,id), además de PK(id); las FK de ámbito se expresan como (contribuyente_id, referencia_id) al par homónimo del padre. Salvo indicación, FK ON DELETE RESTRICT, sin borrado físico de registros tributarios. Todas las columnas no marcadas ? son NN. Los estados/códigos internos se validan por CHECK, no se confunden con códigos SRI.

## Núcleo

### usuario
- id uuid PK; correo_normalizado text UQ (trim/lower de aplicación y CHECK); nombre text; password_hash text (Argon2id, nunca texto plano); activo boolean default true; intentos_fallidos integer default 0 CHECK >=0; bloqueado_hasta timestamptz ?; creado_en timestamptz default now(); actualizado_en timestamptz default now().
- rol_sistema text CHECK IN ('usuario','administrador'); administrador global no concede acceso documental implícito.

### contribuyente
- id uuid PK; tipo_identificacion text CHECK IN ('ruc','cedula'); identificacion varchar(13); tipo_contribuyente text CHECK IN ('natural','sociedad'); razon_social text; activo boolean default true; creado_en timestamptz default now(); actualizado_en timestamptz default now().
- UQ(tipo_identificacion,identificacion); CHECK RUC 13 dígitos o cédula 10 dígitos según tipo; sociedad requiere RUC. No se presume equivalencia entre RUC y cédula ni validez oficial; reconciliación de identidad requiere revisión.

### acceso
- id uuid PK; contribuyente_id uuid FK contribuyente; usuario_id uuid FK usuario; rol text CHECK IN ('administrador','contador','contribuyente'); estado text CHECK IN ('activo','revocado'); creado_en timestamptz default now(); revocado_en timestamptz ?.
- UQ(contribuyente_id,usuario_id); UQ(contribuyente_id,id); revocado_en obligatorio solo cuando revocado. Reactivación auditada. Un usuario puede operar varios ámbitos con roles distintos.

### sesion
- id uuid PK; usuario_id uuid FK usuario; token_hash bytea UQ CHECK octet_length=32 (hash SHA-256 de token aleatorio de alta entropía; token original nunca persistido); creada_en timestamptz default now(); ultima_actividad_en timestamptz; expira_en timestamptz; revocada_en timestamptz ?.
- CHECK expira_en > creada_en; ultima_actividad_en >= creada_en; expiración por inactividad configurable y comprobada por servidor; revocada_en >= creada_en si existe. Revocar al desactivar usuario/cambiar credenciales; verificar sesión en cada petición.

### autorizacion
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK de ámbito acceso; alcance text CHECK IN ('gestion_documental','consulta_sri','descarga_sri','clasificacion_externa'); finalidad text; base_legal text; consentimiento_requerido boolean; consentimiento_otorgado_en timestamptz ?; evidencia_ref text (identificador privado, no credencial); otorgada_en timestamptz; expira_en timestamptz ?; revocada_en timestamptz ?; creada_en timestamptz default now().
- CHECK expira_en > otorgada_en y revocada_en >= otorgada_en si existen. Puede conservar historial; consentimiento_otorgado_en obligatorio si consentimiento_requerido; revocación conserva evidencia; legitimidad requiere revisión humana; no habilita scraping en este sprint.

### lote
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK de ámbito acceso; origen text CHECK IN ('manual','excel','xml','sri','ocr'); tipo_solicitado text ? CHECK IN ('factura','nota_credito','retencion'); direccion_solicitada text ? CHECK IN ('emitido','recibido'); estado text CHECK IN ('pendiente','procesando','completado','parcial','fallido','requiere_intervencion'); periodo_desde date ?; periodo_hasta date ?; iniciado_en timestamptz default now(); finalizado_en timestamptz ?.
- CHECK ambos períodos presentes o ambos nulos y desde <= hasta; finalizado_en >= iniciado_en. Para SRI tipo/dirección y período obligatorios; totales derivados de lote_detalle. No confundir primer lote con historial de todos los intentos.

### documento
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK ámbito acceso; lote_id uuid ? FK ámbito lote; tipo text CHECK IN ('factura','nota_credito','retencion'); direccion text CHECK IN ('emitido','recibido'); origen text CHECK IN ('manual','excel','xml','sri','ocr'); estado_revision text CHECK IN ('pendiente_clasificacion','clasificado','requiere_revision','validado'); estado_interno text CHECK IN ('activo','anulado','eliminado_logico'); estado_sri text ?; motivo_ajuste text ?; motivo_baja text ?; baja_en timestamptz ?; baja_acceso_id uuid ? FK ámbito acceso; fecha_emision date; clave_acceso varchar(49) ? CHECK 49 dígitos cuando existe; numero_autorizacion text ?; autorizado_en timestamptz ?; codigo_establecimiento varchar(3) ?; punto_emision varchar(3) ?; secuencial varchar(9) ?; emisor_tipo_id text; emisor_identificacion text; emisor_nombre text; receptor_tipo_id text; receptor_identificacion text; receptor_nombre text; moneda varchar(3) default 'USD'; subtotal numeric(20,6) ?; descuento numeric(20,6) ?; propina numeric(20,6) ?; otros_importes numeric(20,6) ?; total numeric(20,6) ?; creado_en timestamptz default now(); actualizado_en timestamptz default now().
- UQ(contribuyente_id,clave_acceso) (NULL distintos). Identidad natural parcial para registros numerados, véase restricciones. Componentes de numeración todos presentes o todos ausentes; dígitos y longitudes exactas. Tipo y dirección separados; emisor/receptor son instantáneas documentales, no FK obligatorias a contribuyentes registrados. Importes no negativos cuando presentes; para retención total de factura puede ser NULL; no mezclar sumas de impuestos y retenciones. No se recalcula valor autorizado. Nota de crédito exige motivo_ajuste para validación; baja interna exige motivo, fecha y actor, solo registros manuales según RF-REG-05 (Excel manual sujeto a aprobación); no cambiar estado_sri. Validar coherencia emisor/receptor con identificación del ámbito según dirección y tipo, con tratamiento explícito de excepciones aprobado antes de admitirlas.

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
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK ámbito documento; linea integer CHECK >0; codigo_impuesto text; codigo_retencion text; base_imponible numeric(20,6) CHECK >=0; porcentaje numeric(12,6) CHECK >=0; valor numeric(20,6) CHECK >=0; periodo_fiscal date ? (primer día de mes, obligatorio al validar); relacion_id uuid ?.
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
- id uuid PK; contribuyente_id uuid FK; item_id uuid FK ámbito item; categoria_id uuid FK ámbito categoria; revisor_acceso_id uuid ? FK ámbito acceso; origen text CHECK IN ('manual','ia','regla'); justificacion text ?; indicador_incertidumbre numeric(5,4) ? CHECK BETWEEN 0 AND 1; estado text CHECK IN ('sugerida','aceptada','rechazada','sustituida'); creado_en timestamptz default now(); revisado_en timestamptz ?.
- Índice único parcial (contribuyente_id,item_id) WHERE estado='aceptada'; revisión requiere revisor y fecha en estados aceptada/rechazada/sustituida; historial, no sobrescribir sugerencias. Indicador no calibrado; convención propuesta: 1 = máxima incertidumbre; umbral y traducción desde confianza deben aprobarse. Justificación depurada, no almacenar respuesta completa.

### consumo_ia
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK ámbito acceso; request_id uuid UQ; proveedor text; modelo text; tokens_entrada integer ? CHECK >=0; tokens_salida integer ? CHECK >=0; costo_estimado numeric(20,6) ? CHECK >=0; moneda varchar(3) ?; resultado text CHECK IN ('exito','error'); creado_en timestamptz default now().
- CHECK costo y moneda ambos presentes o ausentes. Consumo por usuario derivado de acceso.usuario_id; límite configurable por usuario y período en limite_consumo_ia; solicitudes automáticas requieren acceso responsable activo. No almacenar prompts, respuestas completas ni datos tributarios enviados. Métricas desconocidas NULL, no cero inventado.

### parametro
- clave text PK; valor jsonb; descripcion text; actualizado_en timestamptz default now(); actualizado_por uuid FK usuario.
- Lista de claves permitidas y esquema de valor en aplicación; no secretos, reglas fiscales ni autorización dinámica. Solo administración.

## Entidades adicionales — núcleo documental y seguridad (TR-007)

### forma_pago_documento
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK ámbito documento; linea integer CHECK >0; codigo_forma_pago text; importe numeric(20,6) ? CHECK >=0; plazo numeric(12,6) ? CHECK >=0; unidad_tiempo text ?.
- UQ(contribuyente_id,documento_id,linea); plazo/unidad ambos presentes o ausentes; no inventar importes; validar sumas cuando fuente completa.

### documento_inconsistencia
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK ámbito documento; codigo text; estado text CHECK IN ('abierta','resuelta','descartada'); detalle_seguro text; detectada_en timestamptz; resuelta_en timestamptz ?; revisor_acceso_id uuid ? FK ámbito acceso.
- Resolución exige actor y fecha; no copiar datos sensibles en detalle; inconsistencias de candidatos no registrados se guardan en lote_detalle.

### lote_detalle
- id uuid PK; contribuyente_id uuid FK; lote_id uuid FK ámbito lote; documento_id uuid ? FK ámbito documento; orden integer CHECK >0; tipo text ?; direccion text ?; resultado text CHECK IN ('pendiente','descargado','importado','duplicado','rechazado','error'); codigo_error text ?; referencia_origen text ?; ocurrido_en timestamptz; hash_original bytea ? CHECK octet_length=32.
- UQ(contribuyente_id,lote_id,orden); un resultado importado/duplicado exige documento_id; error/rechazado exige código. Contadores de lote derivados por resultado; descargados se cuentan a partir de evidencia de descarga (campo descargado_en timestamptz ?), no por estado terminal. Permite registrar error aun sin documento. No incluir credenciales o datos originales en error.

### documento_revision
- id uuid PK; contribuyente_id uuid FK; documento_id uuid FK ámbito documento; numero integer CHECK >0; origen text CHECK IN ('manual','excel','xml','sri','ocr'); acceso_id uuid FK ámbito acceso; archivo_id uuid ?; motivo text; referencia_privada text ?; hash_contenido bytea ? CHECK octet_length=32; creado_en timestamptz.
- UQ(contribuyente_id,documento_id,numero); FK(contribuyente_id,documento_id,archivo_id) a archivo(contribuyente_id,documento_id,id), añadir UQ correspondiente en archivo. Snapshot protegido referenciado, no duplicar información sensible en auditoría. Antes de reconciliar XML autorizado, conservar versión anterior y discrepancia; revisión de retención y supresión pendiente.

## Entidades adicionales — reservadas para fases funcionales

### parametro_fiscal
- id uuid PK; ejercicio smallint CHECK >=2000; perfil text; codigo text; valor numeric(20,6); unidad text; fuente_oficial text; vigente_desde date; vigente_hasta date ?; version integer CHECK >0; estado text CHECK IN ('borrador','vigente','retirado'); aprobado_por uuid ? FK usuario; aprobado_en timestamptz ?.
- UQ(ejercicio,perfil,codigo,version); vigencia final >= inicial; aprobación y fuente obligatorias antes de activar. Prohibir intervalos activos superpuestos por ejercicio/perfil/código mediante restricción de exclusión o serialización validada. No fijar tasas ni límites de forma anticipada. Parametro genérico sigue separado.

### perfil_fiscal
- id uuid PK; contribuyente_id uuid FK; ejercicio smallint CHECK >=2000; perfil text; cargas_familiares integer ? CHECK >=0; revisado_por uuid FK ámbito acceso; revisado_en timestamptz.
- UQ(contribuyente_id,ejercicio); guardar solo información mínima, sin nombres de dependientes. Campos concretos sujetos a verificación normativa y aprobación; no aplicar reglas de personas naturales a sociedades.

### elegibilidad_fiscal
- id uuid PK; contribuyente_id uuid FK; item_id uuid FK ámbito item; perfil_fiscal_id uuid FK ámbito perfil_fiscal; parametro_fiscal_id uuid ? FK parametro_fiscal; estado text CHECK IN ('pendiente','elegible','no_elegible','no_aplica'); importe_elegible numeric(20,6) ? CHECK >=0; justificacion text ?; revisor_acceso_id uuid ? FK ámbito acceso; revisado_en timestamptz ?; creado_en timestamptz.
- Una decisión vigente por ítem y perfil (campo vigente boolean default true; índice único parcial). Estados concluyentes requieren revisión independiente, justificación y fecha; elegible exige importe y fuente fiscal, verificar ejercicio/perfil del parámetro y monto contra base revisada. No deducir elegibilidad de categoria ni del indicador IA; historial preservado. Si requiere varias referencias legales, diseñar relación adicional en fase fiscal.

### regla_clasificacion
- id uuid PK; contribuyente_id uuid FK; proveedor_tipo_id text; proveedor_identificacion text; firma_item text; categoria_id uuid FK ámbito categoria; confirmado_por uuid FK ámbito acceso; confirmado_en timestamptz; activa boolean default true.
- Índice único parcial por ámbito/proveedor/firma_item donde activa. Firma normalizada de código o descripción revisada; no regla global por proveedor, no aplicar sin confirmación. Historial desactivando versión anterior.

### limite_consumo_ia
- id uuid PK; usuario_id uuid FK usuario; periodo_mes date CHECK primer día del mes; max_tokens bigint ? CHECK >=0; max_costo numeric(20,6) ? CHECK >=0; moneda varchar(3) ?; actualizado_por uuid FK usuario; actualizado_en timestamptz.
- UQ(usuario_id,periodo_mes); al menos un límite; costo/moneda juntos; reservar presupuesto de forma transaccional antes de enviar y reconciliar consumo. No inventar costos faltantes.

### programacion_sri
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK ámbito acceso; autorizacion_id uuid FK ámbito autorizacion; frecuencia text CHECK IN ('diaria','semanal','mensual'); tipo text CHECK IN ('factura','nota_credito','retencion'); direccion text CHECK = 'recibido'; zona_horaria text; regla_periodo text; proxima_ejecucion timestamptz; activa boolean default true.
- Verificar autorización vigente y vinculada al mismo acceso antes de cada ejecución, detener ante CAPTCHA; ventana de fechas y política de reintentos por aprobar. No persistir contraseña por defecto.

### trabajo_procesamiento
- id uuid PK; contribuyente_id uuid FK; acceso_id uuid FK ámbito acceso; lote_id uuid ? FK ámbito lote; documento_id uuid ? FK ámbito documento; tipo text CHECK IN ('sri','xml','ocr','ia'); estado text CHECK IN ('pendiente','procesando','reintento','intervencion','completado','fallido'); idempotencia text; intentos integer default 0 CHECK >=0; max_intentos integer CHECK >0; disponible_en timestamptz; lease_hasta timestamptz ?; codigo_error text ?; referencia_entrada text ?; creado_en timestamptz; actualizado_en timestamptz.
- UQ(contribuyente_id,tipo,idempotencia); intentos <= max_intentos; claim atómico y lease recuperable; entradas privadas referenciadas, nunca secretos. Revalidar acceso y consentimiento; intervención no equivale a reintentar CAPTCHA.

### solicitud_derecho_titular
- id uuid PK; contribuyente_id uuid FK; solicitante_usuario_id uuid FK usuario; tipo text CHECK IN ('acceso','rectificacion','exportacion','eliminacion'); estado text CHECK IN ('recibida','en_revision','atendida','limitada','rechazada'); identidad_verificada_en timestamptz ?; recibida_en timestamptz; respondida_en timestamptz ?; responsable_usuario_id uuid ? FK usuario; motivo_decision text ?; evidencia_ref text ?.
- Decisión final exige verificación, responsable, fecha y motivo; comprobar legitimidad aunque solicitante no tenga acceso documental; evidencia privada y conservación según política. No borrar automáticamente.
