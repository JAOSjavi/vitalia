"""Perfil del usuario: datos, contraseña y foto (HU-048, HU-049, HU-050, HU-040 y HU-041)."""

from datetime import date
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Request, Response, status
from pydantic import BaseModel, Field

from vitalia.casos_de_uso.perfil import DeQuien, MiPerfil
from vitalia.dominio.cuentas import DatosDelPaciente, Documento, TipoDocumento
from vitalia.dominio.fotos import TAMANO_MAXIMO_DE_LA_FOTO, TIPO_DE_LA_FOTO, FotoInvalida
from vitalia.dominio.identidad import Rol
from vitalia.entrada.sesion import Sesion, casos, ficha_de_la_sesion

rutas = APIRouter(prefix="/api/v1")


class PerfilRespuesta(BaseModel):
    usuario_id: UUID
    rol: Rol
    tipo_documento: TipoDocumento
    numero_documento: str
    nombres: str
    apellidos: str
    correo: str | None
    telefono: str | None
    fecha_nacimiento: date | None
    registro_profesional: str | None
    identificacion: dict[str, Any] | None

    @classmethod
    def de(cls, perfil: MiPerfil) -> "PerfilRespuesta":
        cuenta, datos = perfil.cuenta, perfil.datos
        return cls(
            usuario_id=cuenta.usuario_id,
            rol=cuenta.rol,
            tipo_documento=cuenta.documento.tipo,
            numero_documento=cuenta.documento.numero,
            nombres=cuenta.nombres,
            apellidos=cuenta.apellidos,
            correo=cuenta.correo,
            telefono=datos.telefono,
            fecha_nacimiento=datos.fecha_nacimiento,
            registro_profesional=datos.registro_profesional,
            identificacion=None if perfil.identificacion is None else dict(perfil.identificacion),
        )


class Contacto(BaseModel):
    # El médico no tiene teléfono en su cuenta: lo deja vacío.
    telefono: str | None = Field(default=None, max_length=30)
    correo: str = Field(max_length=120)
    contrasena: str = Field(min_length=1, max_length=200)


class Identificacion(BaseModel):
    datos: dict[str, Any]


class CambioDeContrasena(BaseModel):
    actual: str = Field(min_length=1, max_length=200)
    nueva: str = Field(max_length=200)


class Correccion(BaseModel):
    tipo_documento: TipoDocumento
    numero_documento: str = Field(max_length=30)
    nombres: str = Field(max_length=120)
    apellidos: str = Field(max_length=120)
    fecha_nacimiento: date
    telefono: str = Field(max_length=30)
    correo: str = Field(max_length=120)


class Corregidos(BaseModel):
    # Cada campo que cambió, con el valor anterior y el nuevo.
    cambios: dict[str, list[str | None]]


@rutas.get("/yo/perfil")
async def ver_perfil(identidad: Sesion, request: Request) -> PerfilRespuesta:
    return PerfilRespuesta.de(await casos(request).perfil.ver(identidad))


@rutas.put("/yo/contacto", status_code=status.HTTP_204_NO_CONTENT)
async def cambiar_contacto(datos: Contacto, identidad: Sesion, request: Request) -> None:
    await casos(request).perfil.cambiar_contacto(
        identidad, datos.telefono, datos.correo, datos.contrasena
    )


@rutas.put("/yo/identificacion", status_code=status.HTTP_204_NO_CONTENT)
async def guardar_identificacion(
    datos: Identificacion, identidad: Sesion, request: Request
) -> None:
    await casos(request).perfil.guardar_identificacion(identidad, datos.datos)


@rutas.put("/yo/contrasena", status_code=status.HTTP_204_NO_CONTENT)
async def cambiar_contrasena(
    datos: CambioDeContrasena, identidad: Sesion, request: Request
) -> None:
    await casos(request).perfil.cambiar_contrasena(
        identidad, datos.actual, datos.nueva, ficha_de_la_sesion(request)
    )


@rutas.put("/yo/foto", status_code=status.HTTP_204_NO_CONTENT)
async def poner_foto(identidad: Sesion, request: Request) -> None:
    """La foto viaja como el cuerpo de la petición, ya recortada y reducida en el equipo."""
    largo = request.headers.get("content-length")
    if largo is not None and largo.isdigit() and int(largo) > TAMANO_MAXIMO_DE_LA_FOTO:
        raise FotoInvalida()
    await casos(request).perfil.poner_foto(identidad, await request.body())


@rutas.delete("/yo/foto", status_code=status.HTTP_204_NO_CONTENT)
async def quitar_foto(identidad: Sesion, request: Request) -> None:
    await casos(request).perfil.quitar_foto(identidad)


async def _foto(identidad: Sesion, request: Request, de: DeQuien) -> Response:
    """Sin foto responde 204: la pantalla muestra las iniciales sin un error en la consola."""
    contenido = await casos(request).perfil.foto(identidad, de)
    if contenido is None:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    return Response(content=contenido, media_type=TIPO_DE_LA_FOTO)


@rutas.get("/yo/foto")
async def mi_foto(identidad: Sesion, request: Request) -> Response:
    return await _foto(identidad, request, "propia")


@rutas.get("/medico/foto")
async def foto_del_medico(identidad: Sesion, request: Request) -> Response:
    return await _foto(identidad, request, "medico")


@rutas.get("/pacientes/{paciente_id}/foto")
async def foto_del_paciente(paciente_id: UUID, identidad: Sesion, request: Request) -> Response:
    return await _foto(identidad, request, paciente_id)


@rutas.put("/pacientes/{paciente_id}/datos")
async def corregir_paciente(
    paciente_id: UUID, datos: Correccion, identidad: Sesion, request: Request
) -> Corregidos:
    cambios = await casos(request).perfil.corregir_paciente(
        identidad,
        paciente_id,
        DatosDelPaciente(
            documento=Documento(datos.tipo_documento, datos.numero_documento),
            nombres=datos.nombres,
            apellidos=datos.apellidos,
            fecha_nacimiento=datos.fecha_nacimiento,
            telefono=datos.telefono,
            correo=datos.correo,
        ),
    )
    return Corregidos(cambios=cambios)
