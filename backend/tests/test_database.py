import unittest
from unittest.mock import Mock, MagicMock
from app.core.config import ConfigurationError, load_settings
from app.core.database import database_url, build_engine, build_session_factory, transaction, require_test_target
from app.models import Base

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
        for name in ("other%2Ftributaec_test", "other%2ftributaec_test",
                     "other%5Ctributaec_test", "other%252Ftributaec_test",
                     "other%00tributaec_test", "other%20tributaec_test",
                     "other/tributaec_test", "other\\tributaec_test",
                     "other-tributaec_test", "a" * 59 + "_test"):
            with self.subTest(name=name), self.assertRaises(ConfigurationError):
                database_url(settings("postgresql://fixture:fixture@localhost/" + name))

    def test_valid_database_and_encoded_password(self):
        url = database_url(settings("postgresql://fixture:synthetic%40pass%2Fword@localhost/tributaec_test"))
        self.assertEqual(url.database, "tributaec_test")
        self.assertEqual(url.password, "synthetic@pass/word")
        self.assertNotIn("synthetic", str(url))

    def test_invalid_database_error_redacted(self):
        with self.assertRaises(ConfigurationError) as exc:
            database_url(settings("postgresql://fixture:private-marker@localhost/bad%2Ftributaec_test"))
        self.assertNotIn("private-marker", str(exc.exception))
        self.assertNotIn("bad%2F", str(exc.exception))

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

    def test_core_metadata(self):
        self.assertEqual(set(Base.metadata.tables), {"usuario", "contribuyente", "acceso", "sesion", "autorizacion", "lote", "documento", "archivo", "item", "impuesto", "documento_relacion", "retencion", "auditoria", "forma_pago_documento", "documento_inconsistencia", "lote_detalle", "documento_revision"})
        self.assertIn("fk", Base.metadata.naming_convention)

    def test_transaction_context(self):
        factory = Mock()
        # Explicit mock context manager to avoid opening a DB connection.
        manager = factory.begin.return_value = MagicMock()
        with transaction(factory) as session:
            self.assertIs(session, manager.__enter__.return_value)
        manager.__exit__.assert_called_once_with(None, None, None)
