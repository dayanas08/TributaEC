---
name: tributaec-ux-ui-master
description: Diseñar, revisar o implementar interfaces UX/UI, plantillas, componentes, tokens y prototipos Figma de TributaEC conforme a Aurora Finance y TR-011. Usar antes de cualquier cambio visual autorizado del frontend.
---

# TributaEC UX/UI Master · v1.0.0

Guía de trabajo para mantener una experiencia tributaria consistente, accesible y centrada en tareas. No sustituye AGENTS.md, los requisitos ni las aprobaciones del equipo.

## Flujo obligatorio al usar esta Skill

1. Leer AGENTS.md, Issue asignado, criterios, permisos y dependencias; revisar decisiones de TR-011 (#18), contratos y trazabilidad. No crear interfaces para funcionalidades no autorizadas.
2. Abrir el archivo Figma TributaEC — UX/UI Design: https://www.figma.com/design/lprIEiNF9yWfFaS5cxhimH. Revisar las capas, componentes, tokens y estado de aprobación. Si no hay acceso, pedir evidencia; no inventar resultados.
3. Aplicar la referencia [Aurora Finance](references/aurora-finance.md). Reutilizar componentes locales antes de crear otros; mantener los cambios editables. No sustituir pantallas por capturas planas.
4. Diseñar primero los recorridos por rol y estados, luego escritorio y móvil en claro y oscuro. Documentar decisiones, datos sintéticos y flujos alternativos.
5. Presentar diseños y prototipo navegable cuando aplique. Verificar estructura, dimensiones, tipografía, contrastes, teclado, estados y comportamiento adaptativo. No afirmar resultados no medidos.
6. Obtener aprobación explícita de la Scrum Master y asignación del Issue de implementación antes de cambiar React, estilos o dependencias. No confundir un diseño Figma con una funcionalidad implementada.
7. Si se autoriza implementación, usar React, TypeScript, Tailwind y componentes existentes; respetar contratos REST, autorización en servidor y separación por contribuyente. No introducir dependencias sin aprobación. Ejecutar npm ci, npm run lint y npm run build, revisar accesibilidad y CI aplicable.
8. Entregar enlace Figma y nodos afectados, decisiones, evidencia, limitaciones, Issue/PR cuando corresponda. No fusionar ni cerrar Issues sin autorización.

## Checklist para revisión

- [ ] Correspondencia con el Issue, rol y ámbito autorizado.
- [ ] Paleta, Inter y componentes de Aurora Finance.
- [ ] Escritorio y móvil; claro y oscuro; preferencia del sistema definida.
- [ ] Formularios, tablas, navegación, foco, errores y recuperación.
- [ ] Estado vacío inicial, sin resultados, carga, éxito, error, sin permiso, sesión expirada y conflicto según aplique.
- [ ] Contrastes medidos; teclado y objetivos táctiles verificados; movimiento reducido.
- [ ] Datos ficticios, sin documentos ni credenciales reales; estados fiscales separados de revisión interna.
- [ ] Prototipo y evidencia revisados por responsable; implementación no iniciada sin aprobación.
- [ ] Sin afirmaciones de disponibilidad, cumplimiento fiscal, seguridad o usabilidad no demostradas.

## Plantilla de entrega

Usar [revisión UX/UI](references/revision-ux-ui.md) como plantilla. Si hay conflicto entre referencia y requisitos vigentes, detener el cambio y solicitar decisión. No convertir la guía en un permiso técnico ni en una orden de modificar todo el repositorio.
