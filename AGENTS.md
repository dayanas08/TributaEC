# AGENTS.md — TributaEC

Instrucciones compartidas para cualquier agente de IA que trabaje en este repositorio. Aplican también a los cambios propuestos por herramientas locales. Las Skills personales son opcionales y no pueden contradecir estas reglas. Si tu herramienta no carga AGENTS.md automáticamente, el desarrollador debe proporcionártelo explícitamente. No asumir acceso al repositorio ni a herramientas que no estén disponibles.

## Antes de programar
- Leer el Issue asignado, sus dependencias y criterios de aceptación. No iniciar tareas no autorizadas ni asignarlas a otros por iniciativa propia.
- Revisar el estado de Git, la última versión de develop y los cambios locales. No sobrescribir trabajo ajeno ni descartar cambios sin permiso.
- Consultar README.md, docs/convenciones.md, docs/flujo-git.md y docs/architecture/decisiones.md. Según la tarea, revisar docs/architecture/api-rest.md, docs/database/diccionario.md, docs/database/restricciones.md, docs/database/rls.md, docs/requirements/trazabilidad.md y docs/requirements/backlog.md, además del código y pruebas actuales.
- Si hay contradicciones entre requerimientos, código o documentación, informar al responsable y solicitar decisión antes de cambiar el alcance. No inventar reglas fiscales, resultados ni requisitos.

## Arquitectura y código
- Monorepo: frontend React + TypeScript + Tailwind; backend Python 3.13 + FastAPI + SQLAlchemy; PostgreSQL 17 y Alembic. Monolito modular de tres capas. No introducir frameworks, dependencias o servicios adicionales sin justificación y aprobación.
- API REST /api/v1, salvo /health; contratos explícitos, validación en servidor, valores monetarios Decimal/NUMERIC y serialización decimal conforme a la arquitectura. Seguir convenciones existentes de nombres y separación de responsabilidades.
- Desarrollo nativo Windows; no imponer Docker, WSL ni herramientas adicionales. Conservar archivos de dependencias y lockfile.
- No cambiar UX, estilos o flujos aprobados sin autorización. SRI, OCR e IA externa se implementan solo en sus Issues autorizados, después del núcleo. No anticipar tablas reservadas.
- La documentación académica y sus entregables son responsabilidad de Dayana; no editarlos sin petición expresa. Actualizar documentación técnica pertinente al cambio.

## Desarrollo evolutivo de base de datos
- Se permite construir, probar, corregir y refactorizar iterativamente. No usar Code and Fix como excusa para saltar diseño, pruebas o revisión.
- Nuevas tablas y correcciones de esquema requieren Issue, revisión de impacto, diccionario/DER y trazabilidad actualizados, migración Alembic nueva y pruebas. No reescribir migraciones integradas ni usar create_all como sustituto.
- Respetar UUID, claves compuestas/triples de ámbito, unicidad, NUMERIC y estados separados. No alterar datos oficiales ni inventar tasas. No borrar datos para resolver incompatibilidades.
- Ejecutar migraciones únicamente en PostgreSQL 17 desechable, APP_ENV=test y base con sufijo _test, verificando destino y rol. Nunca ejecutar downgrade destructivo en bases reales. Coordinar revisiones concurrentes para evitar múltiples heads accidentales.

## Seguridad y privacidad
- Repositorio privado. Nunca subir .env reales, credenciales, tokens, perfiles de navegador, sesiones, ZIP del scraper, comprobantes reales ni datos personales de clientes. Usar fixtures sintéticos y secretos externos. No compartir información tributaria con IA externa sin autorización y controles aplicables.
- Autorizar cada operación en servidor; RLS es defensa adicional, no sustituto. Contexto por contribuyente validado y transaccional, nunca confiar en IDs del navegador. Separar migrador, identidad y aplicación; no conceder BYPASSRLS, privilegios de propietario ni desactivar políticas para pasar pruebas.
- Mantener consultas parametrizadas, auditoría sin secretos, permisos mínimos y protección de archivos. No eludir CAPTCHA ni controles del SRI.
- No afirmar seguridad completa ni cumplimiento legal a partir de una prueba aislada. Si un check falla, investigar y corregir sin debilitar controles.

## Git y colaboración
- Una tarea por rama desde develop actualizado: feature/<ID>-descripcion o fix/<ID>-descripcion; commits tipo(ID): descripción. Mantener compatibilidad con repositorio Git SHA-256 y workflows existentes.
- No push directo a main/develop, force push, reset destructivo ni reescritura de ramas compartidas. Revisar diff y añadir rutas explícitas.
- PR hacia develop con Refs #Issue, objetivo, cambios, pruebas realmente ejecutadas, riesgos, decisiones y pendientes. Mantener borrador si CI falla o sigue pendiente. No fusionar ni cerrar Issues sin aprobación explícita de Scrum Master. Si el PR es propio, solicitar revisión humana independiente cuando corresponda.
- Cambios de alcance, contratos y migraciones compartidas se coordinan antes de editar. No modificar trabajo de otros integrantes sin acuerdo.

## Pruebas y entrega
- Backend: desde backend, ejecutar python -m unittest discover -s tests -v en entorno virtual Python 3.13; pruebas de integración opt-in conforme al README y workflow, con PostgreSQL aislado. Verificar migraciones y RLS cuando corresponda.
- Frontend: desde frontend, npm ci, npm run lint y npm run build conforme a scripts existentes. No cambiar lockfile sin motivo.
- Consultar GitHub Actions del commit exacto. No afirmar que pruebas omitidas, no ejecutadas o pendientes pasaron. No eliminar ni relajar pruebas para ocultar fallos.
- Informar al finalizar: Issue, rama, archivos, evidencia de pruebas, limitaciones, decisiones no autorizadas pendientes y enlace PR. Mantener cambios mínimos y revisables.
- Si no puedes ejecutar herramientas o acceder a archivos, dilo y solicita evidencia; nunca simules acciones.

Las instrucciones locales pueden complementar estas reglas, no reemplazarlas. Las reglas de colaboración requieren revisión humana y protección de ramas; AGENTS.md no impone controles técnicos por sí solo.
