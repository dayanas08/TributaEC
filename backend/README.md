# Backend — TributaEC

Python 3.13 + FastAPI. API local inicial; no conecta PostgreSQL, SRI, OCR ni OpenAI. No hay autenticación implementada.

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
Editar el .env local (nunca Git) con APP_ENV=development, una DATABASE_URL PostgreSQL válida y SESSION_SECRET generado aleatoriamente. Para este diagnóstico sin conexión se permite una URL sintética de formato válido, por ejemplo postgresql://fixture:fixture@localhost/tributaec_dev. No usar credenciales reales todavía. Generar una clave local:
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
app/api: rutas HTTP; app/services: lógica; app/schemas: DTO; app/core: configuración; app/models y app/repositories: reservados para persistencia; tests: unittest y TestClient. Alembic se incorpora en TR-007.

## Verificación
Cuatro pruebas nuevas de salud, OpenAPI, arranque inválido y precedencia de .env aprobadas en copia local con Python 3.13.5 y bibliotecas preinstaladas. No se verificó instalación limpia en venv ni render visual de Swagger. El workflow valida instalación y pruebas; su resultado debe comprobarse antes de cerrar. No se modificó frontend.
