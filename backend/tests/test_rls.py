"""RLS tests use separate non-owner logins on the CI-only database."""
import os
import unittest
from decimal import Decimal
from uuid import uuid4
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from app.core.config import load_settings
from app.core.database import build_engine, require_test_target, build_session_factory, transaction
from app.core.scope import contributor_transaction
from test_documentary_integration import document
from app.models import Documento

SCOPED=("acceso","autorizacion","lote","documento","archivo","item","impuesto","retencion",
        "documento_relacion","forma_pago_documento","documento_inconsistencia","lote_detalle",
        "documento_revision","contribuyente","auditoria")

@unittest.skipUnless(os.environ.get("RUN_RLS_TESTS")=="1","RLS disposable database not enabled")
class ScopeTests(unittest.TestCase):
    def setUp(self):
        settings=load_settings()
        require_test_target(settings)
        self.engine=build_engine(settings)
        self.addCleanup(self.engine.dispose)
        self.factory=build_session_factory(self.engine)
        identity=load_settings(dict(os.environ,DATABASE_URL=os.environ["IDENTITY_TEST_URL"]))
        require_test_target(identity)
        self.identity=build_engine(identity)
        self.addCleanup(self.identity.dispose)
        with self.identity.connect() as conn:
            rows=conn.execute(text("SELECT contribuyente_id, id FROM acceso ORDER BY contribuyente_id")).all()
            self.assertEqual(len(rows),2)
            (self.a,self.aa),(self.b,self.ab)=rows

    def denied(self, session, sql, params=None, code="42501"):
        with self.assertRaises(DBAPIError) as error:
            with session.begin_nested():
                session.execute(text(sql),params or {})
        self.assertEqual(error.exception.orig.sqlstate,code)

    def test_roles_and_force_rls(self):
        with transaction(self.factory) as s:
            self.assertEqual(s.scalar(text("SELECT current_setting('server_version_num')::int"))//10000,17)
            row=s.execute(text("SELECT rolsuper,rolbypassrls,rolcreatedb,rolcreaterole FROM pg_roles WHERE rolname=current_user")).one()
            self.assertFalse(any(row))
            for table in SCOPED:
                row=s.execute(text("SELECT relrowsecurity,relforcerowsecurity,pg_has_role(relowner,'MEMBER') FROM pg_class WHERE oid=to_regclass(:t)"),{"t":"public."+table}).one()
                self.assertEqual(tuple(row),(True,True,False))
            self.assertFalse(s.scalar(text("SELECT has_schema_privilege(current_user,'public','CREATE')")))
            self.assertFalse(s.scalar(text("SELECT pg_has_role('tributaec_identity','MEMBER')")))

    def test_no_context(self):
        with transaction(self.factory) as s:
            for table in SCOPED:
                self.assertEqual(s.scalar(text(f"SELECT count(*) FROM public.{table}")),0,table)
            self.denied(s,"INSERT INTO auditoria(contribuyente_id,accion,resultado,request_id) VALUES (:a,'fixture','exito',:r)",{"a":self.a,"r":uuid4()})
            self.denied(s,"SELECT * FROM usuario")
            self.denied(s,"SELECT * FROM sesion")

    def test_scope_reads_and_cross_writes(self):
        with contributor_transaction(self.factory,self.a) as s:
            self.assertEqual(s.scalar(text("SELECT count(*) FROM documento")),1)
            self.assertEqual(s.scalar(text("SELECT total FROM documento")),Decimal("1.123456"))
            self.assertEqual(s.scalar(text("SELECT count(*) FROM item")),1)
            self.assertEqual(s.scalar(text("SELECT count(*) FROM auditoria")),1)
            self.assertEqual(s.scalar(text("SELECT count(*) FROM contribuyente")),1)
            self.assertEqual(s.scalar(text("SELECT count(*) FROM acceso")),1)
            self.assertEqual(s.scalar(text("SELECT count(*) FROM documento WHERE contribuyente_id=:b"),{"b":self.b}),0)
            self.assertEqual(s.execute(text("UPDATE documento SET total=0 WHERE contribuyente_id=:b"),{"b":self.b}).rowcount,0)
            # The seeded document has an item: the BEFORE UPDATE integrity
            # trigger must reject its identity change before RLS WITH CHECK.
            self.denied(s,"UPDATE documento SET contribuyente_id=:b,acceso_id=:ab",{"b":self.b,"ab":self.ab},code="23514")
            # Exercise WITH CHECK independently on a new row without children.
            # Roll back the savepoint even on success; no fixture is persisted.
            savepoint = s.begin_nested()
            try:
                pk = s.scalar(Documento.__table__.insert().values(**document(self.a,self.aa)).returning(Documento.id))
                self.denied(s,"UPDATE documento SET contribuyente_id=:b,acceso_id=:ab WHERE id=:id",{"b":self.b,"ab":self.ab,"id":pk})
            finally:
                savepoint.rollback()
            self.assertEqual(s.scalar(text("SELECT count(*) FROM documento")),1)
            with self.assertRaises(DBAPIError) as err:
                with s.begin_nested():
                    s.execute(Documento.__table__.insert().values(**document(self.b,self.ab)))
            self.assertEqual(err.exception.orig.sqlstate,"42501")
            self.denied(s,"UPDATE acceso SET rol='administrador'")
            self.denied(s,"DELETE FROM documento")
            self.denied(s,"TRUNCATE documento")
        with contributor_transaction(self.factory,self.b) as s:
            self.assertEqual(s.scalar(text("SELECT contribuyente_id FROM documento")),self.b)

    def test_audit_append_only(self):
        request = uuid4()
        with contributor_transaction(self.factory,self.a) as s:
            self.assertEqual(s.scalar(text("SELECT count(*) FROM auditoria")),1)
            savepoint = s.begin_nested()
            try:
                s.execute(text("INSERT INTO auditoria(contribuyente_id,accion,resultado,request_id) VALUES (:a,'fixture','exito',:r)"),{"a":self.a,"r":request})
                self.assertEqual(s.scalar(text("SELECT count(*) FROM auditoria WHERE request_id=:r"),{"r":request}),1)
                self.denied(s,"UPDATE auditoria SET accion='changed'")
                self.denied(s,"DELETE FROM auditoria")
                self.denied(s,"INSERT INTO auditoria(accion,resultado,request_id) VALUES ('global','error',:r)",{"r":uuid4()})
                self.denied(s,"INSERT INTO auditoria(contribuyente_id,accion,resultado,request_id) VALUES (:b,'cross','error',:r)",{"b":self.b,"r":uuid4()})
            finally:
                savepoint.rollback()
            self.assertEqual(s.scalar(text("SELECT count(*) FROM auditoria")),1)
        # Verify persisted state in a new transaction after the outer commit.
        with contributor_transaction(self.factory,self.a) as s:
            self.assertEqual(s.scalar(text("SELECT count(*) FROM auditoria WHERE request_id=:r"),{"r":request}),0)
            self.assertEqual(s.scalar(text("SELECT count(*) FROM auditoria")),1)

    def test_pool_cleanup_commit_and_rollback(self):
        with contributor_transaction(self.factory,self.a) as s:
            pid=s.scalar(text("SELECT pg_backend_pid()"))
            self.assertEqual(s.scalar(text("SELECT count(*) FROM documento")),1)
        with transaction(self.factory) as s:
            self.assertEqual(s.scalar(text("SELECT pg_backend_pid()")),pid)
            self.assertEqual(s.scalar(text("SELECT count(*) FROM documento")),0)
        with self.assertRaisesRegex(RuntimeError,"fixture rollback"):
            with contributor_transaction(self.factory,self.b) as s:
                s.execute(text("UPDATE documento SET total=9"))
                raise RuntimeError("fixture rollback")
        with transaction(self.factory) as s:
            self.assertEqual(s.scalar(text("SELECT pg_backend_pid()")),pid)
            self.assertEqual(s.scalar(text("SELECT count(*) FROM documento")),0)
        with contributor_transaction(self.factory,self.b) as s:
            self.assertEqual(s.scalar(text("SELECT total FROM documento")),Decimal("1.123456"))

    def test_identity_role_no_document_access(self):
        with self.identity.connect() as conn:
            self.assertEqual(conn.scalar(text("SELECT count(*) FROM acceso")),2)
            self.assertFalse(conn.scalar(text("SELECT pg_has_role('tributaec_app','MEMBER')")))
            for table in ("documento","auditoria","archivo","autorizacion"):
                with self.assertRaises(DBAPIError) as err:
                    with conn.begin_nested():
                        conn.execute(text(f"SELECT * FROM {table}"))
                self.assertEqual(err.exception.orig.sqlstate,"42501")

    def test_reject_untrusted_type(self):
        with self.assertRaises(TypeError):
            with contributor_transaction(self.factory,str(self.a)):
                pass
