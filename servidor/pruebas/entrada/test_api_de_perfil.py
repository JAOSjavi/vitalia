"""Perfil por la API: datos, contraseña, foto y corrección por el médico.

HU-048, HU-049, HU-050, HU-040 (CA-1 a CA-4) y HU-041 (CA-1, del lado del paciente).
"""

import json
from typing import Any
from uuid import UUID

import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy import Row, text

from conftest import IngresarDoctora, NuevoPaciente, navegador
from vitalia.adaptadores.postgres.unidad import UnidadPostgres
from vitalia.dominio.cuentas import FALLOS_POR_HORA
from vitalia.dominio.identidad import Identidad

pytestmark = pytest.mark.bd

CONTRASENA = "girasol2026"


def _jpeg(texto_oculto: bytes = b"") -> bytes:
    def segmento(marcador: int, datos: bytes) -> bytes:
        return bytes([0xFF, marcador]) + (len(datos) + 2).to_bytes(2, "big") + datos

    exif = segmento(0xE1, b"Exif\x00\x00GPS " + texto_oculto) if texto_oculto else b""
    return (
        b"\xff\xd8"
        + segmento(0xE0, b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00")
        + exif
        + segmento(0xDA, b"\x01\x01\x00\x00\x3f\x00")
        + b"\x12\x34\xff\xd9"
    )


async def _ingresar_otra_vez(api: FastAPI, paciente: httpx.AsyncClient, contrasena: str) -> int:
    """Abre otra sesión del mismo paciente desde otro equipo; devuelve el estado del ingreso."""
    perfil = (await paciente.get("/api/v1/yo/perfil")).json()
    async with navegador(api, "10.0.0.77") as otro:
        respuesta = await otro.post(
            "/api/v1/sesion",
            json={
                "tipo_documento": perfil["tipo_documento"],
                "numero_documento": perfil["numero_documento"],
                "contrasena": contrasena,
            },
        )
    return respuesta.status_code


# --- HU-048 y HU-041: ver el perfil y completar la identificación


async def test_el_paciente_ve_su_perfil_con_su_identificacion(
    nuevo_paciente: NuevoPaciente,
) -> None:
    paciente = await nuevo_paciente(nombres="Rosa Elena", apellidos="Duarte")

    perfil = (await paciente.get("/api/v1/yo/perfil")).json()

    assert perfil["rol"] == "paciente"
    assert perfil["nombres"] == "Rosa Elena"
    assert perfil["telefono"] == "3185550116"
    assert perfil["fecha_nacimiento"] == "1958-03-02"
    assert perfil["registro_profesional"] is None
    assert perfil["identificacion"]["municipio"] is None


async def test_la_medica_ve_su_perfil_sin_identificacion(
    ingresar_doctora: IngresarDoctora,
) -> None:
    doctora = await ingresar_doctora()

    perfil = (await doctora.get("/api/v1/yo/perfil")).json()

    assert perfil["rol"] == "medico"
    assert perfil["telefono"] is None
    assert perfil["identificacion"] is None


async def test_el_paciente_completa_su_identificacion_y_no_puede_tocar_su_nombre(
    nuevo_paciente: NuevoPaciente,
) -> None:
    paciente = await nuevo_paciente()

    guardada = await paciente.put(
        "/api/v1/yo/identificacion",
        json={"datos": {"municipio": "Zipaquirá", "ocupacion": "Docente", "sexo": "M"}},
    )
    con_nombre = await paciente.put("/api/v1/yo/identificacion", json={"datos": {"nombres": "X"}})

    assert guardada.status_code == 204
    identificacion = (await paciente.get("/api/v1/yo/perfil")).json()["identificacion"]
    assert identificacion["municipio"] == "Zipaquirá"
    assert identificacion["sexo"] == "M"
    assert con_nombre.status_code == 400


# --- HU-040, CA-1: contacto propio con la contraseña


async def test_el_paciente_cambia_su_contacto_confirmando_con_su_contrasena(
    nuevo_paciente: NuevoPaciente,
) -> None:
    paciente = await nuevo_paciente()
    contacto = {"telefono": "300 555 0199", "correo": "Rosa.Nueva@Ejemplo.Test"}

    sin_contrasena = await paciente.put(
        "/api/v1/yo/contacto", json={**contacto, "contrasena": "otra-cosa"}
    )
    con_contrasena = await paciente.put(
        "/api/v1/yo/contacto", json={**contacto, "contrasena": CONTRASENA}
    )

    assert sin_contrasena.status_code == 422
    assert sin_contrasena.json()["codigo"] == "contrasena_incorrecta"
    assert con_contrasena.status_code == 204
    perfil = (await paciente.get("/api/v1/yo/perfil")).json()
    assert perfil["telefono"] == "3005550199"
    assert perfil["correo"] == "rosa.nueva@ejemplo.test"


async def test_un_contacto_mal_escrito_no_se_guarda(nuevo_paciente: NuevoPaciente) -> None:
    paciente = await nuevo_paciente()

    respuesta = await paciente.put(
        "/api/v1/yo/contacto",
        json={"telefono": "12", "correo": "sin-arroba", "contrasena": CONTRASENA},
    )

    assert respuesta.status_code == 400
    assert set(respuesta.json()["detalle"]) == {"telefono", "correo"}


async def test_demasiados_fallos_de_contrasena_bloquean_los_cambios_por_una_hora(
    nuevo_paciente: NuevoPaciente,
) -> None:
    paciente = await nuevo_paciente()
    malo = {"actual": "no-es-esta", "nueva": "girasol2099"}

    for _ in range(FALLOS_POR_HORA):
        assert (await paciente.put("/api/v1/yo/contrasena", json=malo)).status_code == 422
    bloqueado = await paciente.put(
        "/api/v1/yo/contrasena", json={"actual": CONTRASENA, "nueva": "girasol2099"}
    )

    assert bloqueado.status_code == 429
    assert bloqueado.json()["codigo"] == "demasiados_intentos"


# --- HU-050: cambiar la contraseña


async def test_cambiar_la_contrasena_cierra_las_otras_sesiones_y_deja_esta(
    api: FastAPI, nuevo_paciente: NuevoPaciente
) -> None:
    paciente = await nuevo_paciente()
    perfil = (await paciente.get("/api/v1/yo/perfil")).json()
    otro_equipo = navegador(api, "10.0.0.88")
    await otro_equipo.post(
        "/api/v1/sesion",
        json={
            "tipo_documento": perfil["tipo_documento"],
            "numero_documento": perfil["numero_documento"],
            "contrasena": CONTRASENA,
        },
    )
    assert (await otro_equipo.get("/api/v1/yo")).status_code == 200

    cambio = await paciente.put(
        "/api/v1/yo/contrasena", json={"actual": CONTRASENA, "nueva": "margarita2027"}
    )

    assert cambio.status_code == 204
    assert (await paciente.get("/api/v1/yo")).status_code == 200
    assert (await otro_equipo.get("/api/v1/yo")).status_code == 401
    await otro_equipo.aclose()
    assert await _ingresar_otra_vez(api, paciente, CONTRASENA) == 401
    assert await _ingresar_otra_vez(api, paciente, "margarita2027") == 200


async def test_la_contrasena_nueva_cumple_las_reglas(nuevo_paciente: NuevoPaciente) -> None:
    paciente = await nuevo_paciente()

    respuesta = await paciente.put(
        "/api/v1/yo/contrasena", json={"actual": CONTRASENA, "nueva": "corta"}
    )

    assert respuesta.status_code == 400
    assert "nueva" in respuesta.json()["detalle"]


async def _bitacora(
    unidad: UnidadPostgres, medico: UUID, sql: str, **valores: object
) -> list[Row[Any]]:
    """Lee la bitácora como la médica, que es quien puede consultarla."""
    async with unidad.abrir(Identidad("medico", medico)) as trabajo:
        return list((await trabajo.conexion.execute(text(sql), valores)).all())


async def test_el_cambio_de_contrasena_queda_en_la_bitacora_sin_la_contrasena(
    nuevo_paciente: NuevoPaciente, unidad: UnidadPostgres, medico: UUID
) -> None:
    paciente = await nuevo_paciente()
    usuario = (await paciente.get("/api/v1/yo")).json()["usuario_id"]

    await paciente.put(
        "/api/v1/yo/contrasena", json={"actual": CONTRASENA, "nueva": "margarita2027"}
    )

    filas = await _bitacora(
        unidad,
        medico,
        "SELECT accion, detalle::text AS detalle FROM bitacora WHERE usuario_id = :u",
        u=usuario,
    )
    assert "contrasena_cambiada" in [f.accion for f in filas]
    assert not any("margarita" in (f.detalle or "") for f in filas)


# --- HU-049: foto de perfil


async def test_la_foto_se_guarda_sin_ubicacion_y_solo_la_ven_el_paciente_y_la_medica(
    nuevo_paciente: NuevoPaciente, ingresar_doctora: IngresarDoctora
) -> None:
    paciente = await nuevo_paciente()
    otro = await nuevo_paciente(nombres="Hernando", apellidos="Pardo")
    doctora = await ingresar_doctora()
    perfil = (await paciente.get("/api/v1/yo/perfil")).json()
    paciente_id = (
        await doctora.get(f"/api/v1/pacientes?buscar={perfil['numero_documento']}")
    ).json()["pacientes"][0]["id"]

    puesta = await paciente.put(
        "/api/v1/yo/foto",
        content=_jpeg(b"4.6097,-74.0817"),
        headers={"Content-Type": "image/jpeg"},
    )

    assert puesta.status_code == 204
    propia = await paciente.get("/api/v1/yo/foto")
    assert propia.status_code == 200
    assert propia.headers["content-type"] == "image/jpeg"
    assert propia.content == _jpeg()
    assert (await doctora.get(f"/api/v1/pacientes/{paciente_id}/foto")).content == _jpeg()
    # Otro paciente no la ve: para él no hay foto.
    assert (await otro.get(f"/api/v1/pacientes/{paciente_id}/foto")).status_code == 204


async def test_quitar_la_foto_vuelve_a_las_iniciales(nuevo_paciente: NuevoPaciente) -> None:
    paciente = await nuevo_paciente()
    await paciente.put("/api/v1/yo/foto", content=_jpeg())

    quitada = await paciente.delete("/api/v1/yo/foto")

    assert quitada.status_code == 204
    assert (await paciente.get("/api/v1/yo/foto")).status_code == 204


async def test_lo_que_no_es_una_foto_jpeg_se_rechaza(nuevo_paciente: NuevoPaciente) -> None:
    paciente = await nuevo_paciente()

    respuesta = await paciente.put("/api/v1/yo/foto", content=b"\x89PNG\r\n\x1a\n" + b"0" * 40)

    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "foto_invalida"


async def test_los_pacientes_ven_la_foto_de_la_medica(
    nuevo_paciente: NuevoPaciente, ingresar_doctora: IngresarDoctora
) -> None:
    doctora = await ingresar_doctora()
    paciente = await nuevo_paciente()
    await doctora.put("/api/v1/yo/foto", content=_jpeg())
    try:
        respuesta = await paciente.get("/api/v1/medico/foto")
        assert respuesta.status_code == 200
        assert respuesta.content == _jpeg()
    finally:
        await doctora.delete("/api/v1/yo/foto")


# --- HU-040, CA-3 y CA-4: el médico corrige los datos


async def _id_del_paciente(doctora: httpx.AsyncClient, paciente: httpx.AsyncClient) -> str:
    numero = (await paciente.get("/api/v1/yo/perfil")).json()["numero_documento"]
    paciente_id: str = (await doctora.get(f"/api/v1/pacientes?buscar={numero}")).json()[
        "pacientes"
    ][0]["id"]
    return paciente_id


async def test_la_medica_corrige_los_datos_y_la_bitacora_guarda_el_antes_y_el_despues(
    nuevo_paciente: NuevoPaciente,
    ingresar_doctora: IngresarDoctora,
    unidad: UnidadPostgres,
    medico: UUID,
) -> None:
    paciente = await nuevo_paciente(nombres="Rosa Elena", apellidos="Duarte")
    doctora = await ingresar_doctora()
    paciente_id = await _id_del_paciente(doctora, paciente)
    perfil = (await paciente.get("/api/v1/yo/perfil")).json()

    respuesta = await doctora.put(
        f"/api/v1/pacientes/{paciente_id}/datos",
        json={
            "tipo_documento": perfil["tipo_documento"],
            "numero_documento": perfil["numero_documento"],
            "nombres": "Rosa Helena",
            "apellidos": "Duarte",
            "fecha_nacimiento": "1958-03-02",
            "telefono": "3185550116",
            "correo": "paciente@ejemplo.test",
        },
    )

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["cambios"] == {"nombres": ["Rosa Elena", "Rosa Helena"]}
    assert (await paciente.get("/api/v1/yo/perfil")).json()["nombres"] == "Rosa Helena"
    filas = await _bitacora(
        unidad,
        medico,
        "SELECT detalle::text AS detalle FROM bitacora "
        "WHERE accion = 'datos_del_paciente_corregidos' AND paciente_id = :p",
        p=paciente_id,
    )
    assert json.loads(filas[0].detalle) == {"cambios": {"nombres": ["Rosa Elena", "Rosa Helena"]}}


async def test_un_documento_de_otro_paciente_no_se_repite_y_se_dice_de_quien_es(
    nuevo_paciente: NuevoPaciente, ingresar_doctora: IngresarDoctora
) -> None:
    rosa = await nuevo_paciente(nombres="Rosa Elena", apellidos="Duarte")
    hernando = await nuevo_paciente(nombres="Hernando", apellidos="Pardo")
    doctora = await ingresar_doctora()
    id_de_rosa = await _id_del_paciente(doctora, rosa)
    id_de_hernando = await _id_del_paciente(doctora, hernando)
    documento_de_hernando = (await hernando.get("/api/v1/yo/perfil")).json()["numero_documento"]

    respuesta = await doctora.put(
        f"/api/v1/pacientes/{id_de_rosa}/datos",
        json={
            "tipo_documento": "CC",
            "numero_documento": documento_de_hernando,
            "nombres": "Rosa Elena",
            "apellidos": "Duarte",
            "fecha_nacimiento": "1958-03-02",
            "telefono": "3185550116",
            "correo": "paciente@ejemplo.test",
        },
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["detalle"] == {"paciente_id": id_de_hernando}


async def test_un_paciente_no_corrige_datos_de_nadie(nuevo_paciente: NuevoPaciente) -> None:
    paciente = await nuevo_paciente()
    perfil = (await paciente.get("/api/v1/yo/perfil")).json()

    respuesta = await paciente.put(
        f"/api/v1/pacientes/{perfil['usuario_id']}/datos",
        json={
            "tipo_documento": "CC",
            "numero_documento": perfil["numero_documento"],
            "nombres": "Otro",
            "apellidos": "Nombre",
            "fecha_nacimiento": "1958-03-02",
            "telefono": "3185550116",
            "correo": "paciente@ejemplo.test",
        },
    )

    assert respuesta.status_code == 403
