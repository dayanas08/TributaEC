# Convenciones del monorepo

## Estructura

```text
TributaEC/
├── frontend/          # interfaz web
│   └── tests/         # pruebas frontend
├── backend/           # API REST
│   ├── tests/         # pruebas backend
│   └── alembic/       # migraciones (futuro TR-007)
├── docs/              # documentación técnica
├── fixtures/          # datos sintéticos
├── .gitignore
└── README.md
```

Los directorios de implementación aún no creados se incorporarán en sus Issues correspondientes. Las migraciones generadas por Alembic se guardarán en `backend/alembic/versions/`; no mantener copias independientes del esquema como fuente de verdad.

## Nombres

- Python: módulos, funciones y variables en `snake_case`; clases en `PascalCase`; pruebas `test_*.py`.
- TypeScript: funciones y variables en `camelCase`, componentes en `PascalCase`; pruebas `.test.ts` o `.test.tsx`.
- PostgreSQL: tablas y columnas en `snake_case`, sin espacios ni tildes.
- Documentación: Markdown, nombres descriptivos en minúsculas con guiones (salvo README.md).
- Fixtures: nombres descriptivos en minúsculas, sin identificadores reales.

## Confidencialidad

El repositorio debe permanecer privado. No subir ZIP del scraping, perfiles del navegador, sesiones, credenciales, archivos `.env` con secretos, comprobantes reales ni exportaciones de la empresa. Revisar archivos antes de cada commit. TR-009 implementará los controles de configuración e ignore específicos; este documento no sustituye esos controles.

## Alcance

TR-001 establece únicamente la estructura documental. El flujo Git definitivo corresponde a TR-003. No se inicializan frameworks, bases de datos, integraciones ni dependencias en esta tarea.
