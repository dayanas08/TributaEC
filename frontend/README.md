# Frontend — TributaEC

React + TypeScript, Vite y Tailwind CSS. Requiere Node.js 24 LTS y npm. Desde la raíz del repositorio:

```powershell
cd frontend
npm install
npm run lint
npm run build
npm run dev
```

Abrir http://localhost:5173. La aplicación escucha solo en loopback. El prototipo contiene navegación interna y estados vacíos; no hay login, operaciones persistentes, datos reales ni conexión externa. No introducir secretos en variables VITE_.

Después de generar y versionar package-lock.json, utilizar npm ci en instalaciones reproducibles. No fabricar el lockfile; debe ser producido por npm. La compilación valida TypeScript y genera dist/ (ignorado por Git).

## Estructura
- src/App.tsx: navegación y pantalla inicial.
- src/components/: componentes reutilizables.
- src/index.css: tema y Tailwind.
- tests/: pruebas futuras.

Verificación manual: abrir Inicio, navegar a Contribuyentes, Comprobantes y Reportes, volver al inicio, reducir ancho a 320 px y verificar navegación por teclado. No se requieren credenciales ni backend.
