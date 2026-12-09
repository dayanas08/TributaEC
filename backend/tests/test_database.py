import unittest
from unittest.mock import Mock
from app.core.config import ConfigurationError, load_settings
from app.core.database import database_url, build_engine, build_session_factory, transaction, require_test_target
from app.models.base import Base

def settings(url="postgresql://fixture:synthetic-password@localhost/tributaec_test", mode="test"):
    return load_settings({"APP_ENV": mode, "DATABASE_URL": url, "SESSION_SECRET": "synthetic-only-" * 4})

class DatabaseTests(unittest.TestCase):
    def test_driver_normalization_and_redaction(self):
        url = database_url(settings())
        self.assertEqual(url.drivername, "postgresql+psycopg")
        self.assertNotIn("synthetic-password", str(url))
        self.assertEqual(url.database, "tributaec_test")

    def test_explicit_driver(self):
        self.assertEqual(database_url(settings("postgresql+psycopg://fixture:fixture@localhost/tributaec_test")).drivername, "postgresql+psycopg")

    def test_query_overrides_rejected(self):
        for query in ("host=remote", "dbname=other", "service=other"):
            with self.subTest(query=query), self.assertRaises(ConfigurationError):
                database_url(settings("postgresql://fixture:fixture@localhost/tributaec_test?" + query))

    def test_encoded_database_rejected(self):
        with self.assertRaises(ConfigurationError):
            database_url(settings("postgresql://fixture:fixture@localhost/other%2Ftributaec_test"))

    def test_migration_guard_rejects_development(self):
        with self.assertRaises(ConfigurationError):
            require_test_target(settings(mode="development"))
        require_test_target(settings())

    def test_engine_lazy_and_session_factory(self):
        engine = build_engine(settings())
        self.addCleanup(engine.dispose)
        self.assertEqual(engine.dialect.driver, "psycopg")
        self.assertTrue(engine.hide_parameters)
        self.assertFalse(engine.echo)
        self.assertEqual(engine.pool.checkedout(), 0)
        factory = build_session_factory(engine)
        with factory() as session:
            self.assertIs(session.bind, engine)
        self.assertEqual(engine.pool.checkedout(), 0)

    def test_empty_metadata(self):
        self.assertEqual(len(Base.metadata.tables), 0)
        self.assertIn("fk", Base.metadata.naming_convention)

    def test_transaction_context(self):
        factory = Mock()
        manager = factory.begin.return_value = Mock()
        # Explicit mock context manager to avoid opening a DB connection.
        from unittest.mock import MagicMock
        manager = factory.begin.return_value = MagicMock()
        with transaction(factory) as session:
            self.assertIs(session, manager.__enter__.return_value)
        manager.__exit__.assert_called_once_with(None, None, None)
