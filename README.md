# TributaEC

**Gestión inteligente de comprobantes tributarios para contribuyentes del Ecuador.**

Proyecto académico de Desarrollo de Software, en construcción mediante desarrollo evolutivo. Busca centralizar documentos, facilitar su revisión y clasificación, y apoyar la organización de información tributaria.

> Estado: desarrollo del núcleo técnico y diseño UX/UI. No es un sistema de producción, no emite comprobantes oficiales ni sustituye al SRI o al asesoramiento tributario.

## Stack tecnológico

Versiones declaradas en el repositorio al 12 de diciembre de 2026. Las dependencias frontend corresponden a las resoluciones de `frontend/package-lock.json`; las de backend están fijadas en `backend/requirements.txt`. No representan una recomendación de actualizar a la última versión disponible.

| Capa | Tecnología | Versión |
|---|---|---|
| Frontend | React / React DOM | 19.3.1 |
| Lenguaje frontend | TypeScript | 5.9.3 |
| UI | Tailwind CSS | 4.3.5 |
| Build y servidor local | Vite | 7.3.8 |
| Runtime frontend | Node.js | 24.x |
| Gestor de paquetes | npm | Compatible con Node.js 24; instalación con npm ci |
| Backend | Python | 3.13.x |
| API REST | FastAPI | 0.128.2 |
| Servidor ASGI | Uvicorn | 0.48.0 |
| Validación | Pydantic | 2.13.5 |
| ORM | SQLAlchemy | 2.0.44 |
| Driver PostgreSQL | Psycopg | 3.2.12 |
| Migraciones | Alembic | 1.17.2 |
| Base de datos | PostgreSQL | 17.x |
| Análisis estático | ESLint | 9.39.5 |
| Pruebas backend | unittest | Biblioteca estándar de Python |
| Integración continua | GitHub Actions | Workflows versionados |
| Control de versiones | Git | Compatible con repositorios SHA-256 |
| Diseño UX/UI | Figma | Aurora Finance (propuesta inicial) |

Fuentes de verdad: [manifest frontend](frontend/package.json), [lockfile](frontend/package-lock.json), [dependencias backend](backend/requirements.txt), [CI frontend](.github/workflows/frontend-check.yml) y [CI backend](.github/workflows/backend-check.yml). Actualizar esta tabla cuando cambien las dependencias mediante un PR autorizado; no alterar el lockfile para coincidir con el README.

## Arquitectura

Monolito modular de tres capas con API REST versionada, validación explícita, persistencia relacional y separación por contribuyente.

```mermaid
flowchart LR
    U[Usuario] --> F["Presentación · React / TypeScript"]
    F -->|REST /api/v1| B["Aplicación · FastAPI"]
    B -->|SQLAlchemy / psycopg| D[("Datos · PostgreSQL 17")]
```

La figura representa la arquitectura objetivo, no una afirmación de que todos los flujos estén integrados. La ruta de salud es `/health`. Consultar [decisiones arquitectónicas](docs/architecture/decisiones.md), [contratos REST](docs/architecture/api-rest.md), [trazabilidad](docs/requirements/trazabilidad.md) y [backlog](docs/requirements/backlog.md).

## Alcance y estado

| Área | Estado |
|---|---|
| Interfaz web | Prototipo inicial con datos sintéticos |
| API | Base FastAPI, salud y OpenAPI |
| Persistencia | Modelos de identidad y documentos, migraciones y políticas RLS en desarrollo |
| Login y autorización funcional | Pendientes de implementación y validación |
| UX/UI Aurora Finance | Diseños iniciales de Figma; revisión visual completa, prototipo navegable y aprobación definitiva pendientes |
| Gestión documental funcional, clasificación, conciliación y reportes | Backlog |
| Integración autorizada con SRI, OCR e IA externa | Backlog; después del núcleo |

No declarar seguridad, cobertura de pruebas, integración funcional ni cumplimiento normativo sin evidencia. Consultar [Issues](../../issues) y [Actions](../../actions) del commit correspondiente. La existencia de modelos o pantallas no prueba una funcionalidad de extremo a extremo.

## Primeros pasos

Desarrollo nativo en Windows (PowerShell), sin Docker ni WSL obligatorios. Requisitos: Git compatible con SHA-256, Node.js 24 con npm, Python 3.13 y PostgreSQL 17 para pruebas de persistencia. Un editor como VS Code es opcional. Verificar el entorno:

```powershell
git --version
node --version
npm --version
py -3.13 --version
psql --version
```

Clonar el repositorio y seguir el flujo de ramas autorizado:

```powershell
git clone https://github.com/dayanas08/TributaEC.git
cd TributaEC
git rev-parse --show-object-format
```

El formato esperado es sha256. No crear repositorios SHA-1 para sustituir el repositorio existente. Para desarrollar, seguir [flujo Git](docs/flujo-git.md) y trabajar en una rama de tarea desde develop.

### Frontend

```powershell
cd frontend
npm ci
npm run lint
npm run build
npm run dev
```

Abrir http://localhost:5173. Consultar [guía frontend](frontend/README.md).

### Backend

Desde la raíz, en otra terminal:

```powershell
py -3.13 -m venv backend/.venv
cd backend
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
if (!(Test-Path ../.env)) { Copy-Item ../.env.example ../.env }
```

Configurar el .env privado con APP_ENV=development, DATABASE_URL válida y SESSION_SECRET aleatorio según la [guía backend](backend/README.md). No usar credenciales de CI ni reales compartidas en Git. Con la configuración válida:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Salud: http://127.0.0.1:8000/health (proceso API, no prueba la base).
- OpenAPI: http://127.0.0.1:8000/openapi.json
- Swagger: http://127.0.0.1:8000/docs

Para pruebas PostgreSQL, usar exclusivamente una base desechable, APP_ENV=test, sufijo _test y roles restringidos según la guía backend. No ejecutar downgrade ni migraciones de prueba contra bases reales. La instalación limpia de Windows debe verificarse en el entorno de cada integrante.

## Organización del repositorio

| Ruta | Responsabilidad |
|---|---|
| frontend/ | Interfaz web |
| backend/ | API, persistencia y pruebas |
| backend/alembic/ | Migraciones versionadas |
| docs/ | Arquitectura, requisitos y documentación técnica |
| fixtures/ | Datos sintéticos |
| .github/workflows/ | CI |
| AGENTS.md | Reglas de trabajo compartidas para agentes |

## Diseño y contribuciones

La experiencia Aurora Finance se desarrolla en TR-011 (#18): tipografía Inter, paleta navy/indigo/sky/mint/ice, navegación compacta, temas claro/oscuro y densidad adaptativa. No modificar la interfaz aprobada ni publicar capturas de datos reales. Las propuestas de Figma no constituyen implementación.

Antes de contribuir, leer [AGENTS.md](AGENTS.md), [convenciones](docs/convenciones.md) y [flujo Git](docs/flujo-git.md). Una tarea autorizada por rama, PR hacia develop, pruebas aplicables y revisión humana independiente. No enviar cambios directos a main/develop ni fusionar sin aprobación conforme a las reglas del equipo.

No subir secretos, credenciales SRI, perfiles de navegador, documentos tributarios reales ni información personal de clientes. Revisar cada cambio antes de publicar. La licencia definitiva se trata en TR-018 (#54); esta documentación no concede permisos de reutilización adicionales.
