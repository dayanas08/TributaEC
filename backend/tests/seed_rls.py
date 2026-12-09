"""Only for CI's disposable PostgreSQL 17, before RLS activation."""
from sqlalchemy import text
from app.core.config import load_settings
from app.core.database import build_engine, require_test_target
from test_documentary_integration import identities, document, insert
from app.models import Documento, Item, Auditoria
from uuid import uuid4
from decimal import Decimal

settings=load_settings()
require_test_target(settings)
engine=build_engine(settings)
try:
    with engine.begin() as conn:
        assert conn.scalar(text("SELECT current_database()")) == "tributaec_test"
        assert conn.scalar(text("SELECT current_setting('server_version_num')::int")) // 10000 == 17
        u,a,b,aa,ab=identities(conn)
        for tenant,access in ((a,aa),(b,ab)):
            d=insert(conn,Documento,**document(tenant,access,total=Decimal("1.123456")))
            insert(conn,Item,contribuyente_id=tenant,documento_id=d,linea=1,descripcion="Fixture",cantidad=1,precio_unitario=Decimal("1.123456"),descuento=0,subtotal=Decimal("1.123456"))
            insert(conn,Auditoria,contribuyente_id=tenant,usuario_id=u,accion="fixture",resultado="exito",request_id=uuid4())
        insert(conn,Auditoria,usuario_id=u,accion="global-fixture",resultado="exito",request_id=uuid4())
finally:
    engine.dispose()
