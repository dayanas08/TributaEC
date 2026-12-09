"""Documentary core, TR-007.3.

Revision ID: 0002_documentos
Revises: 0001_identidad
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_documentos"
down_revision = "0001_identidad"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "lote",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("acceso_id", sa.Uuid(), nullable=False),
        sa.Column("origen", sa.Text(), nullable=False),
        sa.Column("tipo_solicitado", sa.Text(), nullable=True),
        sa.Column("direccion_solicitada", sa.Text(), nullable=True),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.Column("periodo_desde", sa.Date(), nullable=True),
        sa.Column("periodo_hasta", sa.Date(), nullable=True),
        sa.Column("iniciado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("finalizado_en", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_lote_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_lote_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name=op.f("fk_lote_contribuyente_id_acceso_id_acceso"), ondelete="RESTRICT"),
        sa.CheckConstraint("origen IN ('manual','excel','xml','sri','ocr')", name=op.f("ck_lote_origen")),
        sa.CheckConstraint("tipo_solicitado IN ('factura','nota_credito','retencion')", name=op.f("ck_lote_tipo_solicitado")),
        sa.CheckConstraint("direccion_solicitada IN ('emitido','recibido')", name=op.f("ck_lote_direccion_solicitada")),
        sa.CheckConstraint("estado IN ('pendiente','procesando','completado','parcial','fallido','requiere_intervencion')", name=op.f("ck_lote_estado")),
        sa.CheckConstraint("(periodo_desde IS NULL AND periodo_hasta IS NULL) OR (periodo_desde IS NOT NULL AND periodo_hasta IS NOT NULL AND periodo_desde <= periodo_hasta)", name=op.f("ck_lote_periodo")),
        sa.CheckConstraint("finalizado_en IS NULL OR finalizado_en >= iniciado_en", name=op.f("ck_lote_finalizacion")),
        sa.CheckConstraint("origen <> 'sri' OR (tipo_solicitado IS NOT NULL AND direccion_solicitada IS NOT NULL AND periodo_desde IS NOT NULL AND periodo_hasta IS NOT NULL)", name=op.f("ck_lote_sri_campos")),
    )
    op.create_index("ix_lote_ambito_inicio", "lote", ["contribuyente_id", "iniciado_en"])
    op.create_index("ix_lote_ambito_acceso", "lote", ["contribuyente_id", "acceso_id"])
    op.create_table(
        "documento",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("acceso_id", sa.Uuid(), nullable=False),
        sa.Column("lote_id", sa.Uuid(), nullable=True),
        sa.Column("tipo", sa.Text(), nullable=False),
        sa.Column("direccion", sa.Text(), nullable=False),
        sa.Column("origen", sa.Text(), nullable=False),
        sa.Column("estado_revision", sa.Text(), nullable=False),
        sa.Column("estado_interno", sa.Text(), nullable=False),
        sa.Column("estado_sri", sa.Text(), nullable=True),
        sa.Column("motivo_ajuste", sa.Text(), nullable=True),
        sa.Column("motivo_baja", sa.Text(), nullable=True),
        sa.Column("baja_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("baja_acceso_id", sa.Uuid(), nullable=True),
        sa.Column("fecha_emision", sa.Date(), nullable=False),
        sa.Column("clave_acceso", sa.String(49), nullable=True),
        sa.Column("numero_autorizacion", sa.Text(), nullable=True),
        sa.Column("autorizado_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("codigo_establecimiento", sa.String(3), nullable=True),
        sa.Column("punto_emision", sa.String(3), nullable=True),
        sa.Column("secuencial", sa.String(9), nullable=True),
        sa.Column("emisor_tipo_id", sa.Text(), nullable=False),
        sa.Column("emisor_identificacion", sa.Text(), nullable=False),
        sa.Column("emisor_nombre", sa.Text(), nullable=False),
        sa.Column("receptor_tipo_id", sa.Text(), nullable=False),
        sa.Column("receptor_identificacion", sa.Text(), nullable=False),
        sa.Column("receptor_nombre", sa.Text(), nullable=False),
        sa.Column("moneda", sa.String(3), nullable=False, server_default=sa.text("'USD'")),
        sa.Column("subtotal", sa.Numeric(20,6), nullable=True),
        sa.Column("descuento", sa.Numeric(20,6), nullable=True),
        sa.Column("propina", sa.Numeric(20,6), nullable=True),
        sa.Column("otros_importes", sa.Numeric(20,6), nullable=True),
        sa.Column("total", sa.Numeric(20,6), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_documento_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_documento_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name=op.f("fk_documento_contribuyente_id_acceso_id_acceso"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "lote_id"], ["lote.contribuyente_id", "lote.id"], name=op.f("fk_documento_contribuyente_id_lote_id_lote"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "baja_acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name=op.f("fk_documento_contribuyente_id_baja_acceso_id_acceso"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "clave_acceso", name=op.f("uq_documento_contribuyente_id_clave_acceso")),
        sa.CheckConstraint("tipo IN ('factura','nota_credito','retencion')", name=op.f("ck_documento_tipo")),
        sa.CheckConstraint("direccion IN ('emitido','recibido')", name=op.f("ck_documento_direccion")),
        sa.CheckConstraint("origen IN ('manual','excel','xml','sri','ocr')", name=op.f("ck_documento_origen")),
        sa.CheckConstraint("estado_revision IN ('pendiente_clasificacion','clasificado','requiere_revision','validado')", name=op.f("ck_documento_estado_revision")),
        sa.CheckConstraint("estado_interno IN ('activo','anulado','eliminado_logico')", name=op.f("ck_documento_estado_interno")),
        sa.CheckConstraint("clave_acceso ~ '^[0-9]{49}$'", name=op.f("ck_documento_clave_formato")),
        sa.CheckConstraint("(codigo_establecimiento IS NULL AND punto_emision IS NULL AND secuencial IS NULL) OR (codigo_establecimiento IS NOT NULL AND punto_emision IS NOT NULL AND secuencial IS NOT NULL AND codigo_establecimiento ~ '^[0-9]{3}$' AND punto_emision ~ '^[0-9]{3}$' AND secuencial ~ '^[0-9]{9}$')", name=op.f("ck_documento_numeracion")),
        sa.CheckConstraint("tipo <> 'nota_credito' OR estado_revision <> 'validado' OR (motivo_ajuste IS NOT NULL AND length(btrim(motivo_ajuste)) > 0)", name=op.f("ck_documento_motivo_nc")),
        sa.CheckConstraint("(estado_interno = 'activo' AND motivo_baja IS NULL AND baja_en IS NULL AND baja_acceso_id IS NULL) OR (estado_interno IN ('anulado','eliminado_logico') AND origen = 'manual' AND motivo_baja IS NOT NULL AND length(btrim(motivo_baja)) > 0 AND baja_en IS NOT NULL AND baja_acceso_id IS NOT NULL)", name=op.f("ck_documento_baja")),
        sa.CheckConstraint("subtotal >= 0", name=op.f("ck_documento_subtotal_rango")),
        sa.CheckConstraint("descuento >= 0", name=op.f("ck_documento_descuento_rango")),
        sa.CheckConstraint("propina >= 0", name=op.f("ck_documento_propina_rango")),
        sa.CheckConstraint("otros_importes >= 0", name=op.f("ck_documento_otros_importes_rango")),
        sa.CheckConstraint("total >= 0", name=op.f("ck_documento_total_rango")),
    )
    op.create_index("uq_documento_numero", "documento", ["contribuyente_id", "tipo", "emisor_tipo_id", "emisor_identificacion", "codigo_establecimiento", "punto_emision", "secuencial"], unique=True, postgresql_where=sa.text("codigo_establecimiento IS NOT NULL AND punto_emision IS NOT NULL AND secuencial IS NOT NULL"))
    op.create_index("ix_documento_ambito_fecha", "documento", ["contribuyente_id", "fecha_emision", "id"])
    op.create_index("ix_documento_ambito_tipo_dir_fecha", "documento", ["contribuyente_id", "tipo", "direccion", "fecha_emision", "id"])
    op.create_index("ix_documento_ambito_revision_fecha", "documento", ["contribuyente_id", "estado_revision", "fecha_emision", "id"])
    op.create_index("ix_documento_ambito_acceso_id", "documento", ["contribuyente_id", "acceso_id"])
    op.create_index("ix_documento_ambito_lote_id", "documento", ["contribuyente_id", "lote_id"])
    op.create_index("ix_documento_ambito_baja_acceso_id", "documento", ["contribuyente_id", "baja_acceso_id"])
    op.create_table(
        "archivo",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=False),
        sa.Column("tipo", sa.Text(), nullable=False),
        sa.Column("storage_key", sa.Text(), nullable=False),
        sa.Column("sha256", sa.LargeBinary(), nullable=False),
        sa.Column("bytes", sa.BigInteger(), nullable=False),
        sa.Column("mime_type", sa.Text(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_archivo_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_archivo_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_archivo_contribuyente_id_documento_id_documento"), ondelete="RESTRICT"),
        sa.UniqueConstraint("storage_key", name=op.f("uq_archivo_storage_key")),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "sha256", name=op.f("uq_archivo_contribuyente_id_documento_id_sha256")),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "id", name=op.f("uq_archivo_contribuyente_id_documento_id_id")),
        sa.CheckConstraint("tipo IN ('xml','pdf','imagen','excel')", name=op.f("ck_archivo_tipo")),
        sa.CheckConstraint("octet_length(sha256) = 32", name=op.f("ck_archivo_sha256_longitud")),
        sa.CheckConstraint("bytes > 0", name=op.f("ck_archivo_bytes_rango")),
        sa.CheckConstraint("length(btrim(storage_key)) > 0", name=op.f("ck_archivo_storage_key_no_vacio")),
    )
    op.create_table(
        "item",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=False),
        sa.Column("linea", sa.Integer(), nullable=False),
        sa.Column("codigo", sa.Text(), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=False),
        sa.Column("cantidad", sa.Numeric(20,6), nullable=False),
        sa.Column("precio_unitario", sa.Numeric(20,6), nullable=False),
        sa.Column("descuento", sa.Numeric(20,6), nullable=False),
        sa.Column("subtotal", sa.Numeric(20,6), nullable=False),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_item_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_item_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_item_contribuyente_id_documento_id_documento"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "linea", name=op.f("uq_item_contribuyente_id_documento_id_linea")),
        sa.CheckConstraint("linea > 0", name=op.f("ck_item_linea_positiva")),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "id", name=op.f("uq_item_contribuyente_id_documento_id_id")),
        sa.CheckConstraint("cantidad > 0", name=op.f("ck_item_cantidad_rango")),
        sa.CheckConstraint("precio_unitario >= 0", name=op.f("ck_item_precio_unitario_rango")),
        sa.CheckConstraint("descuento >= 0", name=op.f("ck_item_descuento_rango")),
        sa.CheckConstraint("subtotal >= 0", name=op.f("ck_item_subtotal_rango")),
    )
    op.create_table(
        "impuesto",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=False),
        sa.Column("item_id", sa.Uuid(), nullable=True),
        sa.Column("linea", sa.Integer(), nullable=False),
        sa.Column("codigo", sa.Text(), nullable=False),
        sa.Column("codigo_porcentaje", sa.Text(), nullable=True),
        sa.Column("tarifa", sa.Numeric(12,6), nullable=True),
        sa.Column("base_imponible", sa.Numeric(20,6), nullable=False),
        sa.Column("valor", sa.Numeric(20,6), nullable=False),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_impuesto_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_impuesto_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_impuesto_contribuyente_id_documento_id_documento"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id", "item_id"], ["item.contribuyente_id", "item.documento_id", "item.id"], name=op.f("fk_impuesto_contribuyente_id_documento_id_item_id_item"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "item_id", "linea", name=op.f("uq_impuesto_contribuyente_id_documento_id_item_id_linea"), postgresql_nulls_not_distinct=True),
        sa.CheckConstraint("linea > 0", name=op.f("ck_impuesto_linea_rango")),
        sa.CheckConstraint("tarifa >= 0", name=op.f("ck_impuesto_tarifa_rango")),
        sa.CheckConstraint("base_imponible >= 0", name=op.f("ck_impuesto_base_imponible_rango")),
        sa.CheckConstraint("valor >= 0", name=op.f("ck_impuesto_valor_rango")),
    )
    op.create_table(
        "documento_relacion",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=False),
        sa.Column("destino_id", sa.Uuid(), nullable=True),
        sa.Column("clase", sa.Text(), nullable=False),
        sa.Column("linea", sa.Integer(), nullable=False),
        sa.Column("tipo_destino", sa.Text(), nullable=True),
        sa.Column("clave_destino", sa.String(49), nullable=True),
        sa.Column("numero_destino", sa.Text(), nullable=True),
        sa.Column("fecha_destino", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_documento_relacion_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_documento_relacion_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_documento_relacion_contribuyente_id_documento_id_documento"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "linea", name=op.f("uq_documento_relacion_contribuyente_id_documento_id_linea")),
        sa.CheckConstraint("linea > 0", name=op.f("ck_documento_relacion_linea_positiva")),
        sa.ForeignKeyConstraint(["contribuyente_id", "destino_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_documento_relacion_contribuyente_id_destino_id_documento"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "id", name=op.f("uq_documento_relacion_contribuyente_id_documento_id_id")),
        sa.CheckConstraint("clase IN ('modifica','sustenta')", name=op.f("ck_documento_relacion_clase")),
        sa.CheckConstraint("clave_destino ~ '^[0-9]{49}$'", name=op.f("ck_documento_relacion_clave_destino")),
        sa.CheckConstraint("destino_id IS DISTINCT FROM documento_id", name=op.f("ck_documento_relacion_no_autoreferencia")),
        sa.CheckConstraint("destino_id IS NOT NULL OR clave_destino IS NOT NULL OR (numero_destino IS NOT NULL AND length(btrim(numero_destino)) > 0)", name=op.f("ck_documento_relacion_referencia")),
    )
    op.create_index("ix_relacion_ambito_destino", "documento_relacion", ["contribuyente_id", "destino_id"])
    op.create_table(
        "retencion",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=False),
        sa.Column("linea", sa.Integer(), nullable=False),
        sa.Column("codigo_impuesto", sa.Text(), nullable=False),
        sa.Column("codigo_retencion", sa.Text(), nullable=False),
        sa.Column("base_imponible", sa.Numeric(20,6), nullable=False),
        sa.Column("porcentaje", sa.Numeric(12,6), nullable=False),
        sa.Column("valor", sa.Numeric(20,6), nullable=False),
        sa.Column("periodo_fiscal", sa.Date(), nullable=True),
        sa.Column("relacion_id", sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_retencion_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_retencion_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_retencion_contribuyente_id_documento_id_documento"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "linea", name=op.f("uq_retencion_contribuyente_id_documento_id_linea")),
        sa.CheckConstraint("linea > 0", name=op.f("ck_retencion_linea_positiva")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id", "relacion_id"], ["documento_relacion.contribuyente_id", "documento_relacion.documento_id", "documento_relacion.id"], name=op.f("fk_retencion_contribuyente_id_documento_id_relacion_41009331"), ondelete="RESTRICT"),
        sa.CheckConstraint("base_imponible >= 0", name=op.f("ck_retencion_base_imponible_rango")),
        sa.CheckConstraint("porcentaje >= 0", name=op.f("ck_retencion_porcentaje_rango")),
        sa.CheckConstraint("valor >= 0", name=op.f("ck_retencion_valor_rango")),
        sa.CheckConstraint("periodo_fiscal IS NULL OR EXTRACT(DAY FROM periodo_fiscal) = 1", name=op.f("ck_retencion_periodo_fiscal")),
    )
    op.create_index("ix_retencion_ambito_doc_rel", "retencion", ["contribuyente_id", "documento_id", "relacion_id"])
    op.create_table(
        "auditoria",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=True),
        sa.Column("usuario_id", sa.Uuid(), nullable=True),
        sa.Column("accion", sa.Text(), nullable=False),
        sa.Column("resultado", sa.Text(), nullable=False),
        sa.Column("recurso_tipo", sa.Text(), nullable=True),
        sa.Column("recurso_id", sa.Uuid(), nullable=True),
        sa.Column("request_id", sa.Uuid(), nullable=False),
        sa.Column("ocurrido_en", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("codigo_evento", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_auditoria_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuario.id"], name=op.f("fk_auditoria_usuario_id_usuario"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_auditoria_contribuyente_id_id")),
        sa.CheckConstraint("resultado IN ('exito','denegado','error')", name=op.f("ck_auditoria_resultado")),
    )
    op.create_index("ix_auditoria_ambito_fecha", "auditoria", ["contribuyente_id", "ocurrido_en"])
    op.create_index("ix_auditoria_request", "auditoria", ["request_id"])
    op.create_index("ix_auditoria_usuario", "auditoria", ["usuario_id"])
    op.create_table(
        "forma_pago_documento",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=False),
        sa.Column("linea", sa.Integer(), nullable=False),
        sa.Column("codigo_forma_pago", sa.Text(), nullable=False),
        sa.Column("importe", sa.Numeric(20,6), nullable=True),
        sa.Column("plazo", sa.Numeric(12,6), nullable=True),
        sa.Column("unidad_tiempo", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_forma_pago_documento_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_forma_pago_documento_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_forma_pago_documento_contribuyente_id_documento_id_documento"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "linea", name=op.f("uq_forma_pago_documento_contribuyente_id_documento_id_linea")),
        sa.CheckConstraint("linea > 0", name=op.f("ck_forma_pago_documento_linea_positiva")),
        sa.CheckConstraint("importe >= 0", name=op.f("ck_forma_pago_documento_importe_rango")),
        sa.CheckConstraint("plazo >= 0", name=op.f("ck_forma_pago_documento_plazo_rango")),
        sa.CheckConstraint("(plazo IS NULL) = (unidad_tiempo IS NULL)", name=op.f("ck_forma_pago_documento_plazo_unidad")),
    )
    op.create_table(
        "documento_inconsistencia",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=False),
        sa.Column("codigo", sa.Text(), nullable=False),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.Column("detalle_seguro", sa.Text(), nullable=False),
        sa.Column("detectada_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resuelta_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revisor_acceso_id", sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_documento_inconsistencia_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_documento_inconsistencia_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_documento_inconsistencia_contribuyente_id_docume_c1c51cdb"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "revisor_acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name=op.f("fk_documento_inconsistencia_contribuyente_id_reviso_ae1e2e34"), ondelete="RESTRICT"),
        sa.CheckConstraint("estado IN ('abierta','resuelta','descartada')", name=op.f("ck_documento_inconsistencia_estado")),
        sa.CheckConstraint("(estado = 'abierta' AND resuelta_en IS NULL AND revisor_acceso_id IS NULL) OR (estado IN ('resuelta','descartada') AND resuelta_en IS NOT NULL AND revisor_acceso_id IS NOT NULL AND resuelta_en >= detectada_en)", name=op.f("ck_documento_inconsistencia_resolucion")),
    )
    op.create_index("ix_inconsistencia_ambito_doc", "documento_inconsistencia", ["contribuyente_id", "documento_id"])
    op.create_index("ix_inconsistencia_ambito_revisor", "documento_inconsistencia", ["contribuyente_id", "revisor_acceso_id"])
    op.create_table(
        "lote_detalle",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("lote_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=True),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("tipo", sa.Text(), nullable=True),
        sa.Column("direccion", sa.Text(), nullable=True),
        sa.Column("resultado", sa.Text(), nullable=False),
        sa.Column("codigo_error", sa.Text(), nullable=True),
        sa.Column("referencia_origen", sa.Text(), nullable=True),
        sa.Column("ocurrido_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("hash_original", sa.LargeBinary(), nullable=True),
        sa.Column("descargado_en", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_lote_detalle_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_lote_detalle_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "lote_id"], ["lote.contribuyente_id", "lote.id"], name=op.f("fk_lote_detalle_contribuyente_id_lote_id_lote"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_lote_detalle_contribuyente_id_documento_id_documento"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "lote_id", "orden", name=op.f("uq_lote_detalle_contribuyente_id_lote_id_orden")),
        sa.CheckConstraint("orden > 0", name=op.f("ck_lote_detalle_orden_rango")),
        sa.CheckConstraint("tipo IN ('factura','nota_credito','retencion')", name=op.f("ck_lote_detalle_tipo")),
        sa.CheckConstraint("direccion IN ('emitido','recibido')", name=op.f("ck_lote_detalle_direccion")),
        sa.CheckConstraint("resultado IN ('pendiente','descargado','importado','duplicado','rechazado','error')", name=op.f("ck_lote_detalle_resultado")),
        sa.CheckConstraint("resultado NOT IN ('importado','duplicado') OR documento_id IS NOT NULL", name=op.f("ck_lote_detalle_resultado_doc")),
        sa.CheckConstraint("resultado NOT IN ('error','rechazado') OR (codigo_error IS NOT NULL AND length(btrim(codigo_error)) > 0)", name=op.f("ck_lote_detalle_resultado_error")),
        sa.CheckConstraint("resultado <> 'descargado' OR descargado_en IS NOT NULL", name=op.f("ck_lote_detalle_descarga")),
        sa.CheckConstraint("octet_length(hash_original) = 32", name=op.f("ck_lote_detalle_hash_original_longitud")),
    )
    op.create_index("ix_lote_detalle_ambito_doc", "lote_detalle", ["contribuyente_id", "documento_id"])
    op.create_table(
        "documento_revision",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("contribuyente_id", sa.Uuid(), nullable=False),
        sa.Column("documento_id", sa.Uuid(), nullable=False),
        sa.Column("numero", sa.Integer(), nullable=False),
        sa.Column("origen", sa.Text(), nullable=False),
        sa.Column("acceso_id", sa.Uuid(), nullable=False),
        sa.Column("archivo_id", sa.Uuid(), nullable=True),
        sa.Column("motivo", sa.Text(), nullable=False),
        sa.Column("referencia_privada", sa.Text(), nullable=True),
        sa.Column("hash_contenido", sa.LargeBinary(), nullable=True),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["contribuyente_id"], ["contribuyente.id"], name=op.f("fk_documento_revision_contribuyente_id_contribuyente"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "id", name=op.f("uq_documento_revision_contribuyente_id_id")),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id"], ["documento.contribuyente_id", "documento.id"], name=op.f("fk_documento_revision_contribuyente_id_documento_id_documento"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "acceso_id"], ["acceso.contribuyente_id", "acceso.id"], name=op.f("fk_documento_revision_contribuyente_id_acceso_id_acceso"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["contribuyente_id", "documento_id", "archivo_id"], ["archivo.contribuyente_id", "archivo.documento_id", "archivo.id"], name=op.f("fk_documento_revision_contribuyente_id_documento_id_7cbf03b7"), ondelete="RESTRICT"),
        sa.UniqueConstraint("contribuyente_id", "documento_id", "numero", name=op.f("uq_documento_revision_contribuyente_id_documento_id_numero")),
        sa.CheckConstraint("numero > 0", name=op.f("ck_documento_revision_numero_rango")),
        sa.CheckConstraint("origen IN ('manual','excel','xml','sri','ocr')", name=op.f("ck_documento_revision_origen")),
        sa.CheckConstraint("octet_length(hash_contenido) = 32", name=op.f("ck_documento_revision_hash_contenido_longitud")),
    )
    op.create_index("ix_revision_ambito_acceso", "documento_revision", ["contribuyente_id", "acceso_id"])
    op.create_index("ix_revision_ambito_doc_archivo", "documento_revision", ["contribuyente_id", "documento_id", "archivo_id"])
    op.execute("CREATE FUNCTION public.tributaec_child_type() RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$\nDECLARE parent_type text; parent_state text; dest_type text;\nBEGIN\n  SELECT tipo, estado_revision INTO parent_type, parent_state FROM public.documento\n    WHERE contribuyente_id=NEW.contribuyente_id AND id=NEW.documento_id FOR SHARE;\n  IF NOT FOUND THEN RETURN NEW; END IF;\n  IF TG_TABLE_NAME IN ('item','impuesto','forma_pago_documento') AND parent_type NOT IN ('factura','nota_credito') THEN\n    RAISE EXCEPTION 'document type incompatible with detail' USING ERRCODE='23514';\n  ELSIF TG_TABLE_NAME='retencion' THEN\n    IF parent_type <> 'retencion' OR (parent_state='validado' AND NEW.periodo_fiscal IS NULL) THEN\n      RAISE EXCEPTION 'retention type or fiscal period invalid' USING ERRCODE='23514';\n    END IF;\n  ELSIF TG_TABLE_NAME='documento_relacion' THEN\n    IF (NEW.clase='modifica' AND parent_type <> 'nota_credito') OR (NEW.clase='sustenta' AND parent_type <> 'retencion') THEN\n      RAISE EXCEPTION 'reference class incompatible with document' USING ERRCODE='23514';\n    END IF;\n    IF NEW.destino_id IS NOT NULL THEN\n      SELECT tipo INTO dest_type FROM public.documento WHERE contribuyente_id=NEW.contribuyente_id AND id=NEW.destino_id FOR SHARE;\n      IF FOUND AND NEW.clase='modifica' AND dest_type <> 'factura' THEN\n        RAISE EXCEPTION 'credit note requires invoice target' USING ERRCODE='23514';\n      END IF;\n    END IF;\n  END IF;\n  RETURN NEW;\nEND $$")
    op.execute("CREATE TRIGGER trg_item_tipo BEFORE INSERT OR UPDATE ON public.item FOR EACH ROW EXECUTE FUNCTION public.tributaec_child_type()")
    op.execute("CREATE TRIGGER trg_impuesto_tipo BEFORE INSERT OR UPDATE ON public.impuesto FOR EACH ROW EXECUTE FUNCTION public.tributaec_child_type()")
    op.execute("CREATE TRIGGER trg_retencion_tipo BEFORE INSERT OR UPDATE ON public.retencion FOR EACH ROW EXECUTE FUNCTION public.tributaec_child_type()")
    op.execute("CREATE TRIGGER trg_documento_relacion_tipo BEFORE INSERT OR UPDATE ON public.documento_relacion FOR EACH ROW EXECUTE FUNCTION public.tributaec_child_type()")
    op.execute("CREATE TRIGGER trg_forma_pago_documento_tipo BEFORE INSERT OR UPDATE ON public.forma_pago_documento FOR EACH ROW EXECUTE FUNCTION public.tributaec_child_type()")
    op.execute("CREATE FUNCTION public.tributaec_document_guard() RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog, public AS $$\nBEGIN\n  IF (NEW.tipo,NEW.direccion,NEW.emisor_tipo_id,NEW.emisor_identificacion,NEW.receptor_tipo_id,NEW.receptor_identificacion,NEW.clave_acceso,NEW.codigo_establecimiento,NEW.punto_emision,NEW.secuencial,NEW.contribuyente_id,NEW.id) IS DISTINCT FROM (OLD.tipo,OLD.direccion,OLD.emisor_tipo_id,OLD.emisor_identificacion,OLD.receptor_tipo_id,OLD.receptor_identificacion,OLD.clave_acceso,OLD.codigo_establecimiento,OLD.punto_emision,OLD.secuencial,OLD.contribuyente_id,OLD.id)\n    AND (EXISTS(SELECT 1 FROM public.item WHERE documento_id=OLD.id)\n      OR EXISTS(SELECT 1 FROM public.impuesto WHERE documento_id=OLD.id)\n      OR EXISTS(SELECT 1 FROM public.retencion WHERE documento_id=OLD.id)\n      OR EXISTS(SELECT 1 FROM public.documento_relacion WHERE documento_id=OLD.id OR destino_id=OLD.id)\n      OR EXISTS(SELECT 1 FROM public.archivo WHERE documento_id=OLD.id)\n      OR EXISTS(SELECT 1 FROM public.forma_pago_documento WHERE documento_id=OLD.id)\n      OR EXISTS(SELECT 1 FROM public.documento_revision WHERE documento_id=OLD.id)\n      OR EXISTS(SELECT 1 FROM public.documento_inconsistencia WHERE documento_id=OLD.id)\n      OR EXISTS(SELECT 1 FROM public.lote_detalle WHERE documento_id=OLD.id)) THEN\n    RAISE EXCEPTION 'document identity with dependents is immutable' USING ERRCODE='23514';\n  END IF;\n  IF NEW.tipo='retencion' AND NEW.estado_revision='validado' AND EXISTS(SELECT 1 FROM public.retencion WHERE documento_id=OLD.id AND periodo_fiscal IS NULL) THEN\n    RAISE EXCEPTION 'retention requires fiscal period' USING ERRCODE='23514';\n  END IF;\n  IF NEW.estado_interno IS DISTINCT FROM OLD.estado_interno AND NEW.estado_sri IS DISTINCT FROM OLD.estado_sri THEN\n    RAISE EXCEPTION 'internal status cannot change official status' USING ERRCODE='23514';\n  END IF;\n  RETURN NEW;\nEND $$")
    op.execute("CREATE TRIGGER trg_documento_guard BEFORE UPDATE ON public.documento FOR EACH ROW EXECUTE FUNCTION public.tributaec_document_guard()")


def downgrade():
    op.execute("DROP TRIGGER trg_documento_guard ON public.documento")
    op.execute("DROP FUNCTION public.tributaec_document_guard()")
    op.execute("DROP TRIGGER trg_item_tipo ON public.item")
    op.execute("DROP TRIGGER trg_impuesto_tipo ON public.impuesto")
    op.execute("DROP TRIGGER trg_retencion_tipo ON public.retencion")
    op.execute("DROP TRIGGER trg_documento_relacion_tipo ON public.documento_relacion")
    op.execute("DROP TRIGGER trg_forma_pago_documento_tipo ON public.forma_pago_documento")
    op.execute("DROP FUNCTION public.tributaec_child_type()")
    op.drop_table("documento_revision")
    op.drop_table("lote_detalle")
    op.drop_table("documento_inconsistencia")
    op.drop_table("forma_pago_documento")
    op.drop_table("auditoria")
    op.drop_table("retencion")
    op.drop_table("documento_relacion")
    op.drop_table("impuesto")
    op.drop_table("item")
    op.drop_table("archivo")
    op.drop_table("documento")
    op.drop_table("lote")
