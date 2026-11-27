"""La bitácora sale a un archivo JSON de líneas, por fechas y por paciente (HU-037, CA-4, D-43)."""

import json
from datetime import datetime, timedelta
from pathlib import Path
from uuid import UUID

import pytest
from sqlalchemy import text

from conftest import IngresarDoctora, NuevoPaciente
from vitalia.adaptadores.postgres.unidad import UnidadPostgres
from vitalia.casos_de_uso.exportar_bitacora import ExportarBitacora
from vitalia.dominio.cuentas import COLOMBIA, DatosInvalidos
from vitalia.dominio.identidad import Identidad
from vitalia.entrada import bitacora_en_json

pytestmark = pytest.mark.bd


async def _ficha_vista(doctora_ingresa: IngresarDoctora, nuevo_paciente: NuevoPaciente) -> str:
    """Registra un paciente, la médica abre su ficha y devuelve el número de documento."""
    paciente = await nuevo_paciente(nombres="Rosa Elena", apellidos="Duarte")
    numero: str = (await paciente.get("/api/v1/yo/perfil")).json()["numero_documento"]
    doctora = await doctora_ingresa()
    encontrados = (await doctora.get(f"/api/v1/pacientes?buscar={numero}")).json()
    paciente_id = encontrados["pacientes"][0]["id"]
    assert (await doctora.get(f"/api/v1/pacientes/{paciente_id}")).status_code == 200
    return numero


async def test_la_bitacora_de_hoy_sale_con_quien_actuo_y_el_paciente(
    unidad: UnidadPostgres,
    ingresar_doctora: IngresarDoctora,
    nuevo_paciente: NuevoPaciente,
    tmp_path: Path,
) -> None:
    numero = await _ficha_vista(ingresar_doctora, nuevo_paciente)
    hoy = datetime.now(COLOMBIA).date()

    entradas = await ExportarBitacora(unidad).ejecutar(hoy, hoy, numero)
    ruta = tmp_path / "bitacora.jsonl"
    bitacora_en_json.escribir(entradas, ruta)

    lineas = [json.loads(linea) for linea in ruta.read_text(encoding="utf-8").splitlines()]
    vista = next(linea for linea in lineas if linea["accion"] == "ficha_vista")
    assert vista["rol"] == "medico"
    assert vista["usuario"] == "CC 52345678"
    assert vista["paciente"] == "Rosa Elena Duarte"
    assert vista["documento_paciente"] == f"CC {numero}"
    assert vista["fecha"].endswith("-05:00")
    # Con el documento, solo sale lo de ese paciente.
    assert {linea["documento_paciente"] for linea in lineas} == {f"CC {numero}"}


async def test_fuera_de_las_fechas_no_sale_nada(
    unidad: UnidadPostgres, ingresar_doctora: IngresarDoctora, nuevo_paciente: NuevoPaciente
) -> None:
    numero = await _ficha_vista(ingresar_doctora, nuevo_paciente)
    ayer = datetime.now(COLOMBIA).date() - timedelta(days=1)

    assert await ExportarBitacora(unidad).ejecutar(ayer, ayer, numero) == []


async def test_las_fechas_al_reves_se_rechazan(unidad: UnidadPostgres) -> None:
    hoy = datetime.now(COLOMBIA).date()

    with pytest.raises(DatosInvalidos):
        await ExportarBitacora(unidad).ejecutar(hoy, hoy - timedelta(days=1))


async def test_ni_la_medica_ni_un_paciente_pueden_exportarla(
    unidad: UnidadPostgres, medico: UUID
) -> None:
    """Solo la orden del servidor, con la identidad sistema; ninguna sesión de la API la tiene."""
    for identidad in (Identidad("medico", medico), Identidad("paciente", medico)):
        with pytest.raises(Exception, match="solo_el_sistema"):
            async with unidad.abrir(identidad) as trabajo:
                await trabajo.conexion.execute(
                    text("SELECT * FROM bitacora_para_exportar(now(), now(), NULL)")
                )
