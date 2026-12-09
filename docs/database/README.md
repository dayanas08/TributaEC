# TR-006 — Modelo relacional PostgreSQL 17 (revisión 2)

Referencia funcional oficial del proyecto: Sistema WEB SRI.docx, 27-11-2026, capítulo II §§2.03.1–2.03.5. El documento académico no se modifica ni se sube al repositorio. El DDL académico es preliminar; este diseño propone UUID, FK compuestas y separación de estados. No constituye certificación normativa.

Se mantienen las 17 entidades de revisión 1 y se agregan 12: forma_pago_documento, documento_inconsistencia, lote_detalle, documento_revision, parametro_fiscal, perfil_fiscal, elegibilidad_fiscal, regla_clasificacion, limite_consumo_ia, programacion_sri, trabajo_procesamiento y solicitud_derecho_titular. Total 29: 17 núcleo (13 previas + 4 nuevas), 12 reservadas (4 previas + 8 nuevas). No todas se implementan en TR-007. Se preservan las 15 entidades originales. Decisión de ampliar sujeta a aprobación Scrum Master; no se ejecuta DDL.

- [DER](der.md)
- [Diccionario](diccionario.md)
- [Restricciones](restricciones.md)
- [Verificación](verificacion.md)
- [Matriz de trazabilidad](../requirements/trazabilidad.md)
- [Backlog propuesto](../requirements/backlog.md)

TR-007 implementará núcleo con SQLAlchemy/Alembic y pruebas PostgreSQL 17; integraciones se posponen. Revisar matriz de permisos, período de notas de crédito, eliminación interna, fuentes fiscales y retención antes de implementar flujos. No cambiar UX ni código en esta revisión.
