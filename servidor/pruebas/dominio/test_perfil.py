"""Reglas del perfil: contacto, contraseña nueva y foto sin metadatos (HU-040, HU-049, HU-050)."""

import pytest

from vitalia.dominio.cuentas import (
    DatosInvalidos,
    Documento,
    revisar_contacto,
    revisar_contrasena_nueva,
)
from vitalia.dominio.fotos import TAMANO_MAXIMO_DE_LA_FOTO, FotoInvalida, foto_limpia


def _segmento(marcador: int, datos: bytes) -> bytes:
    return bytes([0xFF, marcador]) + (len(datos) + 2).to_bytes(2, "big") + datos


JFIF = _segmento(0xE0, b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00")
EXIF = _segmento(0xE1, b"Exif\x00\x00GPSLatitude 4.6097 GPSLongitude -74.0817")
COMENTARIO = _segmento(0xFE, b"tomada en casa")
IMAGEN = _segmento(0xDA, b"\x01\x01\x00\x00\x3f\x00") + b"\x12\x34\x56" + b"\xff\xd9"


def jpeg_con_ubicacion() -> bytes:
    return b"\xff\xd8" + JFIF + EXIF + COMENTARIO + IMAGEN


def test_la_foto_pierde_la_ubicacion_y_los_comentarios_y_conserva_la_imagen() -> None:
    limpia = foto_limpia(jpeg_con_ubicacion())

    assert limpia == b"\xff\xd8" + JFIF + IMAGEN
    assert b"GPS" not in limpia


@pytest.mark.parametrize(
    "contenido",
    [
        b"\x89PNG\r\n\x1a\n" + b"\x00" * 20,
        b"",
        b"\xff\xd8" + JFIF,
        b"\xff\xd8" + EXIF[:6],
        b"\xff\xd8" + b"\x00" * (TAMANO_MAXIMO_DE_LA_FOTO + 1),
    ],
    ids=["png", "vacia", "sin imagen", "cortada", "muy grande"],
)
def test_lo_que_no_es_una_foto_jpeg_completa_se_rechaza(contenido: bytes) -> None:
    with pytest.raises(FotoInvalida):
        foto_limpia(contenido)


def test_el_contacto_se_limpia_y_se_revisa() -> None:
    assert revisar_contacto("318 555-0116", " Rosa@Ejemplo.Test ") == (
        "3185550116",
        "rosa@ejemplo.test",
    )
    assert revisar_contacto(None, "medica@ejemplo.test") == (None, "medica@ejemplo.test")
    with pytest.raises(DatosInvalidos) as error:
        revisar_contacto("12", "sin-arroba")
    assert set(error.value.campos) == {"telefono", "correo"}


def test_la_contrasena_nueva_cumple_las_reglas_del_registro() -> None:
    documento = Documento("CC", "41652318")
    revisar_contrasena_nueva("girasol2027", documento)
    with pytest.raises(DatosInvalidos) as error:
        revisar_contrasena_nueva("41652318x1", documento)
    assert "documento" in error.value.campos["nueva"]
