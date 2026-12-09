# Backend

API prevista en Python 3.13 y FastAPI. La inicialización corresponde a TR-005. El acceso a PostgreSQL mediante SQLAlchemy y las migraciones Alembic corresponden a TR-007.

- `app/`: código de la aplicación (rutas, servicios, modelos, esquemas y configuración).
- `tests/`: pruebas con pytest.
- `alembic/`: directorio reservado para migraciones; se generará mediante Alembic en TR-007.

Las integraciones SRI, OCR y OpenAI quedan fuera de esta tarea y de la implementación inicial.
