"""Perfil de cada usuario: datos, foto y contraseña (HU-048, HU-049, HU-050, HU-040 y HU-041).

- Cada uno cambia su contraseña y su contacto con funciones de la base que solo tocan su fila:
  la API no puede leer ni escribir los resúmenes de contraseña.
- El paciente completa sus datos de identificación (HU-041, CA-1): las columnas ya se le
  conceden a vitalia_api desde 0011; falta la política que le deja actualizar su propia fila.
- El médico corrige cualquier dato de un paciente (HU-040, CA-3 y CA-4) con una función que
  devuelve los valores anteriores y nuevos para la bitácora.
- Las fotos: cada uno la suya; el médico ve las de sus pacientes y los pacientes la del médico.
- El cierre de la atención ya no pide la contraseña (D-40): sale hash_del_medico_actual().
"""

from alembic import op

revision: str = "0014"
down_revision: str | None = "0013"

_INTERNA = "session_user <> current_user"

_PERMISOS = {
    "perfil.editar": ("Cambiar sus datos, su foto y su contraseña", ("medico", "paciente")),
    "pacientes.corregir": ("Corregir los datos de un paciente", ("medico",)),
}


def _sin_forzar(tablas: tuple[str, ...], ordenes: list[str]) -> None:
    for tabla in tablas:
        op.execute(f"ALTER TABLE {tabla} NO FORCE ROW LEVEL SECURITY")
    for orden in ordenes:
        op.execute(orden)
    for tabla in tablas:
        op.execute(f"ALTER TABLE {tabla} FORCE ROW LEVEL SECURITY")


def _solo_la_api(funcion: str) -> None:
    op.execute(f"REVOKE ALL ON FUNCTION {funcion} FROM PUBLIC")
    op.execute(f"GRANT EXECUTE ON FUNCTION {funcion} TO vitalia_api")


def upgrade() -> None:
    ordenes = []
    for codigo, (descripcion, roles) in _PERMISOS.items():
        ordenes.append(f"INSERT INTO permisos VALUES ('{codigo}', '{descripcion}')")
        ordenes += [f"INSERT INTO rol_permiso VALUES ('{rol}', '{codigo}')" for rol in roles]
    _sin_forzar(("permisos", "rol_permiso"), ordenes)

    # --- La contraseña propia: solo su resumen, solo de quien pregunta.
    op.execute(
        """
        CREATE FUNCTION hash_propio() RETURNS text
        LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public, pg_temp
        AS $$
            SELECT hash_contrasena FROM usuarios
            WHERE id = usuario_actual() AND rol = identidad() AND activo
        $$
        """
    )
    _solo_la_api("hash_propio()")
    # El paciente no lee la bitácora: esta función le cuenta solo sus fallos de la última hora.
    op.execute(
        """
        CREATE FUNCTION fallos_de_contrasena_recientes() RETURNS integer
        LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public, pg_temp
        AS $$
            SELECT count(*)::integer FROM bitacora
            WHERE usuario_id = usuario_actual() AND accion = 'contrasena_rechazada'
              AND fecha > now() - interval '1 hour'
        $$
        """
    )
    _solo_la_api("fallos_de_contrasena_recientes()")
    op.execute(
        """
        CREATE FUNCTION cambiar_mi_contrasena(p_hash text, p_huella text, p_ahora timestamptz)
        RETURNS void
        LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp
        AS $$
        BEGIN
            UPDATE usuarios SET hash_contrasena = p_hash
            WHERE id = usuario_actual() AND rol = identidad() AND activo;
            IF NOT FOUND THEN
                RAISE EXCEPTION 'sin_cuenta' USING ERRCODE = 'insufficient_privilege';
            END IF;
            -- Las demás sesiones se cierran; la de este equipo sigue (HU-050, CA-3).
            UPDATE sesiones SET anulada_en = p_ahora
            WHERE usuario_id = usuario_actual() AND anulada_en IS NULL
              AND hash_identificador <> p_huella;
        END
        $$
        """
    )
    _solo_la_api("cambiar_mi_contrasena(text, text, timestamptz)")
    op.execute("DROP FUNCTION hash_del_medico_actual()")

    # --- El contacto propio (HU-040, CA-1). El médico no tiene teléfono en su cuenta.
    op.execute(
        """
        CREATE FUNCTION cambiar_mi_contacto(p_telefono text, p_correo text) RETURNS void
        LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp
        AS $$
        BEGIN
            UPDATE usuarios SET correo = p_correo
            WHERE id = usuario_actual() AND rol = identidad() AND activo;
            IF NOT FOUND THEN
                RAISE EXCEPTION 'sin_cuenta' USING ERRCODE = 'insufficient_privilege';
            END IF;
            IF identidad() = 'paciente' AND p_telefono IS NOT NULL THEN
                UPDATE pacientes SET telefono = p_telefono WHERE usuario_id = usuario_actual();
            END IF;
        END
        $$
        """
    )
    _solo_la_api("cambiar_mi_contacto(text, text)")

    # --- El paciente completa su identificación (HU-041, CA-1).
    op.execute(
        "CREATE POLICY paciente_identifica ON pacientes FOR UPDATE TO vitalia_api "
        "USING (identidad() = 'paciente' AND usuario_id = usuario_actual()) "
        "WITH CHECK (identidad() = 'paciente' AND usuario_id = usuario_actual())"
    )

    # --- El médico corrige los datos de un paciente (HU-040, CA-3 y CA-4).
    op.execute(
        """
        CREATE FUNCTION corregir_paciente(
            p_paciente uuid, p_tipo text, p_numero text, p_nombres text, p_apellidos text,
            p_nacimiento date, p_telefono text, p_correo text
        ) RETURNS jsonb
        LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp
        AS $$
        DECLARE
            v_antes record;
            v_otro uuid;
            v_cambios jsonb := '{}'::jsonb;
        BEGIN
            IF identidad() IS DISTINCT FROM 'medico' THEN
                RAISE EXCEPTION 'solo_el_medico' USING ERRCODE = 'insufficient_privilege';
            END IF;
            SELECT p.usuario_id, u.tipo_documento, u.numero_documento, p.nombres, p.apellidos,
                   p.fecha_nacimiento, p.telefono, u.correo
            INTO v_antes
            FROM pacientes p JOIN usuarios u ON u.id = p.usuario_id
            WHERE p.id = p_paciente;
            IF NOT FOUND THEN
                RAISE EXCEPTION 'paciente_no_existe' USING ERRCODE = 'no_data_found';
            END IF;
            -- Un documento no se repite: se dice de quién es (CA-4).
            SELECT p.id INTO v_otro
            FROM usuarios u LEFT JOIN pacientes p ON p.usuario_id = u.id
            WHERE u.tipo_documento = p_tipo AND u.numero_documento = p_numero
              AND u.id <> v_antes.usuario_id;
            IF FOUND THEN
                RAISE EXCEPTION 'documento_de_otro:%', coalesce(v_otro::text, '')
                    USING ERRCODE = 'unique_violation';
            END IF;

            UPDATE usuarios
            SET tipo_documento = p_tipo, numero_documento = p_numero, correo = p_correo
            WHERE id = v_antes.usuario_id;
            UPDATE pacientes
            SET nombres = p_nombres, apellidos = p_apellidos, fecha_nacimiento = p_nacimiento,
                telefono = p_telefono
            WHERE id = p_paciente;

            SELECT jsonb_object_agg(campo, jsonb_build_array(antes, despues)) INTO v_cambios
            FROM (VALUES
                ('tipo_documento', v_antes.tipo_documento, p_tipo),
                ('numero_documento', v_antes.numero_documento, p_numero),
                ('nombres', v_antes.nombres, p_nombres),
                ('apellidos', v_antes.apellidos, p_apellidos),
                ('fecha_nacimiento', v_antes.fecha_nacimiento::text, p_nacimiento::text),
                ('telefono', v_antes.telefono, p_telefono),
                ('correo', v_antes.correo, p_correo)
            ) AS c (campo, antes, despues)
            WHERE antes IS DISTINCT FROM despues;
            RETURN coalesce(v_cambios, '{}'::jsonb);
        END
        $$
        """
    )
    _solo_la_api("corregir_paciente(uuid, text, text, text, text, date, text, text)")

    # --- Fotos de perfil (HU-049). El archivo va al almacenamiento; aquí solo su clave.
    op.execute(
        """
        CREATE TABLE fotos_perfil (
            usuario_id uuid PRIMARY KEY REFERENCES usuarios,
            clave text NOT NULL,
            de_medico boolean NOT NULL,
            actualizada_en timestamptz NOT NULL
        )
        """
    )
    op.execute("ALTER TABLE fotos_perfil ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE fotos_perfil FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY interna ON fotos_perfil TO CURRENT_USER "
        f"USING ({_INTERNA}) WITH CHECK ({_INTERNA})"
    )
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON fotos_perfil TO vitalia_api")
    propia = "identidad() IN ('medico', 'paciente') AND usuario_id = usuario_actual()"
    # Nadie puede presentarse como médico sin serlo: de_medico sale de la sesión.
    veraz = f"{propia} AND de_medico = (identidad() = 'medico')"
    op.execute(
        "CREATE POLICY lectura ON fotos_perfil FOR SELECT TO vitalia_api "
        f"USING ({propia} OR identidad() = 'medico' OR (identidad() = 'paciente' AND de_medico))"
    )
    op.execute(f"CREATE POLICY pone ON fotos_perfil FOR INSERT TO vitalia_api WITH CHECK ({veraz})")
    op.execute(
        "CREATE POLICY cambia ON fotos_perfil FOR UPDATE TO vitalia_api "
        f"USING ({propia}) WITH CHECK ({veraz})"
    )
    op.execute(f"CREATE POLICY quita ON fotos_perfil FOR DELETE TO vitalia_api USING ({propia})")


def downgrade() -> None:
    op.execute("DROP TABLE fotos_perfil")
    op.execute("DROP FUNCTION corregir_paciente(uuid, text, text, text, text, date, text, text)")
    op.execute("DROP POLICY paciente_identifica ON pacientes")
    op.execute("DROP FUNCTION cambiar_mi_contacto(text, text)")
    op.execute("DROP FUNCTION cambiar_mi_contrasena(text, text, timestamptz)")
    op.execute("DROP FUNCTION fallos_de_contrasena_recientes()")
    op.execute("DROP FUNCTION hash_propio()")
    op.execute(
        """
        CREATE FUNCTION hash_del_medico_actual() RETURNS text
        LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public, pg_temp
        AS $$
            SELECT hash_contrasena FROM usuarios
            WHERE id = usuario_actual() AND identidad() = 'medico' AND rol = 'medico' AND activo
        $$
        """
    )
    _solo_la_api("hash_del_medico_actual()")

    codigos = ", ".join(f"'{codigo}'" for codigo in _PERMISOS)
    _sin_forzar(
        ("permisos", "rol_permiso"),
        [
            f"DELETE FROM rol_permiso WHERE permiso IN ({codigos})",
            f"DELETE FROM permisos WHERE codigo IN ({codigos})",
        ],
    )
