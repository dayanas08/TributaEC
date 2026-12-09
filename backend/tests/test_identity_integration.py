"""PostgreSQL 17 constraint tests against a pre-migrated disposable database."""
import os
import unittest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import sqlalchemy as sa
from sqlalchemy.exc import IntegrityError

from app.core.config import load_settings
from app.core.database import build_engine, require_test_target
from app.models import Usuario, Contribuyente, Acceso, Sesion, Autorizacion

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


@unittest.skipUnless(os.environ.get("RUN_IDENTITY_TESTS") == "1", "Disposable migrated test database not enabled")
class IdentityConstraints(unittest.TestCase):
    def setUp(self):
        settings = load_settings()
        require_test_target(settings)
        self.engine = build_engine(settings)
        self.addCleanup(self.engine.dispose)
        self.conn = self.engine.connect()
        self.addCleanup(self.conn.close)
        self.tx = self.conn.begin()
        self.addCleanup(self.tx.rollback)
        self.assertEqual(self.conn.scalar(sa.text("SELECT current_setting('server_version_num')::int")) // 10000, 17)
        self.assertTrue(self.conn.scalar(sa.text("SELECT current_database()")).endswith("_test"))
        self.u = self.insert(Usuario, correo_normalizado=f"{uuid4().hex}@example.invalid", nombre="Fixture", password_hash="synthetic-hash-not-a-password", rol_sistema="usuario")
        self.a = self.insert(Contribuyente, tipo_identificacion="cedula", identificacion="0000000001", tipo_contribuyente="natural", razon_social="Fixture A")
        self.b = self.insert(Contribuyente, tipo_identificacion="ruc", identificacion="0000000000002", tipo_contribuyente="sociedad", razon_social="Fixture B")
        self.access = self.insert(Acceso, contribuyente_id=self.a, usuario_id=self.u, rol="contador", estado="activo", creado_en=NOW)

    def insert(self, model, **values):
        table = model.__table__
        return self.conn.scalar(table.insert().values(**values).returning(table.c.id))

    def reject(self, model, code, **values):
        with self.assertRaises(IntegrityError) as error:
            with self.conn.begin_nested():
                self.insert(model, **values)
        self.assertEqual(error.exception.orig.sqlstate, code)

    def authorization(self, **changes):
        values = dict(contribuyente_id=self.a, acceso_id=self.access, alcance="gestion_documental",
                      finalidad="Fixture purpose", base_legal="Fixture basis", consentimiento_requerido=False,
                      evidencia_ref="fixture/private", otorgada_en=NOW)
        values.update(changes)
        return values

    def session(self, **changes):
        values = dict(usuario_id=self.u, token_hash=bytes(32), creada_en=NOW,
                      ultima_actividad_en=NOW, expira_en=NOW+timedelta(hours=1))
        values.update(changes)
        return values

    def test_valid_defaults_and_multi_scope(self):
        user = self.conn.execute(sa.select(Usuario.__table__).where(Usuario.id == self.u)).one()
        self.assertTrue(user.activo)
        self.assertEqual(user.intentos_fallidos, 0)
        self.assertIsNotNone(user.creado_en)
        self.insert(Acceso, contribuyente_id=self.b, usuario_id=self.u, rol="contribuyente", estado="activo")
        self.insert(Sesion, **self.session())
        self.insert(Autorizacion, **self.authorization(consentimiento_requerido=True, consentimiento_otorgado_en=NOW))

    def test_user_checks(self):
        email = self.conn.scalar(sa.select(Usuario.correo_normalizado).where(Usuario.id == self.u))
        for changes, code in [
            ({"correo_normalizado":email},"23505"),
            ({"correo_normalizado":" Upper@example.invalid "},"23514"),
            ({"rol_sistema":"superadmin"},"23514"),
            ({"intentos_fallidos":-1},"23514")]:
            values = dict(correo_normalizado=f"{uuid4().hex}@example.invalid", nombre="Fixture", password_hash="fixture-hash", rol_sistema="usuario")
            values.update(changes)
            self.reject(Usuario, code, **values)

    def test_identification_checks(self):
        for kind, number, profile, code in [
            ("cedula","0000000001","natural","23505"),
            ("cedula","123","natural","23514"),
            ("ruc","1234567890","sociedad","23514"),
            ("cedula","0000000003","sociedad","23514"),
            ("otro","0000000003","natural","23514")]:
            self.reject(Contribuyente, code, tipo_identificacion=kind, identificacion=number, tipo_contribuyente=profile, razon_social="Fixture")

    def test_access_constraints(self):
        values = dict(contribuyente_id=self.b, usuario_id=self.u, rol="contador", estado="activo", creado_en=NOW)
        for changes, code in [
            ({"contribuyente_id":self.a},"23505"),
            ({"usuario_id":uuid4()},"23503"),
            ({"rol":"superadmin"},"23514"),
            ({"estado":"revocado"},"23514"),
            ({"revocado_en":NOW},"23514"),
            ({"estado":"revocado","revocado_en":NOW-timedelta(days=1)},"23514")]:
            self.reject(Acceso, code, **(values | changes))
        self.insert(Acceso, **(values | {"estado":"revocado","revocado_en":NOW}))

    def test_authorization_scope_and_consent(self):
        for changes, code in [
            ({"contribuyente_id":self.b},"23503"),
            ({"alcance":"otro"},"23514"),
            ({"consentimiento_requerido":True},"23514"),
            ({"finalidad":" "},"23514"),
            ({"base_legal":""},"23514"),
            ({"evidencia_ref":""},"23514"),
            ({"expira_en":NOW},"23514"),
            ({"revocada_en":NOW-timedelta(days=1)},"23514")]:
            self.reject(Autorizacion, code, **self.authorization(**changes))
        self.insert(Autorizacion, **self.authorization(revocada_en=NOW))

    def test_session_constraints(self):
        self.insert(Sesion, **self.session())
        self.reject(Sesion,"23505",**self.session())
        for changes, code in [
            ({"token_hash":bytes(31)},"23514"),
            ({"token_hash":bytes([1])*32,"expira_en":NOW},"23514"),
            ({"token_hash":bytes([2])*32,"ultima_actividad_en":NOW-timedelta(days=1)},"23514"),
            ({"token_hash":bytes([3])*32,"revocada_en":NOW-timedelta(days=1)},"23514"),
            ({"token_hash":bytes([4])*32,"usuario_id":uuid4()},"23503")]:
            self.reject(Sesion,code,**self.session(**changes))

    def test_restrict_delete(self):
        with self.assertRaises(IntegrityError) as error:
            with self.conn.begin_nested():
                self.conn.execute(sa.delete(Usuario.__table__).where(Usuario.id == self.u))
        self.assertEqual(error.exception.orig.sqlstate,"23503")
