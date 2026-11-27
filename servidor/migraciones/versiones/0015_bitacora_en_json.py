"""La bitácora se consulta exportándola a un archivo JSON, sin pantalla (HU-037, CA-4, D-43).

La tabla sigue siendo la fuente: solo admite inserciones y se escribe en la misma transacción
que la operación. Esta función la entrega con el documento de quien actuó y el nombre del
paciente, y solo a la identidad "sistema", que no existe en ninguna sesión de la API: la usa la
orden exportar-bitacora del servidor.
"""

from alembic import op

revision: str = "0015"
down_revision: str | None = "0014"


def upgrade() -> None:
    op.execute(
        """
        CREATE FUNCTION bitacora_para_exportar(
            p_desde timestamptz, p_hasta timestamptz, p_documento text
        ) RETURNS TABLE (
            fecha timestamptz, rol text, usuario text, paciente text, documento_paciente text,
            accion text, objeto text, detalle jsonb
        )
        LANGUAGE plpgsql STABLE SECURITY DEFINER SET search_path = public, pg_temp
        AS $$
        BEGIN
            IF identidad() IS DISTINCT FROM 'sistema' THEN
                RAISE EXCEPTION 'solo_el_sistema' USING ERRCODE = 'insufficient_privilege';
            END IF;
            RETURN QUERY
            SELECT b.fecha, b.rol,
                   CASE WHEN u.id IS NULL THEN NULL
                        ELSE u.tipo_documento || ' ' || u.numero_documento END,
                   CASE WHEN p.id IS NULL THEN NULL
                        ELSE p.nombres || ' ' || p.apellidos END,
                   CASE WHEN up.id IS NULL THEN NULL
                        ELSE up.tipo_documento || ' ' || up.numero_documento END,
                   b.accion, b.objeto, b.detalle
            FROM bitacora b
            LEFT JOIN usuarios u ON u.id = b.usuario_id
            LEFT JOIN pacientes p ON p.id = b.paciente_id
            LEFT JOIN usuarios up ON up.id = p.usuario_id
            WHERE b.fecha >= p_desde AND b.fecha < p_hasta
              AND (p_documento IS NULL OR up.numero_documento = p_documento)
            ORDER BY b.id;
        END
        $$
        """
    )
    op.execute(
        "REVOKE ALL ON FUNCTION bitacora_para_exportar(timestamptz, timestamptz, text) FROM PUBLIC"
    )
    op.execute(
        "GRANT EXECUTE ON FUNCTION bitacora_para_exportar(timestamptz, timestamptz, text) "
        "TO vitalia_api"
    )


def downgrade() -> None:
    op.execute("DROP FUNCTION bitacora_para_exportar(timestamptz, timestamptz, text)")
