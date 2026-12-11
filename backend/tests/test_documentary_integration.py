"""Disposable PostgreSQL 17 tests; no persistent fixtures."""
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

import sqlalchemy as sa
from sqlalchemy.exc import IntegrityError
from app.core.config import load_settings
from app.core.database import build_engine, require_test_target
from app.models import (Usuario, Contribuyente, Acceso, Lote, Documento, Archivo,
                        Item, Impuesto, Retencion, DocumentoRelacion, Auditoria,
                        FormaPagoDocumento, DocumentoInconsistencia, LoteDetalle,
                        DocumentoRevision)

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)
DAY = date(2026, 1, 1)

def insert(conn, model, **values):
    t = model.__table__
    return conn.scalar(t.insert().values(**values).returning(t.c.id))

def identities(conn):
    user = insert(conn, Usuario, correo_normalizado=f"{uuid4().hex}@example.invalid",
                  nombre="Fixture", password_hash="synthetic-hash", rol_sistema="usuario")
    a = insert(conn, Contribuyente, tipo_identificacion="cedula", identificacion="0000000007",
               tipo_contribuyente="natural", razon_social="Fixture A")
    b = insert(conn, Contribuyente, tipo_identificacion="ruc", identificacion="0000000000008",
               tipo_contribuyente="sociedad", razon_social="Fixture B")
    aa = insert(conn, Acceso, contribuyente_id=a, usuario_id=user, rol="contador", estado="activo")
    ab = insert(conn, Acceso, contribuyente_id=b, usuario_id=user, rol="contador", estado="activo")
    return user, a, b, aa, ab

def document(a, aa, **changes):
    return dict(contribuyente_id=a, acceso_id=aa, tipo="factura", direccion="emitido",
                origen="manual", estado_revision="pendiente_clasificacion", estado_interno="activo",
                fecha_emision=DAY, emisor_tipo_id="fixture", emisor_identificacion="fixture-a",
                emisor_nombre="Fixture A", receptor_tipo_id="fixture", receptor_identificacion="fixture-b",
                receptor_nombre="Fixture B") | changes

@unittest.skipUnless(os.environ.get("RUN_DOCUMENT_TESTS") == "1", "Disposable migrated database not enabled")
class DocumentaryConstraints(unittest.TestCase):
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
        self.u,self.a,self.b,self.aa,self.ab = identities(self.conn)
        self.d = insert(self.conn, Documento, **document(self.a,self.aa))
        self.d2 = insert(self.conn, Documento, **document(self.a,self.aa))
        self.other = insert(self.conn, Documento, **document(self.b,self.ab))
        self.ret = insert(self.conn, Documento, **document(self.a,self.aa,tipo="retencion"))
        self.nc = insert(self.conn, Documento, **document(self.a,self.aa,tipo="nota_credito"))

    def add(self, model, **values):
        return insert(self.conn, model, **values)

    def reject(self, model, code, **values):
        with self.assertRaises(IntegrityError) as err:
            with self.conn.begin_nested():
                self.add(model, **values)
        self.assertEqual(err.exception.orig.sqlstate, code)

    def reject_update(self, model, pk, **values):
        with self.assertRaises(IntegrityError) as err:
            with self.conn.begin_nested():
                self.conn.execute(sa.update(model.__table__).where(model.id == pk).values(**values))
        self.assertEqual(err.exception.orig.sqlstate, "23514")

    def item(self, **changes):
        return dict(contribuyente_id=self.a, documento_id=self.d, linea=1, descripcion="Fixture",
                    cantidad=Decimal("1.000001"), precio_unitario=Decimal("2.000001"),
                    descuento=Decimal("0"), subtotal=Decimal("2.000003")) | changes

    def tax(self, **changes):
        return dict(contribuyente_id=self.a, documento_id=self.d, linea=1, codigo="fixture",
                    base_imponible=Decimal("2.000003"), valor=Decimal("0.123456")) | changes

    def retention(self, **changes):
        return dict(contribuyente_id=self.a, documento_id=self.ret, linea=1, codigo_impuesto="fixture",
                    codigo_retencion="fixture", base_imponible=Decimal("2"), porcentaje=Decimal("1"),
                    valor=Decimal("0.02")) | changes

    def test_document_identity_and_scope(self):
        key="1"*49
        self.add(Documento, **document(self.a,self.aa,clave_acceso=key))
        self.add(Documento, **document(self.b,self.ab,clave_acceso=key))
        self.reject(Documento,"23505",**document(self.a,self.aa,clave_acceso=key))
        number=dict(codigo_establecimiento="001",punto_emision="002",secuencial="000000001")
        self.add(Documento,**document(self.a,self.aa,**number))
        self.reject(Documento,"23505",**document(self.a,self.aa,clave_acceso="2"*49,**number))
        for changes in [dict(clave_acceso="bad"),dict(codigo_establecimiento="001"),
                        dict(total=Decimal("-1")),dict(tipo="otro"),
                        dict(estado_revision="bad"),dict(direccion="otro"),dict(origen="otro"),
                        dict(tipo="nota_credito",estado_revision="validado"),
                        dict(estado_interno="anulado"),
                        dict(estado_interno="eliminado_logico",origen="sri",motivo_baja="fixture",baja_en=NOW,baja_acceso_id=self.aa)]:
            self.reject(Documento,"23514",**document(self.a,self.aa,**changes))
        self.reject(Documento,"23503",**document(self.a,self.ab))
        self.conn.execute(sa.update(Documento.__table__).where(Documento.id==self.d).values(
            estado_interno="anulado",motivo_baja="Fixture",baja_en=NOW,baja_acceso_id=self.aa))

    def test_items_taxes_and_exact_numeric(self):
        i=self.add(Item,**self.item())
        row=self.conn.execute(sa.select(Item.subtotal,Item.cantidad).where(Item.id==i)).one()
        self.assertEqual(row[0],Decimal("2.000003"))
        self.assertEqual(row[1],Decimal("1.000001"))
        self.reject(Item,"23505",**self.item())
        self.reject(Item,"23503",**self.item(documento_id=self.other))
        self.reject(Item,"23514",**self.item(documento_id=self.ret))
        self.reject(Item,"23514",**self.item(linea=0))
        self.reject(Item,"23514",**self.item(cantidad=0))
        self.reject(Item,"23514",**self.item(subtotal=-1))
        self.add(Impuesto,**self.tax())
        self.reject(Impuesto,"23505",**self.tax())
        self.add(Impuesto,**self.tax(item_id=i))
        self.reject(Impuesto,"23503",**self.tax(documento_id=self.d2,item_id=i))
        self.reject(Impuesto,"23514",**self.tax(documento_id=self.ret))
        self.reject(Impuesto,"23514",**self.tax(linea=2,valor=-1))
        self.reject_update(Documento,self.d,tipo="retencion")

    def test_reference_and_retention(self):
        link=dict(contribuyente_id=self.a,documento_id=self.nc,linea=1,clase="modifica")
        self.add(DocumentoRelacion,**link,destino_id=self.d)
        self.add(DocumentoRelacion,**(link|dict(linea=2,numero_destino="fixture-reference")))
        self.reject(DocumentoRelacion,"23503",**(link|dict(linea=3,destino_id=self.other)))
        self.reject(DocumentoRelacion,"23514",**(link|dict(linea=3,destino_id=self.nc)))
        self.reject(DocumentoRelacion,"23514",**(link|dict(linea=3,destino_id=self.ret)))
        self.reject(DocumentoRelacion,"23514",**(link|dict(linea=3)))
        self.reject(DocumentoRelacion,"23514",**(link|dict(documento_id=self.d,destino_id=self.d2)))
        self.reject_update(Documento,self.d,tipo="retencion")
        rr=self.add(DocumentoRelacion,contribuyente_id=self.a,documento_id=self.ret,linea=1,clase="sustenta",destino_id=self.d)
        self.add(Retencion,**self.retention(relacion_id=rr))
        self.reject_update(Documento,self.ret,estado_revision="validado")
        self.reject(Retencion,"23514",**self.retention(documento_id=self.d))
        self.reject(Retencion,"23514",**self.retention(linea=2,periodo_fiscal=date(2026,1,2)))
        self.reject(Retencion,"23503",**self.retention(linea=2,relacion_id=self.conn.scalar(sa.select(DocumentoRelacion.id).where(DocumentoRelacion.documento_id==self.nc).limit(1))))
        self.conn.execute(sa.update(Retencion.__table__).where(Retencion.documento_id==self.ret).values(periodo_fiscal=DAY))
        self.conn.execute(sa.update(Documento.__table__).where(Documento.id==self.ret).values(estado_revision="validado"))
        self.reject(Retencion,"23514",**self.retention(linea=2))

    def test_files_revisions_and_payment(self):
        f=dict(contribuyente_id=self.a,documento_id=self.d,tipo="xml",storage_key="fixture/a",sha256=bytes(32),bytes=1,mime_type="application/xml")
        file=self.add(Archivo,**f)
        self.reject(Archivo,"23505",**(f|dict(storage_key="fixture/b")))
        self.reject(Archivo,"23514",**(f|dict(storage_key="fixture/b",sha256=bytes(31))))
        self.reject(Archivo,"23514",**(f|dict(storage_key="fixture/b",bytes=0)))
        rev=dict(contribuyente_id=self.a,documento_id=self.d,numero=1,origen="xml",acceso_id=self.aa,archivo_id=file,motivo="Fixture",creado_en=NOW)
        self.add(DocumentoRevision,**rev)
        self.reject(DocumentoRevision,"23505",**rev)
        self.reject(DocumentoRevision,"23503",**(rev|dict(documento_id=self.d2)))
        pay=dict(contribuyente_id=self.a,documento_id=self.d,linea=1,codigo_forma_pago="fixture",importe=Decimal("1.000001"))
        self.add(FormaPagoDocumento,**pay)
        self.reject(FormaPagoDocumento,"23505",**pay)
        self.reject(FormaPagoDocumento,"23514",**(pay|dict(linea=2,plazo=1)))
        self.reject(FormaPagoDocumento,"23514",**(pay|dict(linea=2,importe=-1)))

    def test_lots_inconsistencies_and_audit(self):
        lot=dict(contribuyente_id=self.a,acceso_id=self.aa,origen="manual",estado="pendiente")
        l=self.add(Lote,**lot)
        self.reject(Lote,"23514",**(lot|dict(origen="sri")))
        self.reject(Lote,"23514",**(lot|dict(periodo_desde=DAY)))
        self.reject(Lote,"23503",**(lot|dict(acceso_id=self.ab)))
        det=dict(contribuyente_id=self.a,lote_id=l,orden=1,resultado="importado",documento_id=self.d,ocurrido_en=NOW)
        self.add(LoteDetalle,**det)
        self.reject(LoteDetalle,"23505",**det)
        self.reject(LoteDetalle,"23514",**(det|dict(orden=2,documento_id=None)))
        self.reject(LoteDetalle,"23514",**(det|dict(orden=2,resultado="error",documento_id=None)))
        self.reject(LoteDetalle,"23503",**(det|dict(orden=2,documento_id=self.other)))
        self.add(LoteDetalle,**(det|dict(orden=2,resultado="error",codigo_error="fixture",documento_id=None)))
        inc=dict(contribuyente_id=self.a,documento_id=self.d,codigo="fixture",estado="abierta",detalle_seguro="Fixture",detectada_en=NOW)
        self.add(DocumentoInconsistencia,**inc)
        self.reject(DocumentoInconsistencia,"23514",**(inc|dict(estado="resuelta")))
        self.reject(DocumentoInconsistencia,"23503",**(inc|dict(estado="resuelta",resuelta_en=NOW,revisor_acceso_id=self.ab)))
        self.add(DocumentoInconsistencia,**(inc|dict(estado="resuelta",resuelta_en=NOW,revisor_acceso_id=self.aa)))
        self.add(Auditoria,contribuyente_id=self.a,usuario_id=self.u,accion="fixture",resultado="exito",request_id=uuid4())
        self.reject(Auditoria,"23514",accion="fixture",resultado="otro",request_id=uuid4())

    def test_rollback_document_and_detail(self):
        pk=uuid4()
        with self.assertRaises(IntegrityError):
            with self.conn.begin_nested():
                self.add(Documento,**document(self.a,self.aa,id=pk))
                self.add(Item,**self.item(documento_id=pk,cantidad=-1))
        self.assertIsNone(self.conn.scalar(sa.select(Documento.id).where(Documento.id==pk)))

    def test_restrict_delete_and_official_status(self):
        self.add(Item,**self.item())
        with self.assertRaises(IntegrityError) as err:
            with self.conn.begin_nested():
                self.conn.execute(sa.delete(Documento.__table__).where(Documento.id==self.d))
        self.assertEqual(err.exception.orig.sqlstate,"23503")
        self.reject_update(Documento,self.d,estado_interno="anulado",estado_sri="fixture",motivo_baja="Fixture",baja_en=NOW,baja_acceso_id=self.aa)

@unittest.skipUnless(os.environ.get("RUN_DOCUMENT_TESTS") == "1", "Disposable migrated database not enabled")
class ConcurrentDuplicate(unittest.TestCase):
    def test_concurrent_key(self):
        settings=load_settings()
        require_test_target(settings)
        engine=build_engine(settings)
        self.addCleanup(engine.dispose)
        with engine.begin() as conn:
            self.assertTrue(conn.scalar(sa.text("SELECT current_database()")).endswith("_test"))
            self.assertEqual(conn.scalar(sa.text("SELECT current_setting('server_version_num')::int"))//10000,17)
            user,a,b,aa,ab=identities(conn)
        def cleanup():
            with engine.begin() as conn:
                conn.execute(sa.delete(Documento.__table__).where(Documento.contribuyente_id==a))
                conn.execute(sa.delete(Acceso.__table__).where(Acceso.usuario_id==user))
                conn.execute(sa.delete(Contribuyente.__table__).where(Contribuyente.id.in_([a,b])))
                conn.execute(sa.delete(Usuario.__table__).where(Usuario.id==user))
        self.addCleanup(cleanup)
        gate=Barrier(2)
        def worker():
            try:
                with engine.begin() as conn:
                    conn.execute(sa.text("SET LOCAL statement_timeout = '10s'"))
                    gate.wait(timeout=10)
                    insert(conn,Documento,**document(a,aa,clave_acceso="9"*49))
                return "ok"
            except IntegrityError as exc:
                return exc.orig.sqlstate
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures=[executor.submit(worker) for _ in range(2)]
            self.assertEqual(sorted(f.result(timeout=20) for f in futures),["23505","ok"])
        with engine.connect() as conn:
            self.assertEqual(conn.scalar(sa.select(sa.func.count()).select_from(Documento.__table__).where(Documento.contribuyente_id==a)),1)
