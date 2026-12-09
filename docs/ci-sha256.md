# Integración continua con Git SHA-256

Los workflows anteriores fallaron en checkout con referencias no encontradas y finalmente `fatal: mismatched algorithms: client sha1; server sha256` (ejecución backend 48388057216). El repositorio usa identificadores SHA-256 de 64 caracteres.

Ambos workflows inicializan explícitamente Git con `git init --object-format=sha256` antes de obtener el código. Descargan la rama del mismo repositorio, comprueban el formato y verifican que FETCH_HEAD y HEAD coincidan con el commit exacto del evento. Si la rama avanza antes de descargarla, se falla de forma segura; se debe ejecutar el workflow del nuevo commit. El token de lectura solo se pasa al proceso de fetch, no se guarda en la configuración Git ni en la URL. No se aceptan PR de forks en este checkout. La ejecución manual está destinada a ramas, no tags.

Se conservan las comprobaciones Node 24, npm, ESLint, build y Python 3.13, venv, pip check y unittest. El frontend todavía necesita incorporar el lockfile real (TR-012). No se altera el historial del repositorio ni su algoritmo.

Validación local del mecanismo: Git 2.47.3, dos repositorios temporales SHA-256, fetch y checkout detached exitosos; no equivale a validar autenticación HTTPS o GitHub Actions. Consultar las ejecuciones del PR para verificar los resultados completos.

## Lockfile reproducible — TR-012

Se incorporó el archivo exacto del artefacto 16328363064 de la ejecución 48392144402. SHA-256 del ZIP: aa54317d8bca9f3face18b21825ab4b0d98ec78756a893c827092a2f4baacd2b. SHA-256 del archivo: 729f5cd4547aa24c90e6bfa6021d9cd051e63fb97292fe81c8f72a0b4c82d9f8. Se verificó identidad con package.json y blob Git. El workflow temporal de importación se retira de la rama antes de revisión. El frontend exige npm ci y comprueba que el lockfile no cambie; las modificaciones de esta documentación compartida activan también la comprobación backend. Las pruebas completas deben verificarse en el PR de seguimiento.
