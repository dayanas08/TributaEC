# Frontend — TributaEC

React + TypeScript, Vite y Tailwind CSS. Requiere Node.js 24 LTS y npm.

```powershell
cd frontend
npm ci
npm run lint
npm run build
npm run dev
```

Abrir http://localhost:5173. La aplicación escucha solo en loopback. El lockfile está versionado: usar npm ci para instalaciones reproducibles; actualizarlo con npm install solo cuando cambien dependencias.

## Prototipo UX: mesa de trabajo
La interfaz incluye un recorrido de revisión, períodos de ejemplo, datos sintéticos claramente señalados, filtros, búsqueda y detalle en contexto. El indicador de organización se calcula únicamente sobre los registros de ejemplo y no equivale a cumplimiento fiscal. No hay login, persistencia, exportaciones reales, conexión al SRI ni cálculos tributarios oficiales. El interruptor Datos demo permite ver el estado vacío. No introducir secretos en variables VITE_.

## Verificación manual pendiente
- Cambiar período entre noviembre y diciembre: los indicadores y registros deben variar.
- Desactivar Datos demo: los contadores deben quedar en cero y aparecer estados vacíos.
- Abrir bandeja, buscar por código, filtrar por estado y consultar/cerrar el detalle.
- Verificar navegación entre secciones y comportamiento a 320 px, teclado y preferencia de movimiento reducido.
- Ejecutar lint y build; revisar workflow Frontend checks.

## TR-011 — Primera entrega Aurora Finance

La raíz muestra WF-00, login exclusivamente visual. Los campos son de solo lectura con valores ficticios, mostrar/ocultar contraseña alterna el ejemplo y las acciones de sesión/registro explican que no están disponibles. No hay formulario de envío, peticiones de autenticación, tokens ni persistencia de credenciales. La preferencia de tema es local a la vista; Sistema usa CSS prefers-color-scheme. El prototipo previo queda intacto en `/?vista=demo`, accesible también desde el pie de login; no es una ruta protegida ni implica autenticación.

Tokens y controles reutilizables en src/aurora, conforme a Figma WF-00 (6:2, 6:27, 6:304, 6:329). Adaptación: bordes de controles más contrastados, objetivos táctiles y aviso explícito de demostración. Inter se solicita como fuente local con fallback de sistema; distribución de fuente Inter pendiente de aprobación y verificación de licencia. No se añadieron dependencias ni recursos externos.

Validación pendiente en navegador: 1440x900, 390x844 y 320 px, ambos temas, sistema, teclado, zoom, mostrar/ocultar ejemplo, mensajes de acción y navegación a demo. No afirmar equivalencia visual exacta ni WCAG sin medición. Login real corresponde a #28. No se modifican las pantallas existentes de mesa de trabajo.

### Revisión V2 autorizada
Se recupera el símbolo de capas y wordmark bicolor (menta sobre oscuro, verde de contraste sobre claro); panel institucional 42/58 con fondo noche y alcance previsto, sin importe decorativo. Campos de un solo borde, foco visible y región de aviso de altura mínima reservada; puede crecer si el texto se amplía. Tema claro/oscuro/sistema permanece local. Los valores siguen siendo de solo lectura y ninguna acción autentica. No se añaden dependencias. Verificación visual y CI del nuevo commit pendientes.
