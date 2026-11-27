"""Lista, búsqueda y corrección de pacientes en PostgreSQL (HU-023, HU-040)."""

import json
from typing import cast
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncConnection

from vitalia.casos_de_uso.puertos import DatosDeLaFicha, PacienteEnLista
from vitalia.dominio.cuentas import (
    DatosDelPaciente,
    Documento,
    DocumentoDeOtroPaciente,
    TipoDocumento,
)
from vitalia.dominio.errores import NoEncontrado

# Por nombre, sin tildes ni mayúsculas y con cada palabra en cualquier parte ("ana mejia" encuentra
# a Ana María Mejía), o por el comienzo del documento escrito con puntos o espacios.
_COINCIDE = """
    (CAST(:texto AS text) IS NULL
     OR NOT EXISTS (
         SELECT 1 FROM regexp_split_to_table(sin_tildes(trim(:texto)), '\\s+') AS palabra
         WHERE sin_tildes(p.nombres || ' ' || p.apellidos) NOT LIKE '%' || palabra || '%')
     OR u.numero_documento LIKE regexp_replace(upper(:texto), '[\\s.\\-]', '', 'g') || '%')
"""


class PacientesPostgres:
    def __init__(self, conexion: AsyncConnection) -> None:
        self._conexion = conexion

    async def buscar(
        self, texto: str | None, pagina: int, tamano: int
    ) -> tuple[list[PacienteEnLista], int]:
        # Una sola consulta trae la página y el total.
        filas = (
            await self._conexion.execute(
                text(
                    "SELECT p.id, p.nombres, p.apellidos, p.telefono, u.tipo_documento, "
                    "u.numero_documento, count(*) OVER () AS total "
                    "FROM pacientes p JOIN usuarios u ON u.id = p.usuario_id "
                    f"WHERE {_COINCIDE} "
                    "ORDER BY sin_tildes(p.apellidos), sin_tildes(p.nombres) "
                    "LIMIT :tamano OFFSET :salto"
                ),
                {"texto": texto, "tamano": tamano, "salto": (pagina - 1) * tamano},
            )
        ).all()
        pacientes = [
            PacienteEnLista(
                id=f.id,
                nombres=f.nombres,
                apellidos=f.apellidos,
                documento=Documento(cast(TipoDocumento, f.tipo_documento), f.numero_documento),
                telefono=f.telefono,
            )
            for f in filas
        ]
        return pacientes, (filas[0].total if filas else 0)

    async def ficha(self, paciente_id: UUID) -> DatosDeLaFicha | None:
        fila = (
            await self._conexion.execute(
                text(
                    "SELECT p.id, p.nombres, p.apellidos, p.fecha_nacimiento, p.telefono, "
                    "u.tipo_documento, u.numero_documento, u.correo, u.activo "
                    "FROM pacientes p JOIN usuarios u ON u.id = p.usuario_id WHERE p.id = :id"
                ),
                {"id": paciente_id},
            )
        ).one_or_none()
        if fila is None:
            return None
        return DatosDeLaFicha(
            id=fila.id,
            nombres=fila.nombres,
            apellidos=fila.apellidos,
            documento=Documento(cast(TipoDocumento, fila.tipo_documento), fila.numero_documento),
            fecha_nacimiento=fila.fecha_nacimiento,
            telefono=fila.telefono,
            correo=fila.correo,
            activo=fila.activo,
        )

    async def existe(self, paciente_id: UUID) -> bool:
        return bool(
            await self._conexion.scalar(
                text("SELECT EXISTS (SELECT 1 FROM pacientes WHERE id = :id)"), {"id": paciente_id}
            )
        )

    async def mio(self) -> UUID | None:
        paciente_id: UUID | None = await self._conexion.scalar(text("SELECT paciente_actual()"))
        return paciente_id

    async def corregir(
        self, paciente_id: UUID, datos: DatosDelPaciente
    ) -> dict[str, list[str | None]]:
        try:
            cambios = await self._conexion.scalar(
                text(
                    "SELECT corregir_paciente(:paciente, :tipo, :numero, :nombres, "
                    ":apellidos, :nacimiento, :telefono, :correo)"
                ),
                {
                    "paciente": paciente_id,
                    "tipo": datos.documento.tipo,
                    "numero": datos.documento.numero,
                    "nombres": datos.nombres,
                    "apellidos": datos.apellidos,
                    "nacimiento": datos.fecha_nacimiento,
                    "telefono": datos.telefono,
                    "correo": datos.correo,
                },
            )
        except DBAPIError as error:
            mensaje = str(error.orig)
            if "documento_de_otro:" in mensaje:
                otro = mensaje.split("documento_de_otro:", 1)[1].split()[0].strip()
                raise DocumentoDeOtroPaciente(otro or None) from error
            if "paciente_no_existe" in mensaje:
                raise NoEncontrado() from error
            raise
        return cast(
            dict[str, list[str | None]],
            json.loads(cambios) if isinstance(cambios, str) else cambios,
        )
