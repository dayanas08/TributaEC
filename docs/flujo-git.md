# Flujo de trabajo Git — TributaEC

## Ramas y responsabilidades
- `main`: versiones estables aprobadas; destino de PR de publicación desde develop.
- `develop`: integración del Sprint; nace de main.
- `feature/TR-XXX-descripcion`: una tarea del backlog por rama, creada desde develop.
- `fix/TR-XXX-descripcion`: correcciones durante desarrollo, creadas desde develop. Si una corrección urgente parte de main, reintegrarla también en develop mediante PR.
- Usar descripciones en minúsculas, sin espacios ni tildes. No hacer push directo a main o develop ni reescribir ramas compartidas.

## Inicio de una tarea
La Scrum Master asigna el Issue y autoriza el trabajo. Mover a In progress en el tablero.
Desde la raíz del repositorio, con el árbol de trabajo limpio:

```bash
git fetch origin
git switch develop
git pull --ff-only origin develop
git switch -c feature/TR-004-frontend
```

Si develop no existe localmente, ejecutar primero `git switch --track origin/develop`. El ejemplo TR-004 no constituye autorización para iniciar esa tarea.

## Commits
Formato: `tipo(TR-XXX): descripción breve`. Tipos: feat, fix, docs, test, refactor, chore.
Ejemplo: `docs(TR-003): documentar flujo Git`.
Revisar `git status` y `git diff --cached` antes de cada commit. Añadir rutas explícitas, evitar secretos y datos reales; no subir sesiones, ZIP del scraping ni documentos tributarios.

```bash
git add ruta/del/archivo
git diff --cached
git commit -m "docs(TR-003): documentar flujo Git"
git push -u origin feature/TR-003-flujo-git
```

## Pull Request y revisión
1. Abrir PR de la rama de tarea hacia develop; indicar Issue (por ejemplo, Refs #3), objetivo, cambios, pruebas y riesgos.
2. Mover el Issue a In review. Revisar archivos, criterios de aceptación, pruebas aplicables, ausencia de secretos y conflictos.
3. Obtener aprobación explícita de la Scrum Master antes de fusionar. Si es la autora del PR, solicitar revisión de otro integrante cuando se requiera aprobación formal de GitHub (no se puede aprobar el propio PR).
4. Resolver observaciones en la misma rama; revisar de nuevo si hay cambios relevantes.
5. Fusionar solamente tras autorización; se recomienda squash merge para ramas de tarea. Eliminar la rama de tarea cuando no tenga trabajo pendiente.
6. Verificar integración en develop y cerrar manualmente el Issue aprobado; mover a Done. GitHub solo cierra automáticamente mediante palabras clave cuando el PR apunta a la rama predeterminada (main).
7. Para publicar, abrir PR develop → main; revisar y aprobar la versión. Usar merge commit para conservar la relación entre ramas de larga duración. Después sincronizar develop con main mediante PR si procede.

## Protección de ramas
Estado al ejecutar TR-003: main sin protección; develop recién creada. La integración disponible permite crear ramas y PR, pero no configurar protección o rulesets. La disponibilidad del plan no se ha verificado.

Configuración recomendada por la propietaria en Settings → Branches o Settings → Rules → Rulesets, si el plan lo admite:
- Aplicar a main y develop.
- Exigir PR antes de fusionar y una aprobación de otro integrante si hay revisor habilitado.
- Exigir resolución de conversaciones y desestimar aprobaciones obsoletas si hay cambios.
- Bloquear force push y eliminación de ambas ramas; evitar bypass de administradores cuando sea viable.
- Exigir checks solo cuando existan workflows estables; no exigir checks inexistentes.
- Revisar que las reglas no bloqueen al equipo y comprobar que ambas ramas figuren protegidas.

Si el plan no permite protección en repositorios privados, mantener la privacidad y aplicar el procedimiento manual; no convertir el repositorio en público. La política documentada no es un control técnico hasta activarse.

## Verificación y alcance
Verificar en GitHub que develop parte de main, que el PR de TR-003 apunta a develop y que no se fusiona sin autorización. No aplica compilación: esta entrega es documental. Mantener las integraciones SRI, OCR y OpenAI fuera de esta tarea.
