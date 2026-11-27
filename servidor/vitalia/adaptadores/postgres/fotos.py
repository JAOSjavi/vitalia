"""Fotos de perfil en PostgreSQL (HU-049). Quién ve cuál lo deciden los permisos por fila."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


class FotosPostgres:
    def __init__(self, conexion: AsyncConnection) -> None:
        self._conexion = conexion

    async def de_usuario(self, usuario_id: UUID) -> str | None:
        clave: str | None = await self._conexion.scalar(
            text("SELECT clave FROM fotos_perfil WHERE usuario_id = :id"), {"id": usuario_id}
        )
        return clave

    async def de_paciente(self, paciente_id: UUID) -> str | None:
        clave: str | None = await self._conexion.scalar(
            text(
                "SELECT f.clave FROM fotos_perfil f "
                "JOIN pacientes p ON p.usuario_id = f.usuario_id WHERE p.id = :id"
            ),
            {"id": paciente_id},
        )
        return clave

    async def del_medico(self) -> str | None:
        clave: str | None = await self._conexion.scalar(
            text("SELECT clave FROM fotos_perfil WHERE de_medico")
        )
        return clave

    async def guardar(
        self, usuario_id: UUID, clave: str, de_medico: bool, ahora: datetime
    ) -> str | None:
        anterior = await self.de_usuario(usuario_id)
        await self._conexion.execute(
            text(
                "INSERT INTO fotos_perfil (usuario_id, clave, de_medico, actualizada_en) "
                "VALUES (:id, :clave, :de_medico, :ahora) "
                "ON CONFLICT (usuario_id) DO UPDATE "
                "SET clave = excluded.clave, de_medico = excluded.de_medico, "
                "actualizada_en = excluded.actualizada_en"
            ),
            {"id": usuario_id, "clave": clave, "de_medico": de_medico, "ahora": ahora},
        )
        return anterior

    async def quitar(self, usuario_id: UUID) -> str | None:
        clave: str | None = await self._conexion.scalar(
            text("DELETE FROM fotos_perfil WHERE usuario_id = :id RETURNING clave"),
            {"id": usuario_id},
        )
        return clave
