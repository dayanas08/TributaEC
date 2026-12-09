# TR-006 — Modelo relacional PostgreSQL 17

## Alcance y decisión
Diseño lógico revisable, no migración ejecutada. Se conservan las 15 entidades del Issue #6 y se añaden dos: sesion (ADR-007, revocación) y documento_relacion (referencias entre comprobantes, incluso si el original aún no está importado). Total: 17. No se almacena contraseña SRI ni se emiten comprobantes. No se asume cumplimiento fiscal ni tasas fijas.

Núcleo previsto: usuario, contribuyente, acceso, autorizacion, sesion, lote, documento, archivo, item, impuesto, retencion, documento_relacion, auditoria. Reservadas para fases de clasificación/IA y configuración: categoria, clasificacion, consumo_ia, parametro. La autorización expresa del contribuyente para operaciones externas no sustituye permisos internos. La tabla autorizacion conserva evidencia y alcance, nunca credenciales.

## Entregables
- [DER lógico](der.md)
- [Diccionario de datos](diccionario.md)
- [Restricciones y seguridad](restricciones.md)
- [Plan de pruebas](verificacion.md)

TR-007 implementará el núcleo con SQLAlchemy/Alembic, revisará tipos y restricciones con PostgreSQL 17 real y comprobará upgrade/downgrade. Las tablas reservadas no se crean automáticamente en TR-007. Los nombres y reglas son propuestas de diseño; política de retención, matriz funcional de permisos, integración SRI y reglas fiscales se validarán en tareas posteriores. No se modifica frontend, backend ni infraestructura.
