"""Alembic environment. All operations restricted to dedicated test targets."""
from alembic import context
from app.core.environment import read_settings
from app.core.database import build_engine, require_test_target
from app.core.config import ConfigurationError
from app.models.base import Base

target_metadata = Base.metadata

def run_migrations():
    settings = read_settings()
    require_test_target(settings)
    # Offline SQL generation is deliberately disabled until migration policies
    # are reviewed in TR-007.4. No real databases may be migrated in this task.
    if context.is_offline_mode():
        raise ConfigurationError("Offline migrations are not enabled in TR-007.1")
    engine = build_engine(settings)
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection, target_metadata=target_metadata,
                compare_type=True,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()

run_migrations()
