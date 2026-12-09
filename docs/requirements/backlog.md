# Backlog propuesto a partir de la línea base académica

No crea Issues ni asigna sprint o estimación sin aprobación. IDs B01–B12 son paquetes de trabajo; dividir en historias estimables en refinamiento. Prioridades de requisitos se conservan en documento académico; prioridad de paquete propuesta alta salvo indicación. TR-006 debe aprobarse antes de TR-007. TR-008 y TR-010 se actualizan con modelo revisado; TR-011 sigue descubrimiento UX, sin implementar rediseño.

| Paquete | Alcance / criterio de salida | Dependencias | Prioridad propuesta |
|---|---|---|---|
| B01 Identidad, permisos y contribuyentes | Registro/login/logout, hash, bloqueo, sesión inactiva, perfiles, acceso por rol y consentimiento; contribuyente solo lectura; pruebas negativas por ámbito | TR-007 | Alta |
| B02 Núcleo documental | CRUD interno manual de ventas, estados, búsqueda, filtros, originales, revisión de discrepancias y baja lógica auditada; importes Decimal y deduplicación | B01, TR-007 | Alta |
| B03 Conciliación y retenciones | NC compra/venta con motivo y vínculo, retenciones recibidas/practicadas por período, ajustes verificables y pendientes | B02 | Alta |
| B04 Ingesta local XML/Excel | Parser sin IA, originales, previsualización Excel, lotes/rechazos, reconciliación XML autorizado y alternativa manual | B02/B03 | Alta |
| B05 Clasificación manual y referencias fiscales | Catálogo consumo, reglas proveedor+ítem, revisión masiva, elegibilidad independiente y referencias versionadas por ejercicio/perfil/fuente | B02/B03 | Alta |
| B06 Procesamiento persistente | Cola, idempotencia, leases, reintentos limitados, intervención y recuperación; sin integración externa aún | B04, TR-007 (migración adicional) | Alta |
| B07 SRI | Revisar prototipo Playwright reportado y condiciones de acceso, adaptar descarga autorizada, programación/bitácora, detener ante controles, alternativa manual | B01/B04/B06/B11 (privacidad previa) | Alta |
| B08 IA | Gestor secreto, minimización, JSON, incertidumbre/justificación, reglas revisadas, consumo/límites, cola y revisión humana | B05/B06/B11 (evaluación previa) | Alta |
| B09 OCR | PDF/JPG/PNG, extracción de campos y pago, vista original/corrección, duplicados, confirmación y encolado clasificación | B04/B06/B08/TR-011 | Alta |
| B10 Reportes | Gastos base/IVA/total, NC, elegibilidad, ventas netas, retenciones separadas, inconsistencias, dashboard y exportaciones | B03/B05/B04/TR-011 | Alta |
| B11 Seguridad, privacidad y operación | Auditoría, cifrado, TLS, gestión secretos, derechos, copias/restauración y evaluación de transferencia; dividir controles previos a integraciones de operación final | TR-007/B01 | Alta |
| B12 Evaluación integral | 500 comprobantes sintéticos, cobertura y exactitud de extracción/clasificación con referencia, conciliación, rendimiento antes/después, navegadores y accesibilidad, pruebas de permisos | B01–B11/TR-011 | Alta |

Orden recomendado: núcleo y reportes básicos primero; luego procesamiento persistente, SRI, IA y OCR (OCR último de integraciones, según planificación). Seguridad transversal desde el núcleo; no esperar al último sprint. B10 puede entregar incrementos previos a IA/OCR usando clasificación manual. El alcance excluye emisión, firma, autorización oficial, declaraciones, pagos, contabilidad integral y certificación de deducibilidad. No eludir CAPTCHA. No afirmar ahorro ni calidad sin medición.

## Decisiones que requieren aprobación
- Identidad RUC/cédula de una misma persona: reconciliar manualmente con evidencia, no asumir equivalencias.
- Contribuyente solo consulta/exportación; alcance del administrador y permisos de contador.
- Período y criterio de imputación de notas de crédito y asignación de ajustes mixtos.
- Parámetros por ejercicio/perfil, reglas legales, fuentes oficiales y datos mínimos de cargas familiares; sin valores predeterminados inventados.
- Retención documental, eliminación lógica, respaldo, derechos y condiciones de acceso al SRI/transferencias externas.
- Umbral y semántica de incertidumbre IA; catálogo base de consumo editable.
