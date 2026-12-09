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
