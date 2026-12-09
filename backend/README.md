# Backend — TributaEC

Python 3.13 + FastAPI. API local inicial con engine SQLAlchemy y sesiones disponibles; no abre conexión hasta una operación de persistencia. Sin SRI, OCR ni OpenAI. No hay autenticación implementada.

## Instalación local (PowerShell, desde raíz)
```powershell
py -3.13 -m venv backend/.venv
cd backend
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

No se requiere activar el entorno virtual. No versionarlo. Las dependencias están fijadas por versión; la instalación limpia y resolución de Windows quedan pendientes de verificación.

## Configuración y arranque
Desde backend, copiar la plantilla de la raíz únicamente si no existe .env:
```powershell
if (!(Test-Path ../.env)) { Copy-Item ../.env.example ../.env }
```
Editar el .env local (nunca Git) con APP_ENV=development, una DATABASE_URL PostgreSQL válida y SESSION_SECRET generado aleatoriamente. Para /health (sin conexión) se permite una URL sintética de formato válido, por ejemplo postgresql://fixture:fixture@localhost/tributaec_dev. Usar solo credenciales de una base local de desarrollo/prueba autorizada; nunca versionarlas. Generar una clave local:
```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```
Guardar el resultado solo en el .env privado. Las variables del proceso tienen precedencia sobre el archivo .env de la raíz. Se rechaza configuración inválida al inicio. No compartir secretos, capturas ni volcar Settings.
```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
- http://127.0.0.1:8000/health : {"status":"ok"} (solo proceso API, no verifica BD).
- http://127.0.0.1:8000/docs : Swagger UI (sus recursos visuales predeterminados requieren CDN de FastAPI).
- http://127.0.0.1:8000/openapi.json : contrato JSON local, sin CDN.

## Estructura
app/api: rutas HTTP; app/services: lógica; app/schemas: DTO; app/core: configuración; app/models y app/repositories: reservados para persistencia; tests: unittest y TestClient. Alembic y metadata vacía se incorporan en TR-007.1; las entidades y revisiones se añaden en TR-007.2/3.

## Verificación
Cuatro pruebas nuevas de salud, OpenAPI, arranque inválido y precedencia de .env aprobadas en copia local con Python 3.13.5 y bibliotecas preinstaladas. No se verificó instalación limpia en venv ni render visual de Swagger. El workflow valida instalación y pruebas; su resultado debe comprobarse antes de cerrar. No se modificó frontend.

## TR-007.1 — Persistencia y prueba aislada
SQLAlchemy usa psycopg 3 mediante la URL validada de TR-009; se normaliza postgresql:// a postgresql+psycopg://. No se admiten parámetros query que puedan sustituir host/base, ni URLs de otros motores. El nombre de base debe ser un identificador ASCII simple de hasta 63 caracteres, comenzar con letra o guion bajo y contener solo letras, números y guiones bajos; se rechazan escapes porcentuales en el nombre. Codificar caracteres reservados de usuario/contraseña en la URL. El motor es perezoso, no crea tablas ni conecta durante /health. Las transacciones se cierran siempre; los parámetros SQL se ocultan en excepciones de SQLAlchemy, pero no se deben registrar excepciones de driver sin redacción.

Para prueba local en PostgreSQL 17, crear manualmente en pgAdmin una base desechable tributaec_test y un rol LOGIN de prueba sin SUPERUSER, BYPASSRLS, CREATEDB ni CREATEROLE. No usar una base existente con datos. Conceder CONNECT al rol y ninguna otra autorización innecesaria. Usar contraseña local única; no copiar las credenciales sintéticas del CI. En PowerShell (desde backend), configurar variables privadas de proceso:
```powershell
$env:APP_ENV = "test"
$env:DATABASE_URL = "postgresql+psycopg://<rol>:<clave-codificada>@127.0.0.1:5432/tributaec_test"
$env:SESSION_SECRET = .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
$env:RUN_POSTGRES_TESTS = "1"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m alembic heads
.\.venv\Scripts\python.exe -m alembic current
Remove-Item Env:RUN_POSTGRES_TESTS
```
Reemplazar marcadores antes de ejecutar; limpiar también DATABASE_URL y SESSION_SECRET del proceso al terminar. Alembic rechaza development y destinos sin sufijo _test; el sufijo no demuestra aislamiento real, por lo que se requiere una base desechable y rol separado. No ejecutar upgrade/downgrade en bases reales. TR-007.2 incorpora revisión 0001_identidad; CI usa rol migrador separado y rol de aplicación. Las pruebas de identidad requieren base desechable migrada y RUN_IDENTITY_TESTS=1. RLS y permisos finales se difieren a TR-007.4. TR-007.2/3 añade modelos; TR-007.4 comprueba políticas RLS y migraciones. No usar create_all. La CI usa un contenedor PostgreSQL 17 efímero y credenciales sintéticas de ese servicio, nunca la BD del usuario. La prueba de Windows queda pendiente de ejecución local.

## TR-007.2 — Identidad y acceso
Cinco modelos según diccionario aprobado; UUID generados por PostgreSQL gen_random_uuid(), timestamps con zona, restricciones de formato y relaciones de ámbito. La migración 0001_identidad es independiente del código ORM; CI compara metadata con esquema mediante alembic check. Se añade validación de campos no vacíos de legitimación y fecha de revocación de acceso no anterior a creación. No se implementa hash Argon2id, emisión de tokens, expiración efectiva, autorización API ni RLS todavía. actualizado_en se actualizará explícitamente en servicios; no hay trigger automático. El hash de contraseña es almacenamiento, no comprobación de algoritmo. En CI se aplican y revierten migraciones solo en servicio efímero tributaec_test, con roles distintos; no usar el rol migrador en API. Los permisos DML de fixture no son permisos finales. Las pruebas de identidad hacen rollback de sus datos. No ejecutar comandos de migración local hasta preparar una base desechable y un rol migrador separado.

## TR-007.3 — Núcleo documental
Revisión 0002_documentos depende de 0001_identidad. Doce tablas nuevas, total 17 de núcleo; las 12 reservadas no se crean. FK compuestas/triples, NUMERIC, unicidad parcial y NULLS NOT DISTINCT; triggers de tipo y protección de identidad con dependientes. Se exige motivo y actor en baja manual; Excel no se anula hasta aprobar política. El guard impide cambiar simultáneamente estado interno y oficial. No es una garantía de autorización ni de autenticidad SRI. Pendientes: verificación de identidad emisor/receptor y referencias externas, conciliación aritmética completa, criterio de imputación NC, inmutabilidad de archivos y auditoría por permisos, corrección auditada de identidad y RLS (TR-007.4/B02/B03/B04/B11). Los triggers usan esquema public; RLS futuro debe revisar visibilidad, concurrencia y privilegios. No se inventan tasas. No usar create_all ni ejecutar migraciones sobre datos reales. CI usa PostgreSQL 17 efímero; resultados se registran en el PR.

## TR-007.4
Ver [políticas RLS y aprovisionamiento aislado](../docs/database/rls.md). No usar migrador en runtime. Autenticación funcional queda pendiente.
