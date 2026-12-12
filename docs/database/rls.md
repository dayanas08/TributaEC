# TR-007.4 — Seguridad por ámbito y roles PostgreSQL 17

## Alcance y decisiones
La revisión 0003_rls aplica ENABLE/FORCE RLS a las 13 tablas con ámbito (acceso, autorizacion y 11 documentales), contribuyente por id y auditoria por contribuyente_id: 15 tablas. Usuario y sesion no se exponen al rol documental. Roles grupales NOLOGIN tributaec_app y tributaec_identity deben existir antes de migrar; no son propietarios ni tienen BYPASSRLS. Un login migrador independiente posee las tablas. Las credenciales de logins se aprovisionan fuera del repositorio. Los grupos no deben concederse conjuntamente a un mismo login; no usar migrador en aplicación. Revocar CREATE en esquema público a PUBLIC; no otorgar TRUNCATE, DDL ni membresías privilegiadas a runtime.

| Recurso | tributaec_app | tributaec_identity |
|---|---|---|
| usuario, sesion | ninguno | SELECT/INSERT/UPDATE |
| acceso, contribuyente | SELECT por ámbito | SELECT para arranque de identidad |
| autorizacion | SELECT por ámbito | ninguno |
| documentos y detalles | SELECT/INSERT/UPDATE por ámbito, sin DELETE | ninguno |
| archivo, documento_revision | SELECT/INSERT por ámbito | ninguno |
| auditoria | SELECT/INSERT por ámbito no nulo | ninguno |
| alembic_version | ninguno | ninguno |

El rol de identidad puede leer las membresías y contribuyentes para resolver identidad antes de establecer contexto; no tiene acceso documental. La autenticación funcional, validación de sesión, asignación/revocación de accesos, matriz de roles de usuario, alta de contribuyentes y canal restringido de auditoría global/denegaciones se implementan en B01/B11.1; por ahora se deniegan escrituras de acceso y contribuyente a ambos roles. Sin contexto, no hay filas documentales; auditoría global no se expone. No confundir rol SQL técnico con rol de usuario. Los permisos de actualización de detalles son provisionales hasta definir servicios auditados. El contexto GUC no es una credencial: una ejecución SQL arbitraria puede cambiarlo. No protege frente a un runtime comprometido, ni elimina canales laterales de FK/unicidad. Autorización por operación y consultas parametrizadas siguen obligatorias.

## Aprovisionamiento de prueba (solo instancia desechable)
El administrador de una instancia PostgreSQL 17 aislada debe crear la base terminada en _test, los dos grupos NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE y logins independientes con esas mismas restricciones. Otorgar un grupo a cada login runtime, CONNECT a la base, USAGE al esquema; al migrador USAGE/CREATE y propiedad de tablas, nunca a runtime. No conceder privilegios por defecto globales a runtime. La CI contiene un ejemplo reproducible con credenciales sintéticas efímeras. No ejecutar estos comandos sobre bases existentes.

En backend, APP_ENV=test, DATABASE_URL del migrador de prueba y SESSION_SECRET privado:
- python -m alembic upgrade head
- python -m alembic check
- python -m alembic current
- En base descartable exclusivamente, python -m alembic downgrade base y upgrade head para reproducibilidad.

La CI ejecuta las pruebas de restricciones previas en revisión 0002 con rol fixture temporal, retira todos sus privilegios antes de 0003, y ejecuta las pruebas RLS con logins separados. El rol fixture legado no forma parte del despliegue. Las pruebas RLS usan fixtures sintéticos sembrados por migrador antes de activar FORCE RLS y eliminados al destruir el contenedor. No se concede bypass al runtime. El downgrade desactiva RLS y revoca grants; no recrea permisos inseguros previos ni elimina grupos externos. Validar propiedades de roles, permisos y esquema antes de producción. Alembic continúa limitado a _test.

## Contexto de transacción
Usar contributor_transaction(factory, UUID autorizado) solo después de verificar identidad y acceso activo en el futuro servicio B01. set_config(..., true) se aplica al ámbito de una transacción; no hacer commit intermedio ni ejecutar SQL arbitrario. El cierre/rollback limpia el contexto. Los triggers existentes consultan padres/hijos dentro del ámbito, sin SECURITY DEFINER. La aplicación no puede modificar el contribuyente de una fila hacia otro ámbito. Las pruebas demuestran escenarios concretos, no seguridad absoluta ni cumplimiento tributario. La validación Windows local sigue pendiente.

## Regresión TR-007.4
La ejecución 48410441671 falló porque test_audit_append_only persistió un evento que alteró el conteo de otra prueba (2 frente a 1). Se propone revertir las escrituras de prueba mediante savepoints, comprobar la ausencia del evento después del commit exterior y repetir la suite RLS en orden inverso sobre los mismos fixtures. La prueba de cambio de ámbito distingue la restricción del trigger BEFORE UPDATE (23514, documento con dependientes) de WITH CHECK de RLS (42501, documento temporal sin dependientes). No se modifican políticas, privilegios ni migraciones. Resultados definitivos pendientes del nuevo workflow; no aprobar ni fusionar hasta verificar regresiones y reconstrucción completa.
