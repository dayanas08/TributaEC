# Aurora Finance — referencia visual TR-011

## Identidad aprobada

Dirección fintech premium; elegancia, profesionalismo, innovación y cercanía. Tipografía Inter; densidad adaptativa; navegación lateral compacta y expandible. Automatización discreta, no chatbot invasivo. Glassmorphism selectivo en navegación y resúmenes; formularios, tablas y vista documental opacos y legibles.

| Token de marca | Valor |
|---|---|
| Navy | #151B38 |
| Indigo | #5657C9 |
| Sky | #91B6F9 |
| Mint | #B5E9DA |
| Ice | #F4F5FC |

Wordmark exploratorio: tributaec. Eslogan de trabajo: Tus comprobantes. Todo más claro. No tratarlos como identidad final aprobada.

## Tokens semánticos iniciales de Figma

| Rol | Claro | Oscuro |
|---|---|---|
| canvas | #F4F5FC | #10152A |
| surface | #FFFFFF | #202843 |
| ink | #151B38 | #F4F5FC |
| muted | #525F78 | #B8C4DC |
| border | #DDE2EF | #424C6B |
| primary | #5657C9 | #5657C9 |
| onPrimary | #FFFFFF | #FFFFFF |
| accent | #5657C9 | #B7B9FF |
| selected | #E9E9FC | #323867 |
| positive | #176B53 | #B5E9DA |
| warning | #80550A | #F7D99B |
| danger | #A12C48 | #FFB5C3 |

No asumir que cada combinación satisface contraste: comprobar su uso y corregir con aprobación. Estilos Inter: display 40/48 Bold, heading 32/40 Semi Bold, section 20/28 Semi Bold, body 16/24 Regular, label 14/20 Medium, small 12/18 Regular, metric 32/40 Bold. Usar cifras tabulares cuando aplique. Propuesta: retícula 8 px, escritorio 12 columnas, sidebar 240/72 px, header 64 px, controles táctiles recomendados 44 px. Transiciones 120–180 ms propuestas y movimiento reducido. Tema claro, oscuro y sistema; no depender de un efecto para leer contenido.

## Roles y navegación

- Contribuyente: inicio, comprobantes, gastos, reportes, perfil; lectura y exportación autorizadas de su propio ámbito, sin registro/importación/clasificación por defecto.
- Contador: inicio, contribuyentes asignados, documentos, importaciones, clasificación, conciliación, reportes, perfil. Ámbito visible siempre; no agregar ámbitos sin autorización.
- Administrador: inicio operativo, usuarios/accesos, parámetros/referencias, auditoría autorizada, operación, perfil. Sin acceso documental global implícito.
- Verificar la matriz de permisos B01.3 (#30) antes de implementar. Cambio de ámbito debe limpiar datos sensibles previos y gestionar cambios sin guardar. La UI no sustituye autorización de API ni RLS.

## Inventario y prototipos

WF-00 Login; WF-01 inicio contribuyente; WF-02 inicio contador; WF-03 documentos y detalle; WF-04 registro manual; WF-05 importación; WF-06 clasificación; WF-07 conciliación; WF-08 reportes; WF-09 administración; WF-10 perfil/preferencias.

Archivo Figma: tres páginas (Fundamentos, Componentes, Pantallas). Se crearon 48 variables, siete estilos Inter, veinte componentes iniciales y doce frames para WF-00/02/03 en escritorio 1440 px y móvil 390 px, claro/oscuro. Debido a Starter, los temas se separan en colecciones de un modo; no prometer cambio automático dentro de Figma. La validación estructural se hizo; inspección visual completa, interacciones, auditoría WCAG y pruebas de usabilidad pendientes. Estas pantallas son propuestas, no implementación.

## Calidad

Objetivo WCAG 2.2 AA: contraste texto normal 4.5:1 y grande 3:1, contraste no textual 3:1 donde corresponda; navegación por teclado, foco visible, nombres accesibles, no depender de color, etiquetas y errores útiles, reflow a 320 CSS px. El objetivo táctil de 44 px es recomendación de diseño, no mínimo general AA. La preferencia de movimiento reducido debe respetarse. Medir, no declarar conformidad sin auditoría.

Para pruebas de usabilidad, definir tareas por rol, métricas y escenarios; objetivos exploratorios (no resultados): éxito 90%, SUS 80, localizar comprobante en menos de 30 s, cambiar ámbito en tres interacciones o menos. Evaluar errores, conciliación y revisión de duplicados. Referencias: https://www.w3.org/TR/WCAG22/ y https://www.nngroup.com/articles/ten-usability-heuristics/.

No inventar tasas, emitir facturas oficiales, prometer deducciones ni mostrar funciones SRI/IA/OCR futuras como disponibles. No guardar información personal real en Figma.
