"""Transaction-local scope. Call only after trusted authorization (future B01)."""
from contextlib import contextmanager
from uuid import UUID
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker
from app.core.database import transaction

@contextmanager
def contributor_transaction(factory: sessionmaker[Session], contributor_id: UUID):
    """Bind a trusted UUID to one transaction, not to the pooled connection.

    This is not authentication or an access-membership check. Never pass a
    browser-supplied identifier directly. A role with arbitrary SQL can set
    the GUC itself. Callers must not commit, rollback or start another scope
    inside this context.
    """
    if not isinstance(contributor_id, UUID):
        raise TypeError("A trusted contributor UUID is required")
    with transaction(factory) as session:
        session.execute(text("SELECT set_config('app.contribuyente_id', :scope, true)"),
                        {"scope": str(contributor_id)})
        yield session
