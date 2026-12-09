"""Five identity/access entities; no authentication service or implicit grants."""
from datetime import datetime
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base

class Usuario(Base):
    __tablename__ = "usuario"
    __table_args__ = (
        sa.UniqueConstraint("correo_normalizado", name="uq_usuario_correo_normalizado"),
        sa.CheckConstraint("correo_normalizado = lower(btrim(correo_normalizado)) AND length(btrim(correo_normalizado)) > 0", name="correo_normalizado"),
        sa.CheckConstraint("intentos_fallidos >= 0", name="intentos_no_negativos"),
        sa.CheckConstraint("rol_sistema IN ('usuario','administrador')", name="rol_sistema"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    correo_normalizado: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    nombre: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    password_hash: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    activo: Mapped[bool] = mapped_column(sa.Boolean(), nullable=False, server_default=sa.text("true"))
    intentos_fallidos: Mapped[int] = mapped_column(sa.Integer(), nullable=False, server_default=sa.text("0"))
    bloqueado_hasta: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    actualizado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    rol_sistema: Mapped[str] = mapped_column(sa.Text(), nullable=False)


class Contribuyente(Base):
    __tablename__ = "contribuyente"
    __table_args__ = (
        sa.UniqueConstraint("tipo_identificacion", "identificacion", name="uq_contribuyente_tipo_identificacion_identificacion"),
        sa.CheckConstraint("(tipo_identificacion = 'ruc' AND identificacion ~ '^[0-9]{13}$') OR (tipo_identificacion = 'cedula' AND identificacion ~ '^[0-9]{10}$')", name="identificacion_formato"),
        sa.CheckConstraint("tipo_contribuyente IN ('natural','sociedad')", name="tipo_contribuyente"),
        sa.CheckConstraint("tipo_contribuyente <> 'sociedad' OR tipo_identificacion = 'ruc'", name="sociedad_ruc"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    tipo_identificacion: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    identificacion: Mapped[str] = mapped_column(sa.String(13), nullable=False)
    tipo_contribuyente: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    razon_social: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    activo: Mapped[bool] = mapped_column(sa.Boolean(), nullable=False, server_default=sa.text("true"))
    creado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    actualizado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))


class Acceso(Base):
    __tablename__ = "acceso"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_acceso_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"], name="fk_acceso_usuario_id_usuario", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "usuario_id", name="uq_acceso_contribuyente_id_usuario_id"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_acceso_contribuyente_id_id"),
        sa.CheckConstraint("rol IN ('administrador','contador','contribuyente')", name="rol"),
        sa.CheckConstraint("(estado = 'activo' AND revocado_en IS NULL) OR (estado = 'revocado' AND revocado_en IS NOT NULL AND revocado_en >= creado_en)", name="estado_revocacion"),
        sa.Index("ix_acceso_usuario_estado", "usuario_id", "estado"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    usuario_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    rol: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    estado: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    creado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    revocado_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)


class Sesion(Base):
    __tablename__ = "sesion"
    __table_args__ = (
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"], name="fk_sesion_usuario_id_usuario", ondelete="RESTRICT"),
        sa.UniqueConstraint("token_hash", name="uq_sesion_token_hash"),
        sa.CheckConstraint("octet_length(token_hash) = 32", name="token_hash_longitud"),
        sa.CheckConstraint("expira_en > creada_en", name="expiracion"),
        sa.CheckConstraint("ultima_actividad_en >= creada_en", name="actividad"),
        sa.CheckConstraint("revocada_en IS NULL OR revocada_en >= creada_en", name="revocacion"),
        sa.Index("ix_sesion_usuario_expira", "usuario_id", "expira_en"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    usuario_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    token_hash: Mapped[bytes] = mapped_column(sa.LargeBinary(), nullable=False)
    creada_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    ultima_actividad_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    expira_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    revocada_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)


class Autorizacion(Base):
    __tablename__ = "autorizacion"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_autorizacion_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name="fk_autorizacion_contribuyente_id_acceso_id_acceso", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_autorizacion_contribuyente_id_id"),
        sa.CheckConstraint("alcance IN ('gestion_documental','consulta_sri','descarga_sri','clasificacion_externa')", name="alcance"),
        sa.CheckConstraint("expira_en IS NULL OR expira_en > otorgada_en", name="expiracion"),
        sa.CheckConstraint("revocada_en IS NULL OR revocada_en >= otorgada_en", name="revocacion"),
        sa.CheckConstraint("NOT consentimiento_requerido OR consentimiento_otorgado_en IS NOT NULL", name="consentimiento"),
        sa.CheckConstraint("length(btrim(finalidad)) > 0 AND length(btrim(base_legal)) > 0 AND length(btrim(evidencia_ref)) > 0", name="legitimacion"),
        sa.Index("ix_autorizacion_ambito_acceso", "contribuyente_id", "acceso_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    acceso_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    alcance: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    finalidad: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    base_legal: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    consentimiento_requerido: Mapped[bool] = mapped_column(sa.Boolean(), nullable=False)
    consentimiento_otorgado_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    evidencia_ref: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    otorgada_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    expira_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    revocada_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    creada_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))


