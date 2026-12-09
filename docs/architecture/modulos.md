# Módulos y límites funcionales

| Módulo | Responsabilidad | Datos conceptuales |
|---|---|---|
| Autenticación y autorización | Identidad, sesiones, roles, comprobación de acceso por operación | usuario, acceso |
| Contribuyentes | Perfil tributario y vinculación autorizada de usuarios | contribuyente, acceso, autorizacion |
| Documentos | Registro, validación, normalización, consulta y deduplicación; facturas, notas de crédito, retenciones emitidas y recibidas | documento, archivo, item, impuesto, retencion, lote |
| Reportes | Consultas por contribuyente y período, resúmenes y exportaciones Excel/PDF/CSV | Lectura de documentos y categorías |
| Auditoría | Registro de operaciones relevantes y resultado sin secretos | auditoria |
| Clasificación futura | Categorías y sugerencias revisables; consumo de IA | categoria, clasificacion, consumo_ia, parametro |

Entidades conceptuales alineadas con TR-006; claves, cardinalidades y esquema definitivo se revisarán allí. Una persona puede tener acceso a varios contribuyentes; el rol por sí solo no habilita acceso a todos. Administrador gestiona configuración y accesos según autorización; contador opera contribuyentes asignados; contribuyente consulta y opera su propio ámbito conforme a permisos. Matriz detallada de permisos pendiente de aprobación funcional.

Documentos acepta datos manuales y, en fases de funcionalidad, importación Excel/XML validada; conserva origen y dirección emitido/recibido. Reportes reutiliza consultas autorizadas y no modifica documentos. No se asumirán tasas tributarias fijas ni se recalculará un comprobante autorizado como si fuera una nueva emisión.

## Puertos de integración reservados (conceptuales, no implementados)

| Puerto | Entrada | Salida | Condiciones |
|---|---|---|---|
| SriDocumentSource | Contribuyente autorizado, período y tipo | Documentos originales y estado de recuperación | Adaptador futuro; autorización comprobada, credenciales fuera de Git |
| OcrExtractor | Archivo permitido y contexto | Campos candidatos y confianza/advertencias | Revisión humana; no persiste automáticamente |
| ExpenseClassifier | Datos mínimos de ítems y categorías permitidas | Sugerencia de categoría, confianza si disponible, advertencias | Sin enviar credenciales; revisión humana; no confiar en texto externo como instrucciones |

El servicio de documentos valida resultados antes de guardar; los adaptadores no escriben directamente en las tablas. Errores externos se normalizan y no exponen secretos. Los contratos son decisiones propuestas, no clases existentes.

```mermaid
flowchart LR
    D["Servicio de documentos"] --> V["Validación y normalización"]
    V --> R["Repositorio"]
    D -.-> S["Puerto SRI futuro"]
    D -.-> O["Puerto OCR futuro"]
    D -.-> C["Puerto clasificación futuro"]
    S -.-> SA["Adaptador SRI"]
    O -.-> OA["Adaptador OCR"]
    C -.-> CA["Adaptador OpenAI"]
```
