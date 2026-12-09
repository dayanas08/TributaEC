"""Scope policies and restricted database roles (TR-007.4).
Revision ID: 0003_rls
Revises: 0002_documentos
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_rls"
down_revision = "0002_documentos"
branch_labels = None
depends_on = None

SCOPED = ["acceso","autorizacion","lote","documento","archivo","item","impuesto","retencion","documento_relacion","forma_pago_documento","documento_inconsistencia","lote_detalle","documento_revision"]
DOCUMENTS = tuple(t for t in SCOPED if t not in ("acceso", "autorizacion"))
ALL_TABLES = SCOPED + ["usuario", "sesion", "contribuyente", "auditoria", "alembic_version"]

def upgrade():
    # Roles are provisioned by an administrator outside Alembic, without passwords
    # in version control. The migrator owns tables, not the runtime login.
    op.execute("""
        DO $$ BEGIN
          IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='tributaec_app' AND NOT rolcanlogin AND NOT rolsuper AND NOT rolbypassrls AND NOT rolcreatedb AND NOT rolcreaterole)
          OR NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='tributaec_identity' AND NOT rolcanlogin AND NOT rolsuper AND NOT rolbypassrls AND NOT rolcreatedb AND NOT rolcreaterole)
          THEN RAISE EXCEPTION 'Provision restricted runtime group roles before migration'; END IF;
        END $$
    """)
    for table in ALL_TABLES:
        op.execute(f"REVOKE ALL ON public.{table} FROM PUBLIC, tributaec_app, tributaec_identity")
    op.execute("GRANT USAGE ON SCHEMA public TO tributaec_app, tributaec_identity")
    op.execute("GRANT SELECT, INSERT, UPDATE ON public.usuario, public.sesion TO tributaec_identity")
    op.execute("GRANT SELECT ON public.acceso, public.contribuyente TO tributaec_identity")
    # Bootstrap identity role may read access memberships, not document data.
    # No identity writes to access/contribuyente until B01 permission design.
    for table in SCOPED + ["contribuyente", "auditoria"]:
        op.execute(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE public.{table} FORCE ROW LEVEL SECURITY")
        field = "id" if table == "contribuyente" else "contribuyente_id"
        condition = f"{field} = NULLIF(current_setting('app.contribuyente_id', true), '')::uuid"
        if table == "auditoria":
            op.execute(f"CREATE POLICY scope_select ON public.{table} FOR SELECT TO tributaec_app USING ({condition})")
            op.execute(f"CREATE POLICY scope_insert ON public.{table} FOR INSERT TO tributaec_app WITH CHECK ({condition})")
        else:
            op.execute(f"CREATE POLICY scope_runtime ON public.{table} FOR ALL TO tributaec_app USING ({condition}) WITH CHECK ({condition})")
    for table in ("acceso", "contribuyente"):
        op.execute(f"CREATE POLICY identity_bootstrap ON public.{table} FOR SELECT TO tributaec_identity USING (true)")
    op.execute("GRANT SELECT ON public.acceso, public.autorizacion, public.contribuyente TO tributaec_app")
    for table in DOCUMENTS:
        # Physical deletion remains disabled; services will implement audited
        # logical deletion. File and revision metadata are append-only.
        rights = "SELECT, INSERT" if table in ("archivo", "documento_revision") else "SELECT, INSERT, UPDATE"
        op.execute(f"GRANT {rights} ON public.{table} TO tributaec_app")
    op.execute("GRANT SELECT, INSERT ON public.auditoria TO tributaec_app")
    # No global audit channel for runtime users yet (B11.1).
    # Protect trigger functions from direct execution by PUBLIC.
    op.execute("REVOKE EXECUTE ON FUNCTION public.tributaec_child_type(), public.tributaec_document_guard() FROM PUBLIC")

def downgrade():
    for table in SCOPED + ["contribuyente", "auditoria"]:
        if table == "auditoria":
            for policy in ("scope_select", "scope_insert"):
                op.execute(f"DROP POLICY {policy} ON public.{table}")
        else:
            op.execute(f"DROP POLICY scope_runtime ON public.{table}")
        if table in ("acceso", "contribuyente"):
            op.execute(f"DROP POLICY identity_bootstrap ON public.{table}")
        op.execute(f"ALTER TABLE public.{table} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE public.{table} DISABLE ROW LEVEL SECURITY")
    for table in ALL_TABLES:
        op.execute(f"REVOKE ALL ON public.{table} FROM tributaec_app, tributaec_identity")
    op.execute("GRANT EXECUTE ON FUNCTION public.tributaec_child_type(), public.tributaec_document_guard() TO PUBLIC")
    # External role provisioning is deliberately not rolled back.
