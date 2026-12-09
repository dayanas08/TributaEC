# Integración continua con Git SHA-256

Los workflows anteriores fallaron en checkout con referencias no encontradas y finalmente `fatal: mismatched algorithms: client sha1; server sha256` (ejecución backend 48388057216). El repositorio usa identificadores SHA-256 de 64 caracteres.

Ambos workflows inicializan explícitamente Git con `git init --object-format=sha256` antes de obtener el código. Descargan la rama del mismo repositorio, comprueban el formato y verifican que FETCH_HEAD y HEAD coincidan con el commit exacto del evento. Si la rama avanza antes de descargarla, se falla de forma segura; se debe ejecutar el workflow del nuevo commit. El token de lectura solo se pasa al proceso de fetch, no se guarda en la configuración Git ni en la URL. No se aceptan PR de forks en este checkout. La ejecución manual está destinada a ramas, no tags.

Se conservan las comprobaciones Node 24, npm, ESLint, build y Python 3.13, venv, pip check y unittest. El frontend todavía necesita incorporar el lockfile real (TR-012). No se altera el historial del repositorio ni su algoritmo.

Validación local del mecanismo: Git 2.47.3, dos repositorios temporales SHA-256, fetch y checkout detached exitosos; no equivale a validar autenticación HTTPS o GitHub Actions. Consultar las ejecuciones del PR para verificar los resultados completos.
