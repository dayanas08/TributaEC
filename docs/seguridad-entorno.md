# Seguridad y entorno local — TR-009

## Configuración
La aplicación futura debe llamar a load_settings al iniciar y detenerse ante ConfigurationError. El módulo usa exclusivamente la biblioteca estándar de Python 3.13 y lee variables del proceso; no carga archivos .env automáticamente. Los ejemplos son plantillas, no credenciales. Para desarrollo en PowerShell, desde backend:

```powershell
$env:APP_ENV = "development"
$env:DATABASE_URL = Read-Host "URL PostgreSQL local (usuario y contraseña codificados para URL)"
$env:SESSION_SECRET = py -3.13 -c "import secrets; print(secrets.token_urlsafe(48))"
py -3.13 -c "from app.core.config import load_settings; load_settings(); print('Configuracion valida')"
```

Read-Host muestra el valor en pantalla durante la entrada; usar una terminal privada o un mecanismo seguro de inyección de secretos. No copiar la URL a chats, capturas, logs ni comandos guardados en historial. Las variables duran la sesión de PowerShell. Si se usa un archivo .env local, TR-005 deberá integrar un cargador explícito con precedencia de variables del proceso; por ahora no es leído. El esquema propuesto es postgresql+psycopg://usuario:contraseña@localhost:5432/base (codificar caracteres reservados). Crear roles y bases en TR-006/007, no usar postgres como cuenta de aplicación.

Para pruebas, APP_ENV=test y una base independiente con nombre terminado en _test; utilizar un rol que no tenga acceso a la base de desarrollo. El sufijo es una defensa adicional, no garantiza aislamiento por sí mismo. Producción se rechaza hasta definir despliegue seguro. No hay variables SRI ni OpenAI todavía.

## Mínimo privilegio y aislamiento
- Rol de ejecución sin superusuario, DDL ni acceso a otras bases; rol de migración separado. Revisar GRANT y revocar accesos innecesarios al configurar PostgreSQL.
- Autenticar y comprobar permiso por operación y contribuyente en servidor; filtrar cada consulta, detalle, archivo, reporte y exportación por ámbito autorizado. Denegar por defecto. No confiar en ID ni rol enviado por navegador.
- Sesiones opacas revocables, cookies HttpOnly/Secure en HTTPS y protección CSRF según ADR-007; implementar y probar en la tarea de autenticación. No almacenar secretos en frontend ni variables VITE_.
- No registrar contraseñas, URL de conexión, tokens, cookies ni contenido tributario. Usar códigos de error seguros y request_id; no serializar Settings ni volcar entorno. repr oculto no protege serialización arbitraria.
- Usar datos sintéticos; mantener descargas, perfiles y documentos reales fuera del repositorio, incluso si es privado.

## Verificación
Desde backend: `py -3.13 -m unittest discover -s tests -p "test_config.py" -v`. Desde raíz: `git check-ignore -v .env backend/.env.test private/documento.xml sessions/state.json browser_profile/Default downloads/factura.pdf logs/app.log`. Los ejemplos deben ser rastreables; revisar git status y git diff --cached antes de subir. .gitignore no protege archivos ya rastreados ni impide git add -f. Si se filtra un secreto, revocarlo/rotarlo y gestionar historial con la propietaria; borrar un archivo no basta.

Las pruebas de configuración no validan conexión a PostgreSQL ni prueban autenticación, autorización o aislamiento real. Estas se realizarán en las tareas correspondientes. No se instala FastAPI, no se crea base, no se conecta SRI, OCR ni OpenAI. La protección de ramas sigue pendiente de la propietaria.
