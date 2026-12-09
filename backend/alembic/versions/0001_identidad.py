"""Initial identity and access schema (TR-007.2).

Revision ID: 0001_identidad
Revises: None
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_identidad"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "usuario",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("correo_normalizado", sa.Text(), nullable=False),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("intentos_fallidos", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("bloqueado_hasta", sa.DateTime(timezone=True), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("rol_sistema", sa.Text(), nullable=False),
        sa.UniqueConstraint("correo_normalizado", name=op.f("uq_usuario_correo_normalizado")),
        sa.CheckConstraint("correo_normalizado = lower(btrim(correo_normalizado)) AND length(btrim(correo_normalizado)) > 0", name=op.f("ck_usuario_correo_normalizado")),
        sa.CheckConstraint("intentos_fallidos >= 0", name=op.f("ck_usuario_intentos_no_negativos")),
        sa.CheckConstraint("rol_sistema IN ('usuario','administrador')", name=op.f("ck_usuario_rol_sistema")),
    )
    op.create_table(
        "contribuyente",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tipo_identificacion", sa.Text(), nullable=False),
        sa.Column("identificacion", sa.String(13), nullable=False),
        sa.Column("tipo_contribuyente", sa.Text(), nullable=False),
        sa.Column("razon_social", sa.Text(), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.UniqueConstraint("tipo_identificacion", "identificacion", name=op.f("uq_contribuyente_tipo_identificacion_identificacion")),
        sa.CheckConstraint("(tipo_identificacion = 'ruc' AND identificacion ~ '^[0-9]{13}$') OR (tipo_identificacion = 'cedula' AND identificacion ~ '^[0-9]{10}$')", name=op.f("ck_contribuyente_identificacion_formato")),
        sa.CheckConstraint("tipo_contribuyente IN ('natural','sociedad')", name=op.f("ck_contribuyente_tipo_contribuyente")),
        sa.CheckConstraint("tipo_contribuyente <> 'sociedad' OR tipo_identificacion = 'ruc'", name=op.f("ck_contribuyente_sociedad_ruc")),
    )
    op.create_table(
        "acceso",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("usuario_id", sa.Uuid(), nullable=False),
        sa.Column("rol", sa.Text(), nullable=False),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("revocado_en", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_acceso_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"], name=op.f("fk_acceso_usuario_id_usuario"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "usuario_id", name=op.f("uq_acceso_contribuyente_id_usuario_id")),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_acceso_contribuyente_id_id")),
        sa.CheckConstraint("rol IN ('administrador','contador','contribuyente')", name=op.f("ck_acceso_rol")),
        sa.CheckConstraint("(estado = 'activo' AND revocado_en IS NULL) OR (estado = 'revocado' AND revocado_en IS NOT NULL AND revocado_en >= creado_en)", name=op.f("ck_acceso_estado_revocacion")),
    )
    op.create_index("ix_acceso_usuario_estado", "acceso", ["usuario_id", "estado"])
    op.create_table(
        "sesion",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("usuario_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.LargeBinary(), nullable=False),
        sa.Column("creada_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("ultima_actividad_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expira_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revocada_en", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"], name=op.f("fk_sesion_usuario_id_usuario"), ondelete="RESTRICT"),
        sa.UniqueConstraint("token_hash", name=op.f("uq_sesion_token_hash")),
        sa.CheckConstraint("octet_length(token_hash) = 32", name=op.f("ck_sesion_token_hash_longitud")),
        sa.CheckConstraint("expira_en > creada_en", name=op.f("ck_sesion_expiracion")),
        sa.CheckConstraint("ultima_actividad_en >= creada_en", name=op.f("ck_sesion_actividad")),
        sa.CheckConstraint("revocada_en IS NULL OR revocada_en >= creada_en", name=op.f("ck_sesion_revocacion")),
    )
    op.create_index("ix_sesion_usuario_expira", "sesion", ["usuario_id", "expira_en"])
    op.create_table(
        "autorizacion",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("acceso_id", sa.Uuid(), nullable=False),
        sa.Column("alcance", sa.Text(), nullable=False),
        sa.Column("finalidad", sa.Text(), nullable=False),
        sa.Column("base_legal", sa.Text(), nullable=False),
        sa.Column("consentimiento_requerido", sa.Boolean(), nullable=False),
        sa.Column("consentimiento_otorgado_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("evidencia_ref", sa.Text(), nullable=False),
        sa.Column("otorgada_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expira_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revocada_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("creada_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_autorizacion_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name=op.f("fk_autorizacion_contribuyente_id_acceso_id_acceso"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_autorizacion_contribuyente_id_id")),
        sa.CheckConstraint("alcance IN ('gestion_documental','consulta_sri','descarga_sri','clasificacion_externa')", name=op.f("ck_autorizacion_alcance")),
        sa.CheckConstraint("expira_en IS NULL OR expira_en > otorgada_en", name=op.f("ck_autorizacion_expiracion")),
        sa.CheckConstraint("revocada_en IS NULL OR revocada_en >= otorgada_en", name=op.f("ck_autorizacion_revocacion")),
        sa.CheckConstraint("NOT consentimiento_requerido OR consentimiento_otorgado_en IS NOT NULL", name=op.f("ck_autorizacion_consentimiento")),
        sa.CheckConstraint("length(btrim(finalidad)) > 0 AND length(btrim(base_legal)) > 0 AND length(btrim(evidencia_ref)) > 0", name=op.f("ck_autorizacion_legitimacion")),
    )
    op.create_index("ix_autorizacion_ambito_acceso", "autorizacion", ["contribuyente_id", "acceso_id"])


def downgrade() -> None:
    op.drop_table("autorizacion")
    op.drop_table("sesion")
    op.drop_table("acceso")
    op.drop_table("contribuyente")
    op.drop_table("usuario")
