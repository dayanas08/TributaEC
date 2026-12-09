"""Opt-in smoke tests. Never fall back to a development connection."""
import os
import unittest
from sqlalchemy import text
from app.core.config import load_settings
from app.core.database import build_engine, build_session_factory, require_test_target, transaction

@unittest.skipUnless(os.environ.get("RUN_POSTGRES_TESTS") == "1", "Dedicated PostgreSQL test service not enabled")
class PostgreSQLSmokeTests(unittest.TestCase):
    def setUp(self):
        settings = load_settings()
        require_test_target(settings)
        self.engine = build_engine(settings)
        self.addCleanup(self.engine.dispose)
        self.factory = build_session_factory(self.engine)

    def test_connection_version_and_role(self):
        with transaction(self.factory) as session:
            row = session.execute(text("""
                SELECT current_database(), current_setting('server_version_num')::int,
                       current_user, rolsuper, rolbypassrls, rolcreatedb, rolcreaterole
                FROM pg_roles WHERE rolname = current_user
            """)).one()
            self.assertTrue(row[0].endswith("_test"))
            self.assertEqual(row[1] // 10000, 17)
            self.assertFalse(any(row[3:]))
            self.assertEqual(session.scalar(text("SELECT 1")), 1)

    def test_transaction_rollback_and_pool_release(self):
        with self.assertRaisesRegex(RuntimeError, "synthetic rollback"):
            with transaction(self.factory) as session:
                session.execute(text("SELECT set_config('app.tributaec_smoke', 'synthetic', true)"))
                raise RuntimeError("synthetic rollback")
        self.assertEqual(self.engine.pool.checkedout(), 0)
        with transaction(self.factory) as session:
            self.assertIn(session.scalar(text("SELECT current_setting('app.tributaec_smoke', true)")), (None, ""))
