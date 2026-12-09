# Registro de decisiones y restricciones

Todas las decisiones nuevas se proponen para aprobación en TR-002.

| ID | Decisión | Justificación y alternativa |
|---|---|---|
| ADR-001 | Monolito modular de tres capas | Equipo pequeño, despliegue y transacciones simples; microservicios añadirían operación y fallos distribuidos. Riesgo: acoplamiento si no se respetan módulos. |
| ADR-002 | React/TypeScript/Tailwind, FastAPI/Python 3.13, PostgreSQL 17 | Stack aprobado para el proyecto; validar versiones de dependencias al inicializar. |
| ADR-003 | SQLAlchemy y Alembic | Migraciones versionadas y acceso parametrizado; evitar cambios manuales de esquema como fuente de verdad. |
| ADR-004 | REST versionada y esquemas explícitos | Contratos verificables y OpenAPI; no añadir GraphQL sin necesidad. |
| ADR-005 | Autorización por contribuyente y operación | Evitar exposición entre clientes; no confiar en UI ni IDs enviados. |
| ADR-006 | Adaptadores externos diferidos | Núcleo comprobable con fixtures; no depender de disponibilidad SRI, OCR ni OpenAI. |
| ADR-007 | Sesión opaca revocable en cookie HttpOnly | Propuesta para web de mismo origen; Secure en HTTPS, SameSite y defensa CSRF en mutaciones. Evitar tokens persistentes en localStorage. Revisar persistencia de sesiones con TR-006. |

## Seguridad y calidad
- Hash de contraseñas con Argon2id propuesto; no guardar contraseñas en claro. Secretos en configuración externa; TR-009 concreta controles.
- Comprobar permisos en servidor en cada acceso, incluidos detalles, exportaciones y archivos. Pruebas cruzadas de contribuyentes obligatorias.
- TLS en producción; frontend/API mismo origen mediante proxy cuando se despliegue. En desarrollo permitir solo orígenes explícitos; no CORS comodín con credenciales.
- Validar tamaño, tipo y contenido de archivos; parser XML sin entidades externas; impedir traversal; sanitizar celdas de exportaciones para evitar fórmulas inyectadas.
- No guardar credenciales SRI, tokens, XML reales ni datos personales en Git. Logs con request_id, sin secretos ni contenido de documentos.
- Transacciones, restricciones únicas, índices según consultas y paginación; importes NUMERIC. Copias de seguridad y restauración verificadas antes de producción.
- Usabilidad: formularios con etiquetas, teclado, mensajes de error y diseño adaptable.
- No definir SLA, concurrencia ni retención definitiva sin requisitos medibles y aprobación. No afirmar conformidad legal sin revisión específica.

## Despliegue inicial

```mermaid
flowchart LR
    B["Navegador local"] --> F["Vite dev server"]
    F -->|Proxy API| A["FastAPI local"]
    A --> D[("PostgreSQL local")]
```

Desarrollo nativo Windows, sin Docker ni WSL obligatorios. Puerto frontend 5173, API 8000 y PostgreSQL 5432 como valores locales propuestos, configurables. No exponer BD a Internet. Producción, almacenamiento de archivos y política de copias quedan pendientes de diseño detallado; no se despliega infraestructura en TR-002.
