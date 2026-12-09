# Matriz de trazabilidad funcional — TributaEC

Fuente oficial: Sistema WEB SRI.docx, 27-11-2026, capítulo II, tablas 6–15 y 16–41. Los enunciados son síntesis fieles, no sustituyen el texto académico. B01–B12 son paquetes de backlog propuestos, no Issues creados. Las referencias TR son tareas existentes. Todos los estados indican implementación/validación funcional pendiente: hay infraestructura inicial, pero ninguna funcionalidad completa se certifica por el diseño. Los escenarios son pruebas propuestas, no resultados. Las rutas REST se definirán al implementar cada paquete y respetarán /api/v1 y ámbito autorizado.

## RF — 59 requisitos
| ID | Requisito | Datos/componente | Tarea | Prueba de aceptación propuesta | Estado |
|---|---|---|---|---|---|
| RF-USR-01 | Registro, login y logout por correo y contraseña | usuario,sesion | B01 | Registro válido, hash, login y revocación | Pendiente |
| RF-USR-02 | Uno o varios contribuyentes con RUC/cédula y tipo | contribuyente,acceso | B01 | Crear dos ámbitos y rechazar identificación inválida | Pendiente |
| RF-USR-03 | Acceso SRI autorizado sin persistir contraseña por defecto | autorizacion | B07 | Sin autorización denegar; no guardar contraseña | Pendiente |
| RF-USR-04 | Clave API IA en gestor servidor y prueba conectividad | parametro (no secreto) | B08 | Clave inválida y logs sin secreto | Pendiente |
| RF-USR-05 | Roles administrador, contador y contribuyente solo consulta | usuario,acceso | B01 | Contribuyente no escribe; admin no accede sin permiso | Pendiente |
| RF-USR-06 | Categorías, IVA y referencias anuales editables | categoria,parametro_fiscal,perfil_fiscal | B05 | Versionar referencia con fuente y vigencia | Pendiente |
| RF-SRI-01 | Adaptador scraping permitido y alternativa manual | autorizacion,trabajo_procesamiento | B07 | Detener ante restricción y ofrecer carga | Pendiente |
| RF-SRI-02 | Elegir compras, retenciones de ventas y NC compras (recibidos) | lote,documento | B07 | Tres tipos recibidos, sin invertir dirección | Pendiente |
| RF-SRI-03 | Filtro año/mes/rango emisión | lote,documento | B07 | Límites inclusivos y rango inválido | Pendiente |
| RF-SRI-04 | Recuperar XML/RIDE y conservar original | archivo,lote_detalle | B07 | Original y hash; alternativa manual | Pendiente |
| RF-SRI-05 | Extraer XML estructurado sin IA | documento,item,impuesto | B04 | Comparar campos y decimales contra XML sintético | Pendiente |
| RF-SRI-06 | Clave acceso 49 dígitos, deduplicación por ámbito | documento,lote_detalle | TR-007/B02 | Duplicado concurrente y dos ámbitos válidos | Pendiente |
| RF-SRI-07 | Detectar fallo sesión/portal/CAPTCHA y notificar | trabajo_procesamiento,lote_detalle | B07 | Intervención sin evadir control | Pendiente |
| RF-SRI-08 | Sincronización manual y diaria/semanal/mensual | programacion_sri | B07 | Calendario y revocación antes de ejecución | Pendiente |
| RF-SRI-09 | Bitácora fecha usuario tipo cantidades duplicados errores | lote,lote_detalle,acceso | B07 | Conciliar contadores por lote | Pendiente |
| RF-SRI-10 | Vincular NC compra con factura modificada | documento_relacion | B03 | Sustento ausente pendiente; vínculo ajeno rechazado | Pendiente |
| RF-IA-01 | Minimizar descripciones/importes y depurar datos sensibles | trabajo_procesamiento | B08 | Inspeccionar payload sin identificadores/salud identificable | Pendiente |
| RF-IA-02 | Categorías por ítem y elegibilidad separada | categoria,clasificacion,elegibilidad_fiscal | B05/B08 | Factura mixta; categoría no implica elegibilidad | Pendiente |
| RF-IA-03 | JSON categoría incertidumbre justificación, no probabilidad calibrada | clasificacion | B08 | Rechazar JSON inválido y valores fuera de rango | Pendiente |
| RF-IA-04 | Distribuir base e IVA por ítem en factura mixta | item,impuesto,clasificacion | B05/B08 | Sumas conciliadas sin doble conteo | Pendiente |
| RF-IA-05 | Revisión por umbral configurable | clasificacion,documento,parametro | B08 | Incertidumbre alta requiere revisión | Pendiente |
| RF-IA-06 | Corrección manual de categoría | clasificacion,auditoria | B05 | Historial y una clasificación aceptada | Pendiente |
| RF-IA-07 | Reglas proveedor e ítem confirmadas | regla_clasificacion | B05 | No generalizar a otro ítem del proveedor | Pendiente |
| RF-IA-08 | Consumo y límite por usuario/período | consumo_ia,limite_consumo_ia | B08 | Bloquear exceso concurrente y reconciliar tokens | Pendiente |
| RF-IA-09 | Errores/límites con cola y reintentos | trabajo_procesamiento | B08/B06 | Timeout, reinicio y reintentos limitados | Pendiente |
| RF-IA-10 | No enviar credenciales ni datos innecesarios | autorizacion,trabajo_procesamiento | B08 | Prueba de minimización y ausencia de secretos | Pendiente |
| RF-OCR-01 | Cargar PDF JPG PNG individual/lote | archivo,lote,lote_detalle | B09 | Formatos válidos e inválidos | Pendiente |
| RF-OCR-02 | Extraer identificación, número, fecha, autorización, ítems, subtotal, IVA, total y pago | documento,item,impuesto,forma_pago_documento | B09 | Comparar extracción con referencia | Pendiente |
| RF-OCR-03 | Mostrar imagen y campos editables antes de guardar | archivo,trabajo_procesamiento | B09/TR-011 | Corregir candidato antes de confirmar | Pendiente |
| RF-OCR-04 | Validar RUC cuando aplica, numeración y aritmética incluyendo propina | documento,item,impuesto,forma_pago_documento | B09/B02 | Detectar diferencia y formato inválido | Pendiente |
| RF-OCR-05 | Detectar duplicados por clave o RUC/número/fecha | documento,lote_detalle | B09/B02 | Marcar candidato físico sin falso positivo definitivo | Pendiente |
| RF-OCR-06 | Advertir o rechazar imagen ilegible con motivo | lote_detalle,trabajo_procesamiento | B09 | Imagen degradada produce error legible | Pendiente |
| RF-OCR-07 | Enviar documento validado a clasificación | trabajo_procesamiento,documento | B09/B08 | Confirmación encola una sola vez | Pendiente |
| RF-REG-01 | Registrar/importar ventas con cliente detalle IVA total | documento,item,impuesto,lote_detalle | B02/B04 | Venta manual y Excel equivalente | Pendiente |
| RF-REG-02 | Registrar/importar NC venta con vínculo y motivo | documento,documento_relacion | B03/B04 | Motivo obligatorio y factura correspondiente | Pendiente |
| RF-REG-03 | Registrar/importar retenciones compra con sustento período impuesto y valor | retencion,documento_relacion | B03/B04 | Retención emitida con período y código | Pendiente |
| RF-REG-04 | Validar campos identificación numeración fecha y totales | documento,item,impuesto | B02 | Casos inválidos no se consolidan | Pendiente |
| RF-REG-05 | Editar anular eliminar registro manual con auditoría | documento,documento_revision,auditoria | B02 | Baja lógica con motivo; original oficial intacto | Pendiente |
| RF-REG-06 | Adjuntar PDF o imagen respaldo manual | archivo | B02 | Archivo permitido, acceso ajeno denegado | Pendiente |
| RF-REG-07 | Mostrar origen en listados y reportes | documento,documento_revision | B02/B10 | Origen visible y preservado | Pendiente |
| RF-DOC-01 | Filtros tipo fecha proveedor/cliente categoría estado origen | documento,clasificacion | B02/B05 | Combinación de filtros y paginación | Pendiente |
| RF-DOC-02 | Buscar RUC razón social número clave | documento | B02 | Búsqueda por cada campo en ámbito | Pendiente |
| RF-DOC-03 | Detalle con original XML PDF imagen | documento,archivo | B02/TR-011 | Acceso autorizado al original | Pendiente |
| RF-DOC-04 | Estados pendiente clasificación, clasificado, requiere revisión, validado | documento,clasificacion | B05 | Transiciones y revisión obligatoria | Pendiente |
| RF-DOC-05 | Restar NC compra de factura relacionada por categoría | documento_relacion,item,clasificacion | B03/B10 | Ajuste mixto sin doble resta; pendiente si ambiguo | Pendiente |
| RF-DOC-06 | Reclasificar masivamente documentos | clasificacion,auditoria | B05 | Lote autorizado, revisión y auditoría | Pendiente |
| RF-REP-01 | Gastos por categoría mes/año, base IVA total | documento,item,impuesto,clasificacion | B10 | Conciliar totales por período | Pendiente |
| RF-REP-02 | Comparar elegibles con referencias legales ejercicio/perfil sin topes independientes | elegibilidad_fiscal,parametro_fiscal,perfil_fiscal | B05/B10 | Excluir pendientes e inaplicables | Pendiente |
| RF-REP-03 | Retenciones ventas recibidas por período y agente | retencion,documento | B10 | Separar renta/IVA y agente | Pendiente |
| RF-REP-04 | Ventas netas y retenciones compra | documento_relacion,retencion | B10 | Restar NC venta y separar retención emitida | Pendiente |
| RF-REP-05 | Exportar Excel PDF CSV | consultas autorizadas | B10 | Mismos filtros/totales; prevenir fórmulas | Pendiente |
| RF-REP-06 | Dashboard categoría y evolución mensual | consultas autorizadas | B10/TR-011 | Gráficos concilian con resumen | Pendiente |
| RF-REP-07 | Reporte inconsistencias, duplicados y totales | documento_inconsistencia,lote_detalle | B10 | Mostrar pendientes y errores sin duplicar | Pendiente |
| RF-SEG-01 | Auditoría creación modificación clasificación eliminación | auditoria,documento_revision | B11 | Actor fecha acción resultado sin secretos | Pendiente |
| RF-SEG-02 | Cifrado reposo de credenciales si autorizadas, token IA y archivos | archivo,gestor externo | B11/B07/B08 | Verificar cifrado y ausencia de secretos en BD/logs | Pendiente |
| RF-SEG-03 | Finalidad base legitimación consentimiento y revocación | autorizacion | B01/B11 | Revocación impide nuevo acceso externo | Pendiente |
| RF-SEG-04 | Inactividad y bloqueo intentos fallidos | usuario,sesion | B01 | Expiración y bloqueo controlado | Pendiente |
| RF-SEG-05 | Respaldos periódicos BD y archivos | infraestructura | B11 | Restaurar copia aislada | Pendiente |
| RF-SEG-06 | Derechos acceso rectificación exportación eliminación según procedencia | solicitud_derecho_titular | B11 | Petición verificada, decisión y conservación | Pendiente |

## RNF — 15 requisitos
| ID | Requisito | Datos/componente | Tarea | Prueba propuesta | Estado |
|---|---|---|---|---|---|
| RNF-01 | 500 comprobantes como meta de prueba, medir duración y errores | lote,lote_detalle | B12 | Lote sintético de 500; registrar tiempo/errores | Pendiente |
| RNF-02 | Importación manual ante indisponibilidad SRI/IA | documento,lote | B04/B12 | Simular caída sin bloquear manual | Pendiente |
| RNF-03 | Hash adaptativo sesiones expiración bloqueo | usuario,sesion | B01 | Pruebas hash, bloqueo y expiración | Pendiente |
| RNF-04 | HTTPS cifrado reposo secretos fuera registros | infraestructura,archivo | B11 | Inspección TLS, almacenamiento y logs | Pendiente |
| RNF-05 | Permisos y pertenencia en cada consulta | acceso,tablas ámbito | TR-007/B01 | Pruebas negativas entre ámbitos | Pendiente |
| RNF-06 | Finalidad base legal minimización transferencias | autorizacion | B11/B08 | Revisión de tratamiento antes de integración | Pendiente |
| RNF-07 | Transacciones unicidad decimales | documento,item,impuesto | TR-007/B02 | Rollback, concurrencia y Decimal | Pendiente |
| RNF-08 | Interfaz adaptable español errores revisión original | frontend | TR-011/B12 | Tareas de usuario y móvil | Pendiente |
| RNF-09 | Navegadores actuales y formatos definidos | frontend,adaptadores | B12 | Matriz navegador/formato | Pendiente |
| RNF-10 | Auditoría actor acción fecha entidad resultado sin secretos | auditoria | B11 | Evento completo y redacción segura | Pendiente |
| RNF-11 | Copias programadas y recuperación demostrada | infraestructura | B11 | Restauración aislada | Pendiente |
| RNF-12 | Separar adaptadores SRI OCR IA reportes e interfaces | arquitectura | TR-002/B06/B07/B08/B09/B10 | Revisión de dependencias y contratos | Pendiente |
| RNF-13 | Reintentos limitados cola persistente y fallo | trabajo_procesamiento | B06 | Reinicio y recuperación lease | Pendiente |
| RNF-14 | Límite consumo IA y uso período | limite_consumo_ia,consumo_ia | B08 | Límite y resumen mensual | Pendiente |
| RNF-15 | Teclado etiquetas contraste | frontend | TR-011/B12 | Prueba teclado y contraste | Pendiente |

## RN — 10 reglas
| ID | Regla | Datos/componente | Tarea | Prueba propuesta | Estado |
|---|---|---|---|---|---|
| RN-01 | Clave única por contribuyente e identidad física compuesta revisada | documento | TR-007/B02 | Duplicado por ámbito y candidato ambiguo | Pendiente |
| RN-02 | XML autorizado prevalece; conservar discrepancias y origen | documento_revision,archivo,documento_inconsistencia | B04 | Reconciliar sin destruir versión | Pendiente |
| RN-03 | NC vinculada a factura del ámbito, pendiente sin sustento, período definido | documento_relacion | B03/B10 | Vínculo ajeno inválido y ajuste una vez | Pendiente |
| RN-04 | Sugerencia incierta requiere revisión y elegibilidad independiente | clasificacion,elegibilidad_fiscal | B05/B08 | No validar por confianza sola | Pendiente |
| RN-05 | Retenciones por período e impuesto, no gasto | retencion | B03/B10 | Agrupación sin sumar a gasto | Pendiente |
| RN-06 | Parámetros fiscales ejercicio/perfil/fuente versionados | parametro_fiscal,perfil_fiscal | B05 | Rechazar solape y ausencia fuente | Pendiente |
| RN-07 | Anulación interna no altera estado oficial y conserva auditoría | documento,auditoria | B02 | Estado SRI intacto | Pendiente |
| RN-08 | Solo ámbitos autorizados y sin evadir portal | acceso,autorizacion | B01/B07 | Denegar ajeno y detener CAPTCHA | Pendiente |
| RN-09 | No enviar secretos ni datos innecesarios | autorizacion,trabajo_procesamiento | B07/B08/B11 | Inspección payload/log | Pendiente |
| RN-10 | Reportes separan validados pendientes anulados y beneficio fiscal | documento,elegibilidad_fiscal | B10 | Totales separados y exclusiones | Pendiente |

## CU — 26 casos de uso
Vínculos RF/RN reproducen la trazabilidad académica; tareas y pruebas son propuestas técnicas.
| ID | Caso | RF | RN | Tarea | Escenario alternativo/aceptación | Estado |
|---|---|---|---|---|---|---|
| CU-01 | Iniciar sesión | RF-USR-01, RF-SEG-04 | RN-08 | B01 | Credencial inválida registra intento; sesión válida | Pendiente |
| CU-02 | Registrar contribuyente | RF-USR-02, RF-SEG-03 | RN-08 | B01 | Sin autorización no guardar | Pendiente |
| CU-03 | Configurar acceso SRI | RF-USR-03, RF-SRI-01 | RN-08, RN-09 | B07 | CAPTCHA suspende; alternativa manual | Pendiente |
| CU-04 | Configurar API y parámetros | RF-USR-04, RF-USR-06 | RN-06, RN-09 | B05/B08 | Rechazar clave inválida o fuente ausente | Pendiente |
| CU-05 | Gestionar roles | RF-USR-05 | RN-08 | B01 | Rechazar elevación no autorizada | Pendiente |
| CU-06 | Sincronizar comprobantes | RF-SRI-01, RF-SRI-02, RF-SRI-03, RF-SRI-04, RF-SRI-07, RF-SRI-08, RF-SRI-09 | RN-08 | B07 | Lote y fallo de portal trazable | Pendiente |
| CU-07 | Procesar XML | RF-SRI-05, RF-DOC-03 | RN-02 | B04 | XML inválido no consolidado | Pendiente |
| CU-08 | Detectar duplicados | RF-SRI-06, RF-OCR-05 | RN-01, RN-02 | TR-007/B02 | Conflicto a revisión | Pendiente |
| CU-09 | Vincular nota de crédito | RF-SRI-10, RF-DOC-05, RF-REG-02 | RN-03 | B03 | Original ausente queda pendiente | Pendiente |
| CU-10 | Clasificar ítems con IA | RF-IA-01, RF-IA-02, RF-IA-03, RF-IA-04, RF-IA-05, RF-IA-07, RF-IA-10 | RN-04, RN-09 | B08/B05 | Respuesta ambigua a revisión | Pendiente |
| CU-11 | Revisar clasificación | RF-IA-06, RF-DOC-04, RF-DOC-06 | RN-04, RN-10 | B05 | Revisión independiente elegibilidad | Pendiente |
| CU-12 | Controlar consumo IA | RF-IA-08, RF-IA-09 | RN-09 | B08 | Suspender por límite preservando cola | Pendiente |
| CU-13 | Cargar y leer factura escaneada | RF-OCR-01, RF-OCR-02, RF-OCR-03, RF-OCR-04, RF-OCR-05, RF-OCR-06, RF-OCR-07 | RN-01, RN-02, RN-04 | B09 | Imagen ilegible pide corrección | Pendiente |
| CU-14 | Registrar factura de venta | RF-REG-01, RF-REG-04, RF-REG-06, RF-REG-07 | RN-01, RN-07 | B02 | Duplicado o campos inválidos a revisión | Pendiente |
| CU-15 | Registrar nota de crédito de venta | RF-REG-02 | RN-03 | B03 | Sin factura queda pendiente | Pendiente |
| CU-16 | Registrar retención de compra | RF-REG-03, RF-REG-04 | RN-05 | B03 | Valor inconsistente requiere revisión | Pendiente |
| CU-17 | Importar Excel | RF-REG-01, RF-REG-02, RF-REG-03, RF-REG-04, RF-REG-07 | RN-01, RN-02 | B04 | Filas inválidas con detalle | Pendiente |
| CU-18 | Consultar documentos | RF-DOC-01, RF-DOC-02, RF-DOC-03, RF-DOC-04 | RN-08, RN-10 | B02/B05 | Acceso ajeno denegado | Pendiente |
| CU-19 | Editar o anular registro interno | RF-REG-05, RF-SEG-01 | RN-07 | B02 | No alterar oficial | Pendiente |
| CU-20 | Generar reporte de gastos | RF-REP-01, RF-REP-02, RF-DOC-05 | RN-03, RN-06, RN-10 | B10 | Pendientes excluidos y advertidos | Pendiente |
| CU-21 | Generar reporte de retenciones y ventas | RF-REP-03, RF-REP-04 | RN-03, RN-05 | B10 | Nota sin vínculo advertida | Pendiente |
| CU-22 | Exportar reporte | RF-REP-05 | RN-08, RN-10 | B10 | Exportación respeta ámbito y filtros | Pendiente |
| CU-23 | Consultar dashboard e inconsistencias | RF-REP-06, RF-REP-07 | RN-10 | B10/TR-011 | Mostrar cobertura incompleta | Pendiente |
| CU-24 | Auditar operaciones | RF-SEG-01, RF-SRI-09 | RN-07, RN-09 | B11 | Sin secretos, permiso requerido | Pendiente |
| CU-25 | Respaldar y recuperar | RF-SEG-05 | RN-08, RN-09 | B11 | Restauración aislada y alerta fallo | Pendiente |
| CU-26 | Gestionar derechos del titular | RF-SEG-03, RF-SEG-06 | RN-07, RN-08, RN-09 | B11 | Evaluar conservación y limitar cuando procede | Pendiente |
