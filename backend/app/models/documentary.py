"""Core documentary entities; no CRUD or external integrations."""
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base

class Lote(Base):
    __tablename__ = "lote"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_lote_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_lote_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name="fk_lote_contribuyente_id_acceso_id_acceso", ondelete="RESTRICT"),
        sa.CheckConstraint("origen IN ('manual','excel','xml','sri','ocr')", name="origen"),
        sa.CheckConstraint("tipo_solicitado IN ('factura','nota_credito','retencion')", name="tipo_solicitado"),
        sa.CheckConstraint("direccion_solicitada IN ('emitido','recibido')", name="direccion_solicitada"),
        sa.CheckConstraint("estado IN ('pendiente','procesando','completado','parcial','fallido','requiere_intervencion')", name="estado"),
        sa.CheckConstraint("(periodo_desde IS NULL AND periodo_hasta IS NULL) OR (periodo_desde IS NOT NULL AND periodo_hasta IS NOT NULL AND periodo_desde <= periodo_hasta)", name="periodo"),
        sa.CheckConstraint("finalizado_en IS NULL OR finalizado_en >= iniciado_en", name="finalizacion"),
        sa.CheckConstraint("origen <> 'sri' OR (tipo_solicitado IS NOT NULL AND direccion_solicitada IS NOT NULL AND periodo_desde IS NOT NULL AND periodo_hasta IS NOT NULL)", name="sri_campos"),
        sa.Index("ix_lote_ambito_inicio", "contribuyente_id", "iniciado_en"),
        sa.Index("ix_lote_ambito_acceso", "contribuyente_id", "acceso_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    acceso_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    origen: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    tipo_solicitado: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    direccion_solicitada: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    estado: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    periodo_desde: Mapped[date | None] = mapped_column(sa.Date(), nullable=True)
    periodo_hasta: Mapped[date | None] = mapped_column(sa.Date(), nullable=True)
    iniciado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    finalizado_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)


class Documento(Base):
    __tablename__ = "documento"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_documento_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_documento_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name="fk_documento_contribuyente_id_acceso_id_acceso", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "lote_id"], ["lote.contribuyente_id", "lote.id"], name="fk_documento_contribuyente_id_lote_id_lote", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "baja_acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name="fk_documento_contribuyente_id_baja_acceso_id_acceso", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "clave_acceso", name="uq_documento_contribuyente_id_clave_acceso"),
        sa.CheckConstraint("tipo IN ('factura','nota_credito','retencion')", name="tipo"),
        sa.CheckConstraint("direccion IN ('emitido','recibido')", name="direccion"),
        sa.CheckConstraint("origen IN ('manual','excel','xml','sri','ocr')", name="origen"),
        sa.CheckConstraint("estado_revision IN ('pendiente_clasificacion','clasificado','requiere_revision','validado')", name="estado_revision"),
        sa.CheckConstraint("estado_interno IN ('activo','anulado','eliminado_logico')", name="estado_interno"),
        sa.CheckConstraint("clave_acceso ~ '^[0-9]{49}$'", name="clave_formato"),
        sa.CheckConstraint("(codigo_establecimiento IS NULL AND punto_emision IS NULL AND secuencial IS NULL) OR (codigo_establecimiento IS NOT NULL AND punto_emision IS NOT NULL AND secuencial IS NOT NULL AND codigo_establecimiento ~ '^[0-9]{3}$' AND punto_emision ~ '^[0-9]{3}$' AND secuencial ~ '^[0-9]{9}$')", name="numeracion"),
        sa.CheckConstraint("tipo <> 'nota_credito' OR estado_revision <> 'validado' OR (motivo_ajuste IS NOT NULL AND length(btrim(motivo_ajuste)) > 0)", name="motivo_nc"),
        sa.CheckConstraint("(estado_interno = 'activo' AND motivo_baja IS NULL AND baja_en IS NULL AND baja_acceso_id IS NULL) OR (estado_interno IN ('anulado','eliminado_logico') AND origen = 'manual' AND motivo_baja IS NOT NULL AND length(btrim(motivo_baja)) > 0 AND baja_en IS NOT NULL AND baja_acceso_id IS NOT NULL)", name="baja"),
        sa.CheckConstraint("subtotal >= 0", name="subtotal_rango"),
        sa.CheckConstraint("descuento >= 0", name="descuento_rango"),
        sa.CheckConstraint("propina >= 0", name="propina_rango"),
        sa.CheckConstraint("otros_importes >= 0", name="otros_importes_rango"),
        sa.CheckConstraint("total >= 0", name="total_rango"),
        sa.Index("uq_documento_numero", "contribuyente_id", "tipo", "emisor_tipo_id", "emisor_identificacion", "codigo_establecimiento", "punto_emision", "secuencial", unique=True, postgresql_where=sa.text("codigo_establecimiento IS NOT NULL AND punto_emision IS NOT NULL AND secuencial IS NOT NULL")),
        sa.Index("ix_documento_ambito_fecha", "contribuyente_id", "fecha_emision", "id"),
        sa.Index("ix_documento_ambito_tipo_dir_fecha", "contribuyente_id", "tipo", "direccion", "fecha_emision", "id"),
        sa.Index("ix_documento_ambito_revision_fecha", "contribuyente_id", "estado_revision", "fecha_emision", "id"),
        sa.Index("ix_documento_ambito_acceso_id", "contribuyente_id", "acceso_id"),
        sa.Index("ix_documento_ambito_lote_id", "contribuyente_id", "lote_id"),
        sa.Index("ix_documento_ambito_baja_acceso_id", "contribuyente_id", "baja_acceso_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    acceso_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    lote_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    tipo: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    direccion: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    origen: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    estado_revision: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    estado_interno: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    estado_sri: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    motivo_ajuste: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    motivo_baja: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    baja_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    baja_acceso_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    fecha_emision: Mapped[date] = mapped_column(sa.Date(), nullable=False)
    clave_acceso: Mapped[str | None] = mapped_column(sa.String(49), nullable=True)
    numero_autorizacion: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    autorizado_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    codigo_establecimiento: Mapped[str | None] = mapped_column(sa.String(3), nullable=True)
    punto_emision: Mapped[str | None] = mapped_column(sa.String(3), nullable=True)
    secuencial: Mapped[str | None] = mapped_column(sa.String(9), nullable=True)
    emisor_tipo_id: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    emisor_identificacion: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    emisor_nombre: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    receptor_tipo_id: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    receptor_identificacion: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    receptor_nombre: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    moneda: Mapped[str] = mapped_column(sa.String(3), nullable=False, server_default=sa.text("'USD'"))
    subtotal: Mapped[Decimal | None] = mapped_column(sa.Numeric(20,6), nullable=True)
    descuento: Mapped[Decimal | None] = mapped_column(sa.Numeric(20,6), nullable=True)
    propina: Mapped[Decimal | None] = mapped_column(sa.Numeric(20,6), nullable=True)
    otros_importes: Mapped[Decimal | None] = mapped_column(sa.Numeric(20,6), nullable=True)
    total: Mapped[Decimal | None] = mapped_column(sa.Numeric(20,6), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    actualizado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))


class Archivo(Base):
    __tablename__ = "archivo"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_archivo_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_archivo_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_archivo_contribuyente_id_documento_id_documento", ondelete="RESTRICT"),
        sa.UniqueConstraint("storage_key", name="uq_archivo_storage_key"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "sha256", name="uq_archivo_contribuyente_id_documento_id_sha256"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "id", name="uq_archivo_contribuyente_id_documento_id_id"),
        sa.CheckConstraint("tipo IN ('xml','pdf','imagen','excel')", name="tipo"),
        sa.CheckConstraint("octet_length(sha256) = 32", name="sha256_longitud"),
        sa.CheckConstraint("bytes > 0", name="bytes_rango"),
        sa.CheckConstraint("length(btrim(storage_key)) > 0", name="storage_key_no_vacio"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    tipo: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    storage_key: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    sha256: Mapped[bytes] = mapped_column(sa.LargeBinary(), nullable=False)
    bytes: Mapped[int] = mapped_column(sa.BigInteger(), nullable=False)
    mime_type: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    creado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))


class Item(Base):
    __tablename__ = "item"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_item_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_item_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_item_contribuyente_id_documento_id_documento", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "linea", name="uq_item_contribuyente_id_documento_id_linea"),
        sa.CheckConstraint("linea > 0", name="linea_positiva"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "id", name="uq_item_contribuyente_id_documento_id_id"),
        sa.CheckConstraint("cantidad > 0", name="cantidad_rango"),
        sa.CheckConstraint("precio_unitario >= 0", name="precio_unitario_rango"),
        sa.CheckConstraint("descuento >= 0", name="descuento_rango"),
        sa.CheckConstraint("subtotal >= 0", name="subtotal_rango"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    linea: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    codigo: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    descripcion: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    cantidad: Mapped[Decimal] = mapped_column(sa.Numeric(20,6), nullable=False)
    precio_unitario: Mapped[Decimal] = mapped_column(sa.Numeric(20,6), nullable=False)
    descuento: Mapped[Decimal] = mapped_column(sa.Numeric(20,6), nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(sa.Numeric(20,6), nullable=False)


class Impuesto(Base):
    __tablename__ = "impuesto"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_impuesto_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_impuesto_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_impuesto_contribuyente_id_documento_id_documento", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id", "item_id"], ["item.contribuyente_id", "item.documento_id", "item.id"], name="fk_impuesto_contribuyente_id_documento_id_item_id_item", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "item_id", "linea", name="uq_impuesto_contribuyente_id_documento_id_item_id_linea", postgresql_nulls_not_distinct=True),
        sa.CheckConstraint("linea > 0", name="linea_rango"),
        sa.CheckConstraint("tarifa >= 0", name="tarifa_rango"),
        sa.CheckConstraint("base_imponible >= 0", name="base_imponible_rango"),
        sa.CheckConstraint("valor >= 0", name="valor_rango"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    item_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    linea: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    codigo: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    codigo_porcentaje: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    tarifa: Mapped[Decimal | None] = mapped_column(sa.Numeric(12,6), nullable=True)
    base_imponible: Mapped[Decimal] = mapped_column(sa.Numeric(20,6), nullable=False)
    valor: Mapped[Decimal] = mapped_column(sa.Numeric(20,6), nullable=False)


class DocumentoRelacion(Base):
    __tablename__ = "documento_relacion"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_documento_relacion_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_documento_relacion_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_documento_relacion_contribuyente_id_documento_id_documento", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "linea", name="uq_documento_relacion_contribuyente_id_documento_id_linea"),
        sa.CheckConstraint("linea > 0", name="linea_positiva"),
        sa.ForeignKeyConstraint(["contribuyente_id", "destino_id"], ["documento.contribuyente_id", "documento.id"], name="fk_documento_relacion_contribuyente_id_destino_id_documento", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "id", name="uq_documento_relacion_contribuyente_id_documento_id_id"),
        sa.CheckConstraint("clase IN ('modifica','sustenta')", name="clase"),
        sa.CheckConstraint("clave_destino ~ '^[0-9]{49}$'", name="clave_destino"),
        sa.CheckConstraint("destino_id IS DISTINCT FROM documento_id", name="no_autoreferencia"),
        sa.CheckConstraint("destino_id IS NOT NULL OR clave_destino IS NOT NULL OR (numero_destino IS NOT NULL AND length(btrim(numero_destino)) > 0)", name="referencia"),
        sa.Index("ix_relacion_ambito_destino", "contribuyente_id", "destino_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    destino_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    clase: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    linea: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    tipo_destino: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    clave_destino: Mapped[str | None] = mapped_column(sa.String(49), nullable=True)
    numero_destino: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    fecha_destino: Mapped[date | None] = mapped_column(sa.Date(), nullable=True)


class Retencion(Base):
    __tablename__ = "retencion"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_retencion_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_retencion_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_retencion_contribuyente_id_documento_id_documento", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "linea", name="uq_retencion_contribuyente_id_documento_id_linea"),
        sa.CheckConstraint("linea > 0", name="linea_positiva"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id", "relacion_id"], ["documento_relacion.contribuyente_id", "documento_relacion.documento_id", "documento_relacion.id"], name="fk_retencion_contribuyente_id_documento_id_relacion_41009331", ondelete="RESTRICT"),
        sa.CheckConstraint("base_imponible >= 0", name="base_imponible_rango"),
        sa.CheckConstraint("porcentaje >= 0", name="porcentaje_rango"),
        sa.CheckConstraint("valor >= 0", name="valor_rango"),
        sa.CheckConstraint("periodo_fiscal IS NULL OR EXTRACT(DAY FROM periodo_fiscal) = 1", name="periodo_fiscal"),
        sa.Index("ix_retencion_ambito_doc_rel", "contribuyente_id", "documento_id", "relacion_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    linea: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    codigo_impuesto: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    codigo_retencion: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    base_imponible: Mapped[Decimal] = mapped_column(sa.Numeric(20,6), nullable=False)
    porcentaje: Mapped[Decimal] = mapped_column(sa.Numeric(12,6), nullable=False)
    valor: Mapped[Decimal] = mapped_column(sa.Numeric(20,6), nullable=False)
    periodo_fiscal: Mapped[date | None] = mapped_column(sa.Date(), nullable=True)
    relacion_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)


class Auditoria(Base):
    __tablename__ = "auditoria"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_auditoria_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"], name="fk_auditoria_usuario_id_usuario", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_auditoria_contribuyente_id_id"),
        sa.CheckConstraint("resultado IN ('exito','denegado','error')", name="resultado"),
        sa.Index("ix_auditoria_ambito_fecha", "contribuyente_id", "ocurrido_en"),
        sa.Index("ix_auditoria_request", "request_id"),
        sa.Index("ix_auditoria_usuario", "usuario_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    usuario_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    accion: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    resultado: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    recurso_tipo: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    recurso_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    request_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    ocurrido_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    codigo_evento: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)


class FormaPagoDocumento(Base):
    __tablename__ = "forma_pago_documento"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_forma_pago_documento_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_forma_pago_documento_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_forma_pago_documento_contribuyente_id_documento_id_documento", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "linea", name="uq_forma_pago_documento_contribuyente_id_documento_id_linea"),
        sa.CheckConstraint("linea > 0", name="linea_positiva"),
        sa.CheckConstraint("importe >= 0", name="importe_rango"),
        sa.CheckConstraint("plazo >= 0", name="plazo_rango"),
        sa.CheckConstraint("(plazo IS NULL) = (unidad_tiempo IS NULL)", name="plazo_unidad"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    linea: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    codigo_forma_pago: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    importe: Mapped[Decimal | None] = mapped_column(sa.Numeric(20,6), nullable=True)
    plazo: Mapped[Decimal | None] = mapped_column(sa.Numeric(12,6), nullable=True)
    unidad_tiempo: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)


class DocumentoInconsistencia(Base):
    __tablename__ = "documento_inconsistencia"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_documento_inconsistencia_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_documento_inconsistencia_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_documento_inconsistencia_contribuyente_id_docume_c1c51cdb", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "revisor_acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name="fk_documento_inconsistencia_contribuyente_id_reviso_ae1e2e34", ondelete="RESTRICT"),
        sa.CheckConstraint("estado IN ('abierta','resuelta','descartada')", name="estado"),
        sa.CheckConstraint("(estado = 'abierta' AND resuelta_en IS NULL AND revisor_acceso_id IS NULL) OR (estado IN ('resuelta','descartada') AND resuelta_en IS NOT NULL AND revisor_acceso_id IS NOT NULL AND resuelta_en >= detectada_en)", name="resolucion"),
        sa.Index("ix_inconsistencia_ambito_doc", "contribuyente_id", "documento_id"),
        sa.Index("ix_inconsistencia_ambito_revisor", "contribuyente_id", "revisor_acceso_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    codigo: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    estado: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    detalle_seguro: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    detectada_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    resuelta_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)
    revisor_acceso_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)


class LoteDetalle(Base):
    __tablename__ = "lote_detalle"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_lote_detalle_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_lote_detalle_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "lote_id"], ["lote.contribuyente_id", "lote.id"], name="fk_lote_detalle_contribuyente_id_lote_id_lote", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_lote_detalle_contribuyente_id_documento_id_documento", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "lote_id", "orden", name="uq_lote_detalle_contribuyente_id_lote_id_orden"),
        sa.CheckConstraint("orden > 0", name="orden_rango"),
        sa.CheckConstraint("tipo IN ('factura','nota_credito','retencion')", name="tipo"),
        sa.CheckConstraint("direccion IN ('emitido','recibido')", name="direccion"),
        sa.CheckConstraint("resultado IN ('pendiente','descargado','importado','duplicado','rechazado','error')", name="resultado"),
        sa.CheckConstraint("resultado NOT IN ('importado','duplicado') OR documento_id IS NOT NULL", name="resultado_doc"),
        sa.CheckConstraint("resultado NOT IN ('error','rechazado') OR (codigo_error IS NOT NULL AND length(btrim(codigo_error)) > 0)", name="resultado_error"),
        sa.CheckConstraint("resultado <> 'descargado' OR descargado_en IS NOT NULL", name="descarga"),
        sa.CheckConstraint("octet_length(hash_original) = 32", name="hash_original_longitud"),
        sa.Index("ix_lote_detalle_ambito_doc", "contribuyente_id", "documento_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    lote_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    orden: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    tipo: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    direccion: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    resultado: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    codigo_error: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    referencia_origen: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    ocurrido_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)
    hash_original: Mapped[bytes | None] = mapped_column(sa.LargeBinary(), nullable=True)
    descargado_en: Mapped[datetime | None] = mapped_column(sa.DateTime(timezone=True), nullable=True)


class DocumentoRevision(Base):
    __tablename__ = "documento_revision"
    __table_args__ = (
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name="fk_documento_revision_contribuyente_id_contribuyente", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name="uq_documento_revision_contribuyente_id_id"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name="fk_documento_revision_contribuyente_id_documento_id_documento", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name="fk_documento_revision_contribuyente_id_acceso_id_acceso", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id", "archivo_id"], ["archivo.contribuyente_id", "archivo.documento_id", "archivo.id"], name="fk_documento_revision_contribuyente_id_documento_id_7cbf03b7", ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "numero", name="uq_documento_revision_contribuyente_id_documento_id_numero"),
        sa.CheckConstraint("numero > 0", name="numero_rango"),
        sa.CheckConstraint("origen IN ('manual','excel','xml','sri','ocr')", name="origen"),
        sa.CheckConstraint("octet_length(hash_contenido) = 32", name="hash_contenido_longitud"),
        sa.Index("ix_revision_ambito_acceso", "contribuyente_id", "acceso_id"),
        sa.Index("ix_revision_ambito_doc_archivo", "contribuyente_id", "documento_id", "archivo_id"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False)
    contribuyente_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    numero: Mapped[int] = mapped_column(sa.Integer(), nullable=False)
    origen: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    acceso_id: Mapped[UUID] = mapped_column(sa.Uuid(), nullable=False)
    archivo_id: Mapped[UUID | None] = mapped_column(sa.Uuid(), nullable=True)
    motivo: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    referencia_privada: Mapped[str | None] = mapped_column(sa.Text(), nullable=True)
    hash_contenido: Mapped[bytes | None] = mapped_column(sa.LargeBinary(), nullable=True)
    creado_en: Mapped[datetime] = mapped_column(sa.DateTime(timezone=True), nullable=False)


