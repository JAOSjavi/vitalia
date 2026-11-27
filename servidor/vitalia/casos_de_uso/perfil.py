"""El perfil de cada usuario (HU-048): sus datos, su contraseña y su foto.

También la corrección de los datos de un paciente por el médico (HU-040, CA-3 y CA-4).
"""

import secrets
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from vitalia.casos_de_uso.autorizar import Autorizador
from vitalia.casos_de_uso.fichas import huella_de
from vitalia.casos_de_uso.puertos import (
    Archivos,
    Contrasenas,
    Cuenta,
    DatosDelPerfil,
    Reloj,
    UnidadDeTrabajo,
)
from vitalia.dominio.cuentas import (
    COLOMBIA,
    FALLOS_POR_HORA,
    ContrasenaActualIncorrecta,
    DatosDelPaciente,
    DemasiadosIntentos,
    revisar_contacto,
    revisar_contrasena_nueva,
    revisar_correccion,
)
from vitalia.dominio.errores import NoEncontrado
from vitalia.dominio.fotos import foto_limpia
from vitalia.dominio.historia_clinica import CAMPOS_DE_IDENTIFICACION, Valor, revisar
from vitalia.dominio.identidad import Identidad

# Lo que se anota en la bitácora cuando la contraseña que confirma un cambio no coincide.
# La función fallos_de_contrasena_recientes() de la base cuenta esta misma acción.
_CONTRASENA_RECHAZADA = "contrasena_rechazada"


@dataclass(frozen=True)
class MiPerfil:
    cuenta: Cuenta
    datos: DatosDelPerfil
    # Solo del paciente: los datos de identificación de su historia clínica (HU-041).
    identificacion: dict[str, Valor] | None


# De quién es la foto que se pide: la propia, la del médico o la de un paciente.
DeQuien = Literal["propia", "medico"] | UUID


class Perfil:
    def __init__(
        self,
        unidad: UnidadDeTrabajo,
        autorizador: Autorizador,
        contrasenas: Contrasenas,
        archivos: Archivos,
        reloj: Reloj,
    ) -> None:
        self._unidad = unidad
        self._autorizador = autorizador
        self._contrasenas = contrasenas
        self._archivos = archivos
        self._reloj = reloj

    async def ver(self, identidad: Identidad) -> MiPerfil:
        await self._autorizador.exigir(identidad, "cuenta.ver")
        usuario_id = _usuario(identidad)
        async with self._unidad.abrir(identidad) as trabajo:
            cuenta = await trabajo.cuentas.cuenta(usuario_id)
            datos = await trabajo.cuentas.datos_del_perfil(usuario_id)
            identificacion = None
            if (paciente_id := await trabajo.pacientes.mio()) is not None:
                identificacion = await trabajo.historia.identificacion(paciente_id)
        return MiPerfil(cuenta, datos, identificacion)

    async def cambiar_contacto(
        self, identidad: Identidad, telefono: str | None, correo: str, contrasena: str
    ) -> None:
        """Teléfono y correo propios, confirmando con la contraseña (HU-040, CA-1)."""
        await self._autorizador.exigir(identidad, "perfil.editar")
        telefono, correo = revisar_contacto(
            telefono if identidad.clase == "paciente" else None, correo
        )
        await self._confirmar(identidad, contrasena)
        async with self._unidad.abrir(identidad) as trabajo:
            await trabajo.cuentas.cambiar_mi_contacto(telefono, correo)
            await trabajo.bitacora.registrar(
                "contacto_cambiado",
                paciente_id=await trabajo.pacientes.mio(),
                detalle={"campos": ["correo"] if telefono is None else ["telefono", "correo"]},
            )

    async def guardar_identificacion(
        self, identidad: Identidad, cambios: Mapping[str, object]
    ) -> None:
        """El paciente completa los datos que pide su historia clínica (HU-041, CA-1)."""
        await self._autorizador.exigir(identidad, "perfil.editar")
        datos = revisar(cambios, CAMPOS_DE_IDENTIFICACION)
        async with self._unidad.abrir(identidad) as trabajo:
            paciente_id = await trabajo.pacientes.mio()
            if paciente_id is None:
                raise NoEncontrado()
            await trabajo.historia.guardar_identificacion(paciente_id, datos)
            await trabajo.bitacora.registrar(
                "identificacion_del_paciente",
                paciente_id=paciente_id,
                detalle={"campos": list(datos)},
            )

    async def cambiar_contrasena(
        self, identidad: Identidad, actual: str, nueva: str, ficha_de_la_sesion: str
    ) -> None:
        """Cierra las demás sesiones y deja abierta la de este equipo (HU-050)."""
        await self._autorizador.exigir(identidad, "perfil.editar")
        usuario_id = _usuario(identidad)
        async with self._unidad.abrir(identidad) as trabajo:
            cuenta = await trabajo.cuentas.cuenta(usuario_id)
        revisar_contrasena_nueva(nueva, cuenta.documento)
        await self._confirmar(identidad, actual)
        hash_nuevo = await self._contrasenas.cifrar(nueva)
        async with self._unidad.abrir(identidad) as trabajo:
            await trabajo.cuentas.cambiar_mi_contrasena(
                hash_nuevo, huella_de(ficha_de_la_sesion), self._reloj.ahora()
            )
            await trabajo.bitacora.registrar("contrasena_cambiada")

    async def poner_foto(self, identidad: Identidad, contenido: bytes) -> None:
        """La foto llega recortada y reducida; aquí se le quitan los metadatos (HU-049)."""
        await self._autorizador.exigir(identidad, "perfil.editar")
        usuario_id = _usuario(identidad)
        limpia = foto_limpia(contenido)
        clave = f"fotos/{usuario_id}/{secrets.token_hex(8)}.jpg"
        await self._archivos.guardar(clave, limpia)
        try:
            async with self._unidad.abrir(identidad) as trabajo:
                anterior = await trabajo.fotos.guardar(
                    usuario_id, clave, identidad.clase == "medico", self._reloj.ahora()
                )
                await trabajo.bitacora.registrar("foto_puesta")
        except Exception:
            await self._archivos.borrar(clave)
            raise
        if anterior is not None:
            await self._archivos.borrar(anterior)

    async def quitar_foto(self, identidad: Identidad) -> None:
        await self._autorizador.exigir(identidad, "perfil.editar")
        usuario_id = _usuario(identidad)
        async with self._unidad.abrir(identidad) as trabajo:
            clave = await trabajo.fotos.quitar(usuario_id)
            if clave is not None:
                await trabajo.bitacora.registrar("foto_quitada")
        if clave is not None:
            await self._archivos.borrar(clave)

    async def foto(self, identidad: Identidad, de: DeQuien) -> bytes | None:
        """La foto que esta persona puede ver, o None. Los permisos por fila deciden cuál."""
        await self._autorizador.exigir(identidad, "cuenta.ver")
        async with self._unidad.abrir(identidad) as trabajo:
            if de == "propia":
                clave = await trabajo.fotos.de_usuario(_usuario(identidad))
            elif de == "medico":
                clave = await trabajo.fotos.del_medico()
            else:
                clave = await trabajo.fotos.de_paciente(de)
        if clave is None:
            return None
        return await self._archivos.leer(clave)

    async def corregir_paciente(
        self, identidad: Identidad, paciente_id: UUID, datos: DatosDelPaciente
    ) -> dict[str, list[str | None]]:
        """El médico corrige cualquier dato; la bitácora guarda el antes y el después (CA-3)."""
        await self._autorizador.exigir(identidad, "pacientes.corregir")
        hoy = self._reloj.ahora().astimezone(COLOMBIA).date()
        datos = revisar_correccion(datos, hoy)
        async with self._unidad.abrir(identidad) as trabajo:
            cambios = await trabajo.pacientes.corregir(paciente_id, datos)
            if cambios:
                await trabajo.bitacora.registrar(
                    "datos_del_paciente_corregidos",
                    paciente_id=paciente_id,
                    detalle={"cambios": cambios},
                )
        return cambios

    async def _confirmar(self, identidad: Identidad, contrasena: str) -> None:
        """Comprueba la contraseña propia, con un tope de fallos por hora."""
        async with self._unidad.abrir(identidad) as trabajo:
            if await trabajo.cuentas.fallos_de_contrasena_recientes() >= FALLOS_POR_HORA:
                raise DemasiadosIntentos()
            hash_actual = await trabajo.cuentas.hash_propio()
        if not await self._contrasenas.verificar(contrasena, hash_actual):
            async with self._unidad.abrir(identidad) as trabajo:
                await trabajo.bitacora.registrar(_CONTRASENA_RECHAZADA)
            raise ContrasenaActualIncorrecta()


def _usuario(identidad: Identidad) -> UUID:
    assert identidad.usuario_id is not None
    return identidad.usuario_id
