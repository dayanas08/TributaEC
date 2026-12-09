# Arquitectura de TributaEC — TR-002

Estado: propuesta para revisión del Sprint 0. Ámbito: Ecuador, gestión de comprobantes tributarios; no emisión oficial ni presentación de declaraciones. Primero se construye el núcleo con datos ficticios. Las integraciones SRI, OpenAI y OCR se reservan para fases posteriores.

## Arquitectura lógica

Monolito modular de tres capas, en un monorepo. React + TypeScript + Tailwind CSS (Node.js 24 LTS para herramientas de construcción); API REST con Python 3.13 y FastAPI; persistencia PostgreSQL 17 con SQLAlchemy y Alembic. El navegador no accede directamente a la base.

```mermaid
flowchart TD
    U["Administrador / Contador / Contribuyente"] --> UI["Presentación: React + TypeScript"]
    UI -->|HTTPS JSON| API["FastAPI: rutas y validación"]
    API --> AUTH["Autenticación y autorización"]
    API --> TEN["Contribuyentes y accesos"]
    API --> DOC["Documentos"]
    API --> REP["Reportes"]
    DOC --> TEN
    REP --> TEN
    REP --> DOC
    AUTH --> P["Repositorios SQLAlchemy"]
    TEN --> P
    DOC --> P
    P --> DB[("PostgreSQL 17")]
    DOC -.-> PORT["Interfaces futuras: SRI / OCR / IA"]
```

## Responsabilidades

| Capa | Responsabilidad | Restricción |
|---|---|---|
| Presentación | Formularios, navegación, filtros, visualización y descargas | No decide permisos ni calcula valores tributarios definitivos |
| Negocio/API | Validaciones, autorización, reglas de documentos, reportes y transacciones | No depende de proveedores externos concretos |
| Datos | Repositorios, consultas parametrizadas, integridad y migraciones | Sin acceso directo desde el navegador |

## Estructura prevista

- frontend/src: páginas, componentes, servicios HTTP y tipos.
- backend/app: api, core, services, repositories, models, schemas, integrations.
- backend/tests y frontend/tests: pruebas.
- backend/alembic: migraciones (TR-007).
- fixtures: únicamente datos sintéticos.

Las carpetas de implementación se crean en los Issues correspondientes; esta entrega no instala frameworks.

## Lectura complementaria

- [Módulos y límites](modulos.md)
- [Contratos REST y secuencias](api-rest.md)
- [Decisiones, seguridad y restricciones](decisiones.md)
- [Plan de verificación](verificacion.md)
