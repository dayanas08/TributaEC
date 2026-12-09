# Diagrama entidad-relación lógico

Las FK compuestas de ámbito se detallan en el diccionario; el dibujo simplifica atributos. Las tablas de IA están reservadas. Una referencia externa de documento puede no estar resuelta localmente.

```mermaid
erDiagram
    USUARIO ||--o{ ACCESO : posee
    CONTRIBUYENTE ||--o{ ACCESO : delimita
    USUARIO ||--o{ SESION : inicia
    CONTRIBUYENTE ||--o{ AUTORIZACION : otorga
    ACCESO ||--o{ AUTORIZACION : registra
    CONTRIBUYENTE ||--o{ LOTE : agrupa
    ACCESO ||--o{ LOTE : inicia
    CONTRIBUYENTE ||--o{ DOCUMENTO : posee
    ACCESO ||--o{ DOCUMENTO : registra
    LOTE o|--o{ DOCUMENTO : primer_ingreso
    DOCUMENTO ||--o{ ARCHIVO : conserva
    DOCUMENTO ||--o{ ITEM : detalla
    DOCUMENTO ||--o{ IMPUESTO : resume
    ITEM o|--o{ IMPUESTO : desglosa
    DOCUMENTO ||--o{ RETENCION : contiene
    DOCUMENTO_RELACION o|--o{ RETENCION : sustenta
    DOCUMENTO ||--o{ DOCUMENTO_RELACION : origen
    DOCUMENTO o|--o{ DOCUMENTO_RELACION : destino_resuelto
    CONTRIBUYENTE ||--o{ CATEGORIA : define
    ITEM ||--o{ CLASIFICACION : recibe
    CATEGORIA ||--o{ CLASIFICACION : asigna
    ACCESO o|--o{ CLASIFICACION : revisa
    CONTRIBUYENTE ||--o{ CONSUMO_IA : registra
    ACCESO o|--o{ CONSUMO_IA : solicita
    USUARIO ||--o{ PARAMETRO : actualiza
    USUARIO o|--o{ AUDITORIA : actua
    CONTRIBUYENTE o|--o{ AUDITORIA : contextualiza
    USUARIO {
        uuid id PK
        text correo_normalizado UK
        text password_hash
    }
    CONTRIBUYENTE {
        uuid id PK
        varchar ruc UK
        text razon_social
    }
    ACCESO {
        uuid id PK
        uuid contribuyente_id FK
        uuid usuario_id FK
        text rol
    }
    SESION {
        uuid id PK
        uuid usuario_id FK
        bytea token_hash UK
    }
    AUTORIZACION {
        uuid id PK
        uuid contribuyente_id FK
        uuid acceso_id FK
    }
    LOTE {
        uuid id PK
        uuid contribuyente_id FK
        uuid acceso_id FK
    }
    DOCUMENTO {
        uuid id PK
        uuid contribuyente_id FK
        uuid acceso_id FK
        uuid lote_id FK
        varchar clave_acceso
        text tipo
        text direccion
        numeric total
    }
    ARCHIVO {
        uuid id PK
        uuid contribuyente_id FK
        uuid documento_id FK
        bytea sha256
    }
    ITEM {
        uuid id PK
        uuid contribuyente_id FK
        uuid documento_id FK
        integer linea
        numeric subtotal
    }
    IMPUESTO {
        uuid id PK
        uuid contribuyente_id FK
        uuid documento_id FK
        uuid item_id FK
        numeric valor
    }
    RETENCION {
        uuid id PK
        uuid contribuyente_id FK
        uuid documento_id FK
        integer linea
        uuid relacion_id FK
        numeric valor
    }
    DOCUMENTO_RELACION {
        uuid id PK
        uuid contribuyente_id FK
        uuid documento_id FK
        uuid destino_id FK
    }
    CATEGORIA {
        uuid id PK
        uuid contribuyente_id FK
        text nombre_normalizado
    }
    CLASIFICACION {
        uuid id PK
        uuid contribuyente_id FK
        uuid item_id FK
        uuid categoria_id FK
    }
    CONSUMO_IA {
        uuid id PK
        uuid contribuyente_id FK
        integer tokens_entrada
        integer tokens_salida
    }
    PARAMETRO {
        text clave PK
        jsonb valor
        uuid actualizado_por FK
    }
    AUDITORIA {
        uuid id PK
        uuid contribuyente_id FK
        uuid usuario_id FK
        text accion
    }
```

PARAMETRO es global, registra al usuario que lo actualiza y no tiene FK a contribuyente: su uso se limita a configuración no secreta de aplicación, no a tasas tributarias ni permisos. SESION es global por usuario; su pertenencia a un contribuyente se comprueba en cada operación vía ACCESO activo. La relación de IMPUESTO con ITEM utiliza FK de tres columnas para garantizar que pertenece al documento correcto.
