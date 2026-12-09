# Contrato REST preliminar

Prefijo /api/v1, JSON UTF-8 para recursos; HTTPS en despliegue. Contratos orientativos para los siguientes sprints, no endpoints implementados. /health es la excepción de diagnóstico prevista en TR-005.

| Método y ruta | Propósito | Autorización |
|---|---|---|
| GET /health | Disponibilidad básica sin datos sensibles | Pública, respuesta mínima |
| POST /api/v1/auth/login | Inicio de sesión | Credenciales válidas; limitar intentos |
| GET /api/v1/auth/me | Identidad y permisos del usuario | Sesión válida |
| POST /api/v1/auth/logout | Invalidar sesión | Sesión válida |
| GET /api/v1/contribuyentes | Listar ámbitos autorizados | Sesión válida |
| GET /api/v1/contribuyentes/{id}/documentos | Listar por período, tipo y dirección | Lectura en ese contribuyente |
| POST /api/v1/contribuyentes/{id}/documentos | Registrar documento manual | Escritura en ese contribuyente |
| GET /api/v1/contribuyentes/{id}/documentos/{documento_id} | Detalle | Lectura y pertenencia al ámbito |
| GET /api/v1/contribuyentes/{id}/reportes | Consultar resumen | Permiso de reportes |
| GET /api/v1/contribuyentes/{id}/reportes/exportacion | Descargar Excel, PDF o CSV | Permiso de exportación |

Listados: page (desde 1), page_size (máximo propuesto 100), filtros validados, orden estable; respuesta con items, page, page_size, total. Fechas de calendario ISO 8601; instantes UTC; período tributario interpretado con zona America/Guayaquil. Importes decimales serializados como cadenas para evitar redondeos binarios; persistencia NUMERIC. No usar flotantes para cálculos monetarios.

Ejemplo de error sin detalles internos:
```json
{"error":{"code":"VALIDATION_ERROR","message":"Datos inválidos","request_id":"demo-001"}}
```

Códigos: 200 consulta; 201 creación; 204 cierre de sesión; 400 solicitud inválida; 401 no autenticado; 403 permiso insuficiente; 404 recurso inexistente o ajeno cuando convenga evitar enumeración; 409 duplicado/conflicto; 422 campos inválidos; 429 límite; 500 error inesperado sin traza. Normalizar errores FastAPI en implementación. El identificador de contribuyente de la ruta nunca sustituye la autorización en servidor.

```mermaid
sequenceDiagram
    actor U as Usuario
    participant F as React
    participant A as FastAPI
    participant Z as Autorización
    participant S as Servicio documentos
    participant R as Repositorio
    participant P as PostgreSQL
    U->>F: Consultar documentos
    F->>A: GET documentos del contribuyente
    A->>Z: Validar sesión y permiso
    alt No autorizado
        Z-->>A: Denegar
        A-->>F: 401 o 403
    else Autorizado
        Z-->>A: Ámbito validado
        A->>S: Filtros y ámbito
        S->>R: Consulta restringida al contribuyente
        R->>P: SQL parametrizado
        P-->>R: Filas autorizadas
        R-->>S: Resultado
        S-->>A: DTO paginado
        A-->>F: 200 JSON
        F-->>U: Mostrar resultados
    end
```

Escrituras: validar esquema, autorizar contribuyente, validar reglas y deduplicación, guardar documento y detalle en una transacción; rollback ante fallo. Auditoría de éxito vinculada a la transacción cuando corresponda; registrar fallos de seguridad sin datos sensibles. TR-006 definirá restricciones de unicidad, incluida clave de acceso cuando exista. Los registros manuales sin clave requieren estrategia de identidad separada.
